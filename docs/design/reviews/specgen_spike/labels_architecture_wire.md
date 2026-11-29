# Labels round 1: Architecture and Wire integrity (2026-11-29)

Verbatim, except scratch and home paths redacted to `<scratchpad>` and `<home>` (no personal details in the tree). Reviewed: the uncommitted diff on `phase6/specgen-labels` at base `dbdb405`.

---

Pre-push review of the uncommitted diff on phase6/specgen-labels (base dbdb405). Lenses: Architecture and Wire integrity. Nothing in the tree was edited. Scratch files are under <scratchpad>

**What I ran**
- `lint_standards.py` passes. It reads untracked files, so the lesson index, the record format and the paths lint all see the new files.
- I rebuilt `label.html` from the README recipe into scratch and got sha256 `579afac8…2cc198`, which matches the committed page.
- The edited `compare.py` reproduces the README's figures: worst miss 0.21%, and 52 of 52 hidden parts draw zero pixels.
- I recomputed every M6, §6 and M8 number in results.md from `dev_labelled.json`, the key and the labels. All of them match.
- I grepped the new files for home paths, hostnames, addresses and account names: no hits.
- All review reports are under 3,000 words. Lesson 50 is 225 words.

## BLOCKER

**B1. `results.md` M9 "Per good spec", and `score.py::m9` (`per_good_spec_labelled_set`).** The claim "A good spec from R costs half the tokens and almost four times the wall time" rests on a denominator that leaves out most of S's cost.
- The code puts only labelled samples in the cost sum, and only samples that pass M1 get labelled. So the 53 S-A3 paired samples that failed M1, most of them after 4 attempts, add nothing to the cost.
- S's count of 10 good specs also includes 3 M8 "closest fit" yeses on impossible prompts. results.md says neither of these things.
- I recounted from `runs/*-A3-dev.jsonl` and the key over every labelling-set sample:
  - S-A3 (paired + M8): **70,476 tokens and 234.6 s per good spec**.
  - S-A3 (paired only): 84,379 tokens and 258.0 s.
  - R-A3: 12,754 tokens and 278.3 s (20 good).
- On that count R costs about a fifth of S's tokens and about the same wall time. The sentence's conclusion flips.
- Failure scenario: the planning session (results.md "Owed") weighs S against R on cost using a figure that is low by about 3x.
- Fix (unverified as wording; the numbers above are verified by my script):
  - State the denominator.
  - Give the all-samples figures beside the coded ones, or drop the comparison sentence.
  - Record the code's reading as a scoring defect in results.md. Errata are closed after the first run.

## SHOULD-FIX

**S1. `results.md` "What ran → Labelling", and the header sentence "Every metric here was defined there before any measurement".** The instrument changed, and the text doesn't name that change as a departure from the frozen plan.
- Plan §5 M6 fixes the instrument: "three orthographic views and one isometric view, coloured by `color_rgb`".
- The page gives five fixed views (front, side, top, angled, back) plus free rotation and an x-ray mode.
- The text says "As §5 defines M6, the page shows exact shapes". That is true of the primitives, but it implies the plan's instrument was used.
- I agree with keeping this out of errata. `errata.md` allows changes "only before the first run", and E18 is the only exception, by owner ruling. Putting the change in results.md is the only legal place.
- But it has to say plainly: "deviation from plan §5 M6's views, owner ruling 2026-11-28". The "defined before any measurement" header also needs a caveat for M6's instrument.
- Failure scenario: a reader comparing M6 with a later round assumes the same views, when this round's were richer.

**S2. `results.md` "Labelling" and the README "Why a page".** The text doesn't say whether any of the 218 labels were first given on the faulty SVGs. "Finish all 218 on it" reads as if some labelling had already started.
- If some were, those items were seen twice, and for 135 of 218 the first view was wrong.
- Failure scenario: the label set mixes two instruments and nobody can tell.
- Fix: say "none were labelled on the SVGs", or say how many were and that they were relabelled.

**S3. The roadmap Phase 6 row contradicts results.md "What this is, and isn't" and "Owed".**
- The roadmap says "a redesign is to follow as a new pre-registered round (owner, 2026-11-28)".
- results.md says rule 3 leaves the next step to the owner, and "Owed" asks "what, if anything, comes before stage 2".
- The README's ruling ("finish all 218 … then redesign as a new pre-registered round") reads as a redesign of the labelling round, not a §6 decision.
- Failure scenario: the planning session reads the roadmap as the owner having already chosen rule 3's next step.
- Fix: one sentence in one place, saying what was redesigned. The roadmap should link to results.md rather than restate it.

