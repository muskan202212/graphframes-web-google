# Graph Analytics on Large Networks with Spark (GraphFrames)

Repo: https://github.com/muskan202212/graphframes-web-google

Final project, Advanced Big Data Tools (Track 2). Student: Roksana MST Sadia Akter (202212190).

Spark DataFrames, Spark SQL and GraphFrames on the SNAP web-Google graph
(875,713 nodes, 5,105,039 edges): degree, PageRank, connected components,
triangle count and shortest paths, with correctness checks and a
1 vs 2 local-core benchmark.

**Important:** `local[n]` means n threads in one JVM on one machine. These are
local cores, not distributed workers.

## Quick start (Google Colab, easiest)
1. Open `Graph_Analytics_Spark_Colab.ipynb` in Colab (File > Upload notebook).
2. Runtime > Run all. The notebook downloads the dataset itself.

## Run locally (Mac/Linux)
```
bash setup.sh        # or: python3 -m venv .venv && pip install -r requirements.txt
bash run_all.sh
```
Needs Java 11 or 17. `run_all.sh` passes `--driver-memory 4g` and the GraphFrames package
`graphframes:graphframes:0.8.3-spark3.5-s_2.12`.

## Dataset
SNAP web-Google: https://snap.stanford.edu/data/web-Google.html
Download `web-Google.txt.gz` and unzip to `data/web-Google.txt` (the notebook does this automatically).

## Layout
- `src/benchmark.py` benchmark and correctness checks
- `src/summarize.py` medians, speedup, efficiency, throughput
- `results/` measured timings (CSV)
- `paper/main.tex` IEEE paper source

## Measured results (10% sample, local[1] vs local[2], median of 3)
See `results/` and the paper, Table II.
