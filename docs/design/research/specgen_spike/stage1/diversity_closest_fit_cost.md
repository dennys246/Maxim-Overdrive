# Stage 1: M7, M8 and M9

Part of stage 1's results; the decision and the index are `../results.md`. Rates are the plan's: prompt-clustered
95% bootstrap intervals (`../plan.md` §5).

## M7, M8 and M9

- **M7, diversity (dev, per prompt, among M1 passes):** distinct `SpecId`s average 4.6 of 8 for S-A3 and 7.3 for
  R-A3. Vendi at order 0.5 is 4.2 and 6.5, and at order ∞ 2.6 and 3.5. 7 and 1 prompts have fewer than 2 passes.
  S-A2 is the least diverse cell (3.3 distinct).
- **M8, impossible prompts accepted (dev, 23 prompts):** S-A3 0.70 [0.58, 0.80], R-A3 0.85 [0.76, 0.92]. By the
  limit each prompt breaks, R-A3 and S-A3 are: extent 0.88 and 0.66, mass 0.77 and 0.84, primitive count 0.92 and
  0.58. A0 accepts 0.11 in both models. **Closest fit** (12 of its 20 S-A3 items pass M1 and were labelled, E11):
  3 yes, 7 partly, 2 no, a rate of 0.25 [0.00, 0.55] over 8 prompts.

  Under A1–A3 the grammar bounds a box at 300 cm, so extent acceptance partly measures the grammar (§5).
- **M9, cost on the mini (dev):**

  | Cell | Tokens / sample | Seconds / sample | Tokens / M1 pass | Seconds / M1 pass | Cell total |
  |---|---|---|---|---|---|
  | S-A3 | 5,074 | 16.6 | 8,915 | 29.2 | 5.5 h |
  | R-A3 | 2,830 | 66.0 | 3,019 | 70.5 | 22.0 h |

  S-A3 spends more tokens per sample than R-A3, because it retries more: 599 of S's 1,200 samples used all 4 attempts,
  against 119 of R's. **Per good spec** (E8), over every sample drawn for the paired set, failures included: S-A3
  84,379 tokens and 258.0 s (7 good), R-A3 12,754 tokens and 278.3 s (20 good). A good spec from R costs about a
  seventh of S's tokens and about the same wall time. The trend set gives S-A0 13,524 tokens and 131.1 s and S-A1
  12,472 and 104.4 s, each on one good spec (n = 1); S-A2 has none, and R has no trend cells (`null`). **Owner,
  2026-11-29:** E8's "labelled set" means the drawn paired and trend items, failures' cost included, M8 left out (its
  "yes" answers "closest fit"). E8's literal reading, the labelled samples only, gives S-A3 27,165 tokens and 74.4 s
  on the paired set and R-A3 11,177 and 249.9 s; it leaves out every sample failing M1, which were never labelled. A
  first scoring used that reading and added M8's three yeses to S-A3; `score.py::good_on_labelling_sets` now applies
  the ruling.
