# Stage 1c brief design review: Wire integrity

The brief adds or changes about a dozen contracts. Two defects are BLOCKERs. First, the text view feeds back a world outcome and the representation's cell size, which the owner ruled out (D36 (3)). Second, stage 1b's sample key can't tell T1's two arms apart, or a new test prompt from an old one. Most of the other new formats have no name, version or owner section.

## Contract table

| Contract | Producers → consumers, before | After (as written) | Owner section | Versioned? |
|---|---|---|---|---|
| m1 manifest | none | manifest call → geometry prompt, manifest check, view item 1 | stage1c §4 | `format: "m1"` only; no file or record format |
| r1 reply | generator → steps 1–5 (stage1b §3) | also has to equal m1's parts "by index, in order" | stage1b §3, and stage1c §4 adds a rule | r1, unchanged |
| "done" reply | none | round call → loop | stage1c §5 | no tag, no grammar |
| text view | none | code → round prompt | stage1c §5 | none; item 5 may come or go per T3's plan |
| feedback | `feedback.yaml` v1: fixed sentences, indices only, no world outcome | adds manifest faults "naming the part", the view, and "five lines" of history | stage1b §4 and D36 (3), contradicted by stage1c §4/§5 | the new sentences have no file |
| pack | `pack.yaml` v1, hash in the key | T1 keeps pack_04 and changes decoding | stage1b §7 | pack is versioned, decoding isn't keyed |
| decoding (thinking, cap, ctx) | stage 1's frozen `arms.yaml` `sampling` (thinking off, 4096) | thinking on, cap 12,288 | nowhere in stage 1c; brief calls it "stage 1b's" | no file named |
| sample key | (pack, model, arm, prompt_id, seed), `records.py` | reused ("follow stage 1b's records") | stage1b §7 | `specgen1b-run` v1 |
| run records | `specgen1b-run` v1 | manifest call and rounds, with nowhere to put them | stage1c §9 (one sentence) | no format name |
| labels | `specgen1b-labels` v1, yes/partly/no, set `test`\|`kNN` | yes vs not-yes, judge plus owner 20%, panel key | stage1c §7/§8 | unchanged reader; no rater field |
| judge input/output | none (prior local judge, stage1b_plan §… kappa 0.04) | renders → judge → labels | stage1c §8 | none |
| scores (M1, S1, C1, C1 cand.) | scorer.py, stage1b §5 | "as stage 1b defined them" plus a manifest gate | stage1b §5, stage1c §3 | — |
| seeds | instrument `seeds.sample: 0`, `100 * attempt + seed` | panel 0/1/2; manifest and round calls not given | stage1b instrument / stage1c §3, §7 | — |
| world limits | `imagination.Budget` | restated in §3 | `src/simcore/core/imagination.py::Budget` | — |
| voxel survival figures | `voxel_survival.json` (results branch) | restated in brief §1 and the roadmap row | json | — |

## Findings

**WI-1, BLOCKER.** `stage1c_brief.md::§5` (view item 3) and `§4` (manifest-fault feedback) change the feedback contract without naming the change.
- **What D36 (3) and stage 1b ruled.** D36 (3) (owner ruling): "world outcomes are never fed back to a generator" and codes "never reveal the representation". Stage 1b §4 and `spikes/specgen1b/feedback.yaml` hold the rest: `never_fed: [too_small]`, and "Nothing here ever holds model text".
- **How item 3 breaks it.** "World survival" tells R which primitives fill no 0.1 m cell. That is the `too_small` family of world outcome, plus the cell size. It also depends on the scene offset: `voxel_survival.py` uses `place`'s cell-centre rule at stage 1's offsets, so the result isn't a function of the object alone.
- **Model text echoed back.** The manifest check's feedback "naming the part" puts model text into feedback. So do the view's part names (one letter per part) and the "five lines saying what earlier rounds changed and why", which has no stated producer.
- **Failure scenario.** T3 is built as written. Its generator learns to thicken parts to the 0.1 m grid, which is a representation the world is about to drop (S1). The stage's result is then trained against a contract the owner ruled out. A reviewer holding stage 1b's invariant can't tell whether the build is wrong or the brief is.
- **Fix (unverified).** Either take item 3 out and refer to parts by index only, or get an owner ruling that amends D36 (3) for the spike loop, with the reason, and cite it.

**WI-2, BLOCKER.** `stage1c_brief.md::§9`, `§2`, `§7`: the sample key can't tell stage 1c's arms or prompt sets apart.
- **What the key holds.** `records.SampleKey` is (pack, model, arm, prompt_id, seed). Decoding isn't in it.
- **T1 collides with itself.** T1's two arms are both B3 on pack_04 (hash `8bf0b8f5…`), so the key is the same for thinking on and off.
- **New prompts collide with old ones.** The fresh test set, drawn "by stage 1b's procedure", will probably reuse `t###` ids. A T1 sample would then share its key with stage 1b's `runs/test/p04-test-R-B3.jsonl` samples.
- **C2 collides across stages.** C2, which now runs "each test's winning pipeline", keeps arm `C2` against stage 1b's C2 runs.
- **Labels collide.** `labels.by_sample` refuses or merges by that key.
- **Failure scenario.** Labels from T1's off arm get joined to on-arm samples, or the scorer refuses with "labelled twice". If old and new runs are ever read together, stage 1b's test labels attach to stage 1c samples on the same prompt id.
- **Fix (unverified).** Define a stage 1c key that carries a pipeline id (test, arm, decoding digest) and a prompt-set hash, in a named format (for example `specgen1c-run` v1).

