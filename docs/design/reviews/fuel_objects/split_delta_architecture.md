# Architecture, delta: the split's fold (7c41961d)

## Status of round 1's findings

| Finding | Status | Reason (and trigger for deferred) |
|---|---|---|
| A1 (SF): O264/O265 overrule the landing order, but the roadmap, `fire_solid.md` §0 and the plan still state the old gate | **fixed** | `fire_solid.md`'s status line reads "O215–O220, O264, O265 amend it". §0 item 2 reads "6.0b runs beside 5b's PR (3) (O264)". The roadmap's 6.0b row drops "after 5b's code" and names "six stacked PRs (O265), beside 5b's PR (3) (O264)". The plan's gate paragraph now ends "O264 overrules this gate for 5b's PRs (3) and (4), and O265 cuts the step into six stacked PRs". Its old line 17 now says 5b's answers reach the tree only as PRs (3) and (4) merge, and that the session must edit no section they move until then. That ends both failure scenarios: the session stopping at the gate, and the session trusting that the answers are already in the tree. The wording agrees with O264's record ("before 5b's code has all merged"; PRs (3) and (4) open). One leftover stale quote in the plan, which the fold itself made stale, is new finding N1 below. |
| A2 (SF): the name-clash and cap rules had copies in `paint` and `judge` | **fixed** | `regions.taken` (the `entity_key` clash) and `regions.full` (the cap) are now the only places the predicates live. `new_row` composes them. `imagination.judge` calls both and keeps its own `SpecRejected` wording and codes (`NAME_TAKEN`, `OUT_OF_RANGE`). `MaterialGrid.paint`'s copy is deleted, and `entity_key` is no longer imported in `grid.py` or `imagination.py`. A grep of `src/` for `entity_key(` and `MAX_REGION_ID` finds no other copy of the region-table rule. The remaining `entity_key` uses do other jobs: `scene.py:368` dedupes names inside one document, and `fuel_fields`, `schema` and `bridge` match names. I proved the guards by mutating my copy (below): both predicates are now guarded through every site that reads them. `paint` still refuses before any cell or row is written, because `_new_region` runs before `_set_cells`. One ordering change: `_require_edit` and the material lookup now come before the clash check. That is harmless, because each is itself a refusal and writes nothing. |
| A3 (NIT): stale citations of the moved id rule | **fixed** | `docs/known_gaps/world-text-taint-is-permanent.md` cites `src/simcore/core/regions.py`, `new_row`. The generated `docs/known_gaps.md` carries the same text with a new sha header. Plan item 6 now reads "`regions.new_row` (called by `grid._new_region`)", which matches the code. |
| A4 (NIT): `Region`'s docstring cites the superseded `world_v2.md` §2.4 | **fixed** | It now cites `world_model.md` §5's one accessor. I read `world_model.md` §5 ("Ownership: one owner per cell…"), and its second bullet says cells are "`region_id == id`, reached through one accessor". The citation is true. |
| A5 (NIT): a table stamped "read at 396ae10" named `regions.Region.solid` | **fixed** | The row is back to `grid.Region.solid`, which is true at its stamp. That is the first of my two proposed options. |

## What I checked

- **The whole fold diff** (16 files): the source changes (`regions.py`, `grid.py`, `imagination.py`), the test additions,
  the doc and record edits, and the commit message's claims against the tree.
- **Word budget:** I rebuilt the pre-fold `fire_solid.md` by reverse-applying the diff's hunk in my copy. `wc -w` gives
  **5,903 before and 5,903 after**, as the commit claims, so the existing design doc did not grow. The fold paid for the
  longer status line by deleting the "**The order:**" lead-in in §0, which held no content.
- **Decision records O264 and O265:** read in `docs/design/decisions/fire_model/`. Both name `fire_solid.md` §0 as their
  owner section. §0 now states O264's term. O265's cut is named on the status line, the roadmap row and the plan rather
  than in §0's prose. I accept that: the record is the ruling, and §0 holds only the order. Not a finding.
- **Layering and owners:** `regions.py`'s module docstring and CLAUDE.md line 81 ("the one rule for a region's name,
  and the next …") are now honest about the code, as they were not at 42f6e0a0. `new_row`'s docstring describes the
  stage-2 pre-check honestly ("stage 2 asks `taken` and `full` before the window, so the two refuse by one rule").
  `judge` doing its own pre-window checks is the right layer: stage 2 must refuse before Topology would refuse inside
  the window (E2/T1). Calling the shared predicates now means the two can't drift. No import contract changed.
