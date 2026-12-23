# Architecture delta review: step 5b PR (3a), the fold 5bbb6b2c..a581d600

## What I read and ran

Read: the brief, `commit.txt`, all of `fold.diff` (src, scripts, pyproject, tests touched by the fold, every docs hunk),
my round-1 report and `fold.md`, O263, O266, the burial and crate-lag gaps, the checklists hunk. At a581d600 in
full: `core/body/needs/run.py`, the touched parts of `needs/registry.py`, `imagination.py`, `walk.py`, `fields.py`,
`tests/_needs.py`, `tests/test_need_laws.py`. I also read `sim_core.md` §6's unit-vocabulary rule.

Ran in `work-architecture/` (I checked that `simcore.__file__` is the copy; venv read-only; PYTHONDONTWRITEBYTECODE=1):
- Word counts (`wc -w`, the same as `len(split())`). I rebuilt the pre-fold text by reverse-applying the fold's
  hunks for the four design docs in `_base/`. bodies.md 5365 before the fold, 5368 after; main is 5368 (my round-1 N5).
  boundaries 10642 to 10641, sem_stimuli 5875 to 5874, tile_and_client 5221 to 5220. **Every doc is at or under
  main.** The commit message's counts are right.
- `_probe/probe_joiner_order.py`: two needs at one tick's cadence. `alpha` sets its store to 7, and `beta` reads
  `alpha.level`. Actor 1 joined this tick (in the draft, not in held). I ran the laws in name order, then reversed.
  Result: `beta` sees **7.0** in name order and **10.0** (the value the join set) reversed (new finding S1).
- `registry.fields` units against `fields.UNITS`: `probe.period.ticks` has unit `ticks`, and `ticks` is not in
  `fields.UNITS` (new finding S2).
- `spikes/specgen/burn.check_engine()` returns `c6d4f10` (N4).
- pytest `tests/test_need_laws.py tests/test_need_run.py tests/test_fields.py`: 74 passed. That test_fields passes
  is part of S2.
- No plants. The probes stay in my work dir.

## Status of round-1 Architecture findings

| Id | Status | Reason (read from the tree) |
|---|---|---|
| A1 joiner on a due tick crashes | fixed | The crash is gone: `run.py::NeedLaw.step` reads a joiner from the draft. The ticks it lived are counted in `<need>.period.ticks`, and §4.1 states the rule (O263 R1). The fix leaves one hole in the contract's order claim, filed as new finding S1 |
| A2 store laws declare no reads | deferred, accepted | The reason holds: `lanes.check_rows` checks rows against `fields.FIELDS`, so no row can read a `body_points` field yet. The trigger, "the first stimulus row that reads a `body_points` field", is in `checklists.md`, 5b |
| A3 O261 R1 stated only in its record | fixed | §8.2 now says "as its only writer (O261 R1)" and names R4 and R5, so `_one_writer_each`'s §8.2 citation is now true |
| A4 R6 declares a writer that writes nothing | fixed | O263 R2 removes `held_type`/`held_charged` from `FIELDS` and from `fields.md`. `held_rows.py` is deleted, and grep finds no other caller of `pays`. The `APPLIER` comment now names only a join and a leave. The `STORE`-as-writer point in A4's third bullet is untouched, but the field is cited to O195/§7.1, so I accept |
| N1 solid cells computed twice | fixed | `Judged.cells` is the one union, made by `_occupies`; `requests` and `solid_cells` both read it, so the copy of the rule that could drift is gone |
| N2 `NeedRegistry` mutable and shared | deferred, accepted | Trigger: save v1, which is in `checklists.md` |
| N3 docstring vs code on coupling reads | fixed | The docstring now says "reads anything but a store" |
| N4 spike builds no Simulation | fixed | Run: `check_engine()` returns |
| N5 §5.2 cut not named | fixed | `fold.md` and the commit name the cut as a restatement of tile §3.3 |

## New findings

### S1 SHOULD-FIX: a joiner's reads of other needs' fields depend on need order, which breaks §4.1 as the fold rewrote it
`src/simcore/core/body/needs/run.py::NeedLaw.step` (`before = held if actor in found else store`) and
`::_step_body` (`reads = {r: (held if r in self.others else store) ...}`); `docs/design/sem_stimuli.md` §4.1.

