"""Compare the logged forecasts with the county's test results.

Takes the county's LM5 enterococcus test series exactly as pipeline/forecast_rule.py
builds it (load_tests), matches each test date to the forecasts logged for that
date in open-data/forecast_log.csv (one per lead, 0 to 6 days ahead), and writes
open-data/forecast_scored.csv. That file is derived: it is rebuilt from the log
and the database every time and may be regenerated at any time. The log itself
is never touched by this script.

The state's copy of the county's results (ceden_raw) lags by weeks. For a day
it does not have yet, the result is taken from the county's own weekly results
file (table county_weekly, written by pipeline/fetch_county_weekly.py), and the
row's result_source says so. Those results are provisional: once the state's
copy has the day, its number is used instead.

Rows: every test that has a forecast logged for it, and also every test after
the last test the live model was fitted on (models/, data.last_test)
even without a logged forecast, so that each result the rule has never seen is
scored at least with the recorded weather. forecast_logged says which.

Columns: target_date, result_mpn, failed (1 if over 104), far_over (1 if over
312), chance_lead0 .. chance_lead6, level_lead0 .. level_lead6 (blank where no
forecast was logged at that lead), then what actually happened, from the
database as it stands when this is run (the rain archive revises past rain a
little, so these can drift):
  rain3_actual_mm, ground_actual    rain over the test day and two days before,
                                    and the ground index, from weather_daily
                                    and rain_context
  chance_actual_weather,            what the rule gives when fed those actual
  level_actual_weather              values
  rain3_error_mm_lead0/1/3          logged rain3_mm minus actual
  temp_mean_c_lead1,                the temperature and sunshine forecast logged
  temp_mean_actual_c,               one day ahead, beside the values in
  sun_mj_m2_lead1, sun_actual_mj_m2 wx_extra_daily (blank if not available)
and last (added 9 Dec 2026):
  result_source                     "state" (the state's copy) or "county weekly
                                    file" (provisional, see above)
  forecast_logged                   1 if any forecast was logged for the day,
                                    0 for a test kept only because the rule
                                    never saw it
  rule_version                      the version of the model used for
                                    level_actual_weather: the one that issued the
                                    day's forecast, or the live one if none was
                                    logged (pipeline/live_model.py)

Then prints a plain summary: the number of tests scored so far; for leads 0, 1
and 3, how many tests fell in each level and the share that failed, beside the
odds in the live model's file (those odds come from the 2022-2026 record,
held out; they are not a promise); and a ranking score (AUC) once at least 20
tests at that lead have both outcomes. A test is "scored" once at least one
forecast for its date is in the log. A second table covers every test after
the fitted record, with the rule fed the recorded weather.

The summary ends with "Was it the rule or the weather forecast?": for leads 0,
1 and 3, how many tests changed level between the forecast as issued and the
same rule fed the actual weather, the typical size of the rain error, and the
share that failed at each level both ways. A change to the rule is to be
judged on the rule fed the actual weather; the weather forecast's own error is
reported separately. Nothing here says the water is ever safe.

Needs the database (data/pacifica.db), numpy and pandas. Run from the repo root:
    python3 pipeline/forecast_score.py
"""

import csv
import json
import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))  # find forecast_rule even under python -I
import forecast_rule as fr  # noqa: E402  (the county tests and the ranking score)
import live_model as lm  # noqa: E402  (the model that issued each forecast, by version)

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "pacifica.db"
LOG = ROOT / "open-data" / "forecast_log.csv"
OUT = ROOT / "open-data" / "forecast_scored.csv"

LEADS = range(7)
SUMMARY_LEADS = (0, 1, 3)
MIN_TESTS_FOR_AUC = 20
ERROR_LEADS = (0, 1, 3)
# Columns this script reads from the log; the log may have more (the weather
# forecast columns), and the weather ones are optional.
LOG_COLUMNS = ["issued_at_utc", "issue_date", "target_date", "lead_days", "rain3_mm",
               "rain3_forecast_mm", "ground_idx", "chance", "level", "rule_version"]


