#!/usr/bin/env python3
"""Part A regeneration: every figure of items 1-12 on one table of 448 tests.

    python3 -I analysis.py --db DB --table TABLE.csv --label old|new --out OUTDIR

--table is either the table as fitted earlier (review/pooled_reruns_tests.csv) or the current-record
table (docs/review/refit/pooled_tests.csv). Everything else (results, recent results, the ground-index
rebuild, the county's whole record) comes from the database. Imports only pooled_model.py (numpy/pandas/scipy).
"""
import argparse, os, sqlite3, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pooled_model as pm
from pooled_model import (design, fit_logistic, predict, auc, cv_predict, fwd_predict, level_index,
                          boot_indices, YEARS, LEVEL_NAMES, SEED)

PCT = [5, 95]


def save(out, name, df):
    df.to_csv(os.path.join(out, name + ".csv"), index=False)


def best_matched(p, y, fa_max):
    """Forecast cut-off giving no more false alarms than a rule (fa_max). Returns two readings:
    'highest cut' (the highest cut-off at the largest false-alarm share not above the rule's; the one
    the paper's 47% / 79% / 86% / 31% rest on) and 'lowest cut' (the lowest such cut-off)."""
    rows = []
    for c in np.unique(p):
        f = p >= c
        rows.append((c, f[y == 1].mean(), f[y == 0].mean()))
    ok = [r for r in rows if r[2] <= fa_max + 1e-12]
    if not ok:
        return (np.inf, 0.0, 0.0), (np.inf, 0.0, 0.0)
    mfa = max(r[2] for r in ok)
    sel = [r for r in ok if abs(r[2] - mfa) < 1e-12]
    return sel[-1], sel[0]


def shares(flag, y, far, mask):
    f = flag[mask]; yy = y[mask]; ff = far[mask]
    return dict(tests=int(mask.sum()), failed=int(yy.sum()), passed=int((yy == 0).sum()),
                caught=f[yy == 1].mean(), false_alarms=f[yy == 0].mean(),
                caught_n=int(f[yy == 1].sum()), false_alarm_n=int(f[yy == 0].sum()),
                far_over_flagged=int(f[ff].sum()), far_over_total=int(ff.sum()))


