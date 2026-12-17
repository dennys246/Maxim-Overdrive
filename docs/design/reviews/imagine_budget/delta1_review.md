# Imagination budget, delta round 1

Reviewer: an independent delta reader. Diff: `git diff 748baf9 4ee6156` (the fold of round 1). The stop rule
applies: no round follows this one, and a BLOCKER would go to the owner. **Verdict: no BLOCKER. Every fold row's
status is set in `round1_fold.md` from the tree. Two new SHOULD-FIX, three NITs.** One row stays `open`, because it
needs the owner's ruling (A3).

## What I ran

- `.venv/bin/python scripts/lint_standards.py --base origin/main` in the worktree at 4ee6156: `PASS (0 finding(s))`.
- A copy from `git archive 4ee6156` under `/private/tmp/claude-501/delta1_imagine_budget/copy`, run with
  `PYTHONDONTWRITEBYTECODE=1` and the worktree's `.venv/bin/python -m pytest -p no:cacheprovider` (the editable
  install imports the worktree's `src/`, which is identical to 4ee6156's; only the copy's test file was mutated):
  - `tests/test_act_validation.py -k bad_imagination_budget` as committed: 21 passed.
  - With the `max_primitives: 32.0` row's expected code changed from `NOT_INT` to `OUT_OF_RANGE`: 1 failed, 20
    passed, `AssertionError: assert <RefusalCode.NOT_INT: 'not_int'> is <RefusalCode.OUT_OF_RANGE: 'out_of_range'>`.
    The code assertion can fail.
- `scripts/lint_markers.py::check_markers` on the copy's `imagination.py` against its roadmap: `[]`; with the roadmap's
  mention of `src/simcore/core/imagination.py` renamed: `TEMPORARY(phase1): list src/simcore/core/imagination.py
  under Phase 1 in docs/roadmap.md`. The marker is valid and the lint does see it.
- `wc -w docs/design/boundaries.md` at origin/main, 748baf9, 4ee6156: 10,645, 10,674, 10,668 (+23 net).
- Greps for `Budget(` and `DEFAULT_BUDGET` over `src/`, `tests/` and `spikes/`. I also read `boundaries.md` §6.1, the
  new known gap, T1's numbers, and the Step 7 and Step 9 parts of `docs/plans/checklists.md` and
  `docs/plans/next_steps/9_save_v0.md`.

## The four rows asked about

**A1: fixed.** §12 item 4 now says the `imagine:` section is every actor's ceiling, and an actor's own budget is its
body's capability, with refusal past either. That matches §6.1 rule 3 ("the shared physics-safety ceiling
intersected with the actor's capability … a refusal, never a clamp"). It also matches rule 2's table ("within the
actor's budget"). What a missing archetype entry means is left to the agent line. That is mechanism, not a
contradiction.

**A2: fixed, as far as the finding asked.** The marker carries a reason and the real fix, the roadmap's Phase 1 row
lists the file, and the lint catches the file when it is unlisted (above). Eleven `Budget()` arguments at the ten
sites the finding named now pass the data's `BUDGET` (`LIMITS.imagine` or `data.action_limits().imagine`). No bare
`Budget()` is left under `tests/`. But the half of the fold that keeps the field defaults names the wrong readers:
see DL1.

**T1: deferred,** as the known gap `an-imagination-budget-s-primitive-cap-can-stall-a-tick`, closing at step 7. The
numbers are T1's: 0.27, 0.34, 24.0 and 58.9 s on a 200 × 200 × 40 grid, the two masks per primitive, bounded memory,
and the per-tick total left unbounded. The phrasing of the numbers is ambiguous (DL3). The trigger names a step but
puts nothing into that step's work: see DL2.

**T3 and E1: fixed.** Each `imagine:` row now asserts `caught.value.code is code`, and a wrong expected code goes red
(above). The `_budget` helper asserts that its target is inside the `imagine:` line, so no other section can be what
refuses a row.

## New findings

### DL1 SHOULD-FIX: the marker's removal plan misses the field defaults' real readers

`src/simcore/core/imagination.py::DEFAULT_BUDGET` (the `TEMPORARY(phase1)` comment) and the roadmap's "Imagination
budget" row.

The marker and the row both say that `DEFAULT_BUDGET` and `Budget`'s field defaults stay because stage 1c's
`parts.py` and its tests read them, and that once stage 1c's next build step moves those readers, both go. Stage 1c
reads only `DEFAULT_BUDGET`. These read the field defaults:

- `tests/test_imagination.py:166`, `Budget(max_mass_kg=500, max_extent_m=1.5)`;
- `tests/test_validation.py:266`, `Budget(max_mass_kg=100.0)`, and `:410`, `Budget(max_extent_m=1.2, max_mass_kg=1000.0)`;
- `tests/test_imagination.py:333–334`, `Budget(max_name_chars=…)`;
- `spikes/specgen1b/tests/test_specgen1b_loop.py:263`, `Budget()`.

The fold table names the last one as the reason the field defaults stay, but the marker the lint reads doesn't.

Failure scenario: stage 1c's next build step lands and moves `parts.py`. Its author follows the marker and deletes
the field defaults. Five or more test sites in this repo and one in stage 1b's spike then break with a `TypeError`.
Or, the likelier course, the author deletes `DEFAULT_BUDGET`, sees that the field defaults "still have readers", and
keeps them with no marker reason that is still true. Meanwhile the partial constructions still test some limits at
the code copy, not the data's. For example, the line 166 case judges `max_primitives` at the default 32. That is the
second source of truth A2 named.

Fix (unverified): build the partial budgets with `dataclasses.replace(BUDGET, …)`. Then the only reader left is
specgen1b's test, and the marker should name it as the field defaults' reader, with its own trigger. Or drop the
field defaults now and give that one spike test the data's budget, which is the owner's call, since O178 Q14
scoped spike edits.

### DL2 SHOULD-FIX: the T1 gap names step 7 but puts nothing on step 7's checklist

`docs/known_gaps/an-imagination-budget-s-primitive-cap-can-stall-a-tick.md` (`closes_at`).

The gap closes "at step 7: its host loop sets the turn-time budget … and the budget's primitive ceiling is derived
from that". Step 7's work list is `checklists.md`'s "Step 7" (`7_protocol.md` says so), and it has no item for this
gap. The comparable gap `a-hostile-intent-log-holds-its-reader-for-minutes` closes at step 7 too, and does have its
item there ("a read budget … derived from the numbers in the known gap …"). Without an item, step 7 can derive a
turn-time budget and merge while `imagination.BUDGET` still accepts 4096. Nothing would tie the two together, and
the gap would sit open past its own trigger. D2/N1's deferral to step 9 has the same shape (no item under
`checklists.md` "Step 9"), at NIT weight.

