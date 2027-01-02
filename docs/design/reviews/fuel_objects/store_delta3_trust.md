# Trust boundary, delta round 3: 6.0b PR (2)'s fold (567557d6)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| T1 (crash half, round 1) | deferred (owner's ruling (c), 2026-12-24; trigger: the commit in which `Simulation` owns the fuel store), confirmed | `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is still `xfail(strict=True, raises=TypeError)` with the same reason; it xfails in my copy. No new refusal code: the `RefusalCode` enum is unchanged by this fold |
| Fd1 (Performance's; touches my lens) | deferred (author's, on the owner's ruling), confirmed | `docs/standards_backlog/B94-*.md` is byte-identical to delta 2's, with its numbers and its trigger (the first scene or `imagine` batch from outside the repository). Scenes are still repository-only |
| Te1 (NIT): `_seen_by_overlap` cites B95 | fixed | The docstring reads "The two-cell rule at read is B67." B67's body names the floor (`scene_fuel.check_entries`) back. Same fix closes Pe3, Fe1, Ae3 (first half), We1, Ee3 |
| Ae1 (Architecture's SHOULD-FIX; touches my lens: a refusal code) | fixed | `_seen_by_overlap` raises `RefusalCode.OUT_OF_RANGE, field="primitives"`. subcell_solids §11.3's table gives `out_of_range` for "a part under the minimum thickness" and "a zero volume", and its last bullet says `too_small` will be produced by nothing after S1, recoding only the producers it names. Before this fold the floor would have been a fourth, unnamed producer. `refusals.CLASSES[OUT_OF_RANGE]` already includes `load` (`_c(_V, _2, _L)`), so the class table and `docs/generated/refusals.md` need no change, and no code was added or renamed (append-only holds). fire_solid §5.3 says scene codes are shared with §11.3 ("range" among them). Mutation below: `too_small` back, 6 failed |
| Ed5 (a) (Executor's), from the trust side | fixed, still | Only the code changed. 100% branch coverage of `simcore.core.scene_fuel` under the modules I ran. Every rejection path still asserts code and field. The new `test_a_cylinder_is_judged_on_its_diameter_in_whole_micrometres` refuses a 1.0004 mm radius (rounds to 1000 µm, a 2000 µm diameter) and reads 1.001 mm |
| Ee1 (Executor's NIT; touches my lens: what is judged at read) | fixed | `inputs.build`'s comment now says `Scene.from_dict` judges the extent and the overlap with solid primitives, and construction judges fuel against fuel and the store's limits. That matches `check_entries`: `OUTSIDE_EXTENT` and `SPACE_TAKEN` are raised at read. The test docstring says the same |
| Ae3, We2 (NITs; the withdrawn header clause in `store_fold.md`) | fixed | The A1/W1/D3/E1/T1 row now calls the clause false and withdrawn, and points to Ad1. `inputs.py`'s remaining sentence grounds the claim in `recorder.header_of` taking a built `Simulation`, which delta 2 traced as true. It is not the withdrawn causal claim |

## What I checked

- `simcore.__file__` resolves inside my copy. I ran `tests/test_scene_fuel.py`, `test_inputs.py`, `test_overlap.py`, `test_refusals.py`, `test_lint_gates.py` and `test_scene_v1.py`: **291 passed, 3 xfailed**. `simcore.core.scene_fuel` is at **100% branch** coverage (88 statements, 26 branches).
- **The code change against its owners:**
  - subcell_solids §11.3: the table row and the "`too_small` is produced by nothing" bullet.
  - `refusals.py`: the enum, the `CLASSES` row for `out_of_range` (with stage `load`) and `too_small`'s row.
  - fire_solid §5.3.
  - The remaining `too_small` producers are `scene._check_volume` and `imagination.py:247`. These are exactly the producers §11.3 names for recoding at S1, so the fold leaves that plan intact.
- **Other `out_of_range` refusals at scene read:** an inverted box and an inverted cylinder `z_m` (`scene.py:92`, `:143`), and an extent off the lattice (`field="extent_m"`). The floor's `field="primitives"` and its message tell it apart, and it is a load-stage refusal: no reply and nothing logged.
- **Mutation** (restored; `diff -r` of `src`, `tests` and `scripts` against `<scratchpad>/review_delta3/tree` is clean): with `OUT_OF_RANGE` changed back to `TOO_SMALL` in `_seen_by_overlap`, **6 failed** (5 thin shapes and the 0.4 mm slat). That matches the commit's claim. `test_refusals.py` stays green either way, as it should: both codes have built producers.
- **Stale references:** I grepped `src scripts tests docs data content` for `too_small` beside the floor. B67's record and its generated index now say `out_of_range`. Nothing else ties `too_small` to the 2 mm floor. The remaining mentions are the S1 plan, the spike's history and `_check_volume`'s test.
- **The D tag cut:** fire_solid is 5,903 words (`len(text.split())`) in both my copy and the tree. §1.3's "on its geometry, never its box" keeps the rule (geometry in µm, never the box footprint), so no trust rule is lost.
- I read the diff's six code and test files and the doc edits in `inputs.py`, `scene_fuel.py`, B67, `checklists.md` and `store_fold.md`. The rest of the 18 files are the seven delta-2 reports, which I read as data.

## New findings

None.

## Not findings

- **Until S1, a zero-volume primitive is `too_small` but a 1 µm-thin one is `out_of_range`.** The two codes diverge only until S1. That is §11.3's own schedule, which recodes `_check_volume` to `out_of_range` at S1. Recoding it here would move a replay break ahead of S1, which §11.3 records at S1.
- **`out_of_range` is a "spec fault" in §11.3, the class a generator may be fed.** The floor holds scenes only, which are repository-authored and fed to no generator. When B67 extends the check to imagined primitives, the spec-fault class is the right one: a thin part is the spec's fault, not the world's.
- **The `inputs.py` comment keeps "so it never names a scene the build refuses".** Here it rests on `recorder.header_of` taking a built `Simulation`. That is the true claim delta 2 accepted, not the withdrawn one, which rested on `inputs.build`'s judgement.
