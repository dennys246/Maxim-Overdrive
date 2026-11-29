# Kinematics: fold 4 check (reviewer, 2026-11-28)

These are a reviewer's statuses (O25) for fold 4, set from the tree at `e56bb1f` and not from `fold4.md`. Fold 4's text is commit `ea5b1c7` (diffed against `34f272c`). Merges after it touched only `checklists.md` lines outside the kinematics section. Line numbers below are `docs/design/kinematics.md` at `e56bb1f`. I also read `fold3_check.md`, `plans/checklists.md` ("Kinematics, K1 and K2"), `tile_and_client.md` §3.4, `boundaries.md` §6.3, `src/simcore/core/limits.py`, `geometry.whole_micrometres`, `scene.py` and `grid.paint`/`name_region`. Nothing was run: there is no venv, and the check needed no run. `wc -w` gives 4,628 words, under the 6,000 cap for a new design.

**Summary.** All five items are fixed in the text, and the checklist moves are all there. Fold 4's F3-B1 text adds one new contract BLOCKER (F4-B1). `shift_max_m` has no lattice constraint, so the new `to` rule, "the smallest of `max_step_m`, `shift_max_m` and the distance left", can produce a move that isn't a whole number of 0.2 m steps. That breaks §2.1. The fix is one clause. Two NITs follow.

## 1. Statuses

