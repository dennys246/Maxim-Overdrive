# Stage 1c step 3, delta 1: fold

Delta 1 reviewed the round 1 fold (`80e8e22..7929305`) with two readers: Executor with Trust boundary, and
Architecture with Wire integrity and Determinism. Their reports are `step3_delta1_*.md`; the statuses they set on
round 1's rows are in `step3_round1_fold.md`'s reviewer column. Delta 1 found 0 BLOCKER, 2 SHOULD-FIX and 9 NIT,
some seen by both readers.

A correction of the round 1 fold: it said the geometry `grammar` mutants had no code left. They had: the value became
the literal `grammar=True` at two sites, and setting either to `False` passed every test (D2).

Each "red" below was run in the tree with `PYTHONDONTWRITEBYTECODE=1` and the file restored. Every mutant from round 1
(both sets) and the delta 1 reader's 30 (its own harness and list) was rerun against this fold. All are red except:
two equivalent ones the reader named (`DECLINED` put back into `_ends`; `sorted` removed from `fed_back`, where the
check's own order is already by step); and the reader's three warning mutants, whose text this fold changes, rerun on
the new text as seed 0 and an empty prompt, both red.
The proposed statuses are **the author's**; a delta round, if run, sets the reviewer column.

| Report | Id | Finding | What was done | Author's proposal | Reviewer status |
|---|---|---|---|---|---|
| Exec | D1 | Stage 1b's faults before the count: unguarded | The reader's test: one leg 2 cm into the seat gives `parts_overlap` then `parts_count`, fed back in that order. Red: count sentences first | fixed | |
| AWD | SF-A | No step owns the hosted path for T2's and T3's loops | Plan step 6's Files: "T2's and T3's loops reading A0 and ending on a decline" | fixed | |
| AWD | SF3 (open) | O164's "every list refusal is counted by code" in no step | Plan step 5: the runner "counts a step's list refusals by code (O164)", `parts_budget` among them | fixed | |
| Exec | D2 | The `grammar=True` literals: unguarded | The reader's test: a fenced geometry reply is a `parse_failure` (A3 reads the whole reply). Red: each literal `False` | fixed | |
| Exec | D3 | The refusal "by flags" could be by name | A renamed B3 runs a passing sample. Red: refuse unless named B3 | fixed | |
| Exec | D4 | The warning's seed isn't a sample (every prompt runs at seeds 0 to 2) | The warning names the prompt's first 40 characters and the seed. Red: an empty prompt; seed 0 | fixed | |
| AWD, Exec | NIT B, D5 | Plan step 3: "). both"; "counted per sample and per step in the record" | "Both"; "counted per sample" (step 5 owns the step's count) | fixed | |
| AWD | NIT C | Same as D5's second half | Folded with D5 | fixed | |
| Exec | D6 | Step 2's S-3 note changed with no fold row | This row: the note now reads "done", O165d owning the measurement and ruling | fixed | |
| Exec | D7 | The budget test's name and `budget_refusals`'s docstring describe the removed role filter | Test renamed `test_the_budget_count_counts_only_parts_budget_refusals`; the docstring's "(only a list call has one)" removed | fixed | |
| AWD | NIT D | Same docstring, stale once step 4's rounds carry `parts_budget` | Folded with D7. Step 4's per-role count (N6) stays step 4's | fixed | |

The plan is 2,495 words after this fold.
