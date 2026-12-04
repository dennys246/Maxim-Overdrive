# Kinematics: fold 2 check (reviewer, 2026-11-25)

A reviewer's statuses (O25) for fold 2 (`a513678` against `a778850`), read from the tree, not from `fold2.md`. This
is not a new paper round (KR5, B33). Lines cite `docs/design/kinematics.md` at `a513678`. The code checked is
`src/simcore/core/law.py`, `fields.py`, `physics.py`, `damage/loads.py`, `damage/thermal.py` and `schema.py`, plus
`sim_core.md` §5.1, `tile_and_client.md` §3.2 (DC-S7) and `boundaries.md` §7.2. Nothing run.

**Summary.** The nine rows of `fold2.md` are **fixed**. The track closes Physics B1 and Executor N1 for every static
solid and every imagined object. It does not close a case the fold's own text creates. Two movable regions whose tracks
overlap both build, and a shift then reaches the batch's "unreachable" assertion from player input. That is a new
contract BLOCKER (F2-B1 below). Of the checklist's items, 15 are deferred (K1 or K2) and 8 are open, because they are
contract text that is wrong as written or a contract that has no owner. One delta SHOULD-FIX is in neither list
(Arch/Trust N9), and so are two parts of a third (Arch/Trust N6).

## 1. Fold 2's table

| Finding | Status | Shown at | Note |
|---|---|---|---|
| Executor N1, Physics B1 (sweep on cells has a knife edge) | **fixed** | 81–82, 88–97, 149–156, 229–230 | Scene build and `imagine`/`place` judge the track in µm. Track faces lie on the lattice, so a track cell's centre is at least dx/2 inside the track, and a solid that doesn't overlap the track with positive volume can't own one. Stage 2 judges bodies in µm. C3's band scenario and the imagined crate are refused at every grid. One case remains, and the fold added it: F2-B1 |
| Executor X6 (no path for the request) | **fixed** | 176–180, 199–200, 336 | Consistent with the code: `law.Cadence.PER_RECORD` exists; `Changes.requests` carries Topology requests, as `damage/loads.py` returns `Destroy`; `fields.INPUTS` takes `InputSpec("shifts", APPLIER, "kinematics")` with `kinematics` in `LAW_NAMES`; `Physics.resolve_loads` applies each per-record law's edits as its own batch, which is what "that law's batch" says. `LawInputs` gains the field |
| Wire/Bio B-K1, Arch/Trust N4 (NPC gate on the wrong path) | **fixed** | 291–294 | The body modulator and the adapter are named, with DC-S7 and §7.2, and the test drives every entry. The rule binds 5b's modulator, but §10 (lines 322–339) lists no revision to `tile_and_client.md` §3.2 or `boundaries.md` §7.2. By one owner per contract, the owner section must carry the rule. That is the checklist's §10 item, extended (§2, item 12) |
| Arch/Trust N1, Executor X13 (craters ignore the pose from S1) | **fixed** | 331–334 | The contract is stated: frame and pose, with present geometry, statics, openings and mass following. The edit is made at S1 |
| Arch/Trust N2, Executor N3, Wire/Bio S-K4 (reused codes) | **fixed** | 137–140, 245 | `busy`, `out_of_range` (stage 2) and `pilot_live` are replaced, and the scene refusals are separated. NIT: §10 line 325 still says "the three new codes' rows". There are six, plus `space_taken`'s row |
| Arch/Trust N3 (log target vs wire point) | **fixed** | 168–170 | Also closes round 1's A15 |
| Executor N4, Physics S2 (float limit; signed pose) | **fixed** | 123–125, 246 | The comparison is in whole µm (`whole_micrometres` takes a positive limit). Line 246 hands the signed encoding to `sim_core.md` §9, its owner. §10 line 324 should name that encoding, not only "the pose" (NIT) |
| Executor N2 (union of two boxes) | **fixed** | 149–150 | The hull, including the gap |
| Executor N5, Physics S1 (no-gap claim) | **fixed** | 58–59 | Narrowed. The measurement is K1's. Round 1's P8 closes with it |