**WI-3, SHOULD-FIX.** `§9`: the run-record format is unnamed. The brief says files "follow stage 1b's records". `specgen1b-run` v1 holds `exact_keys(SAMPLE_KEYS)` on a sample, so there is no slot for a manifest call, its retries, or the rounds. `ATTEMPT_KEYS` is checked only as a subset (`set(a) >= ATTEMPT_KEYS`).
- **Failure scenario.** A builder appends the manifest call and the round calls as extra `attempts`. The stage 1b scorer accepts them without complaint. It then counts them in "model calls per C1 candidate" and picks the scored attempt by stage 1b's rule ("first that passes"), which may be the manifest call or a pre-round object.
- **Fix (unverified).** Name a new run format and version, and state the scored object for T2 and T3 (see WI-6).

**WI-4, SHOULD-FIX.** `§4`: the plan is stored twice in one sample.
- **Two copies.** The r1 `parts` (name, function, `rests_on`: 1–4 indices) must "be the manifest's parts by index". The manifest has its own name, function and `on`, where `on` is a single part *name*.
- **Undefined points.** Whether R rewrites `parts` or code injects them. Which copy step 3's `plan_rest` and the manifest check's `on` read. How a name resolves to an index: manifest names have no uniqueness rule, no length limit (r1 has ≤24), and nothing stops a part named `floor`.
- **Failure scenario.** R writes `rests_on: [2]` while the manifest says `on: "base"` (index 0). One check passes and the other fails on the same object, and the two give different verdicts depending on which copy the builder wired.
- **Also missing.** Nothing says what happens to an invalid manifest (more than 12 parts, counts above 32, an unknown `on`, a parse failure): whether it is retried, what seed it uses, its token cap, or whether it fails M1.

**WI-5, SHOULD-FIX.** `§3` vs `§4`: M1 and C1 change meaning. §3 says every test reports M1, S1, C1 candidates and C1 "as stage 1b defined them". §4 inserts the manifest check "after step 3", inside stage 1b's steps 1–4, where "the first refusal ends the attempt's checks" and fails M1.
- **Failure scenario.** In T2, the arm's M1 and C1 candidates include a gate that the baseline lacks. The reported "M1 as stage 1b defined it" isn't stage 1b's, and the paired Δ on C1 mixes the mechanism with a stricter metric.
- **Fix (unverified).** State whether a manifest fault fails M1, only C1, or is a diagnostic, and give its name in the frozen instrument.

**WI-6, SHOULD-FIX.** `§5`: the loop's interface is incomplete.
- **What's missing.** Which object is scored after up to 3 rounds. What happens to a revision that passes M1 but has a step 5 or manifest fault. What the `{"done": true}` reply's format tag and grammar are; it is the only reply with no `format` key, and r1's key order is contract. How round calls derive their seeds, since `100 * attempt + seed` is already used by retries.
- **Failure scenario.** Two builders choose "last kept" and "best", and T3's C1 differs by construction.

