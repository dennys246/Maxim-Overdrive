# The records converter clean-up's review (`phase1/records-converter-cleanup`)

The code review of step 4's clean-up, from the brief `docs/plans/next_steps/records_converter_cleanup.md`: the
migration's converter (`migrate`, `migrate-branch` and their six files) deleted with its tests, its fixtures and its
`TEMPORARY(phase1/records-build)` markers.

## Lenses

Executor, Architecture and Wire integrity, as the brief names. Each lens's report is kept verbatim beside this file.

## The stop rule (written before round 1)

- One round, one delta, then stop (`docs/plans/next_steps/rules.md`).
- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call, fixed or left, and recorded here with its reviewer's trigger either way.
- Reviewers, not the author, set each finding's status (O25).

## Scope calls the author made, for the reviewers to judge

- `tests/fixtures/records/today/` is deleted: the brief lists the converter's tests, not their fixtures by name, and
  only the converter's tests read them.
- `records.slugify` and `records_tree.TODAY` are deleted: the brief lists only `records.py`'s docstring, but after the
  converter neither has a caller on the shipped path.
- `records_layout.md` changes in §5, §6, §7 and §9's R4 as well as §8: each named `migrate-branch` as something
  `index` or the lint says, which is no longer true.
- `scripts/records_tree.py` is outside the brief's "Files you may touch" (Executor, scope call 2): `TODAY` lived
  there, and `write`'s comment named `migrate-branch`'s case. The owner should know the brief's letter was exceeded.

## Round 1 (on `6c915f4`)

Executor (`round1_executor.md`), Architecture (`round1_architecture.md`) and Wire integrity (`round1_wire.md`): no
BLOCKER; 5 SHOULD-FIX labels (3 defects: Arch A1 is Wire SF1, Arch A2 is Exec SF-2); 8 NIT labels. All three lenses
agree with the first three scope calls; the fourth (`records_tree.py`) is the Executor's own.

Coverage, from the gate's `coverage.xml` on the mini: `91120b1` (base) 100.00%, 9,253 lines and 2,318 branches;
`6c915f4` 100.00%, 8,659 lines and 2,114 branches. `fail_under` stays 100.

## The author's fold claims (statuses are the delta round's to set, O25)

| Finding | Author's claim |
|---|---|
| Wire SF1, Arch A1, Exec N-1: §8 and §9 R4 misstate which commits ran `migrate-branch` | folded: §8 says `migrate` ran as R3 (#86) and `migrate-branch` as R4 on #88, #89; §9 R4 says the late branches ran it |
| Arch A2, Exec SF-2: RL4's budgets lost their only guard | folded: `tests/test_records.py::test_no_familys_budget_is_above_rl4s`; raising backlog 600 to 900 fails it |
| Exec SF-1: the dispatch test's subdirectory claim can't fail | folded: asserts `6 generated file(s), 1 record(s)`; fails with `_dispatch`'s root set to the cwd |
| Arch A4: `stated_status`'s docstring describes the converter | folded: it names its caller, `lint_records.stated_in_prose` |
| Arch A5, Wire NIT2, Exec N-2: §6's stale "Until that commit" sentence, R2's present tense, two badly wrapped lines | folded |
| Arch A3, Wire NIT1: `lint_records.changes`' pre-migration window (`migrated = bool(base)`, `_base_lessons`' fallback) | left: a lint behaviour change, outside the brief; trigger: the next edit of `lint_records.changes`, or a pre-migration branch revived against O115 |
| Arch A6: `records_tree.tree_files`' `prefixes` has no shipped caller | left; trigger: the next edit of `records_tree.py` |

## The delta round (on the fold, staged; no third round under the stop rule)

`delta_executor.md`, `delta_architecture.md`, `delta_wire.md`: no BLOCKER, no SHOULD-FIX. Statuses, set by each
finding's own lens (O25):

| Finding | Status (reviewer's) |
|---|---|
| Exec SF-1, SF-2, N-1 | fixed |
| Exec N-2 | fixed for the lines named (see the delta NITs) |
| Arch A1, A2, A4 | fixed |
| Arch A5 | fixed (see D1) |
| Arch A3 | deferred: a lint behaviour change outside the brief, O115 bounds the risk; trigger: the next edit of `lint_records.changes`, or `phase6/specgen-spike` revived |
| Arch A6 | deferred: a test-only parameter; trigger: the next edit of `records_tree.py` |
| Wire SF1, NIT2 | fixed |
| Wire NIT1 | deferred: as Arch A3 |

New NITs, the author's call under the stop rule, each fixed after the round (author's claim, unreviewed):
- Arch D1, Exec N-B, Wire NIT A (two new lines over 120 characters in §8 and §9 R2): rewrapped; R2's second "(§8)"
  dropped.
- Arch D2 (the round-1 count above, and "three scope calls"): corrected.
- Arch D3, Wire NIT B (`stated_status`'s "restates"): "refuses wherever it states a status".
- Exec N-A (the budget test claims a ratchet it doesn't hold): its docstring now says it holds no budget above R1's,
  and that a tightening must lower `RL4_BUDGETS` too; the comment cites RL4. A ratchet against the base, as
  `lint_sizes` has for sizes, is left; trigger: the first time a family's budget is tightened.
