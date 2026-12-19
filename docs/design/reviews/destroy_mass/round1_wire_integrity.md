# Round 1, Wire integrity: 510c65b9 (phase1/destroy-mass) against e48e5176

Reader: Wire integrity. Tree: `<scratchpad>/rev-wire` (git archive of 510c65b9, no `.git`). Counts: 1 BLOCKER,
1 SHOULD-FIX, 1 NIT.

## What I ran (in the export, the destroy-mass venv, `PYTHONDONTWRITEBYTECODE=1`)

- `pytest tests/test_tooling_config.py tests/test_records.py tests/test_hypothesis_profile.py tests/test_isolation.py
  tests/test_determinism.py tests/test_destroyed_mass.py -k "not slow"`: 366 passed, 3 xfailed (the new gates), 5
  failed. Four failures are the export having no git (`git ls-files` exit 128:
  `test_the_gate_runs_every_tests_directory_in_the_tree`, `test_ruff_lints_every_tracked_python_file`,
  `test_no_nested_ruff_config_can_override_the_root_one`, `test_lint_records_runs_alone_on_this_repository`). The
  fifth is real: B1 below.
- `scripts/lint_standards.py` needs git, so I called the checks directly on every text file of the export:
  `lint_records.check_records(base=None)`, `lint_ids.check_ids`, `lint_contracts.check_contracts`,
  `lint_markers.check_markers`, `lint_paths.check_paths`, `lint_guards.check_guards`: all empty. So the generated
  indexes (`docs/known_gaps.md`, `docs/design/decisions/world_model.md`, `docs/generated/decisions_index.md`) match
  their records, O226 is defined once, and the roadmap ids pass. Not run: the base-comparing half of `lint_records`
  (needs git) and `lint_sizes`' ratchet.

## Findings

### B1. BLOCKER: the gate test can't read the new gates' reasons, so the suite goes red

`tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books` and
`::test_a_strike_keeps_the_heat_it_destroys_on_the_books`, consumed by
`tests/test_records.py::_red_gate_reasons`.

`_red_gate_reasons` keeps a reason only when it is an `ast.Constant`. Both new reasons end in
`f"... Fixed in {STEP}."`, and implicit concatenation with an f-string makes the whole reason an `ast.JoinedStr`,
so both gates are invisible to it. Measured:

```
FAILED tests/test_records.py::test_every_gaps_red_gate_names_its_gap_and_every_named_gap_exists
AssertionError: destroyed-solid-mass-leaves-the-books's gate tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books is no strict red gate
```

**Failure scenario:** the gate (`scripts/prepush.sh`) and CI fail on this test, so the branch can't get a
`prepush: PASS`. Even with that test fixed some other way, `test_a_gaps_named_red_gate_is_the_one_its_record_names`
passes vacuously for these two gates: the check that ties the reason's "Known gap `x`" to the record's `gate` field
never sees them. `scripts/lint_ids.py::_reason_strings` reads only `ast.Constant` reasons too, so a lesson number
cited in these reasons would also go unchecked. (The heat test's own measured message, "34.36 of ... 186.81 MJ", is
also an f-string with no placeholders. That is harmless, but it is the same pattern.)

**Fix (verified):** make both reasons plain string literals by writing the step text inline (`"Fixed in the mass
ledger step (phase1/mass-ledger, O226)."`) and dropping the `f` prefixes. With that edit applied to the export,
`pytest tests/test_records.py -k red_gate` gave 2 passed; I then restored the file. Keep `STEP` only if something
other than a reason uses it. Making `_red_gate_reasons` accept f-strings is the wrong fix: a reason has to be a
literal so the records checks can read it.

### S1. SHOULD-FIX: 6.0b's brief still gives the old start condition

`docs/plans/next_steps/6_0b_fuel_objects.md`, its opening "Start when …" paragraph.

The roadmap's 6.0b row now waits on "the mass ledger step (O226)". The brief's own start condition still lists only
5b's code, the budget step, O208's pass and the O215–O220 amendment, and then says "if any hasn't, stop and tell the
owner". The roadmap (line 72) makes the next-steps table the owner of order and triggers. The brief is a second copy,
and this diff updated one copy and not the other.

**Failure scenario:** a 6.0b session follows its brief, finds all four of its listed conditions merged, and starts
6.0b before the mass ledger. Its changes to `grid.py`, `topology.py` and `damage/` then conflict with the ledger's
declared writer. O226 sets this order precisely to avoid that.

