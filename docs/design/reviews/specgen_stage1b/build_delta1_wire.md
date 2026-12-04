# Stage 1b build, delta round 1: Wire integrity

Reviewed: the fold 04837f2..1de3889. Lens: every producer and consumer of each contract the fold adds or changes, before
and after, checked against the brief, the plan, O101, O102, stage 1's modules, and what the scorer, the page and the pack
actually do.

Ran: the package's tests in place, read-only (283 pass in 117 s); four probes on scratch copies under
`<scratchpad>/review/delta/wire/` (probe1, partial labels; probe2, the A3 rerun's C0 at an iteration; probe3, two packs
in one iteration, monkeypatching `packs_by_hash` since the tree holds one pack; the pack's model-facing text, old
against new for every arm, plus the schemas). No gate run.

## Round 1 statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| WB1 | open (in part) | `runset._context` refuses a mix of splits or iterations, and `_one_pack_per_cell` refuses two packs in one (model, arm). But one pack per cell isn't one pack per iteration: probe3, B0 on pack `a2d1…` and B1 on pack `9999…`, both tuning iteration 1, load with no refusal (`Context(split='tuning', iteration=1)`). The objective averages arms run on different packs; at the final test rule 2's pairs (B1 − B0, …) can compare arms on different packs; C2's pack is never held to B2's (brief §6). The refusal's message says "an iteration reads one pack", which isn't what the check enforces. Fix (unverified): one pack key across every B-arm and C2 header in a run set |
| WB2 | open (in part) | Fixed: C2's C0 at the test, the iteration B arms' C0 and a cut cell's composites give None with a reason (`scorer.estimable`). Still wrong: the A3 rerun's C0 at an iteration, which `estimable` marks supported. The dev A3 rerun covers all 150 dev prompts (`run.choose_prompts`); the draw's weight is the slice's C0 candidates over 4 (`iteration_items` filters to the slice); but `labelled` divides by every A3 sample in the run set. probe2: every candidate labelled yes (true C0 1.0) prints `c0` 0.133 (20/150), under a key the docstring calls unbiased. Plan §4 asks an iteration only for the label set's yes counts, so this is a printed number nobody needs, and 7.5 times too low. Fix (unverified): restrict an iteration set's composites to the slice's prompts, or report None for A3 at an iteration |
| WB3 | fixed | `labelpage._LOAD` replaces stage 1's handler whole: the first line must be this set's header, and any row `read_labels` would refuse refuses the file. Tests assert the strict handler is in the page and stage 1's isn't; the headless-Chrome drive is recorded in the README |
| WB4 | fixed | Brief §4 step 2 is "all B arms, O101"; the feedback line reads "per code (`plan_ref`: per cause, O101)"; §7's pack line moves the sentences out. New divergences from the fold's own codes are WD4 |
| WB5 | fixed | `read_test_prompts` refuses any id in either of stage 1's splits; tested with `f01` |
| WB6 | fixed | `test_the_sentences_numbers_are_their_owners_values` ties 300 cm, 500 kg and 32 primitives to their owners; the new `domain` sentence's "300 cm" is untied (WD7) |
| WB7 | fixed | The pack's citation names the examples test in `test_specgen1b_loop.py` |
| WB8 | fixed | The README states it; brief §4's loop end implies it |
| WB9 | fixed | `Outcome.s2_codes`: B arms, steps 2 to 5, READ excluded; the A3 rerun, step 5's codes when it passes M1, else stage 1's steps 2–4 code (None for truncated or unparsed, checked in `protocol.classify`) |
| WB10 | fixed | `run.header` records `arms.yaml`'s A3 retries when `pack is None` |
| W14 (fold 2) | deferred | The probe ran (`evidence/probe_grammar_S.json`: build 10621, 40 replies, `violations: []`), but the committed report can't show any reply was checked: that run didn't count truncated replies apart, so 0 checked looks like 40. It ran on pack hash `7bc2d577…`, 04837f2's `pack_01.yaml`; the fold changed that file (now `a2d1e446…`); the `schemas` are equal as data, so the grammar is the same. The report doesn't record `--prompts` or `--seeds` (40 isn't the defaults' 60). Reason: the evidence doesn't yet show what W14 asks. Trigger: before the freeze commit, rerun on the current `pack_01.yaml` with the fold's counts and commit a report showing `checked` > 0, the truncated count and the arguments |