def read_log():
    """{(target_date, lead): the logged row as a dict}; the earliest logged row
    wins if a pair somehow appears twice."""
    if not LOG.exists():
        return {}
    out = {}
    with open(LOG, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or reader.fieldnames[:len(LOG_COLUMNS)] != LOG_COLUMNS:
            sys.exit(f"{LOG.name} does not have the expected header")
        for row in reader:
            key = (row["target_date"], int(row["lead_days"]))
            if key in out:
                print(f"warn: more than one row for {key}; keeping the first", file=sys.stderr)
                continue
            out[key] = row
    return out


def num(x):
    """A float from a log cell, or None if blank."""
    try:
        return float(x) if x not in ("", None) else None
    except ValueError:
        return None


def load_extra_actuals(con):
    """{date string: (temp_mean, solar_mj)} from wx_extra_daily, or {} if the
    table or its columns are not there."""
    try:
        cols = {r[1] for r in con.execute("PRAGMA table_info(wx_extra_daily)")}
        if not {"date", "temp_mean", "solar_mj"} <= cols:
            return {}
        return {str(d)[:10]: (t, m) for d, t, m in
                con.execute("SELECT date, temp_mean, solar_mj FROM wx_extra_daily")}
    except sqlite3.Error:
        return {}


def county_weekly_tests(con, known):
    """LM5 enterococcus days from the county's weekly results files that the
    state's copy does not have (dates not in `known`): columns date, value.
    Empty, with a note, if the table is not in the database."""
    try:
        cw = pd.read_sql("""SELECT sample_date, ent FROM county_weekly
                            WHERE site LIKE 'Linda Mar #5%' AND ent IS NOT NULL""", con)
    except Exception as e:  # pandas wraps sqlite3.Error; the table is absent if the fetch failed
        print(f"note: no county weekly results ({e}); scoring from the state's copy only",
              file=sys.stderr)
        return pd.DataFrame({"date": pd.Series(dtype="datetime64[ns]"), "value": pd.Series(dtype=float)})
    cw["date"] = pd.to_datetime(cw.sample_date).dt.normalize()
    cw = cw.groupby("date", as_index=False).ent.max().rename(columns={"ent": "value"})
    return cw[~cw.date.isin(known)].sort_values("date").reset_index(drop=True)


def all_tests(con):
    """The state's tests (fr.load_tests) plus the county weekly files' days the
    state does not have yet, each with rain3, ground, fail, far and source."""
    state = fr.load_tests(con).assign(source="state")
    extra = county_weekly_tests(con, set(fr.county_series(con).date))
    if extra.empty:
        return state
    wx = pd.read_sql("SELECT date, precip_mm FROM weather_daily", con)
    rc = pd.read_sql("SELECT date, ground_idx FROM rain_context", con)
    extra = fr._attach(extra, wx, rc).assign(source="county weekly file")
    return pd.concat([state, extra], ignore_index=True).sort_values("date").reset_index(drop=True)


def fmt(v, nd):
    return "" if v is None else f"{v:.{nd}f}"


def share(rows, key):
    return f"{sum(r['failed'] for r in rows) / len(rows):.0%}" if rows else "-"


def main():
    if not DB.exists():
        print(f"No database at {DB.relative_to(ROOT)}; the county tests are read from it. Nothing scored.")
        return 1
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        tests = all_tests(con)
        extra = load_extra_actuals(con)
    finally:
        con.close()
    log = read_log()
    fitted_through = lm.model()["data"]["last_test"]

    rows = []
    for _, t in tests.iterrows():
        d = str(t.date.date())
        has_forecast = any((d, k) in log for k in LEADS)
        if not has_forecast and d <= fitted_through:
            continue
        row = {"target_date": d, "result_mpn": f"{t.value:g}", "failed": int(t.fail), "far_over": int(t.far)}
        for k in LEADS:
            row[f"chance_lead{k}"] = f"{float(log[(d, k)]['chance']):.3f}" if (d, k) in log else ""
        for k in LEADS:
            row[f"level_lead{k}"] = log[(d, k)]["level"] if (d, k) in log else ""
        # what actually happened, and what the rule gives with it
        # the rule is the version that issued the shortest-lead forecast for the day (the live one if none was logged)
        version = next((log[(d, k)]["rule_version"] for k in LEADS if (d, k) in log), lm.VERSION)
        p_act = lm.chance(t.rain3, t.ground, version)
        row["rain3_actual_mm"] = f"{t.rain3:.2f}"
        row["ground_actual"] = f"{t.ground:.3f}"
        row["chance_actual_weather"] = f"{p_act:.3f}"
        row["level_actual_weather"] = lm.level(round(p_act, 3), version)
        for k in ERROR_LEADS:
            logged = num(log[(d, k)]["rain3_mm"]) if (d, k) in log else None
            row[f"rain3_error_mm_lead{k}"] = fmt(None if logged is None else logged - t.rain3, 2)
        l1 = log.get((d, 1), {})
        actual_t, actual_m = extra.get(d, (None, None))
        row["temp_mean_c_lead1"] = fmt(num(l1.get("temp_mean_c")), 1)
        row["temp_mean_actual_c"] = fmt(actual_t, 1)
        row["sun_mj_m2_lead1"] = fmt(num(l1.get("sun_mj_m2")), 2)
        row["sun_actual_mj_m2"] = fmt(actual_m, 2)
        row["result_source"] = t.source
        row["forecast_logged"] = int(has_forecast)
        row["rule_version"] = version
        rows.append(row)

    n_logged = sum(r["forecast_logged"] for r in rows)
    n_prov = sum(r["result_source"] != "state" for r in rows)
    print(f"Tests scored so far: {n_logged} with a logged forecast, and {len(rows) - n_logged} more "
          f"since the rule was fitted (through {fitted_through}) with none logged "
          f"(county tests from {tests.date.min().date()} to {tests.date.max().date()} "
          f"in the database; {len(log)} forecasts in the log). "
          f"{n_prov} of the {len(rows)} results are from the county's weekly files and provisional.")
    if not rows:
        print("No tests scored yet: none of the logged forecasts is for a date with a county result. "
              "Results reach the database weeks after the sample. No file written.")
        return 0

    columns = (["target_date", "result_mpn", "failed", "far_over"]
               + [f"chance_lead{k}" for k in LEADS] + [f"level_lead{k}" for k in LEADS]
               + ["rain3_actual_mm", "ground_actual", "chance_actual_weather", "level_actual_weather"]
               + [f"rain3_error_mm_lead{k}" for k in ERROR_LEADS]
               + ["temp_mean_c_lead1", "temp_mean_actual_c", "sun_mj_m2_lead1", "sun_actual_mj_m2"]
               + ["result_source", "forecast_logged", "rule_version"])
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {OUT.relative_to(ROOT)}")

    stated, names = lm.odds(), [n for n, _ in lm.levels()]

    def key(name):
        return lm.key_of(name) if name else ""
    for k in SUMMARY_LEADS:
        sub = [r for r in rows if r[f"level_lead{k}"]]
        print(f"\nForecast {k} day(s) ahead: {len(sub)} tests")
        if not sub:
            print("  none yet")
            continue
        print(f"  {'level':17} {'tests':>5} {'share failed':>13}   odds stated in the model file")
        for lk, name in zip(lm.KEYS, names):
            g = [r for r in sub if key(r[f"level_lead{k}"]) == lk]
            s = stated.get(lk, {})
            odds = f"{s['pct_fail']:.0%} failed (n={s['n']})" if s.get("pct_fail") is not None else "n/a"
            print(f"  {name:17} {len(g):>5} {share(g, 'failed'):>13}   {odds}")
        y = [r["failed"] for r in sub]
        if len(sub) >= MIN_TESTS_FOR_AUC and 0 < sum(y) < len(y):
            a = fr.auc([float(r[f"chance_lead{k}"]) for r in sub], y)
            print(f"  ranking score (AUC): {a:.3f}  (0.5 is a coin flip; {len(sub)} tests)")
        else:
            print(f"  ranking score (AUC): not shown until at least {MIN_TESTS_FOR_AUC} tests "
                  "with both outcomes exist")

    unseen = [r for r in rows if r["target_date"] > fitted_through]
    print(f"\nEvery test after the fitted record (after {fitted_through}), the rule fed the recorded "
          f"weather: {len(unseen)} tests")
    if unseen:
        print(f"  {'level':17} {'tests':>5} {'share failed':>13}   odds stated in the model file")
        for lk, name in zip(lm.KEYS, names):
            g = [r for r in unseen if key(r["level_actual_weather"]) == lk]
            s = stated.get(lk, {})
            odds = f"{s['pct_fail']:.0%} failed (n={s['n']})" if s.get("pct_fail") is not None else "n/a"
            print(f"  {name:17} {len(g):>5} {share(g, 'failed'):>13}   {odds}")
        for r in unseen:
            src = "" if r["result_source"] == "state" else "  (county weekly file, provisional)"
            print(f"    {r['target_date']}  {r['result_mpn']:>6} MPN  {r['level_actual_weather']}{src}")

    print("\nWas it the rule or the weather forecast?")
    print("  'As issued' is the forecast logged ahead of time. 'Actual weather' is the same rule fed the "
          "rain and ground index that the database now holds for the test day.")
    for k in SUMMARY_LEADS:
        sub = [r for r in rows if r[f"level_lead{k}"]]
        print(f"\n  Forecast {k} day(s) ahead: {len(sub)} tests")
        if not sub:
            print("    none yet")
            continue
        changed = sum(key(r[f"level_lead{k}"]) != key(r["level_actual_weather"]) for r in sub)
        print(f"    level changed between as issued and actual weather: {changed} of {len(sub)}")
        errs = [float(r[f"rain3_error_mm_lead{k}"]) for r in sub if r.get(f"rain3_error_mm_lead{k}", "") != ""]
        if errs:
            ordered = sorted(abs(e) for e in errs)
            median_abs = ordered[len(ordered) // 2] if len(ordered) % 2 else \
                (ordered[len(ordered) // 2 - 1] + ordered[len(ordered) // 2]) / 2
            print(f"    rain error (logged minus actual, mm over three days): median size {median_abs:.1f}, "
                  f"average {sum(errs) / len(errs):+.1f} (plus means more rain was forecast than fell)")
        print(f"    {'level':17} {'as issued':>22} {'actual weather':>22}")
        print(f"    {'':17} {'tests':>8} {'failed':>12} {'tests':>8} {'failed':>12}")
        for lk, name in zip(lm.KEYS, names):
            a = [r for r in sub if key(r[f"level_lead{k}"]) == lk]
            b = [r for r in sub if key(r["level_actual_weather"]) == lk]
            print(f"    {name:17} {len(a):>8} {share(a, 'failed'):>12} {len(b):>8} {share(b, 'failed'):>12}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
