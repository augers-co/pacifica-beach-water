"""Assemble the three target frames with every input group, and sanity-check them."""
import pickle

import numpy as np
import pandas as pd

import feat

C = feat.Context()
beach = feat.ceden("%#5%", "%Enterococcus%")
beach_ec = feat.ceden("%#5%", "%E. coli%")
creek = feat.ceden("%San Pedro Creek%", "%E. coli%", start="2015-09-01")
surf = feat.bwtf()
coal, coal_long = feat.coalition()

SERIES = {"beach": beach, "beachec": beach_ec, "creek": creek, "surf": surf,
          "coal_ent": coal["ent"], "coal_ec": coal["ecoli"]}
TARGETS = {
    "County beach (LM5), enterococcus": ("beach", beach, 104.0),
    "County creek, E. coli": ("creek", creek, 320.0),
    "Surfrider creek mouth, enterococcus": ("surf", surf, 110.0),
}

frames = {}
for name, (key, s, std) in TARGETS.items():
    X = C.features(s)
    groups = {g: list(cols) for g, cols in feat.GROUPS.items()}
    st = feat.state(s.date, s, "self")
    X = pd.concat([X, st], axis=1)
    groups["recent readings, same station"] = list(st.columns)
    other = []
    for k, ser in SERIES.items():
        if k == key:
            continue
        o = feat.state(s.date, ser, k)
        X = pd.concat([X, o], axis=1)
        other += list(o.columns)
    groups["recent readings, other programs"] = other
    df = pd.concat([s[["date", "ts", "value", "logc", "hour_known"]], X], axis=1)
    df["exceed"] = df.value > std
    df["serious"] = df.value > 3 * std
    frames[name] = {"df": df, "groups": groups, "std": std}
    allc = [c for g in groups.values() for c in g]
    nan = df[allc].isna().mean().sort_values(ascending=False)
    print(f"\n== {name}: n={len(df)}  {df.date.min().date()} -> {df.date.max().date()}  over standard {df.exceed.mean():.0%}  over 3x {df.serious.mean():.0%}  inputs={len(allc)}")
    print("   most-missing inputs:", {k: f"{v:.0%}" for k, v in nan.head(8).items()})

pickle.dump({"frames": frames, "coal_long": coal_long, "series": SERIES}, open("frames.pkl", "wb"))

b = frames["County beach (LM5), enterococcus"]["df"]
print("\nspot check, beach row for a known storm morning (2024-11-25) and a dry one (2025-08-18):")
show = ["r24", "r72", "rmax72", "hrs_since_rain", "days_since_rain", "log_flow", "wy_pct", "temp7", "solar3", "sky72",
        "tide_h", "tide_dh", "hrs_since_high", "tide_range", "hour", "self_last", "creek_last", "surf_last", "coal_ent_last", "donor_sg", "spill_gal30"]
print(b[b.date.isin(pd.to_datetime(["2024-11-25", "2025-08-18"]))][["date", "value"] + show].round(2).T.to_string())
