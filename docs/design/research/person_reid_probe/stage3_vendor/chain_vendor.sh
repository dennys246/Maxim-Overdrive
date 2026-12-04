#!/bin/bash
# Owner, 2026-11-26: cross world place=shared in its own Stage 3 directory (out3v), once the 10-cell rerun
# process frees its slot, as two shards. Code: probe_v1 (the hashes in out3/provenance.txt).
set -e
cd ~/overdrive-gate/reid-probe
PY=".venv/bin/python -E -s -W error"
while pgrep -f "indices 1,33,65" > /dev/null; do sleep 60; done
mkdir -p out3v
echo "chain_vendor: start $(date -u +%FT%TZ); triggers stage3_vendor_triggers.json, Stage 2 read read2b (the tree's stage2_read)" >> out3v/provenance.txt
shasum -a 256 probe_v1/*.py stage3_vendor_triggers.json read2b/triggers.json >> out3v/provenance.txt
$PY probe_v1/stage3.py stage3_vendor_triggers.json read2b out out3v --shard 0/2 > out3v/run_0.log 2>&1 &
sleep 30
$PY probe_v1/stage3.py stage3_vendor_triggers.json read2b out out3v --shard 1/2 > out3v/run_1.log 2>&1 &
wait
echo "chain_vendor: done $(date -u +%FT%TZ)" >> out3v/provenance.txt
