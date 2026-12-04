# Spec-gen stage 1 results: delta review, Executor and Determinism

**Scope:** the uncommitted fold on `phase6/specgen-results` (base `a5cf4bd`): `results.md`, `scores/*.json`, `posthoc.py`, the new test in `test_spike.py`, and the rename in `score.py`. Read-only. Scratch is `<scratchpad>/delta_ed/`, and `git status` was the same before and after.

**Verdict:** 1 BLOCKER, 1 SHOULD-FIX, 4 NIT. The BLOCKER is a false number, and the fold put it there by adopting a round-1 wording without checking the key. Everything else the fold claims holds in the tree.

## What I ran

| Run | Result |
|---|---|
| `score.py --split dev --runs spikes/specgen/runs/*-dev.jsonl --m3 --m5`, from the repository root, `PYTHONHASHSEED=7`, output to scratch | `f8c8a537…3b73de`, byte-equal to the committed `dev_full.json`. This is the first reviewer regeneration of dev M5 (round 1 did not rerun it) |
| `posthoc.py boxes --runs runs`, from `spikes/specgen/`, `PYTHONHASHSEED=3` and `41` | Both `9776c668…5077`, byte-equal to the committed `posthoc_boxes.json` |
| Recomputed every changed number in M1, M2, M4, M5 and Post-hoc from the two `*_full.json` and the two posthoc JSONs | All true except the two findings below |
| Counted M3 refusals per spec (`score._voxel_m3` at both offsets, S-A3 and R-A3 dev) | See B1 |
| `pytest test_spike.py -k box_faults`, plus 12 mutations of `box_faults` in a scratch copy | Passes on the tree. 10 mutations go red; 2 survive (N3) |
| `ruff check`, `ruff format --check` on the three files | Clean |

I did not rerun `slack`. Its k = 1 and k = 2 counts equal round 1's independent enumeration, and k = 3 to 6 depend only on `default_rng([0, k])` (`score.SEED` is 0).

## Round-1 statuses (reviewer-set, from the tree)

| Finding | Status | Reason |
|---|---|---|
| Exec B1 (shared root 1) | **fixed** | "0 of 12,800 (9,600 dev, 3,200 held-out)". `recorded_class_disagrees` is 0 in both files, and the expected counts sum to 12,800. The per-code match is credited to the review, not to the scorer |
| Exec S1, Det SF1 (shared root 2) | **fixed** | Reproduce quotes `f8c8a537…` and `1b5423e8…`, which equal the committed files' SHA-256. My dev rerun with `--m3 --m5` matches. The PASS log exists but only in scratch (N1) |
| Det SF2 | **fixed** | Machine, commands, cwd and expected digests are given. Recording argv in the output was optional and was not done. The posthoc digests are missing (N2) |
| Det SF3 | **fixed** | Coverage is stated per metric: M1 re-derived, M3 by the Determinism rerun, M5 wood-only golden, M2 and M4 not rerun |
| Exec S2 | **fixed** for the ranges | Every dev and held-out range checks out. The flag ordering repeats the defect: see SF1 |
| Exec S3 | **fixed** on dev | It is true on dev, but the sentence doesn't say dev (SF1) |
| Exec S4, Det SF4 (shared root 3) | **fixed** | k = 1 is 101/106 and k = 2 is 368/5,565, both exact. k = 3 to 6 each have their own generator. No key, sheet or labelling dir is read |
| Exec S5 | **fixed** | "Consistent with … equally with a capability limit". The heuristic is named as one, the 219 zero-extent replies are flagged as unexplained, and the levers are untested |
| Exec N1, N2, N3, N5, N6 | **fixed** | Each reads as proposed. N3's direction is checked: 0.924 against 0.936 |
| Exec N4 | **open**, now B1 | R-A3's two ratios are equal to two places, but "either offset" is false |
| Exec notes (`boxes` docstring, retry split, slack reproducibility) | **fixed** | 131 + 19, 475 and 12 are in the regenerated JSON, and the docstring says it reads recorded codes |
| Exec tests (box_faults) | **fixed** | The test exists and can fail. Mutations: N3 |
| Det NIT 1 | **fixed** (still holds) | `boxes` gives the same output across hash seeds. `slack` iterates `sorted(cand)` and `itertools.combinations`, uses numpy generators, and writes `sort_keys` output. I found no set or dict-order dependence |
| Det NIT 2 | **no change needed** | |

## BLOCKER

**B1. `results.md` § M3 and M5, the M3 table's "Refused at either offset: 191 of 683" and "433 of 1,125" are false.** `score.py::m3` stores `refused_at_an_offset` as `sum(r[3])`, where `r[3]` is the number of offsets (0, 1 or 2) at which `place` refused the spec. That makes it a count of refusals over 2 × n placements, not a count of specs. Counted per spec on dev:

