# Executor, delta: the split's fold (7c41961d)

## Status of round 1's findings

| Finding | Status | Reason (read from the tree) |
|---|---|---|
| N1 (NIT), plan line 95 names `grid._new_region` as the refuser | **fixed** | `docs/plans/next_steps/6_0b_fuel_objects.md:97-98` now reads "`regions.new_row` (called by `grid._new_region`) refuses with". `docs/known_gaps/world-text-taint-is-permanent.md:13` and the regenerated `docs/known_gaps.md:613` cite `regions.py`'s `new_row`. Outside `reviews/` and `decisions/`, no doc still names `grid._new_region` or `grid.MAX_REGION_ID` as the owner of the rule. |
| N2 (NIT), no direct test of the pure `new_row` | **fixed** | `tests/test_validation.py::test_new_row_writes_nothing_and_gives_the_next_id` calls `new_row` on a `MappingProxyType`, so any write raises. It checks the returned `RegionEntry(2, …, False)` and that the table is unchanged, and checks `taken` with " CRATE " and with a miss, plus `not full`. Mutation M7 below (id `+2`) turns it red. |

## What I checked

**Setup.** I copied the tree to `executor_copy` and used the fuel-objects venv with `PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=src`. `simcore.core.regions.__file__` resolves inside the copy. I ran no git. After every mutation `diff -r
src ../tree/src` and `diff -r tests ../tree/tests` came back clean, and I deleted my probe files.

**Baseline.** I ran test_ownership, test_imagination, test_scene_v1, test_validation, test_act_validation and
test_frames: 942 passed, 1 skipped, 5 xfailed, 2 failed. Both failures come from the export having no git repository:
`test_every_shipped_body_and_item_file_loads_…` and `test_every_shipped_data_file_is_at_…` call `git ls-files`. On the
four touched files, ruff check, ruff format --check and mypy are all clean.

**Shipped paths.**
- Imagine path: `Simulation.step` → applier → `imagination.judge` now calls `regions.taken`, then `regions.full`.
  - The order is unchanged, and so are the messages and codes: "something called 'x' already exists" with `name_taken`,
    and the cap message with `out_of_range`.
  - The imagined object's naming still goes through `topology.NameRegion` → `name_region` → `_new_region` → `new_row`.
- Scene path: `Scene.build` → `topology.Paint` → `MaterialGrid.paint` → `_new_region` → `new_row`. A duplicate name in a
  scene now refuses through `new_row` with `name_taken`. I probed this with `Scene(...crate, Crate).build`.
- Visible change: the scene message gains the alias suffix, "region 'Crate' already exists (as 'crate')", where it used
  to read "region 'Crate' already exists". Every test and fixture that matches this message uses the substring "already
  exists". No client or wire fixture holds it.

**Removing paint's pre-check: what changed in refusal order.** I probed direct `MaterialGrid.paint` calls on a taken
name. At the base, each of these would have refused `name_taken` first:

| Call on a taken name | Fold's refusal |
|---|---|
| no footprint | `missing_field` ("needs its authored footprint") |
| unknown material | bare `KeyError` from `MaterialTable.__getitem__` |
| name that `REGION_NAME` rejects (`"crate "`) | `bad_name` |
| outside a window | `WindowClosed` |

None of these is reachable on a shipped path:
- `Scene.build` refuses unknown materials before it builds.
- Scene names pass `REGION_NAME` when parsed.
- `Scene.build` passes a footprint exactly when a primitive has a name.
- Imagination's `Paint` requests carry no region.
- `topology.apply` runs only inside a window.

No test depends on the old precedence; the full module set above passes. No state changes before the refusal:
`_require_edit` and the material lookup only read, and `new_row` raises before `self._regions[region] = row` and before
`_set_cells`.

**Mutations.** Each ran against the same test set, minus test_frames. Counts include the two git failures.

