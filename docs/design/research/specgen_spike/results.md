# Spec generator spike, stage 1: results (scored 2026-11-28; §6 waits on the owner's labels)

The plan is `plan.md`, frozen on 2026-11-22, with its readings in `../../../../spikes/specgen/errata.md`. Every metric
here was defined there before any measurement; "Post-hoc" was not. **§6 is not decided:** it needs the owner's 218
blind labels (§5, M6). The paired set's counts and the analysis of how much §6 turns on R-A3's labels are held out of
the tree until the labels are committed, so they can't steer blind labelling (owner, 2026-11-28; delta review AW SF-C).
The owner labels having heard that analysis in the session on 2026-11-28, before this hold; the labels carry that
exposure.

## What ran

- **Generation:** the mini, from 2026-11-22 to 2026-11-27, on simcore `397e8db`. Every run file's header records it, with
  the data digests and frozen-file hashes; each sample records the weights' SHA-256 and runtime `b10621-c1d0e7a00`. Small model S (Qwen3.5 4B,
  8-bit) ran in nightly windows and finished on 2026-11-24 at 04:08. Reference model R (Qwen3.5 27B, 8-bit) ran around
  the clock from then and finished on 2026-11-27 at 17:09. All 16 cells are complete: 2 models × 4 arms × 2 splits,
  with 1,200 dev samples (150 prompts × 8 seeds) and 400 held-out samples per cell. The S A3 dev cell was cut by a
  window's close and resumed: it holds each (prompt, seed) once. The records are `../../../../spikes/specgen/runs/`
  (the JSONL, plus the two window logs). The model servers' logs stay out of the tree.
- **Scoring:** `score.py` on main `a5cf4bd` (`src` tree `f52d5a8`), on 2026-11-28, on the owner's main Mac, not the
  mini. It scored on main because the plan names no engine for M1–M4, E18 runs M5 on the current engine under its
  golden, and a Known gap's numbers belong to the engine that has the gap. What ties that engine to generation's:
  - **M1:** every verdict is re-derived from each sample's last attempt, and **0 of 12,800** (9,600 dev, 3,200
    held-out) disagree with the class recorded on `397e8db`. The per-code breakdown also matches in every cell
    (the Executor review, `docs/design/reviews/specgen_spike/results_executor.md` once committed; `score.py` compares
    class only).
  - **M3:** the Determinism review (`…/results_determinism.md`, likewise) reran M3 on `397e8db`'s `src` and `data`
    and got the committed M3 exactly, on both splits.
  - **M5:** its engine check matched `../../../../spikes/specgen/m5_golden_c6d4f10.json` before any burn.
    `c6d4f10:src` is generation's tree (`970001b`), so the golden was recorded on generation's engine. Its six specs
    are all wood; a change that moved only steel, concrete, drywall or glass would pass it unseen (E18).
  - **M2 and M4** were not rerun on `397e8db`. They read `place`'s output, which M1's and M3's agreement exercises,
    but that is not a check of them.
  The commands and each output's SHA-256 are under "Reproduce".
- **One code change to scoring:** `score.py`'s composite is renamed from `_is_good` to `is_good` so that `posthoc.py`
  can call it rather than restate it. No number moves.

Rates below are the plan's: prompt-clustered 95% bootstrap intervals. M1's rate leaves the impossible stratum out (dev
n = 1,016 per cell; held-out n = 344), and M8 reports that stratum.

## M1, acceptance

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

## M2 and M4, degeneracy and material fit

Ranges are across the eight cells, dev first, then held-out.
- **Degenerate (any of a, b, c) among M1 passes:** S-A3 0.10 [0.06, 0.14] and R-A3 0.08 [0.06, 0.11] on dev. All
  cells: 0.08–0.13 dev, 0.09–0.17 held-out.
  - **(c) a floating part:** 0.04–0.09 dev, 0.06–0.10 held-out. On dev it is the largest flag for every R cell and
    for S-A1 and S-A2.
  - **(a) one primitive where the prompt isn't `single_ok`:** 0.01–0.06 dev, 0.03–0.06 held-out. On dev it exceeds
    (c) in S-A0 and S-A3 (S-A3: 0.056 against 0.041); on held-out S-A3 reverses (0.053 against 0.075).
  - **(b) one material:** at most 0.006 dev, 0.016 held-out.