## 2. The checklist, "Kinematics, K1 and K2"

| # | Item | Status | Trigger, or why it is contract |
|---|---|---|---|
| 1 | Scene build handed the action limits (Wire/Bio S-K2) | **open** | Contract. Whether a scene builds depends on `actions.yaml`, and no version links the two, so lowering `shift_max_m` silently invalidates committed scenes. Which format owns the caps, and how a scene names the limits it was checked under, is an interface between formats, not a mechanism |
| 2 | Authored footprint in µm; authored vs present names; the slice's readers (Executor N9, Wire/Bio S-K3) | deferred | K1. Lines 106–107 fix the contract (the authored footprint stays; one accessor gives the present one). The rest is storage and the reader list |
| 3 | One digest owner for the movable block (Executor N8) | **open** | Contract: what the tick digest's member 4 holds is a determinism format (`sim_core.md` §9). Lines 111–112 carry the block into `grid.Region`, which member 4 digests, and also make it the scene's to digest |
| 4 | Reach before identity (Arch/Trust N5) | **open** | Contract: a leak rule. §3.2's order (lines 134–141) leaks the movability and pose names that §8 (lines 295–296) calls never perceivable. N5's bodiless actor (`no_body`) has no code either |
| 5 | A test that Topology writes `temperature` only by permutation (Arch/Trust N6, Executor N10) | deferred | K1, for the test. N6's other two parts are missing (§3) |
| 6 | Air labels move in place; a doorway's reading (Wire/Bio S-K1, Physics N4) | **open** | The measurement is K1's, but lines 191–192 and 288–290 still state, as contract to NPC readers, that "a room's mean is over the same volume". That is true by count and false by place. The claim must be narrowed before K1 builds on it |
| 7 | §4.2's known-gap numbers and the jump distance (Executor N6, Physics S4) | deferred | K1, measured into `known_gaps.md` |
| 8 | Region-membership cost; `material`'s version (Executor N7, Physics N5) | deferred | K1 (B5 measurement) |
| 9 | §5 bars: the whole grid, masks left behind, the save check named (Physics N1, Executor N11, Physics N3) | deferred | K1. These are tests to write |
| 10 | "Standing on the top face" as a µm contact rule (Physics N2) | deferred | K1, against 5b's bodies |
| 11 | A v1 log under the bumped limits (Physics S3) | **open** | Contract: line 161 promises "a v1 log still reads", and line 250 breaks the limits digest every header names. A compatibility promise in a format is contract. Also Wire/Bio N-K2: the scene version is missing from line 250's break list |
| 12 | §10's owners (Arch/Trust N8) | deferred | K1, before code. Add `tile_and_client.md` §3.2 (DC-S7) and `boundaries.md` §7.2 for §8's gate (§1) |
| 13 | Round 1, A1 | deferred | K1 (as item 5) |
| 14 | Round 1, A6 | deferred | K1 (as item 12) |
| 15 | Round 1, A15 | **fixed** | Lines 168–170 (§1) |
| 16 | Round 1, T8 | **open** | Contract, leak rule: with the track, stage 2's `space_taken` now means "a body within `max_step_m` behind this door". The design doesn't say whether that is accepted as haptic. One line, or an owner ruling |
| 17 | Round 1, P8 | **fixed** | Lines 58–59 (§1) |
| 18 | Round 1, D6, X19 (a signed µm quantizer) | deferred | K1. The rule is stated (each bound a multiple of `STEP_UM` in µm); which helper converts it is mechanism |
| 19 | Round 1, D8 | **open** | As item 11 |
| 20 | Round 1, W4 (snapshot carrier) | deferred | K1, where line 248 puts it (`client_rendering.md` §4.1–§4.2) |
| 21 | Round 1, W6 | **fixed** | As fold 2's codes row |
| 22 | Round 1, W11 (format versions) | **open** | Contract, and false as written. Line 242 says an older scene "migrates", but `SCENE` is repo-only, and `schema.Format.__post_init__` raises on any migration for a repo-only format. Where `movable` sits (on the primitive or at the top level) and `actions.yaml`'s version number, which `torch_pilot.md` §10 also claims for 6.1b, are format contracts too |
| 23 | Round 1, W16 (docstrings) | deferred | K1 (deferred by its delta reader) |
| 24 | Round 1, X22 (budget) | deferred | K1 (B5) |
| 25 | Round 1, bio N3 (identity through K2) | deferred | **K2**, not K1 as the checklist files it: it is K2's change to cell readings |
| 26 | K2: A9, T15; tracks revisited with the step | deferred | K2's design review (§7.2) |

