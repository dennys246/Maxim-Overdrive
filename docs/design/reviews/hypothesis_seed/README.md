# The Hypothesis profile step's review

This review covers `phase1/hypothesis-seed` against `origin/main`. The step's brief came from the coordinator: one
Hypothesis profile for every test, with a fixed seed and no example database, a guard, and the reach measured before
and after. The ruling it builds is O193.

## Lenses

The lenses are Executor, Architecture, Wire integrity, and Determinism and replay. The step concerns whether tests run
the same way every time. Each reads independently. Their reports are kept here verbatim, one file per lens and round.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger. It
  becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## What the author flags for the reviewers

- **A private Hypothesis function is replaced:** `hypothesis.internal.conjecture.providers._get_local_constants`.
  The owner ruled for it over two alternatives, recorded in O193.
- **Wider settings.** The profile also sets `deadline=None` and suppresses `too_slow` for tests that don't set those
  themselves, which the brief didn't name. GitHub Actions already ran with both; locally, two tests had the 200 ms
  deadline.
- **Two shared files change.** The root `conftest.py` is new, and the gate's ruff paths, `RUFF_PATHS` and mypy's
  `files` now name it. A spikes test file, owned by no open branch, gets three `@example` cases.
- **Not touched.** `tests/test_intent_log.py`'s flaky fuzz has its own fix, 458d0f8, on the panel branch. This branch
  doesn't edit that file.
- **Reach was measured with scratch probes** that aren't in the tree. The commit message gives the numbers.
- **The upstream issue** in this folder is a draft. Posting it is the owner's call.