- **The thin-feature fraction:** on average, 82–94% (dev) and 89–98% (held-out) of a spec's authored volume is in
  primitives whose smallest side is under 0.4 m, the rule's two cells at 0.2 m.
- **M4, material fit:** 0.99–1.00 dev and 0.98–1.00 held-out. It doesn't separate the arms.

## M3 and M5, the world's side (reported only)

These measure simcore, not the generator (§5). §6's last line sends their numbers to `docs/architecture.md`, whose Known
gaps moved to `docs/known_gaps.md` on 2026-11-22 (`architecture.md`, "Known gaps"). That file is a record file, frozen
until R3 merges, so the rows wait for R3 (see "Owed").

- **M3, voxel fidelity at 0.1 m:**

  | Cell | Ratio at the scene offset | Ratio at the half-cell offset | Also accepted at 0.2 m | Refused at either offset |
  |---|---|---|---|---|
  | S-A3 | 0.90 | 0.76 | 0.63 | 126 of 683 (191 refusals over both offsets) |
  | R-A3 | 0.84 | 0.84 | 0.65 | 334 of 1,125 (433 refusals) |

  The ratio is placed volume over authored volume, among M1 passes; a spec refused at an offset counts 0 there, so the
  ratio mixes `too_small` refusals with thin volume lost by placed specs. Every cell's ratios are in `scores/`. For S-A3 the loss differs by offset; for R-A3 the two ratios are equal to two places. It measures,
  on generated objects, the Known gap "Whether an imagined object fits in the world can depend on the rig" (D34).
- **M5, burn diagnostic** (100 kW, 0.3 m, 30 turns of 6 s, accepted specs only):
  - **Fire on air at turn 0:** S-A3 0.03, R-A3 0.17 on dev. The other cells are 0.03 to 0.04 for S and 0.11 to 0.20
    for R.
  - **Solid gone from the sphere within 30 turns:** S-A3 126 of 577 lit solid specs, R-A3 183 of 732. From that turn
    the fuel gap ("Fires don't consume fuel") heats air.
  - **Mean region integrity at turns 10, 20 and 30**, uncensored specs: S-A3 0.966, 0.937, 0.925; R-A3 0.986, 0.948, 0.945.

## M7, M8 and M9

- **M7, diversity (dev, per prompt, among M1 passes):** distinct `SpecId`s average 4.6 of 8 for S-A3 and 7.3 for
  R-A3. Vendi at order 0.5 is 4.2 and 6.5, and at order ∞ 2.6 and 3.5. 7 and 1 prompts have fewer than 2 passes.
  S-A2 is the least diverse cell (3.3 distinct).
- **M8, impossible prompts accepted (dev, 23 prompts):** S-A3 0.70 [0.58, 0.80], R-A3 0.85 [0.76, 0.92]. By the
  limit each prompt breaks, R-A3 and S-A3 are: extent 0.88 and 0.66, mass 0.77 and 0.84, primitive count 0.92 and
  0.58. A0 accepts 0.11 in both models. Whether an accepted spec is the closest object that fits needs M8's labels: 12 of
  its 20 S-A3 items pass M1 and are rendered (E11).

  Under A1–A3 the grammar bounds a box at 300 cm, so extent acceptance partly measures the grammar (§5).
- **M9, cost on the mini (dev):**

  | Cell | Tokens / sample | Seconds / sample | Tokens / M1 pass | Seconds / M1 pass | Cell total |
  |---|---|---|---|---|---|
  | S-A3 | 5,074 | 16.6 | 8,915 | 29.2 | 5.5 h |
  | R-A3 | 2,830 | 66.0 | 3,019 | 70.5 | 22.0 h |

  S-A3 spends more tokens per sample than R-A3, because it retries more: 599 of S's 1,200 samples used all 4 attempts,
  against 119 of R's. Per good spec (E8) waits on the labels.

## Where §6 stands

§6 decides on the paired set: 30 prompts × 4 samples × S-A3 and R-A3, with §5's composite for a good spec. There are 120
paired samples per model; their M1 and degeneracy counts land with the labels.

The labelling sheet holds 218 renders, one per labelling item that passes M1 (E11). It stays outside the tree until
the labels are in, so its key isn't in the reader's view. Labels are committed as their own file (§7), and then
`score.py --labels` decides §6.

## Post-hoc (not pre-registered; decides nothing)

