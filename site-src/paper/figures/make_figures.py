"""Draw the paper's five draft figures.

Run from anywhere:  python site-src/paper/figures/make_figures.py
Optional arguments give other locations for the inputs and outputs
(see --help). Figures are written beside this script as PNG files.

Inputs, by default taken from the repository this script sits in:
  data/pacifica.db                      the project database
  docs/review/pooled_reruns_tests.csv   the 448 fitted tests with hidden-year chances
  docs/review/creek_ocean_pairs.csv     the Coalition's creek counts by morning
  docs/review/lm7_vs_lm5.csv            the county's two ocean places on the same mornings
"""
import argparse
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BLUE, GREY, LIGHT, INK = "#2b6a99", "#555555", "#dfe5ea", "#222222"

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
    "legend.frameon": False, "xtick.direction": "out", "ytick.direction": "out",
    "savefig.dpi": 400,
})


def letter(ax, s, dx):
    ax.text(dx, 1.02, s, transform=ax.transAxes, fontweight="bold", fontsize=10, va="bottom", ha="left")


def tests_failing_by_year(con, out):
    """County tests of the ocean where the creek comes out, 2000 to 19 October 2026."""
    d = pd.read_sql("select SampleDate, Result from ceden_raw "
                    "where StationName like '%#5%' and lower(Analyte) like '%entero%'", con)
    d["date"] = d.SampleDate.astype(str).str[:10]
    d = d.groupby("date").Result.max().reset_index()
    d = d[d.date <= "2026-10-19"]
    d["y"] = pd.to_datetime(d.date).dt.year
    d["f"] = pd.to_numeric(d.Result, errors="coerce") > 104
    yr = d.groupby("y").f.mean() * 100
    fig, ax = plt.subplots(figsize=(7.2, 3.0), layout="constrained")
    ax.bar(yr.index[:-1], yr.iloc[:-1], width=0.75, color=BLUE)
    ax.bar([yr.index[-1]], [yr.iloc[-1]], width=0.75, color="white", edgecolor=BLUE, hatch="////", linewidth=0.8)
    for a, b in [(2000, 2013), (2014, 2021), (2022, 2026)]:
        m = d.y.between(a, b)
        ax.text((a + b) / 2 + (0.6 if a == 2022 else 0), 87, f"{a} to {b}\n{d.f[m].mean():.0%} failed",
                ha="center", va="center", fontsize=8, color=GREY)
    for x in (2013.5, 2021.5):
        ax.axvline(x, color=GREY, lw=0.6, ls=(0, (2, 3)))
    ax.text(2026.55, yr.iloc[-1] + 2, "to 19 Oct", fontsize=7, color=GREY, ha="left", va="bottom")
    ax.set_ylim(0, 97)
    ax.set_xlim(1999.3, 2028.8)
    ax.set_xticks(range(2000, 2027, 2))
    ax.set_yticks(range(0, 81, 20))
    ax.set_ylabel("Tests that failed (%)")
    ax.set_title("At the creek mouth, the share of tests failing rose in two steps")
    fig.savefig(out / "fig_tests_failing_by_year.png")
    plt.close(fig)


def ground_wetness_and_rain(con, out):
    """Daily rain and the ground index built from it, 1 October 2023 to 30 September 2026."""
    rc = pd.read_sql("select date, rain_mm, ground_idx from rain_context", con, parse_dates=["date"])
    rc = rc.set_index("date").sort_index()["2023-10-01":"2026-09-30"]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 4.0), sharex=True,
                                 gridspec_kw={"height_ratios": [1, 2]}, layout="constrained")
    a1.bar(rc.index, rc.rain_mm, width=1.0, color=BLUE)
    a1.set_ylabel("Rain (mm a day)")
    a1.set_ylim(0, None)
    a1.set_title("Rain each day")
    a2.plot(rc.index, rc.ground_idx.clip(lower=1), color=BLUE, lw=1.3)
    a2.set_yscale("log")
    a2.set_yticks([1, 3, 10, 30, 100, 300])
    a2.set_yticklabels(["1", "3", "10", "30", "100", "300"])
    a2.minorticks_off()
    a2.set_ylim(1, 420)
    for y in (2024, 2025, 2026):
        end = pd.Timestamp(f"{y}-10-31") if y < 2026 else pd.Timestamp("2026-09-30")
        a2.axvspan(pd.Timestamp(f"{y}-08-01"), end, color=LIGHT, lw=0)
    a2.text(pd.Timestamp("2024-09-15"), 250, "August to\nOctober", ha="center", va="center", fontsize=8, color=GREY)
    a2.set_ylabel("Ground index (log scale)")
    a2.set_title("Ground wetness jumps after rain and drains through each dry season")
    a2.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    a2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda v, p: mdates.num2date(v).strftime("%b\n%Y") if mdates.num2date(v).month == 1
        else mdates.num2date(v).strftime("%b")))
    a2.set_xlim(pd.Timestamp("2023-09-20"), pd.Timestamp("2026-10-10"))
    fig.savefig(out / "fig_ground_wetness_and_rain.png")
    plt.close(fig)


