"""Not in the Part B list but in Appendix C.3 and not obviously in Part A: the rain-window and no-logarithm variants (C.3, text under Table C2).
Rain windows are built from weather_daily (current record); ground index from the table (old or new). Usage: python3 -I item8_c3_windows.py old|new"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
which = sys.argv[1]; t = load(which); c = con(); wx = pd.read_sql("select date, precip_mm from weather_daily", c, parse_dates=["date"]).set_index("date").precip_mm.sort_index().fillna(0)
y = t.failed.to_numpy(float); yr = t.year.to_numpy(); G = np.log10(np.maximum(t.ground.to_numpy(), 1)); one = np.ones(len(t)); out = []
def sc(X, lab):
    p = cv_pred(X, y, yr); out.append({"variant": lab, "score": auc(p, y.astype(bool))}); print(lab, round(out[-1]["score"], 4))
for k in (1, 2, 3, 5, 7):
    r = sum(wx.reindex(t.date - pd.Timedelta(days=j)).to_numpy() for j in range(k)); sc(np.column_stack([one, np.log1p(r), G]), f"window {k} day(s), rain from weather_daily")
sc(np.column_stack([one, np.log1p(t.rain3), G]), "three days, table rain3")
sc(np.column_stack([one, t.rain3, G]), "rain not through a logarithm (table rain3)"); sc(np.column_stack([one, np.log1p(t.rain3), np.maximum(t.ground, 1)]), "index not through a logarithm")
pd.DataFrame(out).to_csv(OUT + f"item8_c3_windows_{which}.csv", index=False)
