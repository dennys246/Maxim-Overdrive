# Planning 3: what merging `main` at `f6b2e62` changed

The author's note, unreviewed, written after fold 2. `main` moved from `91120b1` to `f6b2e62` with #134 (the mental-map
upstream draft, OD-C17, lesson 70) and #133 (the affordance lifecycle: O170, O171, OD-C19, OD-I14, lesson 71). The
briefs were checked against both merges.

## #134

It changes only OD-C17's row in Phase 3 and adds lesson 70; no brief cites either. Nothing changed here.

## #133

- **The roadmap's 5b row.** It conflicted with this branch's reconciled row. The resolution keeps the reconciled row
  and adds #133's sentence: O171's ruling, OD-C19 (O170) and D86 (OD-I14).
- **Step 8 (`next_steps/8_tile.md`).** #133 added a direct-control item (O171 R3) to the checklist's "Step 8", for
  the client step that first sends a held thing's act. The brief gains it as item 5, with the open click-to-move
  question to ask before the exit script needs it, and the cut's item numbers follow. The debug-key line said "the F
  row", which now names `kindle`'s key in `client_rendering.md` §3, so it says "the function keys (F1 to F12)".
- **Unchanged, checked:**
  - Step 9 already serializes the actor table's `held_item` (O171 R1's held item).
  - Step 7 starts after 5b's code, so a held thing's acts on the wire are 5b's contract, not step 7's.
  - 6.1b's "5b's sphere `kindle`" reads as 5b leaves `kindle`, now a held thing's act (`fire_model.md` §5.4).
  - Question 2 stands. O171 settles the 5b brief's input 2, not the 5b design's questions 1 and 4.
- **Left to the 5b design, not a brief.** Whether a held thing moves with its body, and so whether K1's `shift` or
  K2's poses must carry it. K1 starts after 5b's code and reads the answer. K2 starts on S1, which doesn't wait for
  5b, so its brief now says a held thing's pose isn't its to decide, and that it stops and asks if it needs the answer
  first.
- **Lessons and ids.** No brief cites lesson 70 or 71, O170 or O171 by number apart from the edits above, and this
  branch mints none.

## Merging `main` at `e28b94e` (#128, #137)

- **The roadmap's next-steps table.** Its "4 clean-up" row conflicted. The resolution keeps this branch's rows and
  marks the clean-up done in the Lock row's style: "Done: #137 (`e28b94e`)", followed by #137's account of what went.
- **The budget brief's item 4.** #128 added a fourth reader of `DEFAULT_BUDGET` in stage 1c,
  `spikes/specgen1c/tests/test_specgen1c_sentences.py`. The brief now names the readers as of `e28b94e` and gives the
  `git grep` that finds them, so a later reader isn't missed.
- **Checked, unchanged:** #128 doesn't touch `place_verdict` (question 14), and #137 changes no file a brief edits.

## Merging `main` at `0e8a025` (#140, the 5b design)

- **The roadmap's phase table.** #140 changed only the 5b row, and this branch had rewritten rows 5a to 9. The
  resolution keeps this branch's rows 5a, 6, 7, 8 and 9. The 5b row now says the design merged with round 1 and its
  fold, and that its review questions 1–4 and `bodies.md` §14's Q1–Q3 and Q5 are unruled. Its one delta round waits
  on the four. The next-steps table's "5b design" row records the same.
- **Wording #140 made stale:** question 2 here and the sweep brief's "while `phase1/bodies-design` is open".
- **A correction of this branch's own text:** step 8's brief said `bodies.md` §14 Q5 had been "ruled". It never
  was: `bodies.md` marks it open, and no decision record rules it. The brief now says it was open at `0e8a025`, and
  to read the ruling in the tree or ask.
- **Step 9's index columns.** #140 changed `tile_and_client.md` §2.2: `held_item` (u8) became `held` (u32),
  derived from the item table's `holder`, and `posture` is a new 1-based index. The brief now lists `posture` and
  saves a hold as `holder`.
- **Checked, unchanged:** #140's in-place edits touch none of the sections the 5b review's Q1 would add (tile §1.3
  and §6.2, `sem_stimuli.md` §4.1 and §11.1, `boundaries.md`, `sim_core.md`, `client_rendering.md` §4.1); and the five briefs' readings of the 5b design's Q1 (scope) and Q4 (the bodies tables'
  carrier) match the merged README's numbering and options.
