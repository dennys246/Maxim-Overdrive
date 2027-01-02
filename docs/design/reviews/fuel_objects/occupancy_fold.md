# 6.0b PR (3), occupancy: round 1 fold

Round 1 ran seven lenses on the uncommitted change over b0bea6ac (the diff and the probes are kept in
`_durable/fuel_occupancy/`): Executor, Architecture, Wire integrity, Determinism and replay, Trust boundary,
Bio-faithful integration, and Physics and resolution. No BLOCKER. The reports are `occupancy_<lens>.md` beside this
file. The author folded the findings below into the same uncommitted tree; **every status here is the author's
claim until a reviewer reads it from the tree (O25)**, and the delta round sets them. The owner is away; the commit
waits for their signature, and the items marked *owner* wait for their ruling.

## Corrections the round made to the author's own claims

- **The §3.1 guard wording** (P1, A1). The author recommended "each source's power", and the owner agreed the
  recommendation. In this code a source is a `HeatSource`, so the guard would test `Deposit` alone, and an object's
  loss written into air cells through `temperature` in 6.1 would leave it green. Folded as "every writer of
  `temperature` but heat's conduction puts zero power into `material == AIR_ID` cells"; *owner* confirms.
- **`kindle`** (E1, T3). The author said kindle was exempt and out of the lane, and O299 said "no act reaches an
  object". 5b's `kindle.target` picks every solid region's box, fuel objects' included. Texts corrected; the fix is
  *owner* (`kindle.py` is not in 6.0b's files).

## Findings and what the author did

| Id | Lens | Severity | Site | Author's action |
|---|---|---|---|---|
| Bio SF1 | Bio-faithful | SHOULD-FIX | `bridge.to_maxim_entity` | refuses `object_only_region`, pending the *owner* (the other option widens the entity-name gap); a test |
| Bio SF2 | Bio-faithful | SHOULD-FIX | `RegionInstrument`, `StructureModulator` | both builders refuse through `_refuse_object_only`; a test |
| Bio N1 | Bio-faithful | NIT | `applier._on_region` | checklist "Step 6": a blow felt as contact once a touch row exists |
| Bio N2 | Bio-faithful | NIT | `frames.Observation` | its docstring says `object_only` is never a perceivable |
| Bio N3 | Bio-faithful | NIT | Maxim presence listing | not acted: evidence for OD-C19 (Maxim #1970), for the upstream lane |
| T SF1 | Trust | SHOULD-FIX | `bridge.region_parts` | the object-only return needs a string name; a non-string name reaches the builders' `no_region`; a test |
| T SF2 | Trust | SHOULD-FIX | `fuel.object_holds`, its gate row | squares as products, so a huge coordinate compares False; the row no longer claims an extent check; a test |
| T SF3 | Trust | SHOULD-FIX | `kindle.target` | *owner*; §2's row, O299 point 4, the test docstring and checklist "Step 6" state it |
| T N1 | Trust | NIT | `refusals.CLASSES` | classed (membrane, stage 2), as `no_region`: the builders now produce it |
| T N2 | Trust | NIT | cost per act | see E2 |
| D1 | Determinism | SHOULD-FIX | `object_holds` | squares as products (`fuel_geometry.holds_m`), never `pow`; no test can show a cross-machine difference on one machine |
| D2 | Determinism | NIT | mid-tick reads | checklist "Step 6", triggered by PR (4)'s `imagine` |
| D3 | Determinism | NIT | `Checkpoint.check_fuel` | restore's fuel type checks move here from `Simulation.restore` (checklist's Ar4, in part), then it refuses a frame whose `object_only` is not its fuel store's; a parametrized case |
| W-1 | Wire | SHOULD-FIX | `bridge.region_parts` | as T SF1 |
| W-2 | Wire | SHOULD-FIX | `Checkpoint.check_fuel` | as D3 |
| W-3 | Wire | NIT | `refusals.CLASSES` | as T N1 |
| W-4 | Wire | NIT | bridge builders | as Bio SF2; the mid-run trigger is D2's line |
| P1 | Physics | SHOULD-FIX | `fire_solid.md` §3.1 | see Corrections |
| P2 | Physics | SHOULD-FIX | O299 point 3 | the record states the real scope (a target owns its whole box first); *owner* weighs it |
| P3 | Physics | NIT | `object_holds` | as D1 |
| P4 | Physics | NIT | the ambient gap | states its inputs: 2.3 + 2.2 kW/m² at MaCFP's h, and 3.98 kW/m² at tile 6a's h_c = 10 and ε = 0.9 |
| P5 | Physics | NIT | the ambient gap | its gate line names it a validation gap; the record's `kind` stays `physics`, the only fitting value RL6 allows |
| A1 | Architecture | SHOULD-FIX | §3.1 | as P1 |
| A2 | Architecture | SHOULD-FIX | O299 record | names where each point lives (`holds_m`, `object_holds`, `_on_region`) |
| A3 | Architecture | NIT | O299 point 7 | corrected: no row means the region owns by its footprint box |
| A4 | Architecture | NIT | the ambient gap | not folded: §3.1 asks for the gap "with its costs", and a gap owns its numbers; the reviewer rules |
| A5 | Architecture | NIT | `object_holds` | the shape test is `fuel_geometry.holds_m`, pure; the store keeps the lookup |
| A6 | Architecture | NIT | `refusals.CLASSES` | as T N1 |
| A7 | Architecture | NIT | `Checkpoint.check_fuel` | as D3 |
| A8 | Architecture | NIT | `simulation.py` | one builder, `_frame`; with restore's fuel checks moved out, the module is 495 of its 500 lines |
| A9 | Architecture | NIT | bridge builders | as Bio SF2 |
| A10 | Architecture | NIT | `Frame.reading` | refuses before it builds the mask |
| A11 | Architecture | NIT | `object_holds` | as D1 |
| E1 | Executor | SHOULD-FIX | `kindle.target` | as T SF3 |
| E2 | Executor | SHOULD-FIX | `applier._on_region` | the box first, then the rows: an object's shape lies in its box |
| E3 | Executor | NIT | `bridge.region_parts` | as T SF1 |
| E4 | Executor | NIT | the surface test | a dowel of binary-exact radius pins the curved side; `<` for `<=` now goes red |
| E5 | Executor | NIT | mid-tick reads | as D2 |

## Proofs run by the author after the fold

Each new guard was broken alone and its test went red, the file restored after: the curved side's `<=` as `<`, the
squares as `**` (red through the overflow case; a rounding difference can't be shown on one machine), the builders'
refusal removed, the entity's refusal removed, the checkpoint's check removed, and `region_parts`' string check
removed. A first fold put the frame check in `Checkpoint.check`, before restore's type checks: the full suite
failed ten restore tests with an `AttributeError` on a forged store, and it moved to `check_fuel`. The round-1 plants (no stage-2 refusal, no reading refusal, `region_parts` building parts, ownership by box,
`object_only` empty, an added quantity) stay red.

## Delta round and its fold

Four readers ran on the folded tree (`occupancy_delta_<lens>.md`): Wire integrity; Physics and resolution;
Architecture, which also ruled on Bio-faithful; and Executor, which also ruled on Trust and Determinism. No BLOCKER.
**The round-1 statuses are theirs, read from those reports**: every round-1 finding is fixed except these.
- P1 and A4 are open; the fold below acts on both.
- Bio N3 is open; a checklist line now tracks it.
- E1 and T SF3 are deferred to the *owner*.
- E5 and D2 are deferred to PR (4).
- W-4 is half deferred.

The coordinator's stop rule is one round and one delta, so no second delta runs. **Every action below is the author's
claim**, unread by a reviewer; the owner reads it on return.

| Id | Severity | Site | Author's action |
|---|---|---|---|
| DW-1 | SHOULD-FIX | `Checkpoint.check_fuel` | the comparison moved to `Simulation._adopt`, after the member digests and before the cells are adopted, as an invariant of any first frame; `check_fuel` keeps the type checks. A forged `region_id` now gives "does not match its digests" (a case in `test_a_restore_refuses_a_fuel_store_its_digests_do_not_hold`) |
| DW-2, S1, SF-1 | SHOULD-FIX | `check_fuel`'s docstring | the false claim is removed. Its case, a raised publication after a mid-run insertion, exists only once PR (4) inserts fuel mid-tick, so it joins checklist "Mid-tick fuel", with W-4 |
| DW-3, S2, NIT-2 | SHOULD-FIX | `fire_solid.md` §2 | the lead and the bridge row say the builders and `to_maxim_entity` refuse, the latter pending the *owner*; the checklist line "No entity for an object-only region" |
| DW-4 | NIT | `region_parts` | not acted: its return serves a direct caller; whether it refuses is the *owner*'s SF1 ruling |
| P1, D-S1, D-N1, N2 | open, SHOULD-FIX, NITs | §3.1's guard, §6's row | stated per term of heat within a step. Conduction is bounded by its zero sum over the grid; the fallback is for a source that is no object's. It is marked pending the *owner*, and §6's row now matches |
| A4, N1 | open, NIT | §3.1 and the gap | the gap owns the costs and §3.1 links to it. `fire_solid.md` goes from 5,901 to 5,891 words by both `wc -w` and `records.words` |
| D-N2 | NIT | `holds_m`, O299 (8) | the claim is reworded: a flat face is exact against the float nearest each µm bound |
| D-N3 | NIT | the gap | 4.5 kW/m² is at h = 13 and ε ≈ 0.9 (4.9 at h = 15); tile 6a's values are marked "from memory" |
| N3 | NIT | `Checkpoint.check` | its docstring names `check_fuel` and `_adopt` |
| N4 | NIT | the bridge's gate rows | each builder's refusal test moved into the file its row names (`test_validation.py`, `test_frames.py`, `test_act_validation.py`), with the fixture in `tests/_fuel.py` |
| N5 | NIT | `bridge.py` | one `isinstance` site, `_object_only`, under `_refuse_object_only` and `region_parts` |
| NIT-1 | NIT | the checklist | the owner's kindle ruling comes before fuel first ships, and kindle's line names that trigger |

**Proofs run by the author after this fold.**
- With `_adopt`'s comparison deleted, the `object-only` case went red.
- Each of the three builder refusals, planted away, turned its moved test red. The file was restored after each plant.

## Delta round 2 and its fold

The owner asked for a second delta in the session on 2027-01-01, past the coordinator's one-round, one-delta stop
rule. The same four readers ran on the fold-only diff (`occupancy_delta2_<lens>.md`). No BLOCKER.

**Their statuses of the delta-1 findings, read from the tree:**
- **Fixed:** DW-1, the region_id forge test, NIT-1, N5, D-N2, N4, A4 (the costs half), N1, S1, S2, N3, §2's kindle
  wording, D-S1 (as wording), D-N1, D-N3 and N2 (as wording, pending the *owner*).
- **Fixed where the contract is stated, with stale copies elsewhere:** DW-3 (the copies are SF-1 and DW2-5 below).
- **Deferred:** DW-2 and W-4 to PR (4); DW-4 to the *owner*'s SF1 ruling.
- **Open:** P1 (D2-S1 below) and Bio N3.

**Corrections to the author's delta-1 fold table:**
- **DW-4:** its reason ("serves a direct caller") was wrong. `region_parts`' only caller in `src/` is
  `to_maxim_entity`, which refuses first; the direct callers are tests.
- **A4's counts:** "5,901 to 5,891" was measured from the base to the fold, not from the pre-fold tree to the fold.
  The pre-fold tree had 5,897 words.
- **The `_adopt` move:** it also switched the region map the check uses from the checkpoint's to the frame's own,
  which nothing checked. The delta-1 table didn't say so (S-1 below).

**Every action below is the author's claim**, unread by a reviewer.

| Id | Lens | Severity | Author's action |
|---|---|---|---|
| S-1, DW2-3, Arch N-2 | Executor, Wire, Architecture | SHOULD-FIX, NITs | new `frames.check_first`: each region the frame names is the grid's, with the grid's id; called in `_adopt` before the object-only comparison. The forge that swaps ids with names is refused (a test case) |
| DW2-1 | Wire | SHOULD-FIX | a test that a frame dropping an object-only name is refused, in either direction |
| DW2-4 | Wire | NIT | `check_first` refuses an `object_only` that isn't a frozenset (TypeError); a test case |
| DW2-2, Arch N-5 | Wire, Architecture | SHOULD-FIX, NIT | §2's lead restores the `kindle` exception, marked pending; the bridge row and kindle's row are marked pending the *owner* |
| SF-1, DW2-5 | Architecture, Wire | SHOULD-FIX, NIT | `subcell_solids.md`'s three copies (the old guard's name, §7.3's refusal list, the refusal-code row) now point at `fire_solid.md` §2 and §3.1; it goes from 5,990 to 5,979 words |
| D2-S1, D2-S2, Arch N-4 | Physics, Architecture | SHOULD-FIX, NIT | §3.1's guard is stated for every law: conduction is checked to sum to zero, the fallback is for a source an act made, and contact writes solid cells only. It stays pending the *owner*. §6's row matches, and the checklist adds a planted failure through a second law plus a scan of `HeatSource`'s producers |
| D2-N1 | Physics | NIT | the gap marks 4.9 at h = 15 and ε ≈ 0.9 as derived, not stated in the source |
| Exec N-1, Arch N-1 | Executor, Architecture | NIT | checklist "Mid-tick fuel" says when restore accepts and when it refuses a frame left by a raised publication |
| DW2-6 | Wire | NIT | the `region_parts` test moved to the file its gate row names; its docstring states DW-4 |
| Arch N-6 | Architecture | NIT | `tests/_fuel.rod()` returns a fresh dict each call |
| Arch N-3, Exec N-2 | Architecture, Executor | NITs | none: `simulation.py` is at 498 of 500 lines; the fixture has no import cycle |
| Bio N3 | Architecture | NIT, open | still open: OD-C19's row in `docs/roadmap.md` is outside this PR's files until the coordinator says otherwise |

`fire_solid.md` is at 5,901 words by both counts, equal to its base.

**Proofs run by the author after this fold.** Each new guard was broken on its own, and the file was restored after
each break:
- with no region-map check, the swapped-ids case went red;
- with no frozenset check, the set case went red;
- with a one-sided (subset) comparison, the dropped-name case went red.

A path-argument mypy run left a stale cache that reported three false errors in the untouched `tests/_cells.py`. A
fresh cache was clean, so the worktree's `.mypy_cache` was cleared.

## The owner's rulings, delta round 3 and its fold

The owner ruled on four points (2027-01-01, relayed by the coordinating session): §3.1's guard wording, kindle's
option (a), `to_maxim_entity` refusing, and O299 point 3's scope. O299's ten points and point 8 stay pending. The
fold's kindle change reached `body/held.py`, `target`'s only caller, by one parameter. DW-4 was settled on the
*author*'s reading of the entity ruling: `region_parts` refuses through its builders. The coordinator puts both before
the owner. Bio N3 was folded into OD-C19's row on the coordinator's word. One reader (Executor and Architecture)
reviewed the fold: `occupancy_delta3_rulings.md`, no BLOCKER; every action below is the *author*'s claim.

| Id | Severity | Author's action |
|---|---|---|
| SF1 | SHOULD-FIX | the checklist's "Mid-tick fuel" names `_body_act`'s kindle exclusion among the committed-store readers |
| SF2 | SHOULD-FIX | §2's kindle row reads "none" under "Today" again (396ae10 had no kindle); the ruling is in the 6.0–6.1 column |
| SF3 | SHOULD-FIX | the checklist says the owner ruled the guard's core; its four bounds are marked the reviews', for the owner to confirm |
| NIT 1 | NIT | the test pins that a kindle aimed into the rod lights the wall behind it; whether it should goes to the owner |
| NIT 2 | NIT | not acted: the object-only set is computed for every v1 act, at negligible cost |

## The owner's second rulings, delta round 4 and its fold

The owner ruled again (2027-01-01, relayed): "agreed with your recommendations overall" (O299's ten points, floats for
point 8, the guard's four bounds) and "agreed, refuse for now and find out what 6.1 does" (a kindle point inside a fuel
object is refused until 6.1b). The author chose `object_only_region`, field `point_mm`, in `held._target` before the
candidate search. One reader reviewed it: `occupancy_delta4_refuse.md`, no BLOCKER; every action below is the
*author*'s claim.

| Id | Severity | Author's action |
|---|---|---|
| SF1 | SHOULD-FIX | the *author*'s test had sidestepped it. A kindle's whole-mm point is now judged by `fuel_geometry.holds_um`, exact in integers (`fuel.object_shape` feeds both it and `object_holds`); the test kindles exactly on the rod's side, twice, and `holds_um` has its own test. Put back to the float test, the two rim cases go red; with `<` for `<=`, three go red |
| NIT 1 | NIT | a `TEMPORARY(phase1/torch-pilot)` marker on the refusal, and `kindle.py`'s marker names it, so 6.1b's removal is linted |
| NIT 2 | NIT | the test also holds the restrike ready ticks unchanged; a spent charge stays unobservable while the torch has no consumable |

## Delta round 5, the owner's docs rulings and the fold

One reader (Executor, Trust) reviewed SF1's fold: `occupancy_delta5_holds.md`, no BLOCKER. It set delta 4's SF1,
NIT 1 and NIT 2 to **fixed**. Its own findings, with the *author*'s actions:

| Id | Severity | Author's action |
|---|---|---|
| SF1 | SHOULD-FIX | the reader's assertions: a rod's end face, an x-axis cylinder at negative coordinates, a y-axis one; a strict span and an axis fixed at z now go red |
| NIT 1 | NIT | `fuel.object_shapes` builds the object-only names and their shapes in one pass, so `_target` has no unreachable None |

The owner's docs rulings ("agreed with your recommendations on both"): a Known gap, no spread between objects in
Phase 1; §3.3 and hot-gas preheating are 6.2's (`fire_model.md` §10.2), which `subcell_solids.md` §5.2 now links to.