Fix (unverified): add a Step 7 checklist item: derive `max_primitives`' schema ceiling from the measured
per-primitive cost and the turn budget, with a committed probe. Add a Step 9 item for the `limits`-against-`named`
cross-check.

### DL3 NIT: the gap's timings read as two separate costs

Same file, body. "`judge` then `requests` … n = 4096, 24.0 s and 58.9 s" reads as judge 24.0 s and requests
58.9 s, a total of about 83 s. T1 measured judge 24.0 s and judge plus requests 58.9 s, which is why the title
says "about a minute". Fix: "judge alone 24.0 s; judge and requests together 58.9 s" (likewise for 0.27 and 0.34).

### DL4 NIT: the review README is stale after the fold

`docs/design/reviews/imagine_budget/README.md`. It still says "`boundaries.md` grows by 29 words" (now 23). Its
"Two goldens break, named" doesn't list the third break that W1 found, stage 1's `read_run` refusal. The roadmap
row now names that break, so the README is the only stale copy.

### DL5 NIT: the T4 bounds are recorded as a "no hole" verdict, not a deferral

The gap's last sentences record T4 as "no hole", which is T4's own conclusion. I set T4 to `rejected` (with that
reason), not `deferred`, because the gap closes at step 7 for a different reason, and nothing schedules an upper
bound.

## Status summary

Fixed: A1, A2 (with DL1), A5, T2/E2, T3/E1, W1/D3, N2. Deferred: A4 (the agent line's host), T1 (step 7, with DL2),
D2/N1 (step 9). Rejected: T4 (no hole, T4's own verdict), D1 (the commits exist; the author's call on a NIT).
Open: A3, the 23-word growth of `boundaries.md`, against O22. Only the owner can rule it, and the PR must ask.

## A3 after the owner's ruling

Read: `git diff 4ee6156 0dc8b41 -- docs/design/boundaries.md`, nothing else in `boundaries.md`.

- **(a) Net count.** `wc -w`: origin/main (3c84bb2) 10,645; 0dc8b41 10,644; HEAD (9dc8504, the merge of origin/main)
  10,644, since the merge doesn't touch the file. The document no longer grows.
- **(b) The cuts.** §12 item 1 drops "(`engine` is a working placeholder)". The same fact is stated where it belongs,
  in the document's opening list ("The engine's name is `simcore` (O23; Q1). Below it is written `engine`, a working
  name."), so the cut removes a duplicate and every `engine.*` name in the document still reads as a working name.
  Item 2 drops the rationale (about 70 references in 25 files; reviewability) for a question O23 answered. The
  recommendation stays, and nothing depends on the rationale. Neither cut changes a contract's meaning.

**A3: fixed** (by the owner's ruling, "cut 23 words elsewhere", carried out as ruled).

The delta folds, read in 0dc8b41 (unreviewed by rule; one line each):
- **DL1 holds.** No partial `Budget(...)` is left in `tests/`; the remaining ones are `test_constructors.py`'s bad
  kwargs and `test_validation.py`'s explicit four-value `Budget`. The marker names both remaining readers.
- **DL2 holds.** One item sits under `checklists.md` "Step 7, `phase1/protocol`" and one under "Step 9, save v0".
- **DL3 holds.** The gap now separates `judge` alone from `judge` and `requests` together.
- **DL4 holds.** The README says 23 words and names W1's third break.