## New findings

### SHOULD-FIX

**WD1. `scorer.py::labelled`, `weighted`, `estimable`: a partly labelled set prints biased C1 and C0 with no flag; the old
code had a guard at the final test, and the fold dropped it.** Before the fold, `labelled` printed `c1` only when every C1
candidate had a label. Now `weighted` counts a drawn but unlabelled item as 0, like an undrawn one, and the labelled
items' weights don't make up for it, since they assume every drawn item came back labelled. `estimable` asks only
whether any label of the set exists; `read_labels` never checks every key id is labelled. Failure scenario: the owner
saves half-way through the test set (the page saves partial progress by design) and scores with `--labels`; each cell's
`c1` comes out low by the unlabelled share. probe1: 2 of 8 candidates labelled yes prints 0.1 against a true 0.4; at an
iteration, 1 of 4 labelled prints 0.1, also against 0.4. `--decide` still refuses through `require_labels`; the report's
per-cell C0 and C1 don't. Fix (unverified): in `estimable`, compare each cell's key rows with its labels and report None
("n of m drawn items unlabelled") unless every drawn item is labelled; that needs the key's drawn ids passed in.

**WD2. `scorer.py::_labels`: a label set is never held to the run set's context.** The fold makes `--draw` and `--decide`
refuse another context, but `--labels` alone doesn't: `_labels` never compares the key's `label_set` with `ctx`
(`k{iteration:02d}` for tuning, `test` for the test). Keys collide across iterations: the A3 rerun is one dev file
shared by every iteration, its key `(stage1-a3, model, A3, prompt, 0)` never changes; a B-arm key repeats whenever an
iteration keeps the previous pack and the slices share a prompt. Failure scenario: iteration 4 scored with
`--labels-dir k02 --labels k02/labels.jsonl`: the A3 rerun's labels and weights from k02 join iteration 4's outcomes, and
the output names no set. Fix (unverified): refuse unless the key's label set is the context's set.

**WD3. `stage1b_plan.md` §4, the fold's owner line: "from the 120 possible ones only"; the dev pool holds 127.** Measured
with `prompts.tuning_pool()` and `labelling.POSSIBLE`: 150 dev prompts, mixed 38, furniture 37, barriers 30, glass 22,
impossible 23; `slice_ids` draws from those 127. A reader checking the plan against the code finds them disagree. Fix:
"127" (owner text, so the owner confirms). A test could tie the plan's number to `slice_ids`' pool size.

**WD4. `stage1b_brief.md` §4, §5 against the fold's code: the brief, which owns the contract, again lags the code (WB4's
class, CLAUDE.md B36).** (a) Step 2 now has outcomes the brief doesn't name: `plan_form`, a new code of this loop's own,
counted by S2 and fed back in every arm; `out_of_range` cause `domain`, which also applies to B0, before the reach check.
(b) Brief §4's "a fixed sentence per code (`plan_ref`: per cause, O101)"; `out_of_range` now has two per-cause sentences
(`reach`, `domain`). (c) Brief §5's "Two composites, both reported for every arm and the A3 rerun", and plan §5's "brief
§5 reports C0 for every arm": the fold reports C2's C0 at the test as None ("its step 5 faults are never drawn"), a sound
fix of WB2 that departs from the brief, unruled. Failure scenario: the freeze round or pack 2's author reads the brief
as the contract and meets codes and gaps it doesn't list. Fix (unverified): one sentence in each of brief §4 step 2, the
feedback line and §5, or an O-record with `amends`; point (c) needs the owner's choice: leave C2's C0 out, or draw C2's
step 5 fault sample.

**WD5. `freeze.py::UNFROZEN` holds `run.py`, which chooses every run's prompts, and nothing at scoring checks that
choice.** `run.choose_prompts` applies the frozen slice seed (`prompts.slice_ids`) and picks the A3 rerun's whole pool;
`b_arm_sampler` passes the frozen sample seed. Plan §7 freezes "the slice and label seeds", but the code applying them can
now change after the freeze; `runset.load` never checks a tuning run's prompts are `slice_ids(k)`, or that the dev A3
rerun covers the pool. The header's `spike_tree.stage1b` records the change, but `provenance.COMPARED` leaves it out on
purpose. Failure scenario: a later edit to `run.py` for C2's client also changes `choose_prompts`; iteration k runs
other prompts and the scorer accepts them, so the objective is tuned on a population the plan doesn't name. Fix
(unverified): move `choose_prompts` into `prompts.py` (frozen), or have `runset` check each tuning header's
`prompts.ids` against `slice_ids(k)` and the sample ids against the header.