§4.1 now says need laws read "other needs' fields and plant inputs at tick start (a joiner's: at its join), so order
changes nothing". For a joiner, `before` is the live draft. On a due tick, every need that sorts earlier by name has
already stepped the joiner's stores in that draft. So a later need reads the earlier need's *post-step* value, not
the value the join set. A body that was already present reads `held`, which is correct. I ran the scenario
(`probe_joiner_order.py`): in name order `beta` sees `alpha.level` = 7.0, and reversed it sees 10.0, the join's value.
The shipped tuple's order is fixed, so replay stays deterministic. But the contract's order claim is false for joiners,
and a joiner is treated unlike a body that was already present: a renamed need changes a joiner's first step.
Plant inputs are not affected, because couplings run after every need.

The fold's tests can't see this. `test_a_need_reads_another_need_s_store_as_the_tick_found_it_whatever_the_order`
covers only a present body. `test_a_plant_input_is_read_..._a_joiner_s_as_its_join_set_it` covers only plant inputs.

Not reachable today: no `data/needs/` ships, and no shipped need reads another need. It becomes reachable at 3b's
first need that reads another need. It is in scope because the fold's §4.1 text and O263 R1 claim the rule holds.

Root fix (*unverified*): give step 3 one "found" view that includes each joiner's rows as step 1 left them. For
example, take `held` as a read-only copy of the draft after records are applied and before step 3, instead of
branching per actor in each law. That is round 1's A1 option. It also removes the `found` set. Test: the probe above
as a test, both orders equal, for a joiner.

### S2 SHOULD-FIX: `<need>.period.ticks` registers a unit outside the one closed vocabulary, and no gate checks the assembled registry
`src/simcore/core/body/needs/registry.py::_need_fields` (`spec(PERIOD, "ticks", ...)`); `fields.UNITS`;
`tests/test_fields.py` line 21.

`sim_core.md` §6 (O176) says `fields.UNITS` "holds every unit any module carries". `ticks` is not in it: I ran
`'ticks' in fields.UNITS` and got False. Every registered need now brings one field with this unit, which is saved,
digested and appears in the header's registry digest. Failure scenario: a reader that resolves units through the
vocabulary rejects the field. `converters.unit` refuses any unit not in `UNITS` with `UNKNOWN_KIND`, so a save
loader or the 3b warmth field list that converts by unit fails on the first need. Meanwhile the gate stays green,
because `test_fields` checks only the engine's `FIELDS`, not the tuple `Simulation` assembles from the
`NeedRegistry`. The probe registry carries `ticks` and the tests pass.

Fix (*unverified*): add `ticks` to `fields.UNITS` (it is a count, like `nodes`, which is already listed), or carry
the field in seconds. Extend the unit check to the assembled registry, either at `NeedRegistry` construction or in
`test_fields` over a probe registry.

### N1 NIT: the tile word cuts dropped provenance tags and one stated number
`docs/design/tile_and_client.md` §2.2/§2.3/§6.3 hunks. To make the budget, the fold deleted three "(derived)" tags
("36 B per actor", "8.3 mm/s") and "1.0% slow (derived)" on the diagonal step. The 1.0% figure was the only place
the tree stated that a diagonal walker moves slower than an axis walker; grep finds it nowhere else. The text that
remains is not wrong, and no rule was lost: the "8.3 mm/s" line still ends with "(derived, CO₂ assumed)". But the
tag tells a reader which numbers are cited and which are derived, so better cuts were available. The sem_stimuli cut
("adds no loss") is covered by the sentence that follows it ("the only loss is §4.3's"), and boundaries' "(next
bullet)" is pure navigation. Both are fine.

### N2 NIT: the joiner rule is cited in two places with different scope
`NeedLaw.step`'s comment says the joiner's rows "as its join set them, are what the tick found for it". That is
true only for its own rows and plant inputs (S1). O263 R1 says "a joiner's own rows". §4.1 says it about other needs'
fields too. Once S1 is fixed, make the comment and §4.1 match. §4.1 is the owner.

### Checked, no finding
O263's owner section is §4.1, which states R1. R2–R4 land in the checklists, the gap file and `fields.py`. O266's
owner section is tile §2.3, which states footfalls and legs, and its 2 mm minimum points to `bodies.md` §3.2, the one
owner of that number. `spec.MIN_STEP_MM` refuses at load, and `walk.footfalls` raises rather than loops; that is an
engine error, not a band-aid, and no `except ValueError` in `core` catches it. The three numpy names added to
`_imports.py` are commented. The gate rows for `NeedRegistry` and `initial_values` are present. `pyproject.toml`'s
contracts drop only `held_rows`.
