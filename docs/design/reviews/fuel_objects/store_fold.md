# 6.0b PR (2), the fuel store: round 1 and its fold

Round 1 ran on `c3b4b4f0` (gate `prepush: PASS c3b4b4f0c1ef`, every tier, Python 3.14) with seven readers, each in its
own copy of a `git archive` export without the sealed set: Executor, Architecture, Wire integrity, Physics and
resolution, Trust boundary, Determinism and replay, Performance. Their reports are `store_*.md` beside this file.

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 0 | 3 | 5 |
| Architecture | 2 | 2 | 3 |
| Wire integrity | 0 | 2 | 3 |
| Physics and resolution | 0 | 2 | 4 |
| Trust boundary | 0 | 4 | 1 |
| Determinism and replay | 0 | 3 | 2 |
| Performance | 1 | 3 | 1 |

**Corrections to the round-1 commit's message, first.** Two of its guard proofs were false (E3): deleting the carve
tripwire's air test, or its named-solid test, left it green. "The TYPE_CHECKING workaround in topology.py is gone"
(W5) described an uncommitted state, not the diff. "On every catalogue-backed scene build" (A6, W5, P6, E8, T3) was
false for a scene with no fuel.

## What the author did

Each status is the delta round's to set (O25); until then every row is `open`.

| Finding | What was done | Status |
|---|---|---|
| A1, W1, D3, E1, T1: a v3 scene with fuel passes `inputs.build`, then `Simulation.from_documents` raises TypeError | The owner ruled (c) (2026-12-24, "agreed with your recommendations on both"): #200 stays draft until it holds all of PR (2) (O265), Simulation owning the store, then the raw-4 commit after O275. Meanwhile the strict red gate `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` (`raises=TypeError`) names that commit. `inputs.build` now judges every entry against its recipe (`scene_fuel.requests`) (T1's second half); the clause that followed, "so the header never names a scene the build refuses", was false and is withdrawn (`store_delta_fold.md`, Ad1): `test_a_fuel_entry_its_catalogue_refuses_refuses_the_world` | open |
| A2: no writer declared or enforced for the fuel tables; `fuel_pending` not retired | Deferred to the digest commit, which flips the registry (writers, `fuel_pending` retired, `fields.md`) and makes `FuelDraft` take Topology's token; #200 doesn't leave draft without it (the owner's (c)) | open |
| F1 (BLOCKER), D1: `(*paints, *inserts)` makes every full-grid mask before the first paint | `itertools.chain(paints, inserts)`; `test_each_primitive_is_masked_as_it_is_painted_and_fuel_inserts_last` spies on `Box.mask`, `paint` and `name_object`. Peak traced memory at 400 boxes, 0.1 m: 58 MB (520 MB before) | open |
| D2, E4, A5: nothing holds fuel inserts after every paint | `topology.apply` refuses a cell edit after an insert in one batch (`test_a_cell_edit_after_a_fuel_insert_in_one_batch_is_refused`), and the spy test checks every fuel region's id is above every primitive's | open |
| F2, F3, T2: quadratic overlap checks | `simcore.core.overlap_index`: each solid's box in one integer array; only boxes that, shrunk by half the tolerance, share an interior point go to the exact test. `Tables.solids` holds the store's index (derived, rebuilt when absent). `test_the_index_gives_the_exact_tests_first_overlap` holds it to the exact test by Hypothesis | open |
| F4, F5: count after the window; a full-grid zero mask per fuel object; `grid.regions` rebuilt per insert | `FuelDraft.refuse_past_objects` before the window (`test_entries_past_the_object_limit_are_refused_before_anything_is_painted`); `grid.name_object` names a cell-less region and returns its id. What stays superlinear, with numbers, is B94 | open |
| E2: the padded-count test could not fail | The reader's verified fix: one node under the count refuses the thin rod | open |
| E3: the tripwire's air and named-solid proofs false; unnamed walls unseen | The scan covers every solid primitive; five planted scenes: in a doorway, 0.5 mm short, in an unnamed wall's doorway (hits), air after air, air a later wall paints over, a later solid over an unnamed one (no hit). Renamed `test_no_committed_scene_lays_fuel_in_a_carve`; the gap's `closes_at` follows | open |
| W2, T4: the scene's fuel validators have no gate rows | `scripts/gate_rows_fuel.py`, merged as the bodies' table is: `scene_fuel`, `fuel_geometry` and `fuel` are gate modules, with a direct test naming each gate. Registering them exposed five uncoded ValueErrors (stale rows, density width, arity, a node profile the catalogue bounds); each guards an invariant, not input, so each is now a TypeError | open |
| T3, A6, W5, P6, E8: the ambient cap skipped without fuel | Checked whenever the catalogue is given (`test_a_scene_built_with_the_catalogue_is_built_only_under_the_cap`, both cases) | open |
| A3, W3, P5: the tolerance defined twice | One `OVERLAP_TOLERANCE_UM`, in `fuel_geometry` (where the catalogue can import it without a cycle) | open |
| A4, W4: fire_solid states replaced rules | Status line names O267 and O280; §1.3 names authored primitives (O280); §5.2 says v3 and x, y or z (O267); §7 names `core/world_limits.py`. 5,903 words before and after | open |
| P1: a size under the tolerance overlaps nothing | The catalogue refuses any admitted size, a rod's diameter among them, at or below twice the tolerance (2 mm, the slab limit's value); `test_range_exceeds_limits_any_size_overlap_cannot_see`; fire_solid §1.3: "Admitted sizes exceed 2 mm, so overlap sees containment."; `overlap.py`'s docstring no longer says containment is always overlap | open |
| P2: how a rod node's volume is formed | With the owner as a contract ruling (shells, with a matched cut in §1.2); not folded until it returns | open |
| D4: geometry stored as authored floats | The column holds whole micrometres (`test_two_spellings_of_one_placement_store_the_same_geometry_bytes`) | open |
| T5: `limits.yaml` cites `simcore.core.limits` | It cites `simcore.core.world_limits` | open |
| P3, P4: the last node's size; a rod's end faces | On `checklists.md` "Step 6", for the solid's build (PR (5), 6.1), with the reader's numbers | open |
| A7: the limits and the component order each have two holders | Not changed: the store holds what the catalogue was judged with, and one holder each comes with Simulation owning the store, which builds the store from the catalogue | open |
| E5: a scene cylinder's centre swap survives | `test_a_scene_cylinder_is_judged_at_its_own_centre`, a post where x and y differ | open |
| E7: the default-loadings path untested | NIT, not folded: the path is the variants PR (4) builds, whose tests take it | open |
| E6: two boundary branches in `overlap.py` untested | Not changed: the reader found no input that reaches them; they keep the exact test total over its whole domain | open |
| D5: "105 tick lines" | 105 lines after the header, 74 of them tick digests: corrected in the fold's commit message | open |

## Guards proven by deleting what they guard

Each was broken in the tree, its test watched go red, and the file restored (`cmp`):
- **The tripwire:** dropping the air test, restoring named-only, dropping the solid test, the overlap, the growth,
  walking every primitive, or the walk's recursion: each 1 or 2 red.
- **Construction:** the tuple (1 red), inserts first (4), the order check (1), the count check (1), the cap only with
  fuel (1), raw floats in the geometry column (1).
- **The broad phase:** the full tolerance instead of half (red); no candidate at all (red); the rebuild of
  `Tables.solids` removed (1).
- **The catalogue minimum:** `<` for `<=` (4), the diameter as the radius (29), the call removed (4).
- **`inputs.build`'s entry judgement removed:** 2.
