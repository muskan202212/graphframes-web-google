"""Median runtime, throughput, speedup, efficiency -> results/summary.csv"""
import pandas as pd
d = pd.read_csv("results/benchmark.csv")
g = d.groupby(["algo", "fraction", "cores"]).agg(
    edges=("edges", "first"), nodes=("nodes", "first"),
    median_s=("seconds", "median"), min_s=("seconds", "min"), max_s=("seconds", "max")).reset_index()
g["throughput_edges_per_s"] = (g["edges"] / g["median_s"]).round(0)
base = g[g.cores == 1].set_index(["algo", "fraction"])["median_s"]
g["speedup"] = g.apply(lambda r: base.get((r.algo, r.fraction), float("nan")) / r.median_s, axis=1).round(2)
g["efficiency"] = (g["speedup"] / g["cores"]).round(2)
g.to_csv("results/summary.csv", index=False)
print(g.to_string(index=False))
