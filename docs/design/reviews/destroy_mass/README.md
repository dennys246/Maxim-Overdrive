# The destroyed-mass branch's review

This review covers `phase1/destroy-mass` against `origin/main` (e48e5176). The brief came from the coordinator, on the
owner's "branch for destroyed-mass bug fix": `MaterialGrid.destroy` deletes solid mass, against `world_model.md` §2.
The branch changes no `src/`: the fix needs a destination that doesn't exist, so it ships strict red gates and known
gaps, and the owner's ruling O226 schedules the fix as its own step.

## Lenses

Executor, Architecture, Wire integrity, Physics and resolution, and Determinism and replay, as the brief set. Each read
its own `git archive` export of 510c65b9, without the sealed spec-gen paths, and without the author's case for the
change. Their reports are kept here verbatim, one file per lens and round. The Physics reader's probe scripts are kept
in `.worktrees/_durable/destroy_mass/physrev/` on the author's machine.

## The stop rule (from the brief)

One round and one delta. Every BLOCKER and SHOULD-FIX is folded or answered in writing. The delta round reads only the
fold's diff, and a BLOCKER it finds goes to the owner, not to another round. NITs are the author's call, recorded in
the fold. Reviewers, not the author, set each finding's status (O25).

## Rounds

- **Round 1** on 510c65b9: 2 BLOCKER (one defect, found by Executor and Wire integrity), 10 SHOULD-FIX, 13 NIT. The
  remote gate on the same commit failed on that defect (1 failed, 9,966 passed). The fold: `round1_fold.md`.
- **Delta 1** on 778fa66a, the fold's diff only: every round-1 finding fixed except the heat half of Physics P2
  (strikes only), no BLOCKER, 4 SHOULD-FIX, 8 NIT; reports `delta1_<lens>.md`. The gate passed on 778fa66a. Its fold,
  `delta1_fold.md`, is not reviewed again (the stop rule), so its statuses are the author's.
