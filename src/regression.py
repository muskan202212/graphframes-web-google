"""Runtime regression prototype (valid target: runtime). Baseline vs log-log linear model.
Features: edges, cores. Chronological split by timestamp. Metrics: MAE, RMSE, R2.
Uses numpy only. Needs enough rows (run the full grid first)."""
import numpy as np, pandas as pd
d = pd.read_csv("results/benchmark.csv", parse_dates=["timestamp"])
d = d[d.algo == "pagerank"].sort_values("timestamp").reset_index(drop=True)
assert len(d) >= 12, "need more runs (>=12 rows) for a meaningful split"
cut = int(len(d) * 0.7)
tr, te = d.iloc[:cut], d.iloc[cut:]
X = lambda x: np.column_stack([np.ones(len(x)), np.log(x.edges), np.log(x.cores)])
w, *_ = np.linalg.lstsq(X(tr), np.log(tr.seconds), rcond=None)
pred = np.exp(X(te) @ w)
base = np.full(len(te), tr.seconds.mean())  # baseline: mean runtime
def m(y, p):
    e = y - p
    return dict(MAE=np.abs(e).mean(), RMSE=np.sqrt((e**2).mean()),
                R2=1 - (e**2).sum() / ((y - y.mean())**2).sum())
print("baseline (mean):", m(te.seconds.values, base))
print("log-log linear :", m(te.seconds.values, pred))
print("coefficients [bias, log edges, log cores]:", np.round(w, 3))
