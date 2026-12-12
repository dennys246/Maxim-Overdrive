# Delta review: the S-3 fold (commit ed7ff83)

I ran everything in my own export, `<scratchpad>/s3rev2` (a `git archive ed7ff83`), with the worktree's interpreter.
I restored each mutation and diffed it clean. Baseline: `451 passed`.

**Counts: 0 BLOCKER, 0 SHOULD-FIX, 3 NIT (new).**

## Reviewer statuses

| Id | Status | Read from the tree |
|---|---|---|
| S1 | fixed | The record now has a whole-view token table (legend, titles, rows) in both forms. Its arithmetic holds: 16,384 − 4,096 = 12,288, and 10,082 + 5,844 = 15,926, which is more than 12,288, so the record's "won't fit at `engine-1`" is right. `engine-2` is `-c 32768` (`engine.yaml`), so "doubles the context" is right too. Plan question 12 cites 5,844 and still sends T3 to `view-1a` when `view-1`'s tokens break the context, which matches the record. The record says the cost was not measured before the change and that the owner rules on it, which is honest. See N-a and N-b on wording. I could not check the token counts themselves: I had no tokenizer and made no server call. |
| S2 | fixed | The record now gives both changed lines. The `inside` line charges a token only for its non-space characters inside the cells' span. That would charge 1 for `" ."` and 2 for a token covering two cells, so with the printed script and these two lines the 0/0/0 row can be rerun. |
| N1 | fixed | `test_the_legend_tells_the_model_the_cells_are_spaced`. Mutation, e057624's legend put back: `1 failed, 450 passed`, and the failure is that test. A legend changed to "two spaces between cells" also goes red (`1 failed`). Removing the row spacing (`"".join`) still turns 5 tests red. |
| N2 | fixed | The new legend reads "after its label, a row is one character per 10 cm cell, a space between cells … Each row's label is its cells' lower edge in cm". That is accurate for the label, the cells and the spaces. |
| N3 | fixed | Plan question 14 now reads "… an empty cell as ".", one space between cells, each row led by its lower edge in cm". The plan is 2,500 words both before and after the fold (`check_plan.over_budget`, `len(text.split())`), so it hasn't grown. |
| N4 | deferred (trigger: step 5, where the pipeline and instrument are frozen) | Step 5's "Deferred here" starts "the pipeline digest covers the view's legend and headings (S-3 N4)". That trigger is right: no run uses `view-1` before step 5. |

The committed `step2_s3_review.md` is byte-identical to my report and holds no home path.

## New findings (NIT)

**N-a. `step2_exit_test.md` ("What spacing costs"): "Spaced, a cell costs about two tokens (a space and a character)"
is contradicted by the record's own table.** About 2,700 empty cells cost 3,144 tokens, all labels, legend and
titles included. Taking the overhead the unspaced rows imply (about 500 to 550 tokens), an empty spaced cell costs
about 1 token (`" ."`). A digit cell costs about 2 (5,844 for a solid part). Failure scenario: someone sizing
`engine-3` or a T3 round from "two per cell" overestimates mostly-empty views by about 2×, and the record says
nothing about letters (`" a"` likely 1). Fix: "a digit cell about two tokens (a space and the digit), an empty cell
about one (`" ."`)". This is inferred from the table; not run on a tokenizer.

**N-b. `stage1c_plan.md` question 12: "spaced, three 30 × 30 grids take 5,844 tokens".** That figure is the
worst-case row of the record (one solid digit part), legend and titles included. An all-empty view takes 3,144. The
commit message says "up to"; the plan doesn't. Fix: "up to 5,844 tokens".

**N-c. `stage1c_plan.md`: the trims made to stay at 2,500 words change more than S-3 needs.**
- Question 12 lost "Ruled", leaving only "(O164; …)", so whether it was ruled is now ambiguous.
- Question 16 lost "re-derived by the scorer". Step 5's `scorer.py` bullet ("re-derives every outcome from raw
  replies") still covers it, so no contract was lost.
- Questions 10 and 13 and "Step P notes" are rewordings with the same meaning; I checked each.

Fix: put "Ruled" back, for example by trimming elsewhere. Unverified against the word count.
