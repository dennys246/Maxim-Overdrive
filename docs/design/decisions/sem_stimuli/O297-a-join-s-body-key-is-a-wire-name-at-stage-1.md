---
version: 1
id: O297
slug: a-join-s-body-key-is-a-wire-name-at-stage-1
title: 'A join''s body_key is a wire name at stage 1, in every log version (owner, 2026-12-30).'
date: '2026-12-30'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/npc_lanes.md
  cell: §2
---
**A join's `body_key` is a wire name at stage 1, in every log version (owner, 2026-12-30).** Source: the owner,
relayed by the coordinating session, on agent line part 4's option A: "agreed, enforce the body-key rule where the
join enters". Found by part 4's code round (Architecture A-5, Wire S-3, Determinism D-4, Executor S4,
`docs/design/reviews/agents_log/`). `npc_lanes.md` §2 said a join whose `body_key` is not a `WireName` is refused at
stage 1 and that a join from a log before v3 opens no lanes. The code did neither: the `Join` type took any identity
key, and the simulation opened lanes for every join, so a key such as `café` raised inside the step window and rolled
its tick back, and a v2 log carrying one (legal in v2) no longer replayed. Settled:
- **Stage 1.** The `Join` type holds `body_key` to `WireName` (printable ASCII, no `:`), so a join no lane can name
  is refused `bad_identity_key` before anything runs.
- **Older logs.** The reader refuses a join from a log before v3 with such a key, `bad_identity_key`, saying the log
  predates v3. Every committed v2 log and fixture uses `runner_a` or `runner_b` (the coordinator checked `origin/main`);
  the slice playtest logs on the external drive were not opened.
- **§2 amended.** A join from a log before v3 opens its lanes in the replaying world, which replay compares with
  nothing, as the code already did.
