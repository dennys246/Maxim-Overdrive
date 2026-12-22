# Trust boundary delta review: step 5b PR (2), the fold

Reader: Trust boundary lens, delta round. Tree: `tree/` at f4cb1514; fold: `fold.diff` (f55bfbbc..89e3f7b8 and
08ca758f..f4cb1514). Runs in my own copy `<scratchpad>/review-pr2-delta/trust_boundary-copy` (confirmed `simcore` is
imported from the copy's `src/`), with `PYTHONDONTWRITEBYTECODE=1`. Probes are in
`<scratchpad>/review-pr2-delta/tb-probes/` (p1–p3). Every plant was restored, and `diff -r src ../tree/src` came back
clean after each set.

## What I read

- My first-round report, `fold.md` and O224 (R2, R3, R5, R6, R9 are the ones that touch this lens).
- Every fold hunk under `src/`, plus `scripts/gate_rows.py`, `tests/test_bodies.py` (the new R2/R6/R9/S1/S2 tests),
  `tests/test_intent_log.py` (the recorder re-read test), `tests/test_bodies_guards.py` (drop at the extent) and
  `tests/test_inputs.py::test_a_world_with_no_body_documents_has_no_archetype_and_no_item_type`.
- The contract text the fold touched or should have touched: tile §1.3, §2.3, §3.2, §3.4; bodies.md §6.2;
  sem_stimuli §4.5's row; `generated/refusals.md`.

## What I ran

1. **Plants, the new checks one at a time** (the registered tests, `-k` on the new ones; 10 pass at baseline):
   - drop the `check_placements` call: both cases of `test_a_spawn_or_scene_item_inside_a_solid_is_refused...` go
     red;
   - drop the item half (`open_point`): the item case goes red;
   - drop the spawn half: the spawn case goes red;
   - drop the duplicate `body_key` check: `test_a_join_whose_body_key_a_live_body_holds...` goes red;
   - drop `if body.failed`: `test_a_failed_agent_s_body_halts...` goes red;
   - drop the per-region `pilot_live`: `test_a_second_actor_cannot_kindle_a_region...` goes red;
   - drop the recorder's re-encode comparison: both params of
     `test_a_join_whose_line_its_reader_would_not_write_again...` go red.

   So every guard the author claims for my lens's findings and the new checks fails when its mechanism is removed.
2. **Placement probes** (`p1.py`, `p2.py`): the alley built at 0.2, 0.1 and 0.05 m with edited spawns and items
   (results under S1, S2 and NIT 3).
3. **Lifecycle probes** (`p3.py`): a stop from a failed agent's actor, an `agent_ready` whose `npc` isn't the body's
   key, and a `leave` while failed.
4. **Gate registry**: I ran `lint_gates.check_gates` over the copy's `src/`, `scripts/` and `tests/` read from disk
   (the export has no git) and got `[]`, with the new `SceneItem` rows.
5. **A candidate fix for NIT 3**: refuse an unknown spawn archetype in `BodyContent.__post_init__`. The probe passes,
   but the suite (419 tests) has 1 failure, `test_inputs.py::test_a_world_with_no_body_documents...`. So the plain fix
   is wrong; see NIT 3.

## Statuses

| Finding | Author's claim | Status (mine) | Evidence |
|---|---|---|---|
| S1 spawn clearance unchecked at construction | fixed | **fixed** | `Simulation.__init__` calls `paths.check_placements`, which holds each spawn to `blocked` with the archetype's first posture (posture 1, as `join` uses). The original scenario `[5.0, 0.2, 0.4]` is refused `space_taken`, field `spawns`, at 0.2, 0.1 and 0.05 m. The plant went red. The judgement uses cells, so near a face it can differ by grid (one probe spawn 20 mm under the radius from a post: refused at 0.2 and 0.1, built at 0.05). That is O224 R1's ruled band for the same predicate. One hole is new: NIT 3. |
| S2 scene item inside a solid accepted, rests by grid | fixed | **open** (the finding's own cases are fixed, its general form is not) | The three cases I ran in round 1 (the floor, `wall_south`, the far face) are now refused at every grid. But `open_point` asks whether the point is in a solid *truth cell*, not in an authored solid. So an item inside an authored box whose face lies between the 0.2 m cells is still accepted at 0.2 and refused at 0.1/0.05. Ran it (`p2.py`, a concrete box 0.4–0.9 m high, x 4.0–4.9 m): an item at z 0.85 is **accepted at 0.2 and rests at 800 mm, inside the authored block**, and is refused at 0.1 and 0.05. An item at x 4.85, z 0.6 (inside the block's side) is **accepted at 0.2 and falls through it to the floor (400 mm)**, and is refused at 0.1 and 0.05. Neither box breaks the thin-feature rule. That is still S2's failure (an authored item inside a solid, an outcome that depends on the grid). Now it shows up as "loads on one grid, refused on another" or "rests inside or under the box on the coarse grid". The contract line S2 asked for (the item rule in tile §1.3's owner section) wasn't added either: §1.3 still says only "clearance is checked at construction and `join`". Proposed fix (*unverified*): judge scene item points against the authored primitives in whole micrometres, as `kindle`'s target judges authored boxes, so acceptance doesn't depend on the grid. Or the owner rules that cells are the truth for authored items too and records it as a known gap with these numbers. Either way, state the rule in tile §1.3. |
| N1 no gate rows for `SceneItem` | fixed | **fixed** | `gate_rows.py` adds `SceneItem` (meets) and `SceneItem.from_document` (no input), and `check_gates` returns `[]`. |
| N2 a second live body under one `body_key` | fixed (O224 R9) | **fixed** in code | `stage2.join` refuses `duplicate_id` with field `body_key` after the id check, so the id is still spent, and the key is free again after a `leave`. Tested; the plant went red. NIT 2 covers the missing contract text. |
| N3 header version/vocabulary pairing | deferred to PR (4) | **deferred**, trigger real | PR (4) changes the log and wire readers, and `Header.read` is one of them. |
| N4(a) `bindings` refusal without a field | fixed | **fixed** | `lines.py` adds `field="bindings"`. |
| N4(b) lifecycle `npc` unchecked | deferred to PR (4) | **deferred**, but the reason has weakened and the trigger is a poor fit | R2 gave lifecycle lines a state effect. An `agent_ready` whose `npc` isn't the body's key now clears `failed` (ran it, `p3.py`: applied, `failed` false). A wrong `agent_failed` halts a body. These are still host-stamped lines, so the risk is still a host bug or a hand-edited log, not a client. But the check is a stage 2 check, not a reader's, so PR (4)'s reader changes aren't the natural trigger: `phase1/agents` (the step whose hosts stamp these lines) is. It's cheap enough to fold now. |