**WI-7, SHOULD-FIX.** `§5` item 2: the view's contact definitions aren't the instrument's. Step 5 judges contact at `contact_tolerance_um: 1000` (`instrument.yaml`). The view lists "each gap under 5 cm" and "which parts touch which", and doesn't say touch is step 5's contact.
- **Failure scenario.** The view reports two parts as touching at a 3 mm gap, while step 5 flags `parts_disconnected`. R gets contradictory signals in one prompt.
- **Also unversioned.** The view itself (§5 lets T3's plan drop item 5), so a run header can't say which view R saw.

**WI-8, SHOULD-FIX.** `§6`, `§3`: decoding has no owner file, and its numbers conflict.
- **Where decoding lives today.** Thinking and `max_output_tokens` live in stage 1's frozen `spikes/specgen/arms.yaml` (`thinking: off`, `4096`), which `loop.py` reads. The brief calls it "stage 1b's decoding" and names no stage 1c file.
- **The arithmetic.** §5 cites 10,082 prompt tokens. 10,082 + 12,288 > 16,384, so late retries in T1 overflow by design.
- **Truncation vs overflow.** §6 measures "truncated" attempts, while the records keep `finish` and `context_overflow` as separate fields.
- **NIT.** "100k + seed" reads as 100,000; the contract is `100 * attempt + seed`.

**WI-9, SHOULD-FIX.** `§8`: the judge's inputs and outputs have no contract.
- **Inputs.** The judge needs "rendered images", but stage 1's SVG renderer was retired for drawing the wrong parts (O100). The owner labelled on the interactive 3D page (`labelpage.py`), and no static renderer has been validated.
- **Outputs.** No judge-label format is given. `specgen1b-labels` v1 has no rater field (`_LABEL_ROW` is exact), so the judge's labels and the owner's seeded 20% can't coexist in one set, and `by_sample` refuses them across sets.
- **The bar's source.** The 0.80 bar comes from `diag-r`. All 60 of those items had test labels of partly or no (37 / 23, checked in `diag-r/key/key.jsonl`), on a task framed as finding faults (README). It measures not-yes stability, not agreement on a set with 509 of 934 yes.
- **Not cited.** The earlier local judge's kappa of 0.04 (`stage1b_plan.md`) goes uncited.
- **Failure scenario.** J0 "passes" against a bar measured on another population, scored on images the owner never saw.

**WI-10, SHOULD-FIX.** `diag-r/labels.jsonl` (results branch), which J0's bar reads. It declares `format: specgen1b-labels, version: 1` with `label_set: "diag-r"`, and `labels.SET_NAME` (`^(test|k[0-9]{2})$`) refuses that set name. So this is a second writer of a versioned format, producing files its only reader refuses.
- **Failure scenario.** Stage 1c's J0 reads it through `labels.py` and fails. Or a builder loosens `SET_NAME` without a version bump.

**WI-11, SHOULD-FIX.** `§7` (panel), `§7` (labels): unnamed formats.
- **The panel.** Its key ("carries no arm names until the owner opens the key") and its page have no format or version.
- **Labels.** "yes against not-yes" doesn't say whether the page writes yes/partly/no and collapses them, or writes two values that `LABEL_VALUES` refuses.
- **The T4 trigger.** It reads "placement … a quarter of the misses", which comes from notes coded by a model (diag README: "no second coder"). No contract names that producer for stage 1c.

**WI-12, SHOULD-FIX.** The brief cites files that aren't on its base: `stage1b_results.md`, `spikes/specgen1b_diag/voxel_survival.json`, O154 and lesson 63. None is on origin/main (checked with `ls` in the brief worktree; they exist only on the unmerged results branch, #122).
- **Failure scenario.** Merged first, the brief cites a decision and data that don't exist, and `lint_ids` or reviewers can't resolve O154.
- **Fix.** Rebase onto the results branch or merge after it.

**WI-13, NIT (restatements).**
- **World limits.** §3 restates `imagination.Budget` (3 m, 500 kg, 32 primitives; values match) instead of linking it.
- **Voxel-survival figures.** The 36–78% (R 55–65, S 36–49, C2 78) appears in the brief §1 and again in the roadmap's Off-the-path row (results branch). The values match the json: R 54.5–65.4, S 36.2–49.4, C2 77.9.
- **The test list.** O154 restates the manifest's source rule and the view's items.
- **C2 differs between documents.** O154 has C2 "as the reference" for each test; brief §3 has it run only "each test's winning pipeline once".
- **Semantic misses.** §1's "35 are semantic: 21 lack a part and 13 read as another object" reads as a breakdown, but 21 + 13 = 34. The README's 35 also counts wrong-axis and box-vs-cylinder.

## What I checked

- **Brief size.** The diff adds only the brief, 1,933 words, within the 2,500-word plan budget.
- **Label formats.** `labels.py` reader: exact keys, `SET_NAME`, `LABEL_VALUES`, `by_sample` refusal. Test label files on origin/main: headers `specgen1b-items`/`-labels`/`-sheet`/`-key` v1.
- **Run records.** `records.py`: `SampleKey`, `SAMPLE_KEYS` exact, `ATTEMPT_KEYS` subset-only.
- **Decoding and seeds.** `loop.py` and `runcell.py` read thinking and the token cap from stage 1's `arms.yaml`: `thinking: off`, `max_output_tokens: 4096`, `retry_seed "100 * attempt + seed"`. `instrument.yaml`: `seeds.sample: 0`, `contact_tolerance_um: 1000`, the closed `functions` list. The brief's pointer to "the instrument's function list" holds.
- **Feedback.** `feedback.yaml` and `feedback.py`: no model text, `never_fed: [too_small]`. D36 (3)'s text.
- **World limits.** `imagination.Budget` values match §3.
- **Voxel survival.** I recomputed the per-cell fractions from `voxel_survival.json`; the brief's figures hold. `voxel_survival.py` uses the cell-centre rule at stage 1's offsets.
- **Diagnostic labels.** `diag-r` key test labels: 37 partly, 23 no, 0 yes. The README's 48/60 and 32/60 hold.
- **Results.** `stage1b_results.md`: 934 labels, B3 C1 0.34, precision 0.58, C2 0.89, 10,082 not checked there. B3 = pack_04 `8bf0b8f5…` holds.
- **Earlier judge and renderer.** `stage1b_plan.md`'s judge (kappa 0.04). The labelling README: SVG renderer retired (O100). `labelpage.py` is the 3D page.
- **Dangling citations.** O154, the roadmap diff and the voxel figures exist only on the results branch; O154, `stage1b_results.md` and `specgen1b_diag/` are absent on the brief's base.
- **C2.** `hosted.py`: 16,000 tokens, thinking always on.
- **Stage 1b open items.** §9's B47/`serve.py` and slow-test items match the roadmap row on the results branch.
