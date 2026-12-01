**Executor review: phase6/specgen1b-rule1-drift, origin/main..ce58286**

**A correction to the brief first.** The commit message at ce58286 lists no mutations. Its whole text is "WIP: rule 1 reads delivery; the A3 rerun is held to stage 1's replies (proofs pending)" plus the Co-Authored-By line. The "14 mutations, all red" account is not in the tree, so I have treated the guards as unproven and tested them myself.

## What ran

- **Scratch copies.** Two `git archive ce58286` copies, each committed as its own repo, under `<scratchpad>/review/r1drift/executor/` (`repo/` and `mut/`). I made no edits to the worktree. Both copies were checked clean with `git status` after the mutation runs.
- **Full package suite.** `spikes/specgen1b/tests` on the base copy, run with the worktree's `.venv` and `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider -p no:hypothesispytest`: **370 passed in 737.92 s**, no failures.
- **Mutation runs.** 25 mutations through a script (`<scratchpad>/review/r1drift/executor/mutate.py`). Each one does a single exact replace, runs the relevant tests (by `-k`, or the whole scorer or runs module), then restores the file.
- **Statistics simulation.** Coverage of the 98.75% percentile bootstrap at the precision bar (`sim.py`), plus Clopper-Pearson bounds from scipy for comparison.
- **Stage 1 data.** Read stage 1's `R-A3-dev.jsonl` and `S-A3-dev.jsonl`:
  - their SHA-256 match the pins in `instrument.yaml`;
  - each has 150 seed-0 rows covering 150 distinct prompts;
  - there are no context overflows and no `length` finishes at seed 0;
  - 51 R prompts and 112 S prompts have two or more attempts.
- **Traced paths:**
  - `scorer.score` → `runset.load` → `drift.compare(paths, inst, protocol.load_arms())`;
  - `--decide` → `_labels` → `require_complete` → `require_labels` → `decision` → `rule1_arm` → `stats.rate`.

## Findings

### SHOULD-FIX 1: the precision bound is not at its stated level at the n rule 1 will see
`scorer.py::rule1_arm` (via `stats.py::rate`)

**What happens.** Precision is now bootstrapped over candidate prompts only. With one sample per prompt per arm, that is a plain binomial proportion over n_c prompts, and n_c is small: O106 reports n = 43 for R and 32 for S. The percentile bootstrap undercovers a binomial proportion near its bar at that size.

I simulated 3,000 replications at a true precision of exactly 0.8, with 4,000 resamples each and the scorer's tail of `100*(1-0.9875)/2`. This is the probability that the 98.75% lower bound reaches 0.8, against a nominal 0.625%:

| n_c | P(lower bound ≥ 0.8) | multiple of nominal |
|---|---|---|
| 30 | 4.6% | about 7× |
| 45 | 3.7% | about 6× |
| 60 | 2.5% | about 4× |
| 178 (the old C1 bound's size) | 0.93% | close to nominal |

**Why it matters.** Summed over the four arms, the chance of a false caller candidate can reach about 15–18%. The rule claims a family-wise one-sided 2.5%. All-yes is degenerate: 30 out of 30 gives a bootstrap lower bound of exactly 1.0, while Clopper-Pearson gives 0.844.

**Why this diff causes it.** Plan §6 already used the percentile bootstrap. Moving rule 1 from C1 over 178 prompts to a ratio over about 30–60 candidates is what makes it materially liberal.

**Today's risk.** Small: stage 1's measured precision of 0.19–0.26 is far from 0.8. But the bound the rule reports is not the one it claims.

**Possible fix (unverified).** An exact binomial bound for precision, since there is one sample per prompt. This is a method choice for the owner or the plan.

### SHOULD-FIX 2: the split guard in drift is load-bearing and no test holds it
`drift.py::compare`, the `head["run"]["split"] != "dev"` test (mutation M5 survived; whole scorer module, 82 passed)

**What would break.** Plan §4 runs the A3 rerun "once more on the test set at the final test". If the split condition were lost, a final-test `score` would look up test prompt ids in stage 1's dev reference (`reference[pid]`) and crash with a raw `KeyError`, not a `FileRefused`.

**Why no test catches it.** No test sends a test-split A3 rerun through `score` or `drift.compare`. The two tests that build one (`test_a_run_set_is_one_split_...` and `test_the_a3_reruns_alone_are_one_split`) call only `runset.load`.

**Related, M6.** The `what != "a3-rerun"` half of the condition also survived. That one is equivalent today: no other run kind has split `dev`, so the half is redundant.

**Possible fix (unverified).** Add one assertion that `drift.compare([test-split A3 rerun]) == {}`.

### SHOULD-FIX 3: drift's class comparison disagrees with its documentation, and two of its branches are untested
`drift.py::_m1_class` (mutations M8 and M7 survived)

**(a) What "agrees" means.** `_m1_class` returns `(verdict.klass, verdict.code)`, so `m1_class_agrees` counts prompts whose class *and refusal code* match. O106, plan §4, the README and the drift docstring all say "the same M1 class". Two replies that are both `refused`, with different codes, count as differing. Mutation M8, which drops the code, stays green. Either the code or the documentation is wrong, and no test settles which.

**(b) Overflow handling.** M7 (ignore `context_overflow`) survived. If the rerun overflows (raw `""`, finish `None`), the mutated code classes it as `parse_failure`, not `truncated`, and reports a false disagreement. Stage 1 has no overflows at seed 0, so only a fixture can exercise this branch.

**Duplicated logic.** The branch is a copy of `outcomes.py`'s overflow-to-`length` rule and `score.py`'s, kept in a third place. That is for the Architecture lens to judge.

### NIT 1: a precision branch is unreachable on the shipped path and untested
`scorer.py::precision_value`, the `o.key not in lab` branch (M11 survived)

Counting an unlabelled candidate as 0 stays green. On the shipped path `require_labels` refuses first, so the branch is unreachable there, but `rule1_arm` called on its own drops unlabelled candidates silently.

### NIT 2: no test for an arm with no C1 candidates
`scorer.py::rule1_arm` (M17 survived)

Treating `lo is None` as a pass stays green. It is masked by design, because an arm with no candidates has cost 0, so it can never become a candidate. The edge case is still never tested directly. I traced it by hand: precision is `{rate, lo, hi: None, prompts: 0}`, cost has lo = 0, and `candidate` is False. Correct.

### NIT 3: stale docstring
`stats.py` module docstring

It still says "98.75% for rule 1's four lower bounds". There are now eight (two per arm), each still at 98.75%. The level is right; the count in the text is stale.

### NIT 4: O106's numbers don't reconcile
`docs/design/decisions/npcs_and_sem/O106-*.md`

Cost 0.33 for R over 150 seed-0 prompts would be about 49.5 candidates, but the record gives n = 43 (S: 0.24 × 150 = 36 vs 32). The two numbers may come from different denominators: all 8 seeds, or the labelled subset. I couldn't reproduce them. The record should say how they were measured. Unverified.

### NIT 5: a robustness gap that can't trigger today
`drift.py::compare`, the `reference[pid]` lookup and `attempts[-1]`

A prompt missing from stage 1 would raise `KeyError` and empty attempts would raise `IndexError`, not `FileRefused`. Neither can happen today: the pins fix the file, it has all 150 dev prompts with at least one attempt each, and `runset` holds the rerun to the dev pool and seed 0.

## Checks that came out right

- **Intersection argument.** It is an intersection-union test: an arm is a candidate only if both one-sided nulls are rejected, so the arm-level error is no larger than either test's. No further correction is due within an arm, and Bonferroni over the four arms keeps the family. The argument is correct; only the bootstrap's level (SHOULD-FIX 1) undermines it.
- **What precision counts.** Precision counts only C1 candidates (M10 is red). C1 candidates carry weight 1.0 in `labelsets.test_items`, so leaving the weight out of precision is correct; M16 is equivalent.
- **R and S both present.** `compare` loops over files and sorts the output by model. R is exercised only by the "can't be read" refusal, not by a comparison; that is fine given the pins.
- **Test-split A3 rerun.** It is skipped correctly, but see SHOULD-FIX 2.
- **Freeze list.** `drift.py` is in `FROZEN`, and the freeze manifest test holds it (M25 is red).

## Mutation tally: 25 run, 17 red, 8 survived

**Red (17):**
- M1: no digest check
- M2: no seed-0 filter
- M3: class read from the first attempt
- M4: identity compared on the last attempt only
- M9: differing prompts not recorded
- M10: precision counts non-candidates
- M12: `any` instead of `all`
- M13: cost bar dropped
- M14: precision bar dropped
- M15: rule 1 read at level 1
- M18: drift dropped from `score` (CLI test)
- M19: pins check dropped
- M20: pins allowed as a subset
- M21: hex check dropped
- M22: bar check dropped
- M23: a bar of 1.0 allowed
- M25: `drift.py` removed from `FROZEN`

**Survived, and a real gap (3):**
- M5: split filter dropped (SHOULD-FIX 2)
- M7: overflow ignored (SHOULD-FIX 3b)
- M8: class compared without its code (SHOULD-FIX 3a)

**Survived, but equivalent or masked on the shipped path (5):**
- M6: `what` filter dropped (redundant with the split filter)
- M11: unlabelled candidate counted as no (`require_labels` refuses first)
- M16: precision weighted by label weight (candidate weight is always 1.0)
- M17: a missing lower bound counted as a pass (the cost bar masks it)
- M24: float-type check dropped (no int or bool lies strictly between 0 and 1)

**Counts:** 0 BLOCKER, 3 SHOULD-FIX, 5 NIT.