| Mutation | Result |
|---|---|
| M1 `regions.full` returns False (commit's claim) | red: `test_ownership::test_a_world_out_of_region_ids_refuses_another_region`, `test_imagination::test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records`. Claim holds. |
| M2 `regions.taken` returns None (commit's claim) | 26 failed: both new tests, the "already exists" cases of `test_the_world_refuses_impossible_objects`, `test_stage_1_reads_no_world_…`, `test_region_names_are_unique`, `test_an_imagined_object_named_like_…` and others. Claim holds. |
| M4 `full` off by one (`>`) | red: the same two cap tests |
| M5 `judge` drops its `full` check | red: `test_a_full_region_table_refuses_the_imagine_…` |
| M6 `judge` drops its `taken` check | red: 9 tests (impossible-objects "already exists", stage-2 test, the six imagined-name cases) |
| M7 `new_row` gives `len+2` | red: the new `test_new_row_…`, `test_each_cell_has_one_owner_…`, `test_a_checkpoint_refuses_documents_whose_budget_differs` |
| M3 `paint` writes the mask's cells before `_new_region` (one extra `_set_cells`) | **green, nothing failed** (only the 2 git failures) |
| M3b `paint` writes material, original_material and integrity, then calls `_new_region` | **green, nothing failed** |

Coverage of the new code: every branch of `taken`, `full` and `new_row` runs, because M1, M2, M4 and M7 each bite. That
includes the clash branch with and without the suffix.

## New findings

### BLOCKER
None.

### SHOULD-FIX

**S1. `tests/test_validation.py::test_a_paint_naming_a_taken_region_is_refused_before_anything_changes` cannot fail on
the property its name states.**

- **The claim.** The fold table and the commit message both say "`_new_region` refuses before any cell or row is
  written, now tested".
- **The defect.** The test catches the refusal outside `constructing(g)`: `pytest.raises(...) as refused,
  constructing(g)`. When the window exits on an exception, `WindowOwner.writing` rolls the cells and the region table
  back. So `material == before` and `region_id == owners` hold whether or not `paint` wrote before refusing. M3 and M3b,
  which make `paint` write cells before it names the region, leave this test green, along with every other test in the
  six modules.
- **What still bites.** The test does catch a lost clash rule (M2) and pins the code and the suffix. Only its ordering
  guarantee is untested.
- **The same blind spot already exists**, with the same pattern, in `test_paint_refuses_a_confusable_name_before_painting`
  and `test_a_later_paint_…_a_refused_paint_changes_nothing`, both pre-existing.
- **Failure scenario.** A later change to `paint` moves `_new_region` after `_set_cells`. This is plausible in 6.0b's
  fuel-object paints, which add fields to the paint. A caller that catches `Refused` inside its window then keeps
  half-painted cells under a region id of 0. The prime candidate is a batch requester that skips one bad request, as a
  future admin edit or a 6.0b object batch might. No test goes red. Today's shipped callers don't catch inside the
  window, so this is not live; it is a guarantee held by luck, not by a check.
- **Why SHOULD-FIX and not BLOCKER.** The test can fail; it fails under M2. Only the ordering half of its name is
  unguarded, and no shipped path is wrong today.
- **Proposed fix (*verified*).** Catch the refusal inside the window and assert the cells there:
  ```python
  with constructing(g):  # caught inside the window, so a rollback can't hide a write made before the refusal
      with pytest.raises(Refused) as refused:
          paint(g, np.broadcast_to(x >= 0.5, g.shape), "steel", region="Crate", footprint=footprint)
      assert refused.value.code is RefusalCode.NAME_TAKEN
      assert (g.material == material).all()
      assert (g.field("region_id") == owners).all()
  assert list(g.regions) == ["crate"]
  ```
  I ran this as a probe test in my copy. It passes at the fold and fails under M3b. I then deleted it. Keep the
  `match=r"… \(as 'crate'\)"` check from the current test alongside it. The fold-table entry for A2 should not say the
  ordering is tested until a test like this lands.

### NIT

**N3. `tests/test_validation.py::test_a_paint_naming_a_taken_region_is_refused_before_anything_changes` largely
duplicates `test_paint_refuses_a_confusable_name_before_painting`.**
- **The overlap.** Both paint "crate", then paint "Crate" with the same footprint, and check that the material is
  unchanged. The new test adds the code, the suffix and region_id, and runs at 0.2 m only; the old one is parametrised
  over `dx_m`.
- **Failure scenario.** Two near-identical tests drift apart, and a future fix like S1 lands in one and not the other.
- **Proposed fix (*unverified*).** Fold the new assertions, with S1's in-window form, into the existing test and drop
  one of the two.

**N4. `grid.py::MaterialGrid.paint`: direct callers' refusal precedence changed silently.**
- **The change.** On a taken name, a direct call now refuses for a missing footprint, a bad name or a closed window, or
  raises a bare `KeyError` for an unknown material, ahead of `name_taken` (table above). The commit message doesn't
  mention it.
- **Impact.** No shipped caller can see it, and no test depends on it. The bare `KeyError` predates the fold for an
  unknown material on a free name; the fold only makes it win over the clash.
- **Proposed fix (*unverified*).** Say it in one sentence in the fold table, or leave it.

## Counts
BLOCKER 0, SHOULD-FIX 1 (S1), NIT 2 (N3, N4). Round 1's N1 and N2 are both **fixed**.
