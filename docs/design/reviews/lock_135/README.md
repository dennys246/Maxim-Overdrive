# Review of the 1.3.5 lock move (`phase1/lock-135`)

**Scope.** The branch's diff against `origin/main` at `d12627c`: both lockfiles, `pyproject.toml`'s import-linter and
grimp pins, the deletion of `tests/test_maxim_fixes_pending.py`, the OD-I1, OD-I3 and OD-I6 rows of `docs/roadmap.md`,
O141, lesson 61 and the indexes regenerated from them. The brief is `docs/plans/next_steps/2r_lock_135.md`.

**Lenses:** Executor, Architecture, Wire integrity, and Determinism and replay (the lock moves the stack the replay
goldens are recorded on), per `docs/code_review.md`. One round, run in parallel by independent readers.

**The stop rule** (written before the round, as `docs/plans/next_steps/rules.md` requires):
- A BLOCKER or a SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call (O80): fixed or not, it is recorded with its reviewer's trigger, and becomes a backlog row
  only if it is a rule waiting for a check.
- The reviewers, not the author, set each finding's status (O25). Their reports are recorded verbatim beside this
  file.
