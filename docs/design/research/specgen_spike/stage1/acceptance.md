# Stage 1: M1, acceptance

Part of stage 1's results; the decision and the index are `../results.md`. Rates are the plan's: prompt-clustered
95% bootstrap intervals (`../plan.md` §5).

## M1, acceptance

M1's rate leaves the impossible stratum out (dev n = 1,016 per cell; held-out n = 344), and M8 reports that stratum.

| Cell | Dev | Held-out |
|---|---|---|
| S-A0 | 0.32 [0.27, 0.38] | 0.32 [0.23, 0.42] |
| S-A1 | 0.36 [0.31, 0.41] | 0.34 [0.25, 0.44] |
| S-A2 | 0.29 [0.25, 0.33] | 0.30 [0.23, 0.37] |
| S-A3 | **0.55 [0.50, 0.59]** | **0.54 [0.47, 0.63]** |
| R-A0 | 0.53 [0.47, 0.59] | 0.51 [0.42, 0.61] |
| R-A1 | 0.54 [0.47, 0.60] | 0.53 [0.44, 0.62] |
| R-A2 | 0.73 [0.68, 0.78] | 0.69 [0.62, 0.77] |
| R-A3 | **0.95 [0.94, 0.97]** | **0.92 [0.88, 0.96]** |

- **Held-out agrees with dev:** in every cell, dev's rate lies inside held-out's interval. Held-out's point lies inside
  dev's interval in every cell but R-A3, where 0.924 is below dev's 0.936. §6 reads dev only.
- **Each model fails in its own way.** Of 1,200 dev samples, A3's final classes are:
  - **S:** accepted 597, `out_of_range` 487, `too_small` 86, `over_budget` 30.
  - **R:** accepted 884, `too_small` 241, `out_of_range` 40, `over_budget` 35.

  `too_small` passes M1 when every other check holds (D34, plan §5), so it is counted as the world's outcome. The
  samples that fail M1 are R's 75 (`out_of_range` 40, `over_budget` 35) and S's 517 (`out_of_range` 487,
  `over_budget` 30).
- **The arms:**
  - **The grammar, A1 against A0, changes little** (S 0.32 → 0.36, R 0.53 → 0.54). A0's own classes, which the grammar
    removes (parse failures, unknown fields, truncation), were a small share.
  - **The examples, A2, help R (0.73) but hurt S (0.29).** S under A2 gives `out_of_range` 637 times in 1,200.
  - **The retries, A3, are the largest step for both.**
- **By stratum (S-A3, dev):** barriers 0.67, furniture 0.51, glass 0.42, mixed 0.56. R-A3 is 0.92 to 0.97 in each.
