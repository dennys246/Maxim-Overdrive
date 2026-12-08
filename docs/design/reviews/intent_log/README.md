# Step 6c's review: the intent log, replay and the first golden

The step's brief is `docs/plans/next_steps/6c_intent_log.md`; the rules every step follows are
`docs/plans/next_steps/rules.md`. The diff reviewed is `phase1/intent-log` against `origin/main`.

## Lenses

Executor, Architecture, Wire integrity, Trust boundary (a log is a format other people hold), Determinism and replay,
and Bio-faithful integration (the `invocation` slot and the reserved SEM header slots). Each reads independently;
their reports are kept here verbatim, one file per lens and round.

## The stop rule (written before round 1)

- One round, then one delta, then stop (the brief's rule).
- A BLOCKER or SHOULD-FIX is folded. If a fold changes text or code, one delta round reads only that fold's diff, and
  no round follows it. A BLOCKER the delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## What the author flags for the reviewers

- **The header's world part comes from the simulation.** A first draft computed it in `simcore.host` from the scene
  and the law tuple, which broke the skip-layer import contract. `Simulation.identity` (spacing, truth constants, law
  tuple, digest scheme, registry and budget digests) and `scene_identity` now live in the core; replay compares the
  log's world part with the one the documents and the simulation it is handed give.
- **Two header entries the owner's proposal didn't list** (O123, marked as the author's): `dx_um` and `first_tick`.
- **`cadence` is a `WireName`, not a closed choice,** so the host doesn't import `law`; the identity comparison
  refuses any value the simulation doesn't produce.
- **No shipped caller yet.** `Recorder` and `replay` are called from tests; the host loop that records a live session
  is step 7.
- **An environment mismatch is reported, not checked.** `boundaries.md` §6.3 promises an outcome-class check on a
  mismatch; nothing measures it yet, so `Replay.exact` is false and the golden test asserts digests only on its
  recording environment. Whether the golden replays digest for digest on CI's Linux runners is unmeasured.
- **`refusal.codes` restates at 8,** up from 6, because the generated owner lists every code and `fire_solid.md`'s
  per-gate lists became visible (owner, 2026-12-07).
- **The submit-and-step defaults** (`observed_tick` = apply − 1, `issued_tick` = apply) exist so records built
  without a client's timing stay valid; the client protocol layer fills them at step 7.
