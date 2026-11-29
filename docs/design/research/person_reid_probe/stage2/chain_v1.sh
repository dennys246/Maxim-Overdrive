#!/bin/bash
# Fold of 2026-11-26: the vendor cell (Stage 2 index 160), a full Stage 2 read, then Stage 3's 11 formerly reused cells.
set -e
cd ~/overdrive-gate/reid-probe
PY=".venv/bin/python -E -s -W error"
echo "chain_v1: start $(date -u +%FT%TZ)" >> out/provenance.txt
$PY probe_v1/stage2.py out --only oat:place=shared > out/run_vendor.log 2>&1
.venv/bin/python -I probe_v1/read_stage2.py out stage1_selected.csv read2 > read2.log 2>&1
echo "chain_v1: vendor cell and Stage 2 read done $(date -u +%FT%TZ)" >> out/provenance.txt
mv out3/stage3_cells.json out3/stage3_cells.v0.json
echo "chain_v1: $(date -u +%FT%TZ) old-format listing moved to stage3_cells.v0.json; reruns of the 11 formerly reused cells on probe_v1" >> out3/provenance.txt
shasum -a 256 probe_v1/*.py triggers3b.json >> out3/provenance.txt
$PY probe_v1/stage3.py triggers3b.json read2 out out3 --indices 321 > out3/run_rerun_p500.log 2>&1 &
$PY probe_v1/stage3.py triggers3b.json read2 out out3 --indices 1,33,65,97,129,164,196,228,260,292 > out3/run_rerun.log 2>&1 &
wait
echo "chain_v1: reruns done $(date -u +%FT%TZ)" >> out3/provenance.txt