| Finding | Status | Evidence |
|---|---|---|
| **F3-B1** (`shift_max_m` doesn't bound `to`) | **fixed** (but see F4-B1) | §3.1 lines 124–125: "The region moves toward that pose by the smallest of `max_step_m`, `shift_max_m` and the distance left". §2.2 lines 72–74: "`shift_max_m` bounds every act as well, at stage 1 for `steps` and at stage 2 for `to` (§3.1)". The sentence is now true: stage 1 caps `steps` (line 128), and stage 2 sizes a `to` act. §3.2 item 4's `over_max_step` can't fire for `to`, since that act is sized down, and the text doesn't contradict this. fold3_check's scenario (door `max_step_m: 3.0`, `shift_max_m: 1.0`, `to: open`) now moves 1.0 m per act. |
| **F3-S1, S3/D8** (v1 log) | **fixed** | §3.4 lines 167–168: "A log recorded before K1 is refused by a K1 build: its header's action-limits digest no longer matches (§6, "What K1 breaks"), and the limits format is repo-only, so nothing migrates it." The "replays against the action limits its header names" text is gone. The golden regeneration is in §6 "What K1 breaks" (lines 258–260), and `boundaries.md` §6.3 (line 462) does carry the limits in the header. The scene-version bump would refuse such a log too. The text names one sufficient cause, which is accurate. |
| **N5** (bodiless actor) | **fixed** | §3.2 item 1, line 138: "the actor has no body (`no_body`); its body is farther than reach … (`out_of_reach`)". `no_body` comes first, ahead of every target-dependent check, so a bodiless actor learns nothing about the target. `no_body` already exists as a stage-2 code (`tile_and_client.md` §3.4 line 254), so it needs no new row. See NIT F4-N1 on §8. |
| **W11** (where the `movable` block sits) | **fixed** | §2.2 line 55: "with a `movable` block (§6) on the region's one primitive, beside its `name`". Line 77: "`not_movable`: a block on an unnamed primitive or an air region". "The region's one primitive" is true of today's code: `grid.paint`/`name_region` refuse a second primitive with the same name (`name_taken`), so a named region is exactly one primitive. W11's version-number part stays **deferred**, as fold3_check set it. |
| **F3-S2** (`out_of_reach`'s second meaning) | **fixed** | The fold took fold3_check's first option. §6 refusal row (line 253): "`out_of_reach` widened to a target that is no region (§3.2 item 1), so a name can't be probed from afar". §10 line 336: "§3.4: the new codes' rows, `space_taken`'s, and `out_of_reach`'s widened meaning". §3.2 item 1 says why (line 140, "not even whether its name exists"). The owner row itself is still unedited, which is correct: §10 says each revision is made in its owner section in K1's branch. |

Counts: **fixed 5**, deferred 0, rejected 0, open 0.

**Checklist moves** (`plans/checklists.md`, "Kinematics, K1 and K2"). All are present:
- the `integrity` line (§4.1): "writes `temperature` and existing cells' `integrity` only by permutation";
- the v1-log line, now "a log recorded before K1 is refused by a K1 build, by its action-limits digest (Physics S3, F3-S1)";
- the round 1 list, now "A1, A6, D6, D8, W4, W16, X19, X21, X22, N3 (A15, P8, T8, W6 and W11's migration part fixed, `fold3_check.md`)";
- F3-S3's line: "two tracks that overlap are refused at build, and the admin `set_material` is refused inside a track";
- F3-B1's line: "a `to` act never moves more than `shift_max_m`".

The parenthetical says only "W11's migration part fixed". W11's block placement is now fixed too, and its version number is deferred with its own trigger in fold3_check, so leaving W11 out of the open list is right.

## 2. New contract findings in fold 4's text

**F4-B1. BLOCKER, contract. §3.1 lines 124–125 against §2.1 line 48 and §6 line 251: a `to` act can move a distance that isn't a whole number of steps.**
- **Defect.** Fold 4 brings `shift_max_m` into the `to` step: min(`max_step_m`, `shift_max_m`, distance). `max_step_m` and the distance are multiples of 0.2 m (§2.2), but nothing says `shift_max_m` is. §6's action-limits row says only "version bump; `shift_max_m`". Stage 1 converts the limit with `geometry.whole_micrometres`, which accepts any positive whole number of µm. `ActionLimits` fields are checked only as `_POSITIVE` (`limits.py` line 17). Before fold 4 the `to` step was min(`max_step_m`, distance), which was always on the lattice. So the gap comes from fold 4's text, not from earlier rounds.
- **Failure scenario 1.** `actions.yaml` sets `shift_max_m: 0.3`, which loads. A door with `max_step_m: 1.0` and `open: 1.0` gets `shift {to: open}`. Stage 2 sizes the act at 300,000 µm. That breaks §2.1 ("A move is a whole number of steps of 0.2 m"). It also breaks §4.1's permutation by "the move's length in cells": the move is 1.5 cells at 0.2 m, 3 at 0.1 m and 6 at 0.05 m, so the grids diverge, against the resolution rule. A save then holds a `pose_um` that §6's save loader refuses ("a pose that isn't a whole step").
- **Failure scenario 2.** With `shift_max_m: 0.1`, a `to` act sizes to an amount that rounds to zero steps. §3.1 defines no motion only for a `to` that is already at its pose, so this case is undefined. (`steps` acts are all refused at stage 1, which is at least defined.)
- **Why it's contract.** It is the action-limits format's value rule, and §2.1's invariant, the save loader and the cross-grid bar all depend on it. It sits in the same sentence F3-B1 asked to be made true.
- **Fix (unverified).** State in §6's action-limits row, or in §3.1, that `shift_max_m` is a multiple of 0.2 m and at least 0.2 m, refused at load (`out_of_range`), as `max_step_m` is in §2.2. Or define the `to` step as min(…) floored to whole steps, with a zero step refused under a named code. The first option matches how `max_step_m` is treated.

**F4-N1. NIT. §8 line 306: "Every stage-2 shift refusal depends on its target".** Fold 4 added `no_body` to stage 2, and it doesn't depend on the target. Sending it through the receipt rule is harmless, since that only over-protects. But the sentence is now false. Fix (unverified): "every stage-2 shift refusal after `no_body`".

**F4-N2. NIT. §3.2 item 1 against `tile_and_client.md` §3.4 ("Refusals … in check order").** The owner table lists the `out_of_reach` row (step 6) above the `no_body` row (step 5). Read literally as check order, it puts `out_of_reach` first, while §3.2 puts `no_body` first. The table is probably grouped by step, so a reader is unlikely to act on the literal order. Fix (unverified): §10's §3.4 line notes that the rows are by step and that `shift`'s order is §3.2's.

No other inconsistency found. The numbering and the new cross-references resolve: §3.1 from §2.2, §6 from §3.4, and §3.2 item 1 from §6. No refusal code is used without being defined. No contract is now stated in two places beyond the restatements the fold-3 NITs already cover.

## 3. For K1's checklist (mechanism, one line each)

- For K1's checklist: F3-B1's line should also test that every `to` act is a whole number of steps at every grid (it depends on F4-B1's fold).
- For K1's checklist: the stray line "of bio" under the round 1 list in `checklists.md`. It predates fold 4.
- For K1's checklist: a test that `no_body` beats an absent target, i.e. a bodiless actor naming no region gets `no_body`, not `out_of_reach`.
- For K1's checklist: lines 129, 168 and 336 run past 120 characters. This is fold 3's F3-N3 class, which K1's pre-push round already covers.
