# Spec-gen stage 1 results: Executor review

**Scope read:** `results.md`, the four `scores/*.json`, all 16 `runs/*.jsonl` and both window logs, `posthoc.py`, the `score.py` diff, plan §5 and §6, and errata E8, E11 and E17. I recomputed every number in `results.md` from the JSON and JSONL using stdlib python3. For §6 and the slack analysis I imported the spike modules with the worktree venv and loaded only the S-A3 and R-A3 dev files. I did not rerun the full scorer. All scripts and output are in `<scratchpad>` (`recount.py`, `slack.py`), and nothing was written in the repo (`PYTHONDONTWRITEBYTECODE=1`).

**Summary:** 1 BLOCKER, 5 SHOULD-FIX, 6 NIT. Almost every number in the tables and bullets is right and correctly rounded. Three things are false: the 25,600 sample count, the "c is the largest flag" claim, and M2/M4 numbers presented as true of "every cell" when they hold only on dev. The k = 2 slack share is off by about 1.2 SE, and it can be computed exactly. The causal conclusion in the Post-hoc section is stated more strongly than the analysis supports.

## BLOCKER

**B1. `results.md` § What ran, "0 of 25,600 disagree".** The records hold 12,800 samples, not 25,600: 8 cells × 1,200 dev plus 8 × 400 held-out. `recount.py` counts 12,800 samples and 16,622 attempts, and neither figure is 25,600. The scorer's counter, `m1.recorded_class_disagrees`, is 0 in `dev_full.json` and 0 in `heldout_full.json`, so the true statement is "0 of 12,800". *Failure scenario:* a reader who checks the headline reproducibility claim finds a count twice the size of the data and stops trusting the rest. This is a false number in a results record. Under the first principle it is a BLOCKER, even though the fix is one word.

A related caveat: `score.py::m1` compares only `klass` (accepted, refused, truncated or outside_world), not the refusal code. That matters because `too_small` passes M1 while `out_of_range` does not. I rebuilt each cell's `refused:code[:field]` breakdown from the recorded last attempts, and it matches `m1.classes` exactly in all 16 cells, so the claim does hold at code level too. But the scorer did not check that; I did. Say "0 of 12,800 disagree on class; the per-code breakdown also matches", or leave it at class.

## SHOULD-FIX

**S1. The `--check` digest is not the digest of any committed output (§ What ran, and "complete and reproducible … (`score.py --check` passed)").**
- The digest given is `aef16915…4428`.
- The committed files' SHA-256s are `dev_full.json` f8c8a537… and `heldout_full.json` 1b5423e8….
- `score.py::check` hashes its own temporary outputs, so the check run used arguments different from those behind `dev_full.json`. Most likely it ran without `--m3 --m5`, or with a labelling dir.
- Only dev was checked.

*Failure scenario:* the determinism claim does not cover the committed numbers, and M3/M5, the slowest and most numerical paths, may never have been run twice. Fix: state the exact `--check` command and say what its output omits, or rerun `--check` with the flags behind `dev_full.json` so the digest is that file's. Unverified which flags were used; only the author's shell history has them.

**S2. Two dev-only claims in § M2 and M4 are worded as if they hold everywhere, and held-out breaks them.** The section never says "dev", unlike M5, M7, M8 and M9.
- **M2:** on held-out, degenerate S-A2 is 0.165 and S-A3 is 0.134, outside "0.08 and 0.13". Held-out (b) S-A3 is 0.016, above "at most 0.006". The held-out thin fraction is 0.89–0.98, not 82–94%.
- **M4:** held-out S-A3 is 0.984, so "0.99 to 1.00 in every cell" is false on held-out.

*Failure scenario:* a reader applies the M2 and M4 ranges to both splits. Fix: write "(dev)" in the section heading, and either give the held-out ranges or say they are wider.

**S3. "The part that floats (c) is the largest flag" (§ M2) is false in two dev cells.**
- S-A3: c = 0.041, a = 0.056.
- S-A0: c = 0.049, a = 0.052.

c is the largest flag for R and for S-A1 and S-A2 only. Fix: "for R, c is the largest flag; for S-A3, (a) is."

**S4. Post-hoc 1's shares at k = 1 and k = 2 can be computed exactly (`posthoc.py::slack`).** k = 1 has 106 cases and k = 2 has C(106, 2) = 5,565. `slack.py` enumerated both using `score.decision` with all-yes labels:

| k | 200-draw share in `results.md` | Exact share |
|---|---|---|
| 1 | 0.955 | 101/106 = **0.953** |
| 2 | 0.045 | 368/5,565 = **0.066** |

The k = 2 estimate is 1.2 SE low, and an exact value removes the "approximate" caveat. The k = 1 enumeration also shows which samples matter. Rule 2 breaks on 5 specific single relabels: b34 seed 3, f17 seeds 1 and 2, and f47 seeds 0 and 3. That happens because H's lower bound falls to 0.7917, while the other single relabels leave it at 0.800 or 0.808. In other words, rule 2 has exactly one sample of margin (0.008 = 1/120), and whether one "no" kills it depends on which prompt it lands in. That is more useful to the owner than a sampled share. The proposed fix (enumerate k ≤ 2, and sample only k ≥ 3, where 0 of 200 already makes the point) is verified: I ran the enumeration, which took about 16 min single-threaded on this Mac. My all-yes L, H and Δ also match `results.md` exactly: 0.525 [0.417, 0.633], 0.883 [0.808, 0.942] and 0.358 [0.233, 0.475], with rule 2 holding.