### NIT

**WD6. `docs/plans/checklists.md`: W14 marked "done:".** The evidence doesn't support it (the W14 row). The README says
so fairly; the checklist doesn't. Fix: "open: rerun before the freeze …".

**WD7. `feedback.yaml::spec_faults.out_of_range.domain` says "far outside 0 to 300 cm".** The 300 is `reach_cm`'s value,
and WB6's test checks only the `reach` sentence. Fix: add `domain` to that test.

**WD8. `outcomes.py::Outcome.run` is written and never read** (`git grep` finds no reader; `runset._context` reads the
headers). The fold account says "`Outcome.run` carries the run" for DB1, but nothing depends on it. Fix: drop it, or
make `labelled` and `_draw` read it.

**WD9. `packs/pack_01.yaml` with `Pack.instructions`: `$functions` changes the text the model sees for B1–B3 and C2:** the
function list arrives as one 138-character line where the old text wrapped it; B0 unchanged. Nothing has run yet, so the
only cost is W14's hash mismatch.

## Contract table (contracts the fold adds or changes)

| Contract | Producers | Consumers | Holds? |
|---|---|---|---|
| Label key header `cut` | `labelsets.write_set(cut=)` from `scorer._draw` (`["S"]` only with `--draw test --cut-s`) | `labels.read_key` (only `[]` or `["S"]` at `test`), `read_labels`, `scorer._labels --decide` | yes; `--decide-skip` gone everywhere |
| `Label.label_set` | `read_labels` | `scorer.estimable` | yes; partial labels WD1; set never compared with the context WD2 |
| Run header checks | `run.header` | `records._check_header`, `runset`, `outcomes` | yes, tested end to end |
| `Outcome.run`, `s2_codes` | `outcomes.outcome` | `s2_codes`: `cell_metrics`; `run`: no reader (WD8) | `s2_codes` yes (WB9) |
| runset context | headers | `runset._context`, `_one_pack_per_cell`; `scorer._draw`, `--decide` | one pack per iteration not enforced (WB1); labels unchecked (WD2); a run's prompts unchecked (WD5) |
| `provenance.drift` fields | `provenance.provenance` → header | `runset.load` against `provenance.engine()`; `--rescore-on-this-tree` names moved files | yes; `simcore_commit` and `spike_tree.stage1b` excluded on purpose (stated) |
| `freeze.FROZEN`/`UNFROZEN` | `freeze.py` | `freeze.check` via `provenance` and `scorer.score` | unplaced or missing refused; `run.py` unfrozen WD5 |
| Pack `$functions` | `pack_01.yaml` (H1 delta) | `Pack.instructions`, `_check_instructions`, `_check_arm_texts`, probe | yes; text change WD9 |
| Feedback file (`plan_form`, `domain`) | `feedback.yaml` | `feedback.SLOTS`, `sentence`, `reply.convert`, S2 | yes in code; brief lags (WD4); WD7 |
| Page load handler | `labelpage.substitutions` | the owner's browser → `labels.read_labels` | yes (WB3); its rules match `_label_row` |
| Scorer CLI | `parse_args`; `check._with_out` | README commands | yes |
| Brief and plan text | fold | everyone | WB4 fixed; WD3, WD4 |
| Instrument `readings`, `coordinate_limit_um` | `instrument.yaml` | `read_instrument`, `limit_cm` → `reply.convert`; every header | yes |
| `arms.B_ARMS`/`HOSTED` | from the flags | `_check_rule_arms`, `test_items`, `estimable`, run `--arms` | yes |

Counts: 0 BLOCKER, 5 SHOULD-FIX (WD1–WD5), 4 NIT (WD6–WD9). From round 1, WB1 and WB2 stay open in part, and W14 stays
deferred.