The checklist's round 1 line also names X21, which the delta reader had already deferred to K1. It stays deferred.

Counts: **fixed 4, deferred 15, open 8.** That is items 15, 17 and 21 fixed; item 22 open; and 13 of the 15 deferred
to K1, 2 to K2. Items 1, 3, 4, 6, 11, 16, 19 and 22 must fold, or the owner must overrule them, before K1's design is
used. None reopens KR1 or KR6.

## 3. Delta findings in neither list

- **Arch/Trust N9 (SHOULD-FIX):** KR4's "note in the plan". `plans/foundations_plan.md` still has no K row, and
  `long_term_features.md` gains only the Documents link (line 92). Its Decided row lacks D38, and its Contract row
  still lists the question D38 answers. Still open.
- **Arch/Trust N6, two of its three parts (SHOULD-FIX):** (a) `sim_core.md` §5.1 limits Topology's `integrity`
  writes to "a new cell's value", and a permutation writes existing cells. §10 line 323 revises §5.1 for
  `temperature` only. (b) Line 184's "any cell field a later step adds" makes Topology a writer of every future cells
  field, a rule stated outside its owner (`sim_core.md` §6) and held by no check. The checklist keeps only the
  `temperature` test. (a) is a contradiction in an owner section, so it folds as a §10 row. (b) can be deferred to K1
  with a named guard.
- **Arch/Trust N7 (SHOULD-FIX):** not listed, but **fixed** by lines 81–82 ("named or not").

## 4. A new contract blocker in fold 2's text

**F2-B1. BLOCKER, §2.2 line 81, §2.3 line 94, §3.3 lines 155–156: the track rule doesn't hold between movable
regions, so the "unreachable" assertion is reachable from player input.**

- **Defect.** Scene build refuses a solid primitive that overlaps a region's track. It doesn't refuse two tracks that
  overlap. Door A is authored at x ∈ [0, 1.0) with travel [0, 1.0], so its track is [0, 2.0). Door B is authored at
  [3.0, 4.0) with travel [−1.4, 0], so its track is [1.6, 4.0). Neither authored box overlaps the other's track, so
  the scene builds. Line 94's invariant ("the cells in a track are … the region's own or air no solid region owns")
  is false once A stands at +1.0 m, inside B's track.
- **Failure scenario.** A player opens A, then shifts B toward it. Stage 2 checks only bodies (line 151), so it
  passes. The batch then finds A's cells in B's swept box and "fails loudly" (line 156). That is a crash on client
  input, against "malformed input gets an error reply, never a crash". If the assertion isn't built, the rotation
  carries A's cells into B's place, and one door passes through the other. The host's admin `set_material`
  (`boundaries.md` line 390, a logged world edit) can also paint a solid into a track, and line 93 doesn't cover it.
- **Why it's contract.** KR6 rests on line 94, as do §3.3 and §5.
  Direction (unverified): refuse overlapping tracks at build, or treat other movable regions' present boxes as
  obstacles in µm at stage 2. Say which requesters the track binds. No fix is designed here.

**Contract, SHOULD-FIX level, fold with the rest:**
- **Carves.** Lines 62 and 76 refuse "a carve in its travel" (`not_movable`), and line 82 says "a carve may cross a
  track".
- **The law tuple.** Adding `kinematics` to the law tuple (lines 200, 336) changes the replay header, which carries
  the law tuple (`sim_core.md` §14). Line 250's "What K1 breaks" doesn't list it.


