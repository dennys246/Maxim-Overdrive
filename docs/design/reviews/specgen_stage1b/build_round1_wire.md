# Stage 1b build, review round 1: Wire integrity

Reviewed: 04837f2 (branch phase6/specgen1b-build) against origin/main 56609d1. Lens: every producer and consumer, in
and around the diff, of a contract the diff adds or touches, including the stage 1 modules it calls and the gate
registries it edits.

## Summary

Most contracts hold. Run files, sample keys, label files, the pack and the freeze manifest are versioned and read
strictly, each producer tested against its reader. The loop and the scorer share one check function
(`check.check_attempt`). The A3 rerun goes through stage 1's own `generate.run_sample` and `protocol.classify`. A rerun of
`recount_d6` reproduces the README's table exactly (R-A3 1,125 / 643 / 134 / 710; S-A3 683 / 325 / 29 / 344; R-A2 814 /
453 / 107 / 512; the tolerance decides 58 of 106,546 pairs and 7 specs' verdicts). The package's 211 tests pass in place.

The gaps are where files meet people: the scorer pools whatever run files it is given; it prints a C0 estimate for
cells whose label draw can't support one; the labelling page loads a file with no header into any set; O101
contradicts the brief, which owns the contract and was not updated.

Counts: 0 BLOCKER, 5 SHOULD-FIX, 5 NIT. Fold 2's DW and W rows: all fixed except W14, deferred.

## Findings

### SHOULD-FIX

**WB1. `scorer.py::load`, `scorer.py::_cells`, `labelsets.py::_cells`: runs of different packs, iterations and splits are
pooled into one (model, arm) cell, and nothing refuses the mix.** `load` refuses only a frozen-files mismatch and a key
repeated across files. Cells, the objective and the iteration draws group by (model, arm) alone, though each sample's
key carries its pack. `run.py` writes every cell under one `--out-dir` (`p01-tuning-k01-S-B1.jsonl`,
`p02-tuning-k02-S-B1.jsonl`, `a3-dev-S-A3.jsonl`, ...), and the README's command is `scorer --runs <dir>/*.jsonl`.
Failure scenario: at iteration 2 the owner scores that directory as the README shows, and pack 1's and pack 2's samples
are pooled with no warning; M1, S1, S2, the C1 candidate rate and the objective that iteration tunes against (plan §4)
describe a mixture of two packs; `--draw iteration:2` can draw labels from pack 1's samples where the slices share a
prompt. At the final test `require_labels` happens to refuse a pool that includes tuning runs (their C1 candidates are
unlabelled); the automatic metrics have no such guard. Fix (unverified): refuse a scoring whose B-arm files name more
than one (pack, run.what, run.split, run.iteration), or key the cells by those fields; `--draw iteration:k` reads only
iteration k's files.

**WB2. `scorer.py::labelled` (with `c0_weighted`): it prints `c0` for every cell, but only some label draws can estimate
it.** `c0_weighted` counts an undrawn C0 candidate as 0, unbiased only when every C0 candidate is drawn or stood for by
a weight: the final test's B arms (every C1 candidate plus the 25% fault sample weighted 4) and the A3 rerun (every C0
candidate). It fails for C2 at the final test (`test_items` draws only C2's C1 candidates, so C2's printed `c0` is its
labelled C1 count over all its samples, biased low; brief §5 says both composites for every arm), for iteration sets (at
most 4 items of about 20 per cell; the printed `c0` is roughly yes count / 20, with an interval, under the same key the
final test uses), and under `--cut-s` (S's B-arm cells have no labels, so `c0` prints 0.0 with an interval instead of
"not estimated"). Failure scenario: the report quotes C2's C0 beside B2's as the ceiling's composite, or reads an
iteration's `c0` as drift; both are artefacts of how the labels were drawn. Fix (unverified): print `c0` only where the
key's `drawn_as` covers the cell, else None with the reason; or draw C2's step 5 fault sample as the B arms' is drawn.

