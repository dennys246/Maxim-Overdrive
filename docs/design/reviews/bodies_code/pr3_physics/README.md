# Step 5b PR (3a): the review round on 5bbb6b2c

Eight readers, one per lens, each in a `git archive` export of 5bbb6b2c without `spikes/specgen1b`, `runs/` and the
`labels` directories, after `prepush: PASS 5bbb6b2c5bfd` (every tier). The kickoff's seven lenses (Executor,
Architecture, Wire integrity, Physics and resolution, Determinism and replay, Bio-faithful integration, Performance)
plus Trust boundary, which the charter calls for because `imagine` is a trust boundary and O262 adds a check to its
stage 2. Reports are kept verbatim, one file per lens; paths into the session's scratchpad read `<scratchpad>`.

## The points the brief named

Each reader was given these as claims to check, not conclusions:

1. **O261 R1 against `bodies.md` §8.2** (Architecture, Bio-faithful).
2. **O262 R4, where the engulf check sits:** that no path from an `imagine` record reaches cells without
   `imagination.judge` then `body/stage2.py::room_for`, in that order, inside the step's window (Trust boundary,
   Architecture).
3. **The crate-lag red gate's thin margin:** 15.7% against a 15% bar, 76 s against a 72.5 s allowance (Physics).
4. **`need_files.py::_plain_doc`'s removed list branch,** claimed unreachable (Executor, Wire integrity).
5. **O261 R6** (the applier as the writer of `held_type` and `held_charged`) is the author's and not ruled by the
   owner (Architecture).

## Counts

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 1 | 3 | 4 |
| Architecture | 1 | 3 | 5 |
| Wire integrity | 0 | 4 | 4 |
| Physics and resolution | 1 | 2 | 4 |
| Determinism and replay | 2 | 2 | 2 |
| Bio-faithful integration | 1 | 3 | 3 |
| Performance | 0 | 2 | 3 |
| Trust boundary | 0 | 3 | 3 |

Four lenses found the same blocker independently: a body that joins on a need's cadence tick crashes the tick
(`needs/run.py::NeedLaw._step_body` reads the store as the tick found it, which does not hold the joiner). Three
distinct blockers in all: that one; digest member 8 is guarded by no test that can fail (Determinism F1); and a
1 mm stride loops forever in `walk.py::footfalls` (Physics).

On the brief's points, as the readers found them: point 2 confirmed by Trust boundary, Architecture and Executor
(Executor S3: weakly tested); point 4 confirmed by Executor, Wire integrity and Determinism; point 1 found a
divergence that §8.2 does not record (Architecture A3, Bio-faithful S2); point 3 found the gated crossing entangled
with the burnt-fuel gap (Physics SF-1); point 5 found the fields have no writer at all (Architecture A4, Wire W4).

The fold, and each finding's status, follow in `fold.md`. The delta round's eight reports, on a581d600, are in
`delta/`: its readers set round 1's statuses (O25), and `fold.md`'s last section folds what they found. The verifier's three reports, on a5d52f22, are in `verify/`.
