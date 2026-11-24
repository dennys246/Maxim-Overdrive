# Slice week 4: playtest notes

Working notes for step 5 (`docs/plans/next_steps/5_slice_week4.md`). The verdict note
(`docs/plans/vertical_slice_verdict.md`) is written from these. Records wait for step 4 (O81).

## Pre-flight bars on the Mac mini, set before measuring (2026-11-24)

Each bar is a limit the slice already enforces, not a chosen number:

- **Tick CPU:** p95 below the 0.1 s tick (`ENGINE.tick_us`), and zero overruns in the pre-flight run. A tick
  over its period slips the fixed timestep, and the feel being judged changes with it.
- **Voice:** p95 latency below the 2.5 s timeout (`data/npc.yaml` `voice.timeout_s`). Above it a line falls back
  to canned text, and the playtest judges the canned vendor instead.
- **Tests:** `pytest spikes/slice/tests` passes there, and the committed `slice-log-2` fixture replay MATCHES.

## Tuning log

One YAML value per play session (step 5's brief). Session 1 is played untuned, on main's data at `1ed9caa`
(owner, 2026-11-24).

| Session | Player | Value changed | From → to | Why | Log |
|---|---|---|---|---|---|
| 1 | owner | none (baseline) | | | |
