# The imagination budget step's review

The step's brief is `docs/plans/next_steps/imagination_budget.md`; the rules every step follows are
`docs/plans/next_steps/rules.md`. The rulings it builds are O178 (Q5, Q14) and O184. The diff reviewed is
`phase1/imagine-budget` against `origin/main`.

## Lenses

Executor, Architecture, Wire integrity, Trust boundary (the action limits' gate reads a new section) and Determinism
and replay (the replay golden is re-recorded). Each reads independently; their reports are kept here verbatim, one
file per lens and round.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## What the author flags for the reviewers

- **Where the budget lives.** `ActionLimits.imagine`, a `Budget`, read from the actions file's `imagine:` section. The
  brief allowed `World` or `ActionLimits`; `ActionLimits` was chosen because a checkpoint already carries the limits
  and `restore(documents=)` already compares them, so nothing new had to carry or check the budget.
- **`DEFAULT_BUDGET` and `Budget`'s field defaults stay** as a test-only copy of the data's values: stage 1c's
  `parts.py` and three of its test modules read it, and the brief keeps it until they move. A test holds the copy
  equal to the data. That is a tunable stated twice until stage 1c moves; the roadmap row carries it.
- **Two goldens break, named.** `tests/fixtures/formats/v0/intent_log_header.json` is regenerated as its test's
  docstring says (only the action limits entry moves); the replay golden is re-recorded in linux/amd64 `ubuntu:26.04`
  (the owner chose this over leaving it to CI, 2026-12-17). A third thing breaks (round 1 W1): stage 1's committed
  runs now score only from their recorded commit, since `spikes/specgen/score.py::read_run` refuses moved data bytes.
- **No gate-registry row changes.** `ActionLimits`'s row already names `tests/test_act_validation.py`, which now holds
  the `imagine:` section's rejection paths, and `Budget`'s row names `tests/test_constructors.py`.
- **`boundaries.md` grows by 23 words** (29 before round 1's fold): §12 item 4 states the per-actor contract, as the
  brief asks, against "an existing design document doesn't grow".
- **Stage 1b's session was told** before any push touching `spikes/` (O178 Q14): on 2026-12-17 the coordinator relayed
  the notice to the spec generator's lane, which runs stage 1c and stage 1b's follow-ups. It answered that neither of
  its open branches adds a reader of `DEFAULT_BUDGET` or a `validate` call without a budget (round 1 Wire N2).