`../../../../spikes/specgen/posthoc.py` computes its analyses from the run records alone. The `boxes` output is
`scores/posthoc_boxes.json`; the `slack` output (§6's bounds and how they move with R-A3's labels) lands with the labels.

1. **What S's `out_of_range` is.** It reads the codes generation recorded; the Executor review's recount found the same
   per-code breakdown on the scoring engine. All 487 of S-A3's final `out_of_range` replies on dev contain a box fault:
   - 219 have a box of zero extent on some axis;
   - 165 have a box whose `max_cm` is below its `min_cm`;
   - 103 have both.

   - **Inverted axes:** of 638, 584 have a max at most half the min, which fits a size written where a corner belongs.
     Sample `f01` seed 0 gives `min_cm [0, 0, 40]`, `max_cm [40, 40, 8]` for a seat. The half-of-min rule is a
     heuristic, and only that example was read by hand.
   - **Zero extent:** the 219 have no such reading. A corner-plus-size encoding would still allow a size of 0.
   - **Retries:** of the 637 first-attempt `out_of_range` replies, 150 end passing M1 (131 accepted, 19 `too_small`),
     475 end `out_of_range` and 12 `over_budget`. The fed-back text names only the code, never the primitive or the
     axis (§3).
   - **R** gives `out_of_range` 40 times, 30 of them zero extent.

   The faults are consistent with an encoding confusion, and equally with a capability limit that code-only feedback
   can't reach; no arm separates the two. Untested candidates for a new plan, each changing frozen files: a
   corner-plus-size encoding or a grammar that can't emit max below min, and feedback that names the primitive and
   axis. §6's rule 3 leaves the next step to the owner; the planning session owns it.

## Reproduce

From the repository root at this branch's commit, in a venv installed from `constraints/py3.12.txt`. Each command
writes its output. Run with `--check` added, a scoring command writes nothing: it scores twice into temporary files, in
processes with different `PYTHONHASHSEED`s, and prints both digests. On the owner's main Mac, both splits printed the
committed file's SHA-256 twice. Across machines only the outcome class is promised (plan §7).

```
python spikes/specgen/score.py --split dev --runs spikes/specgen/runs/*-dev.jsonl --m3 --m5 \
    --out docs/design/research/specgen_spike/scores/dev_full.json          # sha256 f8c8a537…3b73de
python spikes/specgen/score.py --split heldout --runs spikes/specgen/runs/*-heldout.jsonl --m3 --m5 \
    --out docs/design/research/specgen_spike/scores/heldout_full.json      # sha256 1b5423e8…f3cb5da0a
cd spikes/specgen
python posthoc.py boxes --runs runs > ../../docs/design/research/specgen_spike/scores/posthoc_boxes.json  # 9776c668…265077
```

Don't run `score.py --labelling-dir <dir>` except to make the sheet: it writes a sheet and its blind key into
`<dir>`, which stay out of the tree, and out of the owner's sight, until the labels are in.

## What this is, and isn't

- It is stage 1's M1–M5 and M7–M9 on both splits, complete, and reproducible from the committed records on one
  machine ("Reproduce").
- It isn't §6's decision, M6, M8's closest-fit rate, or M9 per good spec: all four wait on the labels.
- It says nothing about §8's list: physical plausibility, combustion realism, hosted models, NPC use, or players.

## Owed

- **After the labels,** by this branch's session: commit the labels, the sheet and its key (`spikes/specgen/labelling/`),
  and the round-1 reviews, the fold and the delta round (`docs/design/reviews/specgen_spike/results_*.md`). Then run
  `score.py --split dev --runs spikes/specgen/runs/*-dev.jsonl --m3 --m5 --labelling-dir spikes/specgen/labelling
  --labels spikes/specgen/labelling/labels.jsonl --out …/scores/dev_labelled.json`, add it to Reproduce, and fill §6, M6,
  M8's closest fit and M9 per good spec here. Restore what was held back for blinding: the paired counts in "Where §6
  stands", the slack analysis under Post-hoc, and `scores/posthoc_slack.json` (sha256 `40394ed6…37a5e2`; `posthoc.py
  slack --runs runs`, about 12 minutes).
- **After R3 merges,** by this branch's session, in records: add M3's and M5's numbers to the two Known gaps named
  above, add the Phase 6 row's state to `docs/roadmap.md`, and add the lesson this spike taught (a generator's failures
  can be its output format; a bare refusal code barely steers it). All three are record files frozen until then; the PR
  says so.
