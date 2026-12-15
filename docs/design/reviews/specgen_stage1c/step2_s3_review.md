# Review: stage 1c step 2, S-3 (commit e057624). Lenses: Executor, Wire integrity, Architecture

Scope: `git show e057624` (grids.py, test_specgen1c_view.py, step2_exit_test.md). Mutations ran in my own export
(`<scratchpad>/s3rev`, `git archive 8708016`) with the worktree's interpreter; each was restored and diffed clean.
Baseline: `450 passed`.

**Counts: 0 BLOCKER, 2 SHOULD-FIX, 4 NIT.**

## What I checked and found sound

- **Readers of the grid text (Q1).** The only producer is `grids.grid`. The only consumer in code is `view.render`
  (`lines += grids.views(...)`), which joins lines and never measures them. No code parses, bounds or measures a row
  or the whole view outside the tests. Tests: `_cells` (now splits and asserts), `STOOL_VIEW` (updated), and
  `test_each_row_is_led_by_its_cells_lower_edge_in_cm`, whose one-cell rows (`" 35 0"`) don't change. The
  `len(...) == 30` check in `test_an_object_wider_than_30_cells_is_refused` goes through `_cells`, so it still counts
  cells, not characters. I searched docs/, spikes/ and tests/ for committed grid examples (`^ *\d{1,3} [0-9a-f.]{3,}$`,
  "Top (from above") and found only the test's own. The pack and text files (`texts_05.yaml` "Its view:", the round
  goal) describe the view without any grid detail, so no prompt text disagrees. The legend in `grids.LEGEND` is the
  model's only description of the grid, and it was updated.
- **The replay numbers.** `p04-tuning-k04-S-B3.jsonl` has 20 samples and 74 attempts, and its header holds
  `10cc391b…61e1`, the SHA-256 the record gives. 691 = 289 + 102 + 300 adds up.
- **The guard (Q4).** I replaced `" ".join(row)` in `grids.py::grid` four ways: `"".join` gave 5 failed, two spaces
  gave 5 failed, a tab gave 5 failed, and a trailing space gave 8 failed. So the guard is real for the row form, and
  the commit's "Red: 5" reproduces.
- **Versions (Q3).** No stage 1c run exists yet: there is no specgen1c runs directory, and T3 runs at steps 4 and 5.
  So `view-1` has never been recorded, and changing its text in place needs no version bump. The pipeline digest
  (`records.py::PIPELINE_KEYS`) covers no view code, so no digest moves either. That gap was there before this
  commit; see N4.

## SHOULD-FIX

**S1. `step2_exit_test.md` (S-3 section): the spaced form's token cost is not recorded, and it may double for
digits.** Plan question 12 makes `view-1a` the fallback "if `view-1`'s tokens break the context", and brief §6 sizes
each `engine-N` to "the longest prompt of their call kinds". The record says "every cell is its own token" but gives
no token count for a spaced view.