## New findings from the fold

BLOCKER 0, SHOULD-FIX 0, NIT 4. S2 above stays open at its original SHOULD-FIX severity.

### NIT 1: `src/simcore/core/body/stage2.py::acting`, the "never refused" stop

tile §3.4 still says "**A stop is never refused** (WT-S5)". `acting` refuses every act from a failed agent's actor,
`move {dir: null}` included (ran it: `agent_down`). In effect this is harmless, since `agent_failed` already halted
the body. But the contract now says one thing and the code does another. O224 R2 says "that actor's acts are
refused", so the ruling covers it, and the text is what's stale. Fix (*unverified*): add R2's exception to tile §3.4,
or exempt a null `move` in `acting`. The owner picks which.

### NIT 2: O224 R9 is not in the join's owner section, `docs/design/bodies.md` §6.2

§6.2 lists stage 2's join refusals (id not above `last_actor_id` → `duplicate_id`, no spawn, clearance) and doesn't
include the `body_key` rule. O224's `owner_section` doesn't list R9 anywhere. The code and its test hold the rule,
but a reader of the contract (PR (4)'s host, an NPC adapter that rejoins under a key) won't find it. Fix: one clause
in §6.2 ("or a `body_key` a live body holds, O224 R9"), with R9 added to the decision's `owner_section`.

### NIT 3: `src/simcore/core/body/paths.py::check_placements` skips a spawn whose archetype the world lacks

`if archetype is not None and blocked(...)`. In a world built from documents that *has* archetypes, a spawn whose
archetype is misspelled (`ghost`) builds at every grid (ran it, `p1.py`), even inside a wall, and every join at it is
then `no_spawn`. That is S1's failure mode (an authored error becomes a per-join refusal at run time) for a typo
rather than a position. The skip does have one intended case: `tests/test_inputs.py` builds a world with no body
documents at all and keeps its spawn. That is why the plain fix (refuse any unknown spawn archetype in
`BodyContent.__post_init__`) broke that test in my run. Fix (*unverified*): refuse `unknown_kind`, field `spawns`,
when the world has archetypes and the spawn names none of them, as `BodyContent` already does for a spawn's
`holding`. Or record the owner's choice.

### NIT 4: `src/simcore/core/body/paths.py::check_placements`, the item refusal doesn't say which item

The item refusal reads "a torch is placed inside a solid" with field `items`. It gives no index and no point. A scene
may carry 64 items of one type, so the author can't find the bad one from the error. The spawn refusal names its
spawn. Fix (*unverified*): put the item's list index and `at_mm` in the message (`shown`-bounded is unnecessary,
since both are numbers).

## Checked and clean in the fold

- `acting` runs after `act.check` and before any act's stage 2 and mutates nothing. `no_body` still precedes
  `agent_down`. A `leave` from a failed actor applies, since lines don't go through `acting`. `agent_down` is appended
  last in `RefusalCode` and `CLASSES` and in the generated codes list.
- `held.kindle`'s per-region `pilot_live` is raised before `_spend`, so a refused kindle spends no charge and places
  no source (the test asserts the sources). Its field is `point_mm`.
- `join`'s `body_key` refusal comes after `last_actor_id` is raised, as the docstring and R9's test say, and before
  any body or item is made.
- `drop` now uses `open_point`, the same rule as before (extent half-open, cell lookup) and as construction.
  `test_a_drop_past_the_world_s_extent_is_space_taken` guards the extent half.
- The recorder's re-read compares both the record and the line re-encoded from it, so a join whose stores are out of
  order, or hold an int, is refused `bad_shape` before anything is logged, with the tape and tick unchanged.
- `Ignite.check` (v0) now has a ceiling (`V0_IGNITE_RADIUS_M`), tested one step past each end.
- The douse event's cause is the douse's `(actor, seq)`. The stage-2 ordering and the half-apply behaviour are
  unchanged.
