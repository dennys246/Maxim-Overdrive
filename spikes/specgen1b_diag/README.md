# Stage 1b diagnostic: why R's objects were "partly" or "no" (post hoc, 2026-12-11)

Stage 1b's rule is decided in `docs/design/research/specgen_spike/stage1b_results.md`; nothing here changes it. This
set was drawn after scoring, at the owner's request, to aim decomposition's brief (owner, 2026-12-11).

**The set** (`diag-r/`). It holds 60 of R's final-test items that the owner labelled partly or no, 15 from each of B0
to B3. `draw_diag_r.py` draws them with seed 20261211, shuffles them and shows them blind to arm on stage 1b's frozen
labelling page. Its run: from `spikes/` in a checkout of #109's tree, with this directory on `PYTHONPATH`. In the
draw, 37 were partly and 23 no. The owner re-labelled each item, ticked failure themes and wrote notes
(`labels.jsonl`). `key/key.jsonl` maps each item back to its test id, arm and test label.

## What the owner marked

- **Themes:** ticked on 32 of 60 items. `missing_part` 13, `structure` 12, `shape_choice` 7, `floating` 5,
  `buried` 2, `proportion` 1.
- **Notes:** written on 48 of 60. They say more than the ticks. `note_codes.json` codes each note into six groups.
  The coder is this session's model, working from the notes alone, with no second coder. The counts below rest on
  that coding.

| Group (items of 48 with notes) | Items | Examples from the notes |
|---|---|---|
| Missing part | 21 | no clock face (4 items), no drawer, no door handle, no roof, "3 sided" |
| Reads as another object | 13 | "looks more like a desk", "a door on the ground", "a ladder" |
| Placement between parts | 14 | glass floating in a stove, legs detached, a barrel hidden in a block |
| Wrong axis (expressible) | 3 | a horn pointing up, grinders vertical |
| Box vs cylinder | 2 | "press should be a circle" |
| Needs a world type | 4 | a pitched roof, a taper, angled legs, a hollow |

**Semantic** (missing part, another object, wrong axis or box vs cylinder): 35 of 48. **Placement:** 14, and 9 of
them name only placement. **World types:** 4.

**Placement fades by arm; semantics doesn't** (items with notes, per arm, about 12 each, so rough):

| | B0 | B1 | B2 | B3 |
|---|---|---|---|---|
| Semantic | 8 | 9 | 7 | 11 |
| Placement | 6 | 3 | 4 | 1 |

The step 5 checks and the box form clear placement faults. What's left on the best arm is mostly wrong or missing
parts.

**The owner's labels moved.** On re-labelling, 32 of 60 kept their test label. 12 rose to yes (6 from no, 6 from
partly), 15 rose from no to partly, and 1 fell from partly to no. The diagnostic framed the task as finding reasons,
on items already known to be weak, so this isn't a clean test-retest. It does mean partly and no aren't stable
categories for one rater, and a future judge should be validated against yes versus not-yes.

## What it points to for decomposition

- **Assembly addresses the minority.** Snapping parts at attachment points removes placement faults: 14 of 48
  overall, 1 on B3.
- **The first call is where the work is.** Most misses are a part the prompt names (a clock's face, a cabinet's
  door) that never appears, or an object that reads as something else. Decomposition's first call writes the parts.
  It helps only if that call is made to account for the prompt's parts, for example by listing what the prompt names
  and checking each part against it. Plan-first (H1) already wrote a part list, and its Δ was +0.07, so a part list
  alone isn't enough.
- **World types are small:** 4 of 48. Rotation and curves aren't the bottleneck yet.

## What the world holds (`voxel_survival.py`)

A second post-hoc measure, on every scored M1 pass of the final test. It counts how many primitives fill no cell
when stage 1's protocol places the object at 0.1 m by the cell-centre rule. That is the gap `stage1b_brief.md` §1
names: the labels judged exact shapes. Across the eleven cells, 36% to 78% of primitives fill no cell: R 55–65%,
S 36–49%, C2 78%. Whole objects fill no cell (`too_small`, which M1 counts as a pass, D34) in 21 to 37 per cell on
R and C2. Per-cell counts are in `voxel_survival.json`. Thin parts hold in the world once `subcell_solids.md` S1
lands.
