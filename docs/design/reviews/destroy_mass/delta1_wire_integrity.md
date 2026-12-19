# Delta 1, Wire integrity: the fold 510c65b9..778fa66a (phase1/destroy-mass)

Reader: Wire integrity. Tree: `<scratchpad>/del-wire` (git archive of 778fa66a, no `.git`), with `FOLD.diff`.
New findings: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT.

## My round-1 findings

| Finding | Status | Read from the tree |
|---|---|---|
| B1 BLOCKER (reasons were `ast.JoinedStr`) | **fixed** | Both `reason=` are plain literal concatenations (`ast.Constant`), `STEP` is gone. `test_every_gaps_red_gate_names_its_gap_and_every_named_gap_exists` and `test_a_gaps_named_red_gate_is_the_one_its_record_names` pass, and neither passes vacuously: the first asserts each gap's `gate` is in the reader's map, and the second walks both reasons, whose `Known gap` slugs match their records' `gate` ids. `lint_ids._reason_strings` reads the same constants (no lesson cited, `check_ids` empty). |
| S1 SHOULD-FIX (6.0b brief's start list) | **fixed** | `docs/plans/next_steps/6_0b_fuel_objects.md` now lists "the mass ledger step (O226)", which matches the roadmap's 6.0b row. No other brief or checklist restates 6.0b's start conditions (grep "6.0b" over `docs/plans/`, `docs/roadmap.md`). The brief is still a second copy of the row's list (B36 prose). That predates the branch, so I'm not raising it again. |
| N1 NIT (no brief tracked) | **fixed** | The roadmap's "Mass ledger" row, brief column: "brief to write; it settles what the total is made of (world_model Physics B4, open under O203)". |

## Contract table (contracts the fold touches)

| Contract (owner) | Producers, before → after | Consumers | What each gets, before → after | Status |
|---|---|---|---|---|
| Gap `gate` field (`records_layout.md` §4) | mass gap: `test_a_strike_keeps_the_mass_it_destroys_on_the_books` → `test_destroying_keeps_the_mass_on_the_books`; heat gap unchanged | `records_index.gap_block` → `docs/known_gaps.md` | the regenerated index names the new id (`check_records` empty) | OK |
| | | `test_records.py` (both red-gate tests) | not found (JoinedStr) → found, the slug matches, the gate id matches | OK |
| Gate test ids, cited anywhere | the fold renames one | grep over the tree: only the gap record, `known_gaps.md`, and the round-1 reports and fold | the old id survives only in round-1 reports, which are verbatim history | OK |
| Strict-xfail convention | 10 parametrized cases, `strict=True`, `raises=AssertionError`; preconditions raise `RuntimeError` | `test_tooling_config` red-gate rule; pytest | 10 xfailed, no XPASS | OK |
| Gate reasons' claims | the mass reason: "a 1 MJ strike 33.6 kg" (no spacing named) | readers of the reason | measured in the export: partial strike 33.6 kg at 0.2 m **and** 0.1 m, whole 129.6 kg at both. True | OK |
| Hypothesis profile (O193, `conftest.py` collection hook) | `@given` property removed | `refuse_unfixed`, `test_hypothesis_profile.py` | the module no longer imports Hypothesis, so the hook has nothing to refuse; the profile tests pass. The gap and the roadmap row both say the step adds the property | OK |
| 6.0b start conditions (roadmap next-steps table; brief copy) | the brief: + the mass ledger step | 6.0b session | four conditions → five, consistent with the row | OK (S1) |
| Roadmap "Mass ledger" row | the heat goes through `removed_with_mass`; "digested and checkpointed"; + Hypothesis property; brief column | `check_roadmap_ids`, `check_markers` (no parser reads this row's prose) | empty | OK; see D1 |
| O226 record (decision family) | body edited in branch (not on `main`) | `lint_ids.check_decisions`, the decision logs, `decisions_index.md` | regenerated logs match (`check_records` base=None empty); the base-comparing half needs git and was not run | OK (partial) |
| Digest scheme and checkpoint (`sim_core.md` §9) | O226's author's reading: a new member, the scheme "beside `raw-2`", re-recording the `raw-1` fixtures | 5b's code PR (2) (`raw-2`, the checkpoint; O201), the 5b brief's "next version after whatever merged" rule | unordered against 5b: see D1 | **D1** |
| Review directory `docs/design/reviews/destroy_mass/` | new: README, five round-1 reports, fold | `lint_paths` (home paths), `lint_contracts` (fold tables only outside designs), B24 budgets | `check_paths`/`check_contracts` empty; word counts 239–1,488 (≤3,000) | OK; see D2 |

## New findings

### D1. NIT: the Mass ledger row doesn't say where the step falls against 5b's code, and both change the digest scheme

`docs/roadmap.md`, the "Mass ledger" row; O226's author's reading.

The row orders the step only "before 6.0b". O226 says the step amends `sim_core.md` §9 with a new digest member and
the checkpoint, "beside `raw-2`", and migrates or re-records the `raw-1` fixtures. `raw-2` and the checkpoint come
from 5b's code PR (2), which is in flight (O201, `5b_code.md`). 5b's brief lists who waits on it ("6.0b, the content
store, K1, step 7 and `phase1/agents`"), and the mass ledger isn't on that list. **Failure scenario:** the ledger
session starts beside 5b PR (2), reads "re-record the `raw-1` fixtures" as its job, and the second of the two to merge
finds a second scheme bump on the same members. Each then names the other's digest break after the fact. 5b's
"version after whatever merged" rule limits the damage, which is why this is a NIT. **Fix (unverified):** state the
order in the row ("after 5b's code", or "beside 5b's code; the second to merge bumps the scheme"). The brief still
to be written then inherits it.

### D2. NIT: the README points to a delta report that isn't in the tree

`docs/design/reviews/destroy_mass/README.md`, "Delta 1: …; `delta1_review.md`". The file doesn't exist at 778fa66a.
**Failure scenario:** if hand-off happens without it, the record of the delta round's statuses (O25) is a dangling
pointer, and the fold table's `open` column is never set in the tree. **Fix:** commit the delta reports, or a summary
under that name, and set the fold table's status column from them before hand-off.

## What I ran (in the export, the destroy-mass venv, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`)

- `pytest tests/test_records.py tests/test_destroyed_mass.py tests/test_tooling_config.py tests/test_hypothesis_profile.py`:
  169 passed, 10 xfailed (6 mass, 4 heat), 4 failed. All four failures come from the export having no git (`git ls-files`
  exit 128): `test_lint_records_runs_alone_on_this_repository`, `test_the_gate_runs_every_tests_directory_in_the_tree`,
  `test_ruff_lints_every_tracked_python_file`, `test_no_nested_ruff_config_can_override_the_root_one`. I don't count them.
- I called the lint checks directly on the export's 4,324 text files: `check_records(base=None, merging=False)`, `check_ids`,
  `check_contracts`, `check_markers`, `check_paths`, `check_guards`, `check_inputs`, `check_gates`. All came back empty.
  Not run: the base-comparing half of `lint_records`, `lint_sizes`' ratchet, and the full `prepush.sh`.
- A probe (`<scratchpad>/dw_meas.py`) measured the destroyed kg for the whole and 1 MJ strikes at 0.2 and 0.1 m: 129.6 and
  33.6 kg at both spacings, matching the reason and the gap.
- I grepped every old and new gate id, every "6.0b" start condition in `docs/`, `raw-2`, and the Hypothesis promises.