**WB3. `labelpage.py::substitutions` (the page's `load` handler): a file with no header loads into any set.** The page
refuses a mismatched header only when one is present; any headerless row whose id is in the set loads, and a missing
`failures` reads as `[]`. Failure scenario: stage 1's committed `spikes/specgen/labelling/labels.jsonl` is such a file
(rows like `{"id":"r002","label":"partly","note":...}`, ids r001 to r218, the scheme every stage 1b set uses). Loading it
on set k02's page fills r001 to r040 with stage 1's labels; the next save stamps k02's header on them, and
`labels.read_labels` accepts the result, every row now having `failures`. Forty labels of other samples enter the
iteration's report, undetectable downstream. The docstring's "a resume refuses another set's or version's file" is false
for this file. Smaller: a row with an unknown theme is skipped as "bad" while the rest loads, where `read_labels` refuses
the whole file. Not tested: the README says load wasn't driven, and the tests cover the build, not the JavaScript. Fix
(unverified): require the first non-blank line to be this set's header and refuse the whole file otherwise; refuse,
not skip, any row `read_labels` would refuse.

**WB4. O101 and `stage1b_brief.md` §4 and §7: the brief, which owns the contract, says the opposite of the ruling the code
follows.** O101 has `owner_section: []` and no `amends`, and the brief wasn't edited. Brief §7 says the pack holds "the
schemas and the feedback sentences"; O101 (2) and the code say not. Brief §4 step 2 is headed "Convert (r1)"; O101 (1)
and `reply.convert` apply the reach check to B0 too. Brief §4 "Feedback" says "a fixed sentence per code"; O101 (3) gives
`plan_ref` one per cause. Failure scenario: the freeze round or the next pack's author reads the brief, where the plan
says the contract lives, edits the sentences in pack 2, and the pack reader refuses the unknown key; or a reviewer flags
B0's reach refusal as a departure from the brief. Rule broken: CLAUDE.md B36, one owner per contract. Fix
(unverified): rewrite the three brief sentences to say what O101 says, a word-count-neutral swap; or give O101 `amends`
or `owner_section` entries so the index links it to the brief.

**WB5. `prompts.py::read_test_prompts` and `scorer.py::prompt_meta`: a test prompt whose id a dev prompt already has is
not refused.** `prompt_meta` builds the dev pool's metadata, then `meta.update`s with the test prompts; a shared id
silently replaces the dev prompt's `expect`, `single_ok` and `text`. Plausible: stage 1's ids look like `f01`, and the
sealed file's id scheme isn't confirmed. Failure scenario: a dev run scored with `--test-prompts` (which WB1 allows) uses
the test prompt's `expect` for M2(b) and its `single_ok` for M2(a), so its C0 candidates are wrong; a label item drawn
from it shows the test prompt's text beside the dev sample's render. A shared A3 rerun key refuses loudly; the metadata
swap doesn't. Fix (unverified): `read_test_prompts` refuses a test id in either of stage 1's pools; check it before the
freeze.

### NIT

**WB6. `feedback.yaml` (`out_of_range.reach`, `place_codes.over_budget`): sentences hard-code numbers other files own.**
"300 cm" belongs to `instrument.yaml::reach_cm`; "500 kg, 300 cm, 32 primitives" to `simcore/core/imagination.py::Budget`.
No test ties them, so when the S steps change `Budget` the frozen sentence tells the model the old limit. Fix
(unverified): a test that each number equals its owner's value.

**WB7. `packs/pack_01.yaml` cites `tests/test_specgen1b_pack.py`, which doesn't exist.** The real test is
`test_specgen1b_loop.py::test_the_examples_are_stage_1s_four_objects_and_pass_every_check_in_each_form`. Fix before
pack 1's hash is first recorded.

**WB8. `loop.py`, `feedback.yaml::parse_failure`: B arms feed back a parse failure and retry, where stage 1's A3
stopped.** Contract: it sets B0's attempt count and its M1 against A3. It's stated only in the README, the loop's
docstring and the YAML, not in brief §4 or O101. Rare under the grammar; an unconstrained C2 would hit it. Fix: record
it beside O101's four points.

**WB9. `outcomes.py::outcome`, `scorer.py::cell_metrics`: S2 counts different steps for different arms.** For B arms it
counts the scored attempt's fault from any step, including step 1's `parse_failure` (brief §5 says steps 2 to 5); for
the A3 rerun only step 5 codes (`faults = step5 if m1 else ()`), so A3's step 2 and 4 codes appear only under
`classes`. The mixes can't be compared across cells. Fix: one rule for both.

**WB10. `run.py::header`: the A3 rerun's header records `decoding.retries` from `inst.retries`, but its sampler uses
`arms.yaml::arms.A3.retries`.** Both 3 today; one field, two sources. Fix: record arms.yaml's value for the rerun.

## Contract table

| Contract | Owner | Producers | Consumers | What each consumer gets |
|---|---|---|---|---|
| r1 reply | brief §3 | the model under `pack.schemas.r1`, `r1_h3`; pack_01's examples | `reply.read`, `_plan`, `_owners`, `probe_grammar` | keys in §3's order (`_check_schemas`, `_check_examples`); function enum = the instrument's; not yet proven on the frozen build (W14, deferred) |
| r0 reply (B0) | `arms.yaml` schema | the model under `pack.schemas.r0` | `reply.convert`, then `protocol.convert` | schema must equal stage 1's (checked); no `format` key (DW7) |
| Converted spec to `place` | stage 1's `protocol` | `reply.convert` (strips `format`, `parts`, `part`; `at+size` in integers) | `protocol.authored`, `outside_world`, `place_verdict`; `plan.check`; `solids.judge` | an r0 spec; reach before `protocol.convert`; order read, convert, plan, world, rules (DW2) |
| Faults and feedback | brief §4, O101, `feedback.yaml` | `reply`, `plan`, `check._world_fault`, `rules.faults` | `feedback.sentence`, `message`, `loop.fed`, run records' `faults` | slots checked per (code, cause); world outcomes name no code; `place_codes` hand-listed, grepped complete against `imagination.py`, `scene.py`, `checks.py`, `schema.py`; stale numbers WB6 |
| Step 5 indices | brief §3 | `rules._with_parts` | `feedback` (H2 arms all r1); S2 | primitive and plan index, 0-based (DW4); B0 and A3 primitive only, never fed back |
| Run file | `records.py` | `run.header`, `sample_record`, `loop.attempt_record`, stage 1's `generate.run_attempt` (A3) | `read_run`, `done`, `outcomes`, `scorer.load` | versioned, exact keys; sample keys checked against header; `MUST_MATCH` on resume; header = `HEADER_KEYS` (tested end to end) |
| Sample key | brief §7, `SampleKey` | `run.run_cell` | `read_run`, `scorer`, `labelsets`, `labels` | (pack or `stage1-a3`, model, arm, prompt, seed), per W10; pooling across packs WB1 |
| Pack file | `pack.py` | hand-written `packs/pack_NN.yaml` | `read_pack`, `packs_by_hash` | `version: 1`, name matches number, disjoint deltas, stage 1's four examples, schemas checked; hash is the key |
| Instrument | `instrument.yaml` | hand-written | `reply`, `plan`, `rules`, `loop`, `labels`, `labelpage`, `labelsets`, `scorer`, `run.header` | exact keys and version; `failures` = `posthoc_note_tags.json`'s themes (checked); fdbe02a gives §4.1's 1,000 µm |
| Freeze manifest | `freeze.py` | `freeze.write` (not yet written) | `freeze.check` via `run.provenance`, `scorer.score` | every root `.py`, `.yaml` plus `prompts_test`; packs and tests excluded |
| Label sheet, key, items, labels | `labels.py` (items: `labelpage.ITEMS_FORMAT`, also a literal in `labelsets.write_set`) | `write_set`; the page's save | `read_key`, `read_labels`, `by_sample`; `labelpage._items`; the page's load | save writes header + `{id, label, failures[, note]}`, accepted by `read_labels`; load is WB3; `sheet.jsonl` has no reader |
| Test prompts | plan §3, `prompts.py` | the sealed file (not read) | `read_test_prompts`, `prompt_meta`, `run.choose_prompts` | gated by hash, exact keys; id collisions WB5 |
| Calls into stage 1 | stage 1's modules | — | `protocol.classify`, `convert`, `parse_reply`, `authored`, `place_verdict`, `outside_world`; `generate.run_sample`, `check_server`, `check_weights`, `sampling`, `compact`, `repair_tail`; `score.Sample`; `geometry.shape` | signatures match at 56609d1; `score.Sample` built positionally with its 13 fields in order; `degenerate` reads `meta.single_ok` and `expect` |
| Gate registries | `pyproject.toml`, `prepush.sh`, `test_isolation`, `test_determinism` | this diff | pytest, ruff, the scans | testpaths, ruff lines and ignores name the package; `ALLOWED_SPAWNS` names both spawn sites; `SPIKE_HOST` exempts only `serve.py` |
| Claims | README, commits, O101 | — | the reader | D6 recount verified; "load not driven" true (WB3); pack's citation WB7; O101 vs the brief WB4 |

## Fold 2: status of every DW and W row (set from the tree at 04837f2)

| Id | Status | Reason |
|---|---|---|
| DW1 (with DA6) | fixed | brief §4 feeds plan faults in every r1 arm; `loop.fed` feeds `c.fault` in any arm; B1 covered |
| DW4 (with DA1) | fixed | two 0-based index spaces; `rules._with_parts` and the step 5 sentences name both |
| DW2 (with DA8) | fixed | `check.check_attempt` runs brief §4's order; reach is step 2's `out_of_range`; "floor" is §8.4's base |
| DW3 (with DA2) | fixed | `world_outcome` names no code (tested); the A3 rerun is stage 1's `generate.run_sample` |
| DW5 (with A6) | fixed | steps 1-4 stop at first fault; `rules.faults` returns every step 5 fault; S2 counts each (scope WB9) |
| DW6 (with DA5) | fixed | every cell reports C0 and C1 candidates; the rule reads C1; labelled C0 artefacts are WB2 |
| DW7 | fixed | r0 schema held to `arms.yaml`'s; `format` only in r1 |
| W10 | fixed | key carries `stage1-a3`; labels keyed (label set, id) |
| DW9 | fixed | only `parts_overlap` and `parts_disconnected` |
| DW10 | fixed | list in `instrument.yaml::functions`; `_check_schemas` refuses a differing enum |
| DW11 | fixed | `reply._reach_cm` includes a cylinder's centre plus radius |
| DW12 | fixed | brief §4 cites §11.3 |
| W11 (labels format) | fixed | versioned; `read_labels` refuses unknown version or theme; the page's load hole is WB3 |
| W14 (grammar order) | deferred | probe and checker built and tested, not run on the frozen build. Reason: needs the mini and the owner's go-ahead. Trigger: before the freeze commit, with the probe's report committed |
| W16 (arm names) | fixed | `arms.py` branches on flags; B arms never reach stage 1's arm branches; `--arms` accepts only `B_ARMS` |
| W15 (with E14) | fixed | one sentence per (code, cause), tested for indices and no model text |
| D6's cylinder approximation | fixed | `recount_d6.py` uses exact cylinders; rerun reproduces the README |