**S5. "This is a representation failure, not a capability one" (§ Post-hoc 2) states an untested hypothesis as fact, in a section that says it decides nothing.** What `posthoc.py::box_faults` shows is narrower: every S-A3 final `out_of_range` reply contains a box with an inverted or zero-extent axis. That much is true; I recomputed 219 / 165 / 103, 638 inverted axes and 584 at most half the min. But:
- "Size written where a corner belongs" rests on a `hi <= lo/2` heuristic. One example (f01 seed 0 has `min_cm [0, 0, 40]`, `max_cm [40, 40, 8]`; checked) supports it, but no count shows it.
- The 219 zero-extent-only replies, the largest group, have no corner/size explanation at all. A corner-plus-size encoding would not stop a size of 0.
- Neither lever has been tested.

Fix: "points to a representation failure (hypothesis)", and note that zero extent, 45% of the group, is not explained by corner/size confusion.

## NIT

- **N1. § Post-hoc 1, "over 200 draws".** k = 0 is one evaluation, not 200 (`n = DRAWS if k else 1`). Say so, or drop k = 0 from the list.
- **N2. "S's labels are held at 'yes' (its best case)".** It is L's best case, but S's labels cannot affect rule 2. Rule 2 needs H's lower bound ≥ P and Δ's lower bound > 0, and lowering L only raises Δ. `slack.py` checked this: with S all "no", rule 2 still holds. Saying "S's labels can't change rule 2" makes the analysis stronger, not weaker.
- **N3. § M1, "Held-out agrees with dev in every cell, within its interval".** True only if "its" means held-out's interval. R-A3's held-out point, 0.924, is below dev's lower bound of 0.936. Name the direction.
- **N4. § M3, "Thin parts lose volume, by a different amount at each offset".** R-A3's two ratios are 0.840 and 0.837, which are the same to two places. True for S-A3 (0.90 against 0.76) and R-A0, R-A1 and R-A2, not for R-A3. Also, "Refused at one offset" reads the key `refused_at_an_offset`; "at either offset" would be the unambiguous wording, if that is what the key means.
- **N5. § M2, "in 82–94% of each spec's authored volume".** The key is `m2_thin_fraction_mean_of_specs`, a mean over specs, not a property of each spec. Write "on average, 82–94%".
- **N6. § M8, "needs M8's labels (20 S-A3 items)".** Only 12 of the 20 M8 items pass M1 and are rendered (E11), so the closest-fit rate will rest on 12. I counted from the records: paired 67 + 116 = 183, trend 23 and M8 12, which totals 218 and matches the sheet count.

## posthoc.py and tests

- `boxes` reads the recorded `code` and `m1_pass` rather than re-deriving them, which is the opposite of `score.py`'s stated principle. It is harmless only because the recorded and re-derived breakdowns match, which I verified above. Worth one line in the docstring.
- "Fixed by retries" counts M1 passes. Of the 150, 131 are accepted and 19 end `too_small`, which counts as a pass under D34. That is fine, but a reader of "fixed" may assume they were all accepted. Of the 637 first-attempt `out_of_range` replies, 475 are still `out_of_range` at the end and 12 move to `over_budget`.
- `slack` needs the labelling key (`read_labels`), which stays outside the tree, plus a hand-made all-yes file that no script produces. So `posthoc_slack.json` cannot be reproduced from committed files. The all-yes labels can be built directly from the samples, as `slack.py` does, with no key. That fix is verified: it gives the same 106 candidates and the same all-yes decision.
- **Tests:** `posthoc.py` has none. Is that a finding under the charter? `spikes/specgen/` is outside `testpaths` and outside coverage, since coverage measures `src/` and `scripts/`, so no gate requires tests. But this spike already keeps `test_spike.py` for `score.py`, and `posthoc.py`'s numbers are cited in a committed results document. I rate it **SHOULD-FIX-lite / NIT**: a hand-spec test of `box_faults` (inverted, zero, both, non-box, the half-of-min edge) costs about 10 lines and would fail if the classification were broken. My independent recount stands in for it this time. `slack`'s exactness is better handled by S4 than by a test.
- The rename `_is_good` → `is_good` has no other callers (grepped), and `test_spike.py` does not reference it. `ruff check` and `ruff format --check` pass on both files.

## Verified true (no finding)

- **M1:** the table, including the 1,016 and 344 n values, the class counts for S-A3 and R-A3, A2's 637, and the stratum rates.
- **M2:** the degenerate intervals.
- **M3:** every M3 figure.
- **M5:** fire on air, 126/577 and 183/732, and the integrity triples.
- **M7:** every figure, including 7 and 1 prompts with fewer than 2 passes and S-A2's 3.3.
- **M8:** every rate and interval.
- **M9:** every figure, including 5.5 h and 22.0 h, and 599 and 119 samples using all 4 attempts.
- **§6:** 67/63 and 116/106 passes, and 218 renders.
- **Box analysis:** all counts, R's 40 (30 zero extent, 6 non-box), and the fed-back text, which names only the code.
- **Records:** window times from the logs; one header and no duplicate (prompt, seed) in every file, the cut-and-resumed S-A3 dev included; simcore `397e8db` and runtime `b10621-c1d0e7a00` in every header; and `a5cf4bd:src` = `f52d5a8`, the M5 engine `src_tree`.
- **Rule 1 impossible:** sound. `cluster_rate` resamples with a fixed index set per statistic name, and each prompt has 4 samples whatever the labels, so L's lower bound can only fall as labels drop from "yes". The all-yes 0.417 is a true ceiling.