def how_the_forecast_was_tested(out):
    """A schematic of the cross-validation: each year hidden in turn."""
    fig, ax = plt.subplots(figsize=(5.2, 2.8), layout="constrained")
    ax.set_axis_off()
    for r in range(5):
        ax.text(-0.25, 4 - r + 0.4, f"Round {r + 1}", ha="right", va="center", fontsize=8, color=GREY)
        for c, year in enumerate(range(2022, 2027)):
            hidden = r == c
            ax.add_patch(Rectangle((c * 1.05, 4 - r), 0.95, 0.8, facecolor=BLUE if hidden else LIGHT, edgecolor="none"))
            ax.text(c * 1.05 + 0.475, 4 - r + 0.4, str(year), ha="center", va="center", fontsize=8,
                    color="white" if hidden else INK)
    ax.set_xlim(-1.5, 5.4)
    ax.set_ylim(-1.0, 5.0)
    ax.legend(handles=[Patch(facecolor=LIGHT, label="Used to build the model"),
                       Patch(facecolor=BLUE, label="Hidden, then predicted")],
              loc="lower center", ncol=2, bbox_to_anchor=(0.56, -0.02), handlelength=1.2, columnspacing=1.6)
    ax.set_title("Each year is hidden in turn, then predicted from the other four")
    fig.savefig(out / "fig_how_the_forecast_was_tested.png")
    plt.close(fig)


def forecast_against_what_happened(tests_csv, out):
    """Share of tests that failed beside the model's hidden-year chance."""
    t = pd.read_csv(tests_csv)
    t["lev"] = pd.cut(t.base_hidden_year_chance, [0, .5, .7, .85, 1.01], right=False,
                      labels=["About\n4 in 10", "About\n6 in 10", "About\n8 in 10", "About\n9 in 10"])
    a = t.groupby("lev", observed=True).agg(n=("failed", "size"), failed=("failed", "mean"),
                                            chance=("base_hidden_year_chance", "mean"))
    dry = t[t.rain3 < 1].copy()
    dry["band"] = pd.cut(dry.ground, [0, 6, 15, 40, 100, 1000], right=False,
                         labels=["Under 6", "6 to 15", "15 to 40", "40 to 100", "100 and\nover"])
    b = dry.groupby("band", observed=True).agg(n=("failed", "size"), failed=("failed", "mean"),
                                               chance=("base_hidden_year_chance", "mean"))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True, layout="constrained",
                                 gridspec_kw={"width_ratios": [4, 5]})
    for ax, d, xl, title in [(a1, a, "Forecast level (tests that fail)", "The higher the level, the more tests failed"),
                             (a2, b, "Ground index, driest to wettest", "No rain: drier ground, more failures")]:
        x = np.arange(len(d))
        ax.bar(x, d.failed * 100, width=0.62, color=BLUE)
        ax.plot(x, d.chance * 100, ls="none", marker="D", ms=5.5, mfc="white", mec=INK, mew=1.1, zorder=3)
        ax.set_xticks(x)
        ax.set_xticklabels([f"{lab}\n({n} tests)" for lab, n in zip(d.index, d.n)])
        ax.set_xlabel(xl)
        ax.set_title(title)
        ax.set_ylim(0, 100)
        ax.set_xlim(-0.6, len(d) - 0.4)
    a1.set_ylabel("Tests that failed (%)")
    a1.legend(handles=[Patch(facecolor=BLUE, label="Tests that failed"),
                       Line2D([], [], ls="none", marker="D", ms=5.5, mfc="white", mec=INK, mew=1.1,
                              label="Forecast's average chance")], loc="upper left", handlelength=1.2)
    letter(a1, "a", -0.16)
    letter(a2, "b", -0.06)
    fig.savefig(out / "fig_forecast_against_what_happened.png")
    plt.close(fig)