**Fix (unverified):** add the mass ledger step (O226) to the brief's start list, or, better under the one-owner rule
(B36), replace the brief's list with a link to the roadmap's 6.0b row.

### N1. NIT: "the step's brief" is named in three places, but nothing tracks writing it

`docs/roadmap.md`, the "Mass ledger" row (brief column "—"); O226's last bullet; the gap's last paragraph.

O226 and the gap both leave the choice of what the total is made of (gas fines or an inert debris pool, Physics B4)
to "the step's brief". No brief exists, and the roadmap row names none and gives no trigger for writing one, unlike
the rows that link a brief. **Failure scenario:** the step starts with no settled destination, and the B4 question is
reopened in a code review. **Fix (unverified):** put "brief to write; settles Physics B4 (O203)" in the row's brief
column.

## Contract table

| Contract (owner) | Producers, before → after | Consumers | What each consumer gets, before → after | Status |
|---|---|---|---|---|
| Gap record `gate` field (`records_layout.md` §4, `scripts/records.py` Field `gate`) | heat gap: "none: …" → test id; new gap: test id | `records_index.gap_block` (renders it) | text → backticked test id; generated file matches (`check_records` empty) | OK |
| | | `test_records.py::test_every_gaps_red_gate_names_its_gap…` | heat gap skipped (not `tests/`) → both gates looked up, not found (JoinedStr) | **B1** |
| | | `test_records.py::test_a_gaps_named_red_gate_is_the_one…` | — → both gates unseen (vacuous pass) | **B1** |
| Gap record `closes_at` (records.py Field) | "unscheduled: …" → "the mass ledger step (phase1/mass-ledger), before 6.0b (O226)" | `gap_block`; no script parses "unscheduled:" (grep) | rendered text only | OK |
| Strict-xfail convention (CLAUDE.md Testing; pyproject `xfail_strict`) | two new gates: `strict=True`, `raises=AssertionError`, reasons name their gap | `test_tooling_config.py::test_red_gates_are_strict…` (config only); `_red_gate_reasons`; `lint_ids._reason_strings` | config passes; the reason readers get nothing | **B1** |
| Hypothesis profile (`tests/_hypothesis_profile.py`, O193) | new `@given` + `@example`, no `@settings` | `conftest.py` → `refuse_unfixed` at collection | collected, not refused; 3 xfailed | OK |
| Shared scenario constants (`tests/test_determinism.py` `SCENE`, `MATERIALS`, `LIMITS`, `IGNITE`) | unchanged | new importer `test_destroyed_mass.py` (`test_laws.py`, `test_tick_digest.py` and `test_exposure.py` already import from it) | import-time loads of data files only, no test functions imported, so nothing is collected twice | OK |
| `tests/_sim.py` helpers (`make`, `record`, `physics_steps`, `world_of`) | unchanged | new caller | used as other tests use them | OK |
| Decision record family (`lint_ids.check_decisions`, `records_layout.md`) | + O226 (world_model log) | `lint_ids`; `records_index` → `decisions/world_model.md`, `generated/decisions_index.md` | ids unique; logs regenerate equal | OK |
| Roadmap next-steps table (roadmap line 72: owner of order and triggers) | + "Mass ledger" row; 6.0b row + prerequisite | `lint_ids.check_roadmap_ids` (OD- rows only), `lint_markers` (phase rows), `check_plan.py` (Open questions section) | no parser reads these rows; checks empty | OK |
| | | `docs/plans/next_steps/6_0b_fuel_objects.md` start condition (prose copy) | its list of four → still four; now stale | **S1** |
| Claims: world_model §2 "mass is never silently deleted", §10 row 8b | unchanged (O226 defers the edit to the step) | readers of §2 | §2 still claims the ledger "is exact from day one"; both gaps now record the divergence with numbers and a step | OK (recorded gap) |
| Claims: other docs citing the heat gap (grep for "removes its heat", "counted at R3", "no red gate") | — | review reports (historical), `states_of_matter` research, lesson 3 | none say the gap is ungated or unscheduled; no doc counts gaps without a gate | OK |
| Gap cross-reference `fires-diverge-across-rigs-mid-burn-so-fire-outcomes-don-t` | cited by the new gap | file exists | — | OK |

Not reviewed (other lenses): whether the bars are right (`REL = 1e-12`), and whether a refused generated strike
(`RuntimeError`) would break the mass gate once it flips (Executor).
