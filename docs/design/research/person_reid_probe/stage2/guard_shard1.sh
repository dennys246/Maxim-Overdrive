#!/bin/bash
# Stop shard 1/8 once it finishes cell 18/20 (index 137), before it duplicates index 145,
# which runs on its own; then run its last cell, index 153 (oat:e=20), alone.
cd ~/overdrive-gate/reid-probe
until grep -q "cell 18/20" out/run8_1.log; do sleep 30; done
pkill -f "out --shard 1/8"
echo "guard: stopped shard 1/8 at $(date -u +%FT%TZ)" >> out/provenance.txt
nice -n 10 .venv/bin/python -E -s -W error probe/stage2.py out --only oat:e=20 > out/run_e20.log 2>&1