| Cell | Refused at both | Scene offset only | Half-cell only | Specs refused at either | Refusals |
|---|---|---|---|---|---|
| S-A3 | 65 | 21 | 40 | **126 of 683** | 191 |
| R-A3 | 99 | 142 | 93 | **334 of 1,125** | 433 |

All the scene-offset refusals are M1 passes ending `too_small` (D34).

*Failure scenario:* a reader takes 191 of 683 (28%) as the share of S's specs the world refuses somewhere, when the true share is 18%. R's is overstated from 30% to 43%. That is a false number in a results record, the same class as round 1's B1.

*Fix:* write "126 of 683 (191 refusals over the two offsets)", or rename the column "Refusals over both offsets", out of 2 × n. Don't change the key: `score.py` is frozen.

Related, same table: "The ratio is placed volume over authored volume" leaves out that a refused spec counts 0 (per `m3`'s docstring). The ratio therefore mixes `too_small` refusals with lost thin volume, and "Thin parts lose volume" can't be read off it alone. Say so in one clause.

## SHOULD-FIX

**SF1. `results.md` § M2 and M4, "(c) … is the largest flag for every R cell and for S-A1 and S-A2" and "In S-A0 and S-A3 it exceeds (c)".** Both statements are true on dev only, and the section opens "dev first, then held-out" without labelling them. On held-out:
- S-A3's (c), 0.075, exceeds its (a), 0.053, so the ordering reverses.
- In S-A0, (a) and (c) are both exactly 0.0631.

*Failure scenario:* the same as round 1's S2, which the fold fixed for the ranges but reintroduced here. *Fix:* "On dev, …", or add the held-out ordering.

## NIT

- **N1. The `--check` evidence is in scratch.** The post-fold PASS log (`f8c8a537…` twice, `1b5423e8…` twice) is at `<scratchpad>/specgen_dry/check_full.log`. `_durable/specgen_stage1_score/full.log` holds only the pre-fold `aef16915…` check. A reboot wipes the scratch log. The digests in Reproduce are evidence anyone can check, so this is a NIT: copy the log to `_durable`.
- **N2. § Reproduce gives the scoring commands' SHA-256 but not the posthoc commands'.** For completeness, `posthoc_boxes.json` is `9776c668…5077` and `posthoc_slack.json` is `40394ed6…a5e2`.
- **N3. `test_spike.py::test_box_faults_counts_inverted_zero_and_size_for_corner_axes` has 2 surviving mutations, neither a real gap.** These went red:
  - half-of-min changed to `<`, to `/3`, to `<= lo`, and to a constant;
  - `hi < lo` changed to `<=`;
  - the zero-extent branch removed;
  - the inverted counter zeroed;
  - the kind not added;
  - the non-box `continue` removed;
  - the axes truncated.

  These survived:
  - `elif hi == lo` changed to `elif hi <= lo`. It is equivalent, because the `hi < lo` branch comes first.
  - `kind != "box"` changed to `kind == "cylinder"`. The fixture's only non-box is a cylinder. The A3 dev records contain only boxes and cylinders, so this can't change a committed number.

  The author's claim of five red mutations holds.
- **N4. `posthoc.py::all_yes` takes `samples` and never uses it.** This is harmless. Also, "two almost never" (§ Post-hoc 1) is loose for a 6.6% hold rate; "about 1 in 15" is the number.

## Recomputed and true

**M1:**
- The held-out cells R-A0 0.515 and R-A2 0.695 round to 0.51 and 0.69, as the table gives them.
- "Dev's rate lies inside held-out's interval" holds in all 8 cells, and "held-out's point inside dev's interval" holds in all but R-A3.
- 517 = 487 + 30, and 75 = 40 + 35.

**M2 and M4:**
- Degenerate: 0.08–0.13 on dev, 0.09–0.17 on held-out.
- (c): 0.04–0.09 and 0.06–0.10. (a): 0.01–0.06 and 0.03–0.06. (b): 0.006 and 0.016.
- Thin fraction: 82–94% and 89–98%.
- M4: 0.99–1.00 and 0.98–1.00.

**M5:** the dev "other cells" are 0.03 to 0.04 for S and 0.11 to 0.20 for R.

**Post-hoc 1:** best case L 0.525 [0.417, 0.633], H 0.883 [0.808, 0.942], Δ 0.358 [0.233, 0.475]. Rule 2 holds, with a margin of 0.0083 (1/120).

**Post-hoc 2:**
- 219, 165 and 103; 638 and 584.
- R: 30 zero extent and 6 not a box.
- Attempts: 599 and 119 used all 4.
