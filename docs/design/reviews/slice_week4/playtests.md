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

## Pre-flight results on the Mac mini (2026-11-24, `03c465b`)

Load average about 1.6. Session -18's specgen chain was live (its R window, a 27B `llama-server`, idle at the
time); a playtest that overlaps one of its generations shares the GPU with the voice.

- **Tests: pass.** 175 passed in 18.75 s; Godot 4.7.2 imported the project; the `slice-log-2` fixture's replay
  MATCHES the recorded end.
- **Tick CPU: pass.** `Sim.step` thread CPU over the fixture, then a re-kindled crate for 3,000 ticks (it spread to
  the pallet, peaked at 401 kW and burnt out): p95 0.36 ms with no fire, 0.43 ms with one, 0.45 ms with two; max
  0.79 ms; no tick over 100 ms. Snapshot encoding and the socket are not in this number; each session log's stats
  carry them.
- **Voice, warm: pass.** 30 lines through `voice.ollama` at the 2.5 s timeout: p50 0.36 s, p95 0.50 s, max 0.51 s,
  none failed.
- **Voice, cold: miss.** With the model unloaded (Ollama unloads it after 5 minutes idle), the first line timed out
  at 2.51 s and fell back. The p95 bar passes and hides this: a session's first line, and any line after five quiet
  minutes, would be canned.
- **B47 (open item 3): no trigger.** The vendor-line test took 2.92 s and the hello deadline 0.91 s, both under
  3 s, no flake. The vendor test's margin is 0.08 s; its time is read again in each later run.

## Open item 1: does `src` coverage lean on the slice's tests? (2026-11-24, `03c465b`, on the mini)

No. Branch coverage of `src`, every tier and the Godot fixtures (`MAXIM_OVERDRIVE_ALL_TIERS=1`,
`MAXIM_OVERDRIVE_GODOT=1`, `--cov=src --cov-branch`):

- **with** `spikes/slice/tests`: 100.00% (3,636 statements, 784 branches, none missed), 3,928 passed, 9 xfailed;
- **without** them (`pytest tests`): 100.00% (the same 3,636 and 784, none missed), 3,753 passed, 9 xfailed.

No `src` line is covered only by the slice, so deleting it at step 10's close leaves the floor where it is.

A trap in the first try: `--ignore=spikes/slice/tests` dropped nothing (3,832 collected either way, 175 under
`spikes/slice`), because pytest treats each `testpaths` entry as an explicit argument and `--ignore` doesn't
remove an explicit argument. Passing `tests` as the path, or `--ignore-glob=spikes/slice/tests/*`, drops all 175.
The first "without" run was a second "with" run, and its number is discarded.

## Before each session (owner, 2026-11-24)

- **Pause session -18's specgen chain** for the session, so the voice doesn't share the GPU with its 27B model.
- **Warm the voice:** one request to Ollama for `qwen2.5:3b` with `keep_alive` of 30 minutes, just before the
  server starts, so the first line isn't cold. Not a code change: the slice's voice stays as on main.
- Restart the server, so the world starts fresh, and keep the session log.

## Tuning log

One YAML value per play session (step 5's brief). Session 1 is played untuned, on main's data at `1ed9caa`
(owner, 2026-11-24).

| Session | Player | Value changed | From → to | Why | Log |
|---|---|---|---|---|---|
| 1 | owner | none (baseline) | | | |