def creek_and_ocean(con, pairs_csv, stations_csv, out):
    """Typical dry-weather counts along the creek, and the two ocean places."""
    p = pd.read_csv(pairs_csv, parse_dates=["date"])
    p = p[(p.date != "2026-03-30") & (p.rain3 < 1)]
    pos = pd.read_sql('select "site name" as site, latitude, longitude from bwtf_lindamar group by 1', con)
    pos[["latitude", "longitude"]] = pos[["latitude", "longitude"]].apply(pd.to_numeric)
    m0 = pos[pos.site == "Linda Mar Beach/San Pedro Creek"].iloc[0]
    pos["mi"] = np.hypot((pos.latitude - m0.latitude) * 69.0,
                         (pos.longitude - m0.longitude) * 69.0 * np.cos(np.deg2rad(37.59)))
    sites = [("creek_linda_mar_bridge", "Linda Mar Bridge"), ("creek_sanchez_adobe", "Adobe Sanchez"),
             ("creek_peralta_bridge", "Peralta Bridge"), ("creek_mouth", "Creek Mouth")]
    rng = np.random.default_rng(20261211)
    rows = []
    for col, key in sites:
        v = np.log10(p[col].dropna().to_numpy())
        bs = [10 ** rng.choice(v, len(v)).mean() for _ in range(2000)]
        rows.append((float(pos[pos.site.str.startswith(key)].mi.iloc[0]), 10 ** v.mean(),
                     np.percentile(bs, 5), np.percentile(bs, 95)))
    c = pd.DataFrame(rows, columns=["mi", "gm", "lo", "hi"])
    pr = p[["creek_sanchez_adobe", "creek_peralta_bridge"]].dropna()
    ratio = 10 ** np.log10(pr.creek_peralta_bridge / pr.creek_sanchez_adobe).mean()
    st = pd.read_csv(stations_csv)
    r0 = st[st.subgroup == "all"].iloc[0]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.4), layout="constrained",
                                 gridspec_kw={"width_ratios": [2.25, 1.2]})
    a1.axvspan(c.mi[1], c.mi[2], color=LIGHT, lw=0)
    a1.plot(c.mi, c.gm, color=BLUE, lw=1.2, zorder=2)
    a1.errorbar(c.mi, c.gm, yerr=[c.gm - c.lo, c.hi - c.gm], fmt="o", color=BLUE, ms=5.5, capsize=2.5, lw=1.1, zorder=3)
    a1.text(c.mi[0], c.hi[0] + 18, "Linda Mar Bridge", ha="left", va="bottom", fontsize=9)
    a1.text(c.mi[1] + 0.04, c.lo[1] - 16, "Sanchez Adobe", ha="left", va="top", fontsize=9)
    a1.text(c.mi[2], c.hi[2] + 18, "Peralta Bridge", ha="center", va="bottom", fontsize=9)
    a1.text(c.mi[3] + 0.03, c.hi[3] + 18, "Creek mouth", ha="right", va="bottom", fontsize=9)
    a1.text((c.mi[1] + c.mi[2]) / 2, 42, f"rises\n{ratio:.1f} times", ha="center", va="center", fontsize=8, color=GREY)
    a1.text(1.86, 14, "Creek flows toward the beach →", ha="left", va="bottom", fontsize=8, color=GREY)
    a1.set_xlim(1.92, -0.12)
    a1.set_ylim(0, 490)
    a1.set_xticks([1.5, 1.0, 0.5, 0.0])
    a1.set_xlabel("Distance from the beach in a straight line (miles)")
    a1.set_ylabel("Typical count in dry weather (per 100 mL)")
    a1.set_title("In dry weather, the count rises between\nSanchez Adobe and Peralta Bridge")
    v = [float(r0.lm5_failed_pct), float(r0.lm7_failed_pct)]
    a2.bar([0, 1], v, width=0.55, color=BLUE)
    for x, val in zip([0, 1], v):
        a2.text(x, val + 2.5, f"{val:.0f}%", ha="center", va="bottom", fontsize=8)
    a2.set_xticks([0, 1])
    a2.set_xticklabels(["Where the creek\ncomes out", "200 yards\nup the beach"])
    a2.set_ylim(0, 100)
    a2.set_xlim(-0.65, 1.65)
    a2.set_ylabel("Tests that failed (%)")
    a2.set_xlabel(f"The same {int(r0.tests)} mornings")
    a2.set_title("In the ocean, failures are\nfar more frequent where\nthe creek comes out")
    letter(a1, "a", -0.185)
    letter(a2, "b", -0.30)
    fig.savefig(out / "fig_creek_and_ocean.png")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, default=REPO / "data" / "pacifica.db")
    ap.add_argument("--review", type=Path, default=REPO / "docs" / "review", help="folder holding the three CSV inputs")
    ap.add_argument("--out", type=Path, default=HERE)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True)
    tests_failing_by_year(con, a.out)
    ground_wetness_and_rain(con, a.out)
    how_the_forecast_was_tested(a.out)
    forecast_against_what_happened(a.review / "pooled_reruns_tests.csv", a.out)
    creek_and_ocean(con, a.review / "creek_ocean_pairs.csv", a.review / "lm7_vs_lm5.csv", a.out)
    con.close()
    print("wrote", ", ".join(sorted(p.name for p in a.out.glob("fig_*.png"))))


if __name__ == "__main__":
    main()