**S4. Lesson 50 overclaims.** Files: `docs/lessons/50-the-world-s-checks-accept-objects-that-aren-t-what-was-asked.md` and the regenerated `docs/lessons_maxim_in_games.md`.
- "Passing the world's validation says little about whether an imagined object is the object asked for" is a claim about how much M1 tells you. Only samples that passed M1 were labelled, so there is nothing to compare against, and "says little" isn't measured.
- `place` was never meant to judge semantics, so the measured finding is narrower: about 19% "yes" among valid R specs.
- The title counts "partly" (71 of 106) as "aren't what was asked". Under the composite that is a design choice, not a finding.
- The lesson leaves out the owner's exposure to the slack analysis, which results.md states.
- The tie to Maxim is thin: "whether Maxim's side needs that check is … not yet one for Maxim". The lesson is mostly about the spike's generator.
- Fix (unverified):
  - Narrow it to "acceptance is far from fit: 20 of 106 accepted, non-degenerate R specs were labelled yes".
  - Add the exposure and instrument caveats.
  - State the Maxim-facing consequence concretely, or move the lesson to the "Game and general engineering" section (records_layout RL7).

**S5. three.js has no licence text in the tree, and the licence files are silent about it.** Files: `spikes/specgen/labelling/tools/three.min.js`, `label.html`, the README "Third-party code" section, and `ASSETS_LICENSE.md`.
- MIT requires "this permission notice shall be included in all copies". Both copies carry only the `@license` copyright line and an SPDX id. Neither the file nor the README includes the MIT text.
- This is the first vendored third-party code in the repo (no other match in the tree).
- `LICENSE` says the code is Apache-2.0, and `ASSETS_LICENSE.md` says "everything else … any files in this repository" is all rights reserved. Neither carves out MIT files.
- It isn't a "licensed third-party asset" under `.gitignore`'s `assets/licensed/`, and B8's manifest covers non-code assets. So no rule forbids the file, but nothing records it at the repo level either.
- Failure scenario: someone redistributing the repo carries three.js without its licence. A reader of `ASSETS_LICENSE.md` would think the file is all rights reserved.
- Fix (unverified):
  - Add the full MIT text, e.g. `tools/three.LICENSE`, or quote it in the README.
  - Add a one-line carve-out in `ASSETS_LICENSE.md` or a top-level third-party notice, because the README sits three directories down.
  - Consider committing three.js once. It is stored twice (603 KB loose and inlined in a 783 KB page). Building the page from the loose file is reproducible, so the loose copy may be the one to drop if the page is the artifact.

## NIT

**N1. `docs/design/reviews/specgen_spike/results_fold.md` (lines 25, 42, 53) and `results_delta_*`.** The verbatim reports cite paths outside the tree: `_durable/…`, `.worktrees/specgen-score`, and "stay in `.worktrees/_durable/specgen_reviews/` until the labels are in". Committing them verbatim is right. Add a one-line header note in the fold file saying they are now in the tree and that the `_durable` evidence paths are outside the repo, so a reader doesn't chase dead paths.

**N2. `results.md` §6 restates the plan's rules** ("Rule 1 needs L's lower bound at P = 0.8, and rule 2 H's"). That is a restatement of plan §6, which owns the rules. The risk is small because the plan is frozen, but a link alone is cleaner under one owner per contract.

**N3. `README.md` and `tools/gpu_counts2.json`.** The GPU counts were "read from the page" in a browser, and no tool or README step says how they were captured. `compare.py` is reproducible, but only against that one capture. Add one line on how to recapture them (unverified).

**N4. `results.md` "What ran → Labelling".** "Owner, 2026-11-28: finish all 218 on it" is dated 11-28, but the labels finished on 11-29. This is consistent, but it only reads correctly if S2 is answered.

**Checked and found clean:**
- The lessons index was regenerated, not hand-edited: the lint's `generated` check passes on the untracked record.
- The blinding: the page holds no model, arm, seed or set field.
- Every relative path in the new text resolves: `../../../../spikes/specgen/labelling/`, `../../../docs/…/results.md`, `labelling.py::svg` and boundaries §5.2's `runpy` ban.
- The page rebuilds to the committed sha256, and the edited `compare.py` reproduces the README's figures.
- Privacy is clean.
