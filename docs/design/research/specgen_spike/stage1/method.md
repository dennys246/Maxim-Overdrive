# Stage 1: what ran, and how to reproduce it

Part of stage 1's results; the decision and the index are `../results.md`. Rates are the plan's: prompt-clustered
95% bootstrap intervals (`../plan.md` §5).

## What ran

- **Generation:** the mini, from 2026-11-22 to 2026-11-27, on simcore `397e8db`. Every run file's header records it,
  with the data digests and frozen-file hashes; each sample records the weights' SHA-256 and runtime `b10621-c1d0e7a00`.
  Small model S (Qwen3.5 4B, 8-bit) ran in nightly windows and finished on 2026-11-24 at 04:08. Reference model R
  (Qwen3.5 27B, 8-bit) ran around the clock from then and finished on 2026-11-27 at 17:09. All 16 cells are complete: 2
  models × 4 arms × 2 splits, with 1,200 dev samples (150 prompts × 8 seeds) and 400 held-out samples per cell. The S A3
  dev cell was cut by a window's close and resumed: it holds each (prompt, seed) once. The records are
  `../../../../../spikes/specgen/runs/` (the JSONL, plus the two window logs). The model servers' logs stay out of the
  tree.
- **Scoring:** `score.py` on main `a5cf4bd` (`src` tree `f52d5a8`), on 2026-11-28, on the owner's main Mac, not the
  mini. It scored on main because the plan names no engine for M1–M4, E18 runs M5 on the current engine under its
  golden, and a Known gap's numbers belong to the engine that has the gap. What ties that engine to generation's:
  - **M1:** every verdict is re-derived from each sample's last attempt, and **0 of 12,800** (9,600 dev, 3,200
    held-out) disagree with the class recorded on `397e8db`. The per-code breakdown also matches in every cell
    (the Executor review, `docs/design/reviews/specgen_spike/results_executor.md`; `score.py` compares
    class only).
  - **M3:** the Determinism review (`…/results_determinism.md`) reran M3 on `397e8db`'s `src` and `data`
    and got the committed M3 exactly, on both splits.
  - **M5:** its engine check matched `../../../../../spikes/specgen/m5_golden_c6d4f10.json` before any burn.
    `c6d4f10:src` is generation's tree (`970001b`), so the golden was recorded on generation's engine. Its six specs
    are all wood; a change that moved only steel, concrete, drywall or glass would pass it unseen (E18).
  - **M2 and M4** were not rerun on `397e8db`. They read `place`'s output, which M1's and M3's agreement exercises,
    but that is not a check of them.
  The commands and each output's SHA-256 are under "Reproduce" below.
- **Labelling departs from plan §5 M6's instrument** (owner, 2026-11-28). §5 fixes three orthographic views and one
  isometric view; the sheet's SVG renders paint the isometric view's parts in centroid order, so 135 of 218 showed
  pixels of the wrong part (found by the owner). The owner had labelled fewer than 10 items on the SVGs; those labels
  were discarded, and all 218 were labelled from the start on a 3D page instead. It draws the same authored primitives,
  coloured by `color_rgb`, in front, back, top, angled and x-ray views with free rotation, so it shows more than §5's
  four views. It was checked against a CPU ray cast on all 218 (worst per-part miss 0.21%). The ruling: finish all 218
  on it under the frozen rubric, and redesign the labelling instrument as a new pre-registered round. The page, its
  tools and why are in `../../../../../spikes/specgen/labelling/` (its README); the SVGs stay out of the tree. As §5's M6
  intends, the page shows exact shapes, not cells, so a wall that vanishes at 0.1 m (M3) was judged as present.
- **Two code changes to scoring:** `score.py`'s composite is renamed from `_is_good` to `is_good` so that `posthoc.py`
  can call it rather than restate it, and no number moves; and M9 per good spec counts every drawn paired and trend
  sample, by the owner's ruling on E8 (O99; `score.py::good_on_labelling_sets`, `diversity_closest_fit_cost.md`).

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
python posthoc.py slack --runs runs > ../../docs/design/research/specgen_spike/scores/posthoc_slack.json  # 40394ed6…37a5e2, ~12 min
cd ../..
python spikes/specgen/score.py --split dev --runs spikes/specgen/runs/*-dev.jsonl --m3 --m5 \
    --labelling-dir spikes/specgen/labelling --labels spikes/specgen/labelling/labels.jsonl \
    --out docs/design/research/specgen_spike/scores/dev_labelled.json      # sha256 a3de1dc7…f43644
```

`--check` printed `a3de1dc7…f43644` twice for the labelled score, and `posthoc.py slack` reran to `40394ed6…37a5e2`,
both on 2026-11-29. The labelling page rebuilds to sha256 `579afac8…2cc198`
(`../../../../../spikes/specgen/labelling/README.md`).

The labelled score ran on main `dbdb405` (`src` tree `744ee08`), on 2026-11-29, on the owner's main Mac. Beside
`dev_full.json` it adds `decision`, `m6`, `m8_closest_fit` and M9's per-good-spec rows; every other value is equal but
M5's recorded `src` tree, and M5's golden check passed on that tree.

Don't run `score.py --labelling-dir <dir>` except to make the sheet: it writes a sheet and its blind key into
`<dir>`, which stay out of the tree, and out of the owner's sight, until the labels are in.