def analyse(db, table, label, out):
    os.makedirs(out, exist_ok=True)
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    t = pd.read_csv(table, parse_dates=["date"])
    built, allres, precip = pm.build_tests(con)
    # recent-result columns come from the database for both tables (identical inputs)
    m = t.merge(built[["date", "group", "last_result_2to14d", "last_result_1to14d", "last_result_same_group_any_age",
                       "last_result_age_days"]], on=["date", "group"], how="left", validate="1:1")
    assert len(m) == 448 and (m.date.values == t.date.values).all()
    t = m
    y = t.failed.to_numpy(float); far = t.far_over.to_numpy(bool); y3 = far.astype(float)
    yr = t.date.dt.year.to_numpy(); g = t.group.to_numpy()
    X = design(t.rain3, t.ground)
    b = fit_logistic(X, y)
    p = cv_predict(X, y, yr)
    if "base_hidden_year_chance" in t:
        assert np.abs(p - t.base_hidden_year_chance.to_numpy()).max() < 1e-6
    pf = fwd_predict(X, y, yr); fm = ~np.isnan(pf)
    R = {}   # name -> DataFrame
    S = {}   # scalars

    # ---- item 2: weights, ranges, scores
    bw, ba = [], []
    for i in boot_indices(g):
        bw.append(fit_logistic(X[i], y[i])); ba.append(auc(p[i], y[i]))
    bw = np.array(bw); lo, hi = np.percentile(bw, PCT, axis=0)
    R["a2_weights"] = pd.DataFrame({"term": ["intercept", "rain", "ground"], "weight": b, "lo5": lo, "hi95": hi})
    S["auc_range_lo"], S["auc_range_hi"] = np.percentile(ba, PCT)
    S["cv_fail"] = auc(p, y); S["cv_far"] = auc(p, y3); S["fwd_fail"] = auc(pf[fm], y[fm]); S["fwd_far"] = auc(pf[fm], y3[fm])
    S["fwd_n"] = int(fm.sum()); S["brier"] = float(np.mean((p - y) ** 2))
    yrows = []
    for k in YEARS:
        mk = yr == k
        yrows.append(dict(year=k, tests=int(mk.sum()), failed_n=int(y[mk].sum()), failed=y[mk].mean(), chance=p[mk].mean(),
                          auc_fail=auc(p[mk], y[mk]), auc_far=auc(p[mk], y3[mk])))
    R["a2_a6_by_year"] = pd.DataFrame(yrows)
    dry = t.rain3.to_numpy() < 1
    S["dry_n"] = int(dry.sum()); S["wet_n"] = int((~dry).sum())
    S["auc_dry"] = auc(p[dry], y[dry]); S["auc_wet"] = auc(p[~dry], y[~dry])
    S["dry_failed_n"] = int(y[dry].sum()); S["failed_n"] = int(y.sum()); S["dry_failed_share_of_failed"] = y[dry].sum() / y.sum()

    # ---- item 3: grid and thin extremes
    grid = []
    for G in (150, 30, 4):
        grid.append(dict(ground=G, **{f"rain_{r}": float(predict(design([r], [G]), b)[0]) for r in (0, 5, 25)}))
    R["a3_table1_grid"] = pd.DataFrame(grid)
    r3, gr = t.rain3.to_numpy(), t.ground.to_numpy()
    S["n_r3_gt75"] = int((r3 > 75).sum()); S["max_r3"] = float(r3.max())
    for gcut in (25, 50):
        mm = (r3 > 10) & (gr < gcut)
        S[f"n_r3gt10_G_lt{gcut}"] = int(mm.sum()); S[f"failed_r3gt10_G_lt{gcut}"] = int(y[mm].sum())

    # ---- item 4: levels
    lv = level_index(p)
    R["a4_levels"] = pd.DataFrame([dict(level=LEVEL_NAMES[k], tests=int((lv == k).sum()), failed_n=int(y[lv == k].sum()),
                                        failed=y[lv == k].mean(), far_over=y3[lv == k].mean(),
                                        far_over_n=int(y3[lv == k].sum())) for k in range(4)])

    # ---- item 5: comparison with rules of thumb
    last = t.last_result_2to14d.to_numpy(float); h = ~np.isnan(last); lf = np.where(h, last > 104, False)
    allm = np.ones(448, bool)
    rows = []
    def add(name, flag, mask, score_auc):
        d = shares(flag, y, far, mask); d.update(guide=name, auc=score_auc); rows.append(d)
    add("Forecast at about 8 in 10 or above (>=70%)", p >= 0.7, h, auc(p[h], y[h]))
    add("Forecast at about 6 in 10 or above (>=50%)", p >= 0.5, h, auc(p[h], y[h]))
    add("Most recent result failed (2 to 14 days)", lf.astype(bool), h, auc(np.nan_to_num(last)[h], y[h]))
    add("Three-day rain rule, 0.1 inch (2.5 mm)", r3 >= 2.5, h, auc(r3[h], y[h]))
    add("Three-day rain rule, 0.5 inch (12.7 mm)", r3 >= 12.7, h, auc(r3[h], y[h]))
    add("Flag every day", np.ones(448, bool), h, 0.5)
    add("(448 tests) Forecast >=70%", p >= 0.7, allm, auc(p, y))
    add("(448 tests) Forecast >=50%", p >= 0.5, allm, auc(p, y))
    add("(448 tests) Rain rule 2.5 mm", r3 >= 2.5, allm, auc(r3, y))
    add("(448 tests) Rain rule 12.7 mm", r3 >= 12.7, allm, auc(r3, y))
    R["a5_table3"] = pd.DataFrame(rows)
    mrows = []
    for nm, flag, mask in [("most recent result (2-14 d)", lf.astype(bool), h), ("rain rule 2.5 mm", r3 >= 2.5, h),
                           ("rain rule 2.5 mm (448 tests)", r3 >= 2.5, allm)]:
        fa = flag[mask][y[mask] == 0].mean(); ca = flag[mask][y[mask] == 1].mean()
        hi_, lo_ = best_matched(p[mask], y[mask], fa)
        mrows.append(dict(rule=nm, rule_caught=ca, rule_false_alarms=fa, cutoff_highest=hi_[0], forecast_caught_highest=hi_[1],
                          cutoff_lowest=lo_[0], forecast_caught_lowest=lo_[1], forecast_fa=hi_[2]))
    # no-delay versions
    for nm, col in [("1 to 14 d, either group", "last_result_1to14d"), ("previous test, same group, any age", "last_result_same_group_any_age")]:
        v = t[col].to_numpy(float); mk = ~np.isnan(v); fl = np.where(mk, v > 104, False).astype(bool)
        fa = fl[mk][y[mk] == 0].mean(); ca = fl[mk][y[mk] == 1].mean(); hi_, lo_ = best_matched(p[mk], y[mk], fa)
        mrows.append(dict(rule="NO DELAY: " + nm, tests=int(mk.sum()), rule_caught=ca, rule_false_alarms=fa, rule_auc=auc(np.nan_to_num(v)[mk], y[mk]),
                          cutoff_highest=hi_[0], forecast_caught_highest=hi_[1], cutoff_lowest=lo_[0], forecast_caught_lowest=lo_[1], forecast_fa=hi_[2]))
    R["a5_matched_and_no_delay"] = pd.DataFrame(mrows)
    xr = pd.DataFrame({"level": lv[h], "recent_failed": lf[h].astype(bool), "y": y[h]})
    R["a5_adds_little"] = xr.groupby(["level", "recent_failed"]).y.agg(tests="size", failed="mean").reset_index().assign(
        level=lambda d: d.level.map(dict(enumerate(LEVEL_NAMES))))
    S["rule_auc_447_r3"] = auc(r3[h], y[h]); S["fc_auc_447"] = auc(p[h], y[h]); S["last_auc_447"] = auc(np.nan_to_num(last)[h], y[h])
    S["n_447"] = int(h.sum()); S["failed_447"] = int(y[h].sum()); S["passed_447"] = int((y[h] == 0).sum())

    # ---- item 6: calibration by year (above), dry-day table, rain table, B.3
    dd = t[dry]; pdry = p[dry]
    brows = []
    for lo_, hi_, nm in [(0, 6, "Under 6 (driest)"), (6, 15, "6 to 15"), (15, 40, "15 to 40"), (40, 100, "40 to 100"), (100, 1e9, "100 and over (wettest)")]:
        mk = ((dd.ground >= lo_) & (dd.ground < hi_)).to_numpy()
        brows.append(dict(band=nm, tests=int(mk.sum()), failed_n=int(dd.failed[mk].sum()), failed=dd.failed[mk].mean(), chance=pdry[mk].mean()))
    R["a6_table_B1"] = pd.DataFrame(brows)
    rrows = []
    for lo_, hi_, nm, zero in [(0, 0, "None", True), (0, 1, "Under 1 mm", False), (1, 5, "1 to 5 mm", False), (5, 15, "5 to 15 mm", False),
                               (15, 40, "15 to 40 mm", False), (40, 1e9, "40 mm and over", False)]:
        mk = (r3 == 0) if zero else ((r3 > 0) & (r3 < 1) if nm == "Under 1 mm" else (r3 >= lo_) & (r3 < hi_))
        rrows.append(dict(band=nm, tests=int(mk.sum()), failed_n=int(y[mk].sum()), failed=y[mk].mean(), chance=p[mk].mean()))
    R["a6_table_B2"] = pd.DataFrame(rrows)
    mm = t.rain3.between(1, 10).to_numpy(); th = pd.qcut(t.ground, 3, labels=["driest", "middle", "wettest"])
    b3 = pd.DataFrame({"third": th[mm].astype(str), "y": y[mm]}).groupby("third").y.agg(tests="size", failed="mean", failed_n="sum").reset_index()
    R["a6_B3_light_rain_thirds"] = b3
    S["b3_two_drier_tests"] = int(b3[b3.third != "wettest"].tests.sum()); S["b3_two_drier_failed"] = b3[b3.third != "wettest"].failed_n.sum() / S["b3_two_drier_tests"]
    S["b3_wettest_tests"] = int(b3[b3.third == "wettest"].tests.iloc[0]); S["b3_wettest_failed"] = float(b3[b3.third == "wettest"].failed.iloc[0])

    # ---- item 7: single inputs, shuffle, time of year
    one = np.ones(448)
    lr = np.log1p(r3); lg = np.log10(np.maximum(gr, 1)); doy = t.date.dt.dayofyear.to_numpy()
    sn, cs = np.sin(2 * np.pi * doy / 365.25), np.cos(2 * np.pi * doy / 365.25)
    models = {"rain alone": [one, lr], "ground alone": [one, lg], "rain + ground (base)": [one, lr, lg],
              "rain + smooth season (in place of ground)": [one, lr, sn, cs], "rain + ground + smooth season": [one, lr, lg, sn, cs]}
    mrows = []
    for nm, cols in models.items():
        Xm = np.column_stack(cols); pp = cv_predict(Xm, y, yr)
        mrows.append(dict(model=nm, auc_fail=auc(pp, y), auc_far=auc(pp, y3), brier=float(np.mean((pp - y) ** 2)),
                          auc_county=auc(pp[g == "county"], y[g == "county"]), auc_surfrider=auc(pp[g == "surfrider"], y[g == "surfrider"])))
    R["a7_single_inputs_and_season"] = pd.DataFrame(mrows)
    rs = np.random.default_rng(1)
    sh = [auc(cv_predict(X, yy, yr), yy) for yy in (rs.permutation(y) for _ in range(500))]
    S["shuffle_max"] = float(max(sh)); S["shuffle_p95"] = float(np.percentile(sh, 95)); S["shuffle_mean"] = float(np.mean(sh))
    Zs = np.column_stack([one, lr, lg, sn, cs])
    wg = np.array([fit_logistic(Zs[i], y[i]) for i in boot_indices(g)])
    bs = fit_logistic(Zs, y); lo_, hi_ = np.percentile(wg[:, 2], PCT)
    S["ground_w_with_season"] = float(bs[2]); S["ground_w_with_season_lo"] = float(lo_); S["ground_w_with_season_hi"] = float(hi_)
    S["season_ground_w_note_base"] = float(b[2])

    # ---- item 8: one model for two groups
    isC = g == "county"; isS = ~isC
    Sf = isS.astype(float)
    XX = np.column_stack([one, lr, lg, Sf, Sf * lr, Sf * lg])
    spec = {"county_only": ([0, 1, 2], isC), "surfrider_only": ([0, 1, 2], isS), "pooled_no_group_term": ([0, 1, 2], np.ones(448, bool)),
            "pooled_with_surfrider_term": ([0, 1, 2, 3], np.ones(448, bool)), "pooled_effects_free": ([0, 1, 2, 3, 4, 5], np.ones(448, bool))}
    PP, FF = {}, {}
    for k, (cols, trm) in spec.items():
        pp = np.full(448, np.nan); pq = np.full(448, np.nan)
        for tt in YEARS:
            te = yr == tt; tr = trm & ~te
            pp[te] = predict(XX[te][:, cols], fit_logistic(XX[tr][:, cols], y[tr]))
        for tt in pm.FORWARD:
            te = yr == tt; tr = trm & (yr < tt)
            pq[te] = predict(XX[te][:, cols], fit_logistic(XX[tr][:, cols], y[tr]))
        PP[k], FF[k] = pp, pq
    rows = []
    for k in spec:
        for gn, mk in [("county", isC), ("surfrider", isS), ("all", np.ones(448, bool))]:
            f2 = mk & ~np.isnan(FF[k])
            rows.append(dict(model=k, on=gn, auc_fail=auc(PP[k][mk], y[mk]), auc_far=auc(PP[k][mk], y3[mk]), brier=float(np.mean((PP[k][mk] - y[mk]) ** 2)),
                             fwd_fail=auc(FF[k][f2], y[f2])))
    R["a8_group_scores"] = pd.DataFrame(rows)
    rng = np.random.default_rng(SEED); ci = np.flatnonzero(isC); si = np.flatnonzero(isS)
    BB = {k: [] for k in spec}
    for _ in range(2000):
        bc = rng.choice(ci, len(ci)); bsr = rng.choice(si, len(si)); both = np.concatenate([bc, bsr])
        for k, (cols, _) in spec.items():
            idx = {"county_only": bc, "surfrider_only": bsr}.get(k, both)
            BB[k].append(fit_logistic(XX[idx][:, cols], y[idx]))
    nm6 = ["intercept", "rain", "ground", "surfrider term", "surfrider x rain", "surfrider x ground"]
    wr = []
    for k, (cols, trm) in spec.items():
        bf = fit_logistic(XX[trm][:, cols], y[trm]); Bk = np.array(BB[k])
        for j, c in enumerate(cols):
            l5, h95 = np.percentile(Bk[:, j], PCT)
            wr.append(dict(model=k, term=nm6[c], weight=bf[j], lo5=l5, hi95=h95, width=h95 - l5, includes_zero=bool(l5 <= 0 <= h95)))
    R["a8_group_weights"] = pd.DataFrame(wr)

    # ---- item 9: settings grid and windows (rain from t.rain3, index rebuilt from weather_daily)
    P0 = precip.sort_index()
    Y = y; ycol = yr
    def cv_auc(Rv, Gv):
        Xg = np.column_stack([one, Rv, Gv]); return auc(cv_predict(Xg, Y, ycol), Y)
    LG = lambda v: np.log10(np.maximum(v, 1))
    grid9 = {}
    for a_ in (0.80, 0.85, 0.90, 0.95):
        for bk in (0.95, 0.96, 0.97, 0.98, 0.99):
            Gv = pm.rebuild_ground(P0, a_, bk).reindex(t.date).to_numpy()
            grid9[(a_, bk)] = cv_auc(np.log1p(r3), LG(Gv))
    G9 = pd.Series(grid9).unstack(); G9.index.name = "fast_keeps"; G9.columns = [f"slow_{c:.2f}" for c in G9.columns]
    R["a9_table_C2"] = G9.reset_index()
    wrows = []
    for k in (1, 2, 3, 5, 7):
        rk = pm.rain_window(P0, t.date, k)
        wrows.append(dict(setting=f"rain window {k} days (index as in table)", auc=cv_auc(np.log1p(rk), LG(gr))))
    wrows.append(dict(setting="rain not logged", auc=cv_auc(r3, LG(gr))))
    wrows.append(dict(setting="index not logged", auc=cv_auc(np.log1p(r3), gr)))
    wrows.append(dict(setting="table inputs (model's own)", auc=cv_auc(np.log1p(r3), LG(gr))))
    R["a9_windows"] = pd.DataFrame(wrows)
    vals = np.array([v for k_, v in grid9.items() if k_ != (0.90, 0.97)])
    S["grid_min_other"] = float(vals.min()); S["grid_max_other"] = float(vals.max()); S["grid_own"] = float(grid9[(0.90, 0.97)])
    S["grid_best_minus_own"] = float(vals.max() - grid9[(0.90, 0.97)])

    # ---- item 10: tests after the fitted record, and 7 December
    ww = precip; rcg = pd.read_sql("select date, ground_idx from rain_context", con, parse_dates=["date"]).set_index("date").ground_idx
    def chance_for(d):
        d = pd.Timestamp(d); r3_ = float(sum(ww.get(d - pd.Timedelta(days=k), np.nan) for k in range(3))); g_ = float(rcg.get(d, np.nan))
        pp = float(predict(design([r3_], [g_]), b)[0]); return r3_, g_, pp, LEVEL_NAMES[int(level_index([pp])[0])]
    cs_ = pd.read_csv("/home/claude/results/review/comparisons_since_19_october.csv")
    post = [(r.date, "County", r.result_mpn) for r in cs_.itertuples()]
    sb = pd.read_sql("select collection_date d, entero r from bwtf_lindamar where \"site name\"='Linda Mar Beach/San Pedro Creek' "
                     "and entero is not null and collection_date > '2026-10-19' order by 1", con)
    post += [(str(r.d)[:10], "Surfrider", r.r) for r in sb.itertuples()]
    prow = []
    for d, grp, res in sorted(post):
        r3_, g_, pp, lev = chance_for(d)
        prow.append(dict(date=d, group=grp, result=res, outcome=("failed, far over" if res > 312 else "failed" if res > 104 else "passed"),
                         rain3=r3_, ground=g_, chance=pp, level=lev))
    r3_, g_, pp, lev = chance_for("2026-12-07")
    prow.append(dict(date="2026-12-07", group="(no result yet)", result=np.nan, outcome="", rain3=r3_, ground=g_, chance=pp, level=lev))
    R["a10_after_fitted_record"] = pd.DataFrame(prow)

    # ---- item 11: eras (county station 5, whole record, from the database)
    ce = pd.read_sql("select SampleDate, Result from ceden_raw where StationName like '%#5%' and lower(Analyte) like '%entero%'", con)
    ce["date"] = pd.to_datetime(ce.SampleDate.astype(str).str[:10]); ce["value"] = pd.to_numeric(ce.Result, errors="coerce")
    ce = ce.dropna(subset=["value"]).groupby("date", as_index=False).value.max().sort_values("date")
    ce = ce[(ce.date >= "2000-01-01") & (ce.date <= "2026-10-19")].reset_index(drop=True)
    ce["rain3"] = pm.rain_window(P0, ce.date); ce["ground"] = rcg.reindex(ce.date).to_numpy()
    ce = ce.dropna(subset=["rain3", "ground"]).reset_index(drop=True)
    ce["failed"] = (ce.value > 104).astype(float); ce["year"] = ce.date.dt.year
    ce["era"] = np.where(ce.year < 2014, "2000-2013", np.where(ce.year < 2022, "2014-2021", "2022-2026"))
    S["county_tests_since_2000"] = len(ce)
    erows = []
    for era, d in ce.groupby("era"):
        Xe = design(d.rain3, d.ground); ye = d.failed.to_numpy(); yre = d.year.to_numpy()
        be = fit_logistic(Xe, ye); pe = cv_predict(Xe, ye, yre)
        erows.append(dict(era=era, tests=len(d), share_failing=ye.mean(), rain_w=be[1], ground_w=be[2], hidden_year_auc=auc(pe, ye), source="database (current record)"))
    # 2022-2026 row on the county's tests of the table being scored (old table: as fitted earlier)
    cty = t[t.group == "county"]; Xc = design(cty.rain3, cty.ground); yc = cty.failed.to_numpy(float); yrc = cty.date.dt.year.to_numpy()
    bc_ = fit_logistic(Xc, yc); pc_ = cv_predict(Xc, yc, yrc)
    erows.append(dict(era="2022-2026 (county rows of the table)", tests=len(cty), share_failing=yc.mean(), rain_w=bc_[1], ground_w=bc_[2],
                      hidden_year_auc=auc(pc_, yc), source="table: " + label))
    R["a11_table_A1"] = pd.DataFrame(erows)
    # thirds on rain-free days, thirds defined within each era's rain-free tests
    trows = []
    for era, d in ce.groupby("era"):
        nr = d[d.rain3 < 1]; a_, b_ = nr.ground.quantile([1 / 3, 2 / 3])
        thd = np.where(nr.ground <= a_, "1 driest", np.where(nr.ground <= b_, "2 middle", "3 wettest"))
        s = nr.groupby(thd).failed.agg(["size", "mean"])
        trows.append(dict(era=era, rain_free_tests=len(nr), driest=s["mean"].iloc[0], middle=s["mean"].iloc[1], wettest=s["mean"].iloc[2]))
    R["a11_thirds"] = pd.DataFrame(trows)
    # earlier-era models predicting the county's 2022-26 tests (inputs of the table being scored)
    prow = []
    for nm, mk in [("2000-2013", ce.year <= 2013), ("2014-2021", (ce.year >= 2014) & (ce.year <= 2021)), ("2000-2021", ce.year <= 2021)]:
        d = ce[mk]; be = fit_logistic(design(d.rain3, d.ground), d.failed.to_numpy())
        pr = predict(Xc, be)
        prow.append(dict(fitted_to=nm, mean_predicted=pr.mean(), share_failed_2022_26=yc.mean(), auc_2022_26=auc(pr, yc),
                         share_at_lowest_level=(pr < 0.5).mean()))
    R["a11_earlier_years_check"] = pd.DataFrame(prow)

    for k, v in R.items():
        save(out, k, v)
    pd.Series(S).rename("value").to_csv(os.path.join(out, "scalars.csv"), index_label="name")
    pd.DataFrame({"date": t.date, "group": t.group, "result": t.result, "failed": t.failed, "far_over": t.far_over, "rain3": t.rain3,
                  "ground": t.ground, "hidden_year_chance": p, "forward_chance": pf}).to_csv(os.path.join(out, "per_test.csv"), index=False)
    con.close()
    return R, S


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True); ap.add_argument("--table", required=True)
    ap.add_argument("--label", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    R, S = analyse(a.db, a.table, a.label, a.out)
    print("done", a.label, {k: round(v, 4) if isinstance(v, float) else v for k, v in list(S.items())[:8]})
