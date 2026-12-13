"""Benchmark Spark DataFrame/SQL/GraphFrames on SNAP web-Google.

spark-submit --packages graphframes:graphframes:0.8.3-spark3.5-s_2.12 src/benchmark.py \
    --data data/web-Google.txt --fraction 0.1 --cores 2 --repeats 3
Appends long-format rows to results/benchmark.csv (one row per algorithm per timed repeat).
A warm-up run per algorithm is executed first and not logged.
"""
import argparse, csv, os, time, datetime
from pyspark.sql import SparkSession, functions as F

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data/web-Google.txt")
ap.add_argument("--fraction", type=float, default=1.0)
ap.add_argument("--cores", type=int, default=2)
ap.add_argument("--repeats", type=int, default=3)
ap.add_argument("--skip", default="", help="comma list: triangles,components,paths")
ap.add_argument("--out", default="results/benchmark.csv")
a = ap.parse_args()
skip = set(s for s in a.skip.split(",") if s)

spark = (SparkSession.builder.master(f"local[{a.cores}]").appName("web-google-benchmark")
         .config("spark.sql.shuffle.partitions", str(a.cores * 4)).getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
spark.sparkContext.setCheckpointDir("checkpoints")
from graphframes import GraphFrame

# ---- load + clean
raw = spark.read.option("sep", "\t").option("comment", "#").csv(a.data).toDF("src", "dst")
e = raw.select(F.col("src").cast("long"), F.col("dst").cast("long")).dropna()
n_raw = e.count()
e = e.filter("src <> dst").dropDuplicates()
if a.fraction < 1.0:
    e = e.filter(F.pmod(F.hash("src", "dst"), F.lit(1000)) < int(a.fraction * 1000))  # deterministic sample
e = e.cache()
n_edges = e.count()
v = e.select(F.col("src").alias("id")).union(e.select(F.col("dst").alias("id"))).distinct().cache()
n_nodes = v.count()
print(f"raw={n_raw:,} clean_edges={n_edges:,} nodes={n_nodes:,}")
if a.fraction == 1.0:
    print("SNAP reference: 875,713 nodes / 5,105,039 edges")
e.createOrReplaceTempView("edges")
g = GraphFrame(v, e)

SQL = "SELECT dst, COUNT(*) AS in_deg FROM edges GROUP BY dst ORDER BY in_deg DESC, dst LIMIT 10"
def df_deg():
    return [tuple(r) for r in e.groupBy("dst").agg(F.count("*").alias("in_deg"))
            .orderBy(F.desc("in_deg"), "dst").limit(10).collect()]
def sql_deg():
    return [tuple(r) for r in spark.sql(SQL).collect()]
def pagerank():
    return g.pageRank(resetProbability=0.15, maxIter=10).vertices.agg(F.sum("pagerank")).collect()
def components():
    return g.connectedComponents().select("component").distinct().count()
def triangles():
    return g.triangleCount().agg(F.sum("count")).collect()
def paths():
    lm = [r["id"] for r in v.limit(3).collect()]
    return g.shortestPaths(landmarks=lm).count()

algos = [("degree_dataframe", df_deg), ("degree_sql", sql_deg), ("pagerank", pagerank)]
if "components" not in skip: algos.append(("components", components))
if "triangles" not in skip: algos.append(("triangles", triangles))
if "paths" not in skip: algos.append(("shortest_paths", paths))

# correctness: DataFrame and SQL must match
match = df_deg() == sql_deg()
print("DataFrame == SQL:", match)
spark.sql(SQL).explain()

os.makedirs(os.path.dirname(a.out), exist_ok=True)
new = not os.path.exists(a.out)
with open(a.out, "a", newline="") as f:
    w = csv.writer(f)
    if new:
        w.writerow(["timestamp", "algo", "fraction", "cores", "repeat", "nodes", "edges", "seconds", "sql_df_match"])
    for name, fn in algos:
        try:
            fn()  # warm-up, not logged
            for r in range(1, a.repeats + 1):
                t = time.time(); fn(); sec = time.time() - t
                w.writerow([datetime.datetime.now().isoformat(timespec="seconds"), name, a.fraction,
                            a.cores, r, n_nodes, n_edges, round(sec, 3), match])
                f.flush()
                print(f"{name} run{r}: {sec:.2f}s")
        except Exception as ex:
            print(f"!! {name} failed: {str(ex)[:200]}")
spark.stop()