- **Runs in my copy** (`simcore.__file__` = `.../architecture_copy/src/simcore/__init__.py`):
  - `pytest` on `test_validation`, `test_imagination`, `test_ownership`, `test_scene_v1` and `test_tick_digest`: 715
    passed, 2 xfailed, 2 failed. The 2 failures are `git ls-files` calls (`test_every_shipped_body_and_item_file_loads…`
    and `test_every_shipped_data_file_is_at…`), which are export artefacts.
  - `mypy` on `regions.py`, `grid.py`, `imagination.py` and `tests/test_validation.py`: clean.
  - `lint-imports`: 13 kept, 0 broken.
  - `ruff check src/simcore/core tests/test_validation.py`: clean.
- **Guard proofs, rerun myself:**
  - `regions.full` → `return False`: `test_ownership::test_a_world_out_of_region_ids_refuses_another_region` and
    `test_imagination::test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` go red, plus the
    2 git failures. This matches the commit's claim.
  - `regions.taken` → `return None`: 21 tests go red beyond the 2 git failures. They include both new tests,
    `test_paint_refuses_a_confusable_name_before_painting`, the imagination "already exists" cases and
    `test_stage_1_reads_no_world_and_stage_2_judges_against_the_world_now`. This matches the commit's claim, and more.
  - `regions.py` restored and diffed identical to the export afterwards.
- **Process note:** while rebuilding the pre-fold `fire_solid.md`, I briefly copied a file to `/tmp/fs_after.md`,
  outside my copy, against the brief's rule. I deleted it at once. It held only export content and nothing read it.

## New findings

### BLOCKER

None.

### SHOULD-FIX

None.

### NIT

**N1. `docs/plans/next_steps/6_0b_fuel_objects.md::intro` (gate paragraph, line 8) still quotes §0 as saying "6.0b
lands after step 5b". The fold removed that text from §0.**
- **Defect:** the gate paragraph reads "(§0: "6.0b lands after step 5b"; item 3 …)". After this fold, §0 item 2 reads
  "6.0b runs beside 5b's PR (3) (O264)". The plan therefore quotes a sentence its cited section no longer holds. The
  bolded gate ("Start when step 5b's code … has merged") also still stands as written, with the O264 override appended
  two sentences later rather than folded into it.
- **Failure scenario:** a 6.0b PR (2) reviewer checks the gate against §0, as the parenthesis invites. They find §0 and
  the quote disagree, and have to work out from O264 which one rules. A session that reads only the bold sentence is
  held to the old gate, the same confusion A1 named, now on a smaller surface.
- **Proposed fix (*unverified*):** change the parenthesis to "(§0: "6.0b runs beside 5b's PR (3)" (O264); item 3 …)".
  In the bold gate, replace "step 5b's code" with "5b's PRs (1) and (2)", and drop the appended "O264 overrules this
  gate…" sentence, which is then redundant. The plan is not a design doc, so its length is free within the 2,500-word
  plan budget.

**N2. `src/simcore/core/grid.py::MaterialGrid.name_region` docstring restates the clash rule's rationale that
`regions.taken` now owns.**
- **Defect:** `name_region`'s docstring says "Names must differ under Maxim's name normalisation (`entity_key`),
  because Maxim resolves an NPC's 'crate' to whichever entity normalises to it…". The fold gave `regions.taken` a
  docstring with the same rule and the same reason. That makes two prose statements of one rule, in the module the
  split was meant to take it out of. The text predates the fold, but the fold created the second copy.
- **Failure scenario:** the rule changes in `regions.taken`, for example `entity_key` is replaced by an alias-aware key
  (`MAXIM_TARGET_ALIASES` is already imported there). `name_region`'s docstring then goes on describing the old rule.
  That is a stale-copy drift of the kind B36 exists for.
- **Proposed fix (*unverified*):** reduce `name_region`'s docstring to "Name the cells in `mask` as a region with its
  footprint, without changing what they are made of; refused by `regions.new_row`'s rules."

**N3. `tests/test_validation.py::test_a_paint_naming_a_taken_region_is_refused_before_anything_changes` largely
duplicates `test_paint_refuses_a_confusable_name_before_painting` (line 601).**
- **Defect:** both tests paint "crate" and then "Crate" inside `constructing`, and both assert the refusal and unchanged
  material. The new test adds the code, the "(as 'crate')" text, the unchanged region table and the unchanged
  `region_id`. These assertions are worth having. The new message match even pins that the refusal comes from
  `new_row`, not a reintroduced copy in `paint`. But they belong in the existing test, which is parametrised over
  `dx_m`, rather than a second test that runs at one spacing.
- **Failure scenario:** a later change to the paint path updates one test and not the other. Or a reader asks why both
  exist. This is a maintenance cost, not a hole.
- **Proposed fix (*unverified*):** merge the new assertions into `test_paint_refuses_a_confusable_name_before_painting`
  and delete the new test.

## Counts

Round 1: A1 fixed, A2 fixed, A3 fixed, A4 fixed, A5 fixed. 0 open, 0 deferred, 0 rejected.
New: 0 BLOCKER, 0 SHOULD-FIX, 3 NIT (N1, N2, N3).
