# Stage 1c build piece 1, delta 2: fold

The report is `build1_delta2.md`, which reviewed commit 691a5dc's delta 1 fold. It found no blocker and no
should-fix, and four nits. It set every delta 1 status. One of them corrects the author's table: ET N1 was marked
folded, but its second half (a pack whose `r1_h3` has another shape is blamed on `formats.yaml`) was still open. That
half is N-A below.

The author folded all four nits. Mutation scripts: `<scratchpad>/fold1c/mut_d3.py` and `mut_d4.py`.

| Id | Finding | What was done | Proof | Reviewer status |
|---|---|---|---|---|
| N-A | A pack whose `r1_h3` is null, `{}`, or missing a copied value is blamed on `formats.yaml`, and the mismatch message says "pack 4's" whatever the pack | `parts.py::_pack_owners` reads every owner value inside the pack's own refusal, so `_copies` walks only `parts_1`. The mismatch message names `pack_path.name`. `test_the_formats_file_is_refused_by_name_against_a_pack_whose_r1_h3_is_another_shape` has five rows | 3 rows red with the owners read outside the refusal | open |
| N-B | The arbitrary-input property never reaches `insert`'s `r1p` path, and its floor was a round number | An `_R1P` arm: arbitrary `r1p` replies without parts must get the list in both modes. `R1P_FLOOR = 63`: measured 95 of 600, the floor a third below. The author first guessed 150 and wrote 100 before measuring; that run went red at 95, so the floor now comes from the measurement | red with the arm dropped; red with `insert`'s `r1p` path returning the reply as is | open |
| N-C | A sentence with a conversion or format spec (`{round!z}`, `{round:{x}}`, `{round:Q}`) loads, then fails when filled | `feedback.py::_fields` refuses any slot with a conversion or spec; three rows | 3 red with the check off | open |
| N-D | Plan step 3 says "pack 5's r1 schema", but the code reads `r1_h3`; three lines run past 120 characters | "pack 5's `r1_h3`"; the lines are rewrapped (none is over 120 now) | wording | open |

Results:
- `pytest spikes/specgen1c`: 218 passed.
- `ruff check` on src, tests, scripts and both spikes: clean. ruff format: clean.
- The plan is 2,151 words.
