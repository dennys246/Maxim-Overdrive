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
