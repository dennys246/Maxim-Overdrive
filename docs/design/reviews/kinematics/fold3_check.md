# Kinematics: fold 3 check (reviewer, 2026-11-25)

A reviewer's statuses (O25) for fold 3 (`34f272c` against `a513678`), read from the tree, not from `fold3.md`. This is
not a new paper round (KR5, B33): it sets statuses on fold 3's claims and on what `fold2_check.md` left open, and
reviews only the text fold 3 added. Lines cite `docs/design/kinematics.md` at `34f272c`. Also read:
`boundaries.md` §6.1 and §6.3, `sim_core.md` §9, `tile_and_client.md` §3.4, `torch_pilot.md` §10,
`src/simcore/core/schema.py` (`Format`), `scene.py` (`SCENE`, the list caps), `limits.py` (`ACTION_LIMITS`),
`topology.py`, `imagination.py` (`_voxelize`), `refusals.py`, `plans/checklists.md` ("Kinematics, K1 and K2"),
`roadmap.md` (K1, K2) and `decisions/world_model.md` D38. Run: `scripts/lint_standards.py` (PASS, 0 findings) and
`wc -w` (4,572 words, from 4,303; under 6,000).

**Summary.** Fold 3 closes F2-B1 and most of the open contract items. One new contract BLOCKER is in the text it added
(F3-B1: the S-K2 fold claims stage 1 caps every act at `shift_max_m`, and it doesn't cap a `to` act). Three earlier
items stay open as contract: the v1-log text (S3, D8), the bodiless actor (N5's `no_body`), and where the `movable`
block sits in the scene (W11). Each is a sentence or two.

## 1. Statuses

| Finding | Status | Where | Note |
|---|---|---|---|
| F2-B1 (overlapping tracks reach the batch assertion) | **fixed** | 81–83, 93–95 | Build refuses two overlapping tracks; `imagine`, `place` and the admin `set_material` (`boundaries.md` line 390, §6.1) refuse a solid in any track. Only `imagination._voxelize` and `scene` construction emit `topology.Paint` today, and imagined objects are never air, so "every world edit that can make a cell solid" is the full list. With disjoint tracks, line 96's invariant holds against the A/B scenario. The tests for it are in neither §5 nor the checklist (F3-S3) |
| Carves (62 and 76 against 82) | **fixed** | 62, 76, 81–82 | One rule: no carve in a track. "A carve may cross a track" is gone |
| Law tuple missing from "What K1 breaks" | **fixed** | 256–257 | `laws` is hashed config (`sim_core.md` line 92) |
| Wire/Bio N-K2 (scene version missing from the breaks) | **fixed** | 257 | |
| Wire/Bio S-K2 (scene legality depends on the action limits), checklist item 1 | **open** | 71–72, 77–79 | The dependence is gone: the caps are scene constants, beside `scene.MAX_PRIMITIVES` and `MAX_SPAWNS`. But the sentence the fold rests on ("Stage 1 also caps any act at `shift_max_m`") is false for `to`. See F3-B1 |
| Executor N8 (two digest owners), item 3 | **fixed**; mechanism **deferred** to K1 | 113–114, 248, 252 | One owner: the scene's digest holds the block, the tick digest only `pose_um`. That agrees with `sim_core.md` §9, where member 4 is name, id and the footprint's scene digest. That `grid.Region` carries the block without member 4 digesting it is a K1 test; the checklist line exists |
| Arch/Trust N5 (refusal order leaks), item 4: the leak | **fixed** | 136–139 | Reach comes first, so an actor out of reach learns nothing. An actor in reach learns movability and pose names. For a player that is game data; for an NPC, §8 (306–308) makes every target-dependent refusal a receipt. Consistent |
| N5, item 4: the bodiless actor | **open** | 136 | Step 1 reads "the actor's body". An actor with no body (the slice's AI, §8 line 311) has no defined refusal. `no_body` exists (`tile_and_client.md` §3.4, `refusals.RefusalCode.NO_BODY`), but §3.2 doesn't list it or place it in the order. Contract: a refusal vocabulary and its order. One line |
| Wire/Bio S-K1, Physics N4 (same volume, by place), item 6 | **fixed**; measurement **deferred** to K1 | 196–198, 295–297 | Narrowed to the same count, some relocated within the track. The checklist line (§4.1, §8) carries the measurement and the known-gap entry |
| Physics S3, round 1 D8 (a v1 log reads), items 11 and 19 | **open** | 165–166 | The new text reads as if a v1 log replays under K1 against "the action limits its header names". The header holds a digest and a version (`boundaries.md` §6.3), not the limits. `ACTION_LIMITS` is repo-only (`held_by_others=False`), so K1's bump refuses the old version and can't migrate it (`schema.Format.__post_init__`). And "a content mismatch is refused, loudly". So under K1 a pre-K1 log is refused, as line 256 ("What K1 breaks: the action-limits digest") and the golden regeneration already admit. The contract should say that plainly: a pre-K1 log is refused by its limits digest, and its golden is regenerated. The checklist line ("or the claim is narrowed") is the same item |
| Round 1 T8 (`space_taken` leaks), item 16 | **fixed** | 144–145, 306–308 | Stated as intended: the actor learns that the door met something, never what or where. It is a receipt for an NPC |
| Round 1 W11, item 22: migration | **fixed** | 248 | No migration; K1 rewrites the repository's scenes. Matches `schema.Format` and `scene._V0_REFUSED` |
| W11: where the `movable` block sits | **open** | 55, 248 | It is still unstated whether the block sits on the primitive, beside `name`, or in a top-level list keyed by region name. Every scene author, the slice and the scene schema depend on it. Contract: format shape. One line |
| W11: `actions.yaml`'s version number | **deferred** | 249 | `kinematics.md` names no number. `torch_pilot.md` §10 line 324 says 6.1b bumps "over 5b's v1". Trigger: whichever of K1 and 6.1b lands second takes the next version, and that branch fixes the other's text |
| Arch/Trust N6 (a) (Topology writes existing cells' `integrity`) | **fixed** | 330–331 | `sim_core.md` §5.1's revision now covers `integrity` |
| Arch/Trust N6 (b) (every future field) | **fixed**; guard **deferred** to K1 | 189, 331–332 | Each field's registry entry (§6, its owner) says whether Topology permutes it. No checklist line names the guard, a registry check that every `cells` field declares it. Add one (K1). See also F3-N2 |
| §8's gate with no §10 rows (item 12, extended) | **fixed** | 334–336 | DC-S7 and `boundaries.md` §7.2 are listed |
| NIT: "the three new codes' rows" | **fixed** | 334 | |
| NIT: §10 should name §9's signed encoding | **open** (NIT) | 333 | Still "§9: the pose in the region member". §6 line 252 names it, so this is a link to add |
| Arch/Trust N9 (KR4 recorded in no plan file) | **open**, owner-held (author's status) | — | `fold3.md` says it waits on the owner. Unchanged in the tree |

Counts, one row each: **fixed 13** (four of them with a mechanism half deferred to K1: N8, S-K1, N6 (b) and, via
F3-S3, F2-B1), **deferred 1** (W11's version number), **open 6** (S-K2, N5's bodiless actor, S3/D8, W11's block
placement, the §10 NIT, N9 with the owner), **rejected 0**.

## 2. New findings in fold 3's text

**F3-B1. BLOCKER, contract. `kinematics.md` §2.2 lines 71–72 against §3.1 lines 125–127 and §3.2 item 4: `shift_max_m`
doesn't bound a `to` act.**
- **Defect.** Fold 3 dropped the build check `max_step_m ≤ shift_max_m` and replaced it with "Stage 1 also caps any
  act at `shift_max_m` (§3.1)". §3.1's stage 1 caps only `steps` (`|steps| × STEP_UM ≤ shift_max_um`). A `to` act is a
  name at stage 1. Its length is decided at stage 2 as min(`max_step_m`, distance left) (line 122), and stage 2
  checks it only against `max_step_m` (item 4). Nothing else bounds `max_step_m` but the travel.
- **Failure scenario.** A scene has a door with travel [0, 3.0], `max_step_m: 3.0` and a pose `open: 3.0`, and
  `actions.yaml` has `shift_max_m: 1.0`. The scene builds, since build no longer reads the limits. `shift {to: open}`
  passes stage 1 and stage 2 and moves the door 3.0 m in one act. That breaks the ceiling `actions.yaml` declares, and
  `ActionLimits` calls these physics-safety ceilings. The same scene replayed with a lower `shift_max_m` still moves
  3.0 m per `to` and is refused per `steps`, so the one limit means two things.
- **Why it's contract.** What the action limits bound is an interface among `limits.py`, the act and the scene format.
  The S-K2 fold rests on this sentence.
- **Direction (unverified).** Stage 2 takes the step as min(`max_step_m`, `shift_max_m`, distance), or the scene format
  gets its own ceiling on `max_step_m`. Either way the sentence must be true.

**F3-S1. SHOULD-FIX, contract. §3.4 lines 165–166.** This is the S3/D8 row above, raised here because fold 3 wrote
the text. The plain reading, that a v1 log replays under K1, is false. Scenario: a bug report recorded before K1 is
replayed on a K1 build. The header's limits digest doesn't match, the replay is refused, and the design promised it
would play.

**F3-S2. SHOULD-FIX, contract. §3.2 lines 136–137 against §6 line 251 and §10 line 334: `out_of_reach` gains a second
meaning.** Step 1 now refuses "the target is no region" as `out_of_reach`. §6 says `out_of_reach` is "reused with its
meaning", and §10 revises no `out_of_reach` row in `tile_and_client.md` §3.4, the codes' owner. `region_gone` already
exists for a vanished target. Scenario: the client, or slice 2's handler (line 322), maps `out_of_reach` to "walk
closer". A shift at a destroyed or misspelled region then sends the player toward something that isn't there, and the
codes table, the one owner of meanings, says otherwise. Fold: state the widened meaning in §3.4's row (a §10 line), or
use `region_gone` where it doesn't leak.

**F3-S3. SHOULD-FIX, mechanism. Deferred to K1 (the admin path to the step that builds `set_material`).** F2-B1's fix
has no test row. §5's trust-boundary row (line 235) names solid primitives and imagined objects, not two overlapping
tracks and not the admin edit. The checklist has no line for either. Scenario: K1 builds the solid-in-track check and
forgets the track-against-track one. Every §5 bar passes, and F2-B1's crash returns. The checklist needs one line: two
overlapping tracks refuse the scene at every grid, and `set_material` into a track is refused (`space_taken`), proved by
deleting the check.

**NITs (fold with the rest, no status needed):**
- **F3-N1. §4.3 lines 220–221** restate §2.2's caps (16 regions, 8 m³). One owner: link §2.2, or a cap change leaves
  §4.3 stale. The checklist's first K1 line restates them too.
- **F3-N2. §4.1 lines 188–189.** The bullet opens "Every per-cell value moves with its cell, verbatim" and then
  allows a later field to move only "when its registry entry says so". A field whose entry says no contradicts the
  bullet, and the §5 bar 1 ("every cell field … equal to `numpy.roll`") would then fail by design. Say the default
  (moves) and that an exception needs its own bar.
- **F3-N3. §10 lines 334–337.** `boundaries.md` now has two bullets and `tile_and_client.md` §3.2 appears twice in
  one bullet. Lines 166, 189, 220, 221 and 334 run past 120 characters; fold 3 left them unwrapped.
- **F3-N4. §2.2 line 82.** "Two tracks that overlap" doesn't say "with positive volume". Two flush tracks on the
  lattice (one door's pocket ends where another's begins) should be legal, and the text doesn't say so.
- **F3-N5, not in fold 3's diff.** The title still says "fold 2", and §11 is still "Open questions for the delta
  round", which has closed.

## 3. Did fold 3 break anything else

- **Numbering and cross-references.** §1–§11 are intact. Every `§n` the fold added resolves: §2.3 from §2.2, §3.1 from
  §2.2, §4.1 from §8, §8 from §3.2, and `boundaries.md` §6.1, §6.3 and §7.2 exist. But §2.2's "(§3.1)" points at text
  that doesn't say what the sentence claims (F3-B1).
- **Word budget.** 4,572 words, under 6,000. `fold3.md` is 369 words.
- **One owner per contract.** The scene caps are stated in `kinematics.md` §2.2 as scene-format constants with
  `scene.py`'s schema as owner (§6). `scene.py` holds the existing list caps as code constants
  (`MAX_PRIMITIVES = 4096`, `MAX_SPAWNS = 64`) and no design section restates them. So the claim "the scene format's
  own, like its list caps" is accurate, and until K1 writes them into `scene.py`, §2.2 is their one design statement.
  The restatements are F3-N1. `lint_standards.py` passes.
- **Rows elsewhere.** `roadmap.md` (K1, K2), D38 and the checklist agree with the doc on step order and triggers.
  Neither the roadmap row nor D38 records KR6, the track. That is a NIT and not fold 3's. The checklist lags fold 3 in
  three places:
  - the S3 line, which stays until F3-S1 folds;
  - "a test that Topology writes `temperature` only by permutation", which should now say "and `integrity`";
  - the round 1 list, which still names A15, P8, T8, W6 and W11's migration part, all now fixed.

## 4. Verdict

**Not yet done until K1.** These contract items still must fold, or the owner must overrule them, before K1's design
is used:
1. **F3-B1:** bound a `to` act by `shift_max_m`, or give `max_step_m` a scene ceiling, and make §2.2's sentence true.
2. **S3/D8 (F3-S1):** say plainly that a pre-K1 log is refused under K1 by its limits digest, and drop or narrow the
   checklist line.
3. **N5's bodiless actor:** place `no_body` in §3.2's order.
4. **W11:** say where the `movable` block sits in a scene.
5. **F3-S2:** `out_of_reach`'s widened meaning goes in its owner row, or the step uses `region_gone`.

Each is a sentence or two. None reopens KR1–KR6. F3-S3 and the checklist lags are mechanism, deferred to K1 above. They
need their checklist lines, which a delta check of the next fold can confirm. N9 is the owner's.
