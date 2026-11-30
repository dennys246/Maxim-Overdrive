# Labels round 1: the fold (2026-11-29)

The author's account of each round-1 finding (`labels_architecture_wire.md`, AW; `labels_executor_determinism.md`,
ED). The statuses here are the author's claims; the delta round sets them from the tree (O25).

| Finding | What changed | Author's claim |
|---|---|---|
| AW B1, ED B1: M9 per good spec | `score.py::good_on_labelling_sets` gives `m9` every drawn paired and trend sample, failures included, M8 left out; the field is now `per_good_spec_labelling_sets`; test `test_m9_per_good_spec_pays_for_unlabelled_failures_and_leaves_m8_out`, red with either half of the old behaviour put back; rescored (`a3de1dc7…`, `--check` PASS); results.md M9 gives the new figures and names the first scoring's defect | fixed |
| AW S1: instrument departs from §5 | results.md header caveat; "What ran" names the departure, the page's views and the owner's ruling | fixed |
| AW S2: labels given on the SVGs | results.md and README: the few given on the SVGs were discarded; all 218 labelled on the page | fixed |
| AW S3, ED S1: roadmap's redesign clause | roadmap row now says only that rule 3 leaves the next step to the owner, linking results.md "Owed"; the redesign is scoped to the labelling instrument in results.md and the README | fixed |
| AW S4: lesson 50 overclaims | narrowed to the measured gap, `place` named as a legality check, the four limits added, moved to "Game and general engineering" | fixed |
| AW S5: three.js licence | `tools/three.LICENSE` (the r128 tag's MIT text); README row cites it; `ASSETS_LICENSE.md` names third-party code as keeping its own licence. The loose `three.min.js` stays: the rebuild needs it | fixed in part |
| ED S2: "Δ here is larger" | "Δ's best case (0.358) is larger" | fixed |
| AW N1: out-of-tree paths in old reports | not changed: they are verbatim records | rejected (author) |
| AW N2, ED N2: §6 rules restated | the sentence now says neither lower bound is near P, so rules 1 and 2 fail, without restating them | fixed |
| AW N3, ED N4: GPU counts capture | README: how to rerun the check, and that the capture can't be regenerated | fixed |
| AW N4 | answered by S2's fold | fixed |
| ED N1: M6 rows 65 and 113 | rows say "plain prompts" | fixed |
| ED N3: no `--check` log | the rescore's `--check` log is kept outside the tree (`_durable`, `check_labelled_2026-11-29.log`) | fixed in part |

## Delta round's findings, folded after `e83ae11` (author's claims; statuses for the next reviewer)

The delta round (`labels_delta_executor_architecture.md`) set round 1's statuses; its open items and new findings:

| Finding | What changed | Author's claim |
|---|---|---|
| Delta S1: E8's basis changed without a ruling | Put to the owner. **Owner, 2026-11-29:** E8's "labelled set" means the drawn paired and trend items, failures included, M8 left out. results.md M9 records the ruling and gives the literal reading's figures beside it; `good_on_labelling_sets` cites it | fixed |
| AW S4 (open on the title) | Lesson 50's title and lead say "judged only partly, or not, the object asked for" | fixed |
| AW N1 (open) | `results_fold.md`'s "stay in `_durable`" line notes that the reviews were committed with the labels and that `_durable` paths are outside the repository | fixed |
| Delta N1: "a few" | **Owner, 2026-11-29:** fewer than 10, discarded; results.md and the README say so | fixed |
| Delta N2: licence paragraph order | `ASSETS_LICENSE.md`'s third-party paragraph moved to the end, saying neither this file nor `LICENSE` covers third-party code | fixed |
| Delta N3: `null`'s two meanings, n = 1 | results.md says S-A0 and S-A1 rest on one good spec each and that R has no trend cells (`null`) | fixed |
| Delta N4: a missing drawn sample counts silently | `good_on_labelling_sets` refuses (`ScoreRefused`) when any drawn sample is missing; the test feeds R's samples and asserts the refusal, red with the refusal deleted; M9 on the real data equals `dev_labelled.json` (no rescore needed) | fixed |
| Delta N5: unwrapped lines | the edited paragraphs in results.md, the README, lesson 50 and the roadmap's Phase 6 row rewrapped at 120 | fixed |

## The final round's findings, folded after `f0cd427` (author's claims)

The final round (`labels_final_executor_architecture.md`) set the delta round's statuses; its open items and findings:

| Finding | What changed | Author's claim |
|---|---|---|
| Delta N5 (regressed), final: lines over 120 | the split's paragraphs in results.md and `stage1/`, and the paragraph each Known gap's citation sits in, rewrapped at 120 | fixed |
| Delta S1's scenario, final S2: errata still say the literal reading | E8 and E17 in `spikes/specgen/errata.md` now record O99 (not a hashed file: `freeze.sha256` doesn't list it) | fixed |
| Final S1: records cite results.md for numbers in sub-files | the two Known gaps cite `stage1/world_side.md`; lesson 49 cites `stage1/posthoc.md`, with an `amended` entry | fixed |
| Final S3: headline M6 row | says "plain prompts" | fixed |
| Final N1: O98's dates and measurement | the discard sentence is dated 2026-11-29; the ray-cast figure is left to `stage1/method.md` | fixed |
| Final N2: O99's "real" | "a third of its cost per good spec under this ruling" | fixed |
| Final N3: headline M3 row | both offsets, among M1 passes | fixed |
| Final N4: rates sentence in two headers | dropped from `method.md` and `posthoc.md` | fixed |
| Final NIT, `is_good`'s dead `None` path | not changed: other callers (`decision`, `m6_m8_labels`) still pass a sample that may be absent | rejected (author) |