Failure scenario: Qwen-family pre-tokenizers split each digit on its own (the record confirms this: "digits stay one
per token"). They also keep a space before a digit as a separate piece, while `" ."` and `" a"` stay one piece each.
If so, a digit cell now costs two tokens (`" "`, `"0"`), where unspaced it cost one. The worst case for three 30 × 30
views of digit cells goes from about 2,700 tokens to about 5,400, plus labels. Character count is certain: a full row
is 3 + 1 + 59 = 63 characters, so 90 rows come to roughly 5,800 characters. A round prompt carries the rules, the
request, the object and the view. At `engine-1` that leaves 16,384 − 4,096 = 12,288 tokens for the prompt, and stage
1b's longest R prompt is already 10,082. So step 4 or 5 could meet an overflow, or a needless switch to `view-1a`,
that this step's record could have predicted.

Fix: rerun the same probe and record the tokens for a full 30-cell digit row, dot row and letter row in both forms,
plus a worst-case three-view total. Unverified: no tokenizer is available here, and I made no model or server call.
The digit-space split is my reading of the Qwen2 pre-tokenizer regex, not a measurement on Qwen3.5.

**S2. `step2_exit_test.md` ("The probe, as run"): the spaced result's code isn't shown, and the metric shown would
not give 0 on spaced text.** The script counts `inside > 1` characters of a token within the cells' span. On spaced
text, a `" ."` or `" a"` token puts 2 characters inside that span, so the script as printed would flag nearly every
spaced row. The 0 / 0 / 0 row depends on a variant that is described in one parenthetical ("counts non-space
characters as cells") but not shown. The record calls this "as run", yet the evidence behind the code change cannot
be rerun from it. Fix: show the variant, for example `inside = sum(1 for ch in text[max(lo,start):hi] if ch != " ")`,
or one script that takes the form as an argument. Unverified: needs the served tokenizer.

## NIT

**N1. `grids.py::LEGEND`: no test holds the text.** I reverted the legend to "each character is a 10 cm cell" (no
"one space apart") and got 450 passed. The tests compare against `grids.LEGEND` itself, so the model's only
description of the grid can drift from the row form unseen. Fix: one assertion that the legend states the
spacing, for example `assert "one space apart" in grids.LEGEND`. Verified only that the mutation survives today.

**N2. `grids.py::LEGEND`: the wording is literally wrong.** "Each character, one space apart, is a 10 cm cell" is
false of the separating spaces and of the label digits, which are characters too. Since the legend is model-facing,
say it exactly: "each cell is one character, the cells one space apart: …". Unverified.

**N3. `stage1c_plan.md` question 14 ("The grids:") holds the row format but not the spacing.** Question 14 lists the
index symbols, ".", and the lower-edge label. Step 2's bullet only says "if they do, space them" (a condition), so
the outcome now lives only in `grids.py`'s docstring and the record. If question 14 owns the grid format, add "cells
one space apart (S-3)" there. That is a handful of words, within the plan's budget. Brief §5 item 4 ("character
grids") stays true and needs nothing.

**N4 (pre-existing, outside this diff). The view's model-facing text is in no pipeline digest.** The legend and the
view headings live in `grids.py`/`view.py`, not in `TEXT_FILES`, so an edit to them (this commit is one) moves no
`pipeline`. Only the version name `view-1` and the tree provenance would tell two runs apart. Harmless today because
no run has used `view-1`. Once step 5's instrument freezes, a later edit like this one must become `view-2`, and
nothing enforces that. Worth a line in the step 5 checklist. Not a fold for this commit.

## On the probe's soundness (Q2)

- **Unspaced verdict: sound.** Any merge answers S-3's question, and pairs (all 289) plus pure runs to 30 cover
  every transition and every block, which is how real views look (long same-symbol runs).
- **Random rows: not representative, but not needed.** Each character is drawn nearly independently (a random choice
  of alphabet per character), so the rows alternate far more than real, blocky views do. The pairs and runs already
  cover the real structure, so the random rows add little and the conclusion doesn't depend on them.
- **Blind spots that don't change the verdict:**
  - A token joining the label's last digit to the first cell has only 1 character inside the cells' span, so the
    probe doesn't count it. Digits split singly, so it is unlikely.
  - Rows were tokenized alone, without the `"\n"` before and after them. A piece like `".\n"` joins one cell to the
    newline, not two cells.
  - Only the label `" 20"` was tried. Every label is 3 characters right-aligned, so this is fine.
- **Overstatement, mild.** "Hiding cells in 237 of 300 random rows" counts rows with a multi-cell token. Whether a
  model loses count on them was not measured. The record's own phrasing, "a model counting a width would have to
  split them", is the accurate one. "Spaced, every cell is its own token" may be true only as "no token spans two
  cells" if digits cost two tokens (S1).
- **The replay claims check out** against the run file: 20 samples, 74 attempts, the header's SHA-256.
