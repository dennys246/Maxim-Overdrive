---
version: 1
id: a-hostile-intent-log-holds-its-reader-for-minutes
slug: a-hostile-intent-log-holds-its-reader-for-minutes
title: A budget-sized hostile intent log holds its reader for about two minutes.
date: '2026-12-07'
kind: performance
gate: 'none: the reader has no shipped caller yet, so there is no turn budget to gate it against'
closes_at: step 7 (`phase1/protocol`), when the host first loads a log; its checklist item (Step 7, carried from step 6c) derives the read budget from these numbers (B5)
---
**A budget-sized hostile intent log holds its reader for about two minutes.** `MAX_LOG_BYTES` (64 MiB) bounds a log's
bytes, and the writer enforces it (`simcore.host.recorder`; owner, 2026-12-07), but the time a budget-sized file costs
the reader was never budgeted. Measured on the folded reader (step 6c, Apple Silicon, Python 3.12; the step 6c
review's Trust S2 measured the first draft):

| 64 MiB input | Result | Read time (review → fold) | Peak RSS |
|---|---|---|---|
| bare newlines | refused at line 1 | 0.9 s → under 0.1 s | 186 MiB, none added (was +500 MiB) |
| header plus 454,177 published tick lines | accepted | 56 s → 35 s | +18 MiB |
| header plus 167 `imagine` records of 4,096 boxes each (each line under 1 MiB) | accepted | 136 s (183 records) → 113 s | +35 MiB |

Lines are now read one at a time, so memory stays bounded and a malformed first line is refused at once. The time is
linear in lines, about 76 µs per tick line. Most of it goes to the per-character scans of `strict_json` and
`digest`, and to the reader building every primitive up to `MAX_PRIMITIVES` (4,096), although stage 2's budget is 32.
Nothing crashes. No shipped path reads a log yet, so today this is a cost, not a hang. When step 7's host loads a log
or a save at startup, a hostile file would hold it for about two minutes unless a read budget is derived from these
numbers first.

These are floors from an idle machine, timed with `time.perf_counter` around the reader on files built in a
throwaway script that isn't committed. The delta round's rerun under load 21 to 27 measured 100 to 310 µs per tick
line and 0.7 to 2.1 s per `imagine` record, so step 7 re-measures with a committed probe before deriving its budget.
