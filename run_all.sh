#!/usr/bin/env bash
# Runs the experiment grid. Start small: bash run_all.sh quick
PKG="graphframes:graphframes:0.8.3-spark3.5-s_2.12"
if [ "$1" = "quick" ]; then FRACS="0.1"; CORES="1 2"; else FRACS="0.1 0.5 1.0"; CORES="1 2 4"; fi
for f in $FRACS; do for c in $CORES; do
  echo "=== fraction=$f cores=$c ==="
  extra=""; [ "$f" = "1.0" ] && extra="--skip triangles,paths"
  spark-submit --driver-memory 4g --conf spark.sql.autoBroadcastJoinThreshold=-1 --packages $PKG \
    src/benchmark.py --data data/web-Google.txt --fraction $f --cores $c --repeats 3 $extra
done; done
python src/summarize.py
