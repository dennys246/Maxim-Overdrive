# Stage 1b brief, round 1: Wire integrity

Reviewed: `docs/design/research/specgen_spike/stage1b_brief.md` at e537564, against stage 1's frozen code
(`spikes/specgen/arms.yaml`, `protocol.py`, `generate.py`, `score.py`, `labelling.py`), `plan.md`, `results.md` and
`src/simcore/core/imagination.py`, `scene.py` at the same commit.

## Summary

The brief's new values mostly have a producer and a consumer, but three hops have two contradictory or missing
specifications, and each one decides what is scored: where `part_ref` is checked (§3 says before geometry, as a
refusal; §4 says after `place` accepts, as a structure finding), how the retry loop ends once structure findings join
it (stage 1's loop ends at the first M1 pass; the brief only says the budget is shared), and what B0 is (stage 1's A3,
or A3 with examples rewritten to v1). Several "unchanged" claims don't hold hop by hop: run through stage 1's
`protocol.classify`, every v1 reply is refused `unknown_field`, because `convert` drops only top-level `intent` and
renames only v0's keys (verified); a box's far corner between 301 and 349 cm passes both the scorer's bounds check and
`place` (verified), so the brief's "caught by the bounds check" is false for that window. The run record, the label
sheet and key, and the pack carry no format version, and a sample's identity has no pack in it, so per-iteration
runs and labels collide in `score.py`. Counts: 3 BLOCKER, 9 SHOULD-FIX, 4 NIT.

## Findings

### BLOCKER

**W1. `stage1b_brief.md` §3 (last bullet) vs §4 (intro and table): `part_ref` has two sites.** §3: "Every reference in
the reply is checked before geometry ... refused with its own code". §4: the structure check "runs after `place`
accepts a spec", and `part_ref` is its first code. These give different classes for the same reply. Failure scenario:
an S reply in B1 has a primitive naming no part and an inverted box. Under §3, it ends as `part_ref` (a refusal: does
it fail M1? is it fed back in B1, which has no H2?). Under §4, `place` refuses it `out_of_range`, which is fed back as
in A3, and `part_ref` is never computed. M1, S1, S2 and the feedback text all differ between the readings, and M1 is
part of the primary outcome. The brief must name one site, its place in stage 1's order (truncation, parse, bounds,
`place`: `arms.yaml::protocol.a3_conversation`, `protocol.classify`), and whether a `part_ref` attempt passes M1.

**W2. `stage1b_brief.md` §4 "Retries": the loop's end and the scored attempt are unspecified once findings join it.**
Stage 1's loop ends at the first M1 pass (`generate.py::loop_ends`). The brief says only that a refusal and a finding
"share the budget". Unspecified: (a) whether an M1 pass with a finding continues in B2/B3 (it must, for H2 to mean
anything, which changes `loop_ends`); (b) whether a finding that is "only reported" (`upside_down`, §9 item 4) or any
finding in B1 continues the loop, and with what message; (c) whether one attempt's feedback carries every finding or
the first in check order (S2 counts "per code", implying several); (d) which attempt is scored. Stage 1 scores the last
(`score.py::from_record`), so a B2 sample whose attempt 1 is accepted with a `loose` finding and whose attempt 2, after
feedback, is refused `over_budget` is scored as an M1 failure: feedback can lower M1, and the brief doesn't say that
is intended. (e) `too_small`: stage 1 ends the loop at it and counts it an M1 pass, but §4's check runs only "after
`place` accepts", so a `too_small` spec is never structure-checked, yet S1's denominator is "M1 passes". In stage 1,
R's dev classes include 241 `too_small` against 884 accepted (`results.md` M1 breakdown): about one R M1 pass in five
would enter S1 unchecked, counted as passing or excluded, by no rule.

**W3. `stage1b_brief.md` §6: B0 is defined twice.** The table says B0 is "stage 1's A3, rerun"; the line above says
"All arms keep stage 1's A3 decoding, examples and retry budget. Its examples are rewritten to v1". If B0 gets v1
examples it is not stage 1's A3, and its "second baseline, for drift" against stage 1's A3 samples compares different
prompts' contexts; if it keeps v0, it is not in any iteration's pack, and §7's "each run records the pack's hash" has
nothing to record for it. Decision rule (2) is a paired Δ over B0 (§8), so the baseline of the primary comparison is
ambiguous. Failure scenario: pack 3 rewrites the examples; one reading reruns B0 with them (B0 moves with tuning,
shrinking Δ), the other doesn't.

### SHOULD-FIX

**W4. `stage1b_brief.md` §3 "Every addition is dropped before `place`, as `intent` is in v0, so `place` and spec v0
are unchanged": the drop isn't the v0 mechanism.** `arms.yaml::protocol.drop_before_place` is a top-level key list and
`protocol.convert` applies it only at the top level; `keys_to_m` renames only v0's keys. `place` holds the spec to
`SPEC_KEYS = {name, primitives}` and each primitive to its schema (`scene.py::BOX`, which allows `name` but not
`part`). Verified (ran `protocol.classify` from this tree's `src` on three replies): a reply with `parts` and
`primitives[].part`, one with a box in `at_cm`/`size_cm`, and one with only `primitives[].part` each end `refused`,
code `unknown_field`. The brief must say where each of `parts`, `primitives[].part` and `at_cm`/`size_cm` is
removed or converted, in which order relative to `v / 100`, and that the protocol's drop contract changes (it is a
frozen-file change, so a new pack field, not "unchanged"). Note `scene.py::_LABELS` already has an optional primitive
`name`, a region name; the brief neither uses it nor says why `part` isn't it.

**W5. `stage1b_brief.md` §3, `at_cm`/`size_cm` bullet: "A box's far corner beyond 300 cm is caught by the bounds
check" is false for 301 to 349 cm.** `protocol.outside_world` tests against the 4 m scene at offset 0.503 m, so it
fires only past 349.7 cm; `place` checks extent across the object, not position. Verified: a 140 cm box with far
x = 340 or 344 cm is inside at both offsets and accepted; at 345 to 349 cm it is inside at offset 0.503 and outside
at the half-cell offset 0.553 (`generate.py::header` `offsets_m`), so its class depends on the offset, which M3
compares. v0's grammar capped every box at 300; v1 moves that cap from the grammar to a check that doesn't hold it,
while the instructions still tell the model 0..300. Cylinders have the same window today (centre 300, radius 40 is
accepted), so "as a cylinder's radius already is" is accurate only as a shared gap, not as "caught". The brief must
name the check that refuses a far corner past 300 and its code, or record the window as accepted.

**W6. `stage1b_brief.md` §3 schema: what the grammar can't enforce has no refusal path.** llama.cpp's schema grammar
is context-free (unverified on build 10621 for each item; the first is certain from the grammar's form): it can't check
that `rests_on` and `primitives[].part` name listed parts, that part names are unique, or that `at + size ≤ 300`.
`arms.yaml`'s schema comment records that it drops `maxLength` with a `pattern`, so "≤ 24 chars" holds only if the
part-name pattern bounds the length itself; the brief writes it as a length, not a pattern. `part_ref` covers unknown
names but not duplicate part names (§3 says "unique"; no code refuses two parts called `leg`), a part resting on
itself (vacuously in contact: `rest_mismatch` passes), or a part named `floor` (matches the snake_case pattern and
collides with the `rests_on` token). Failure scenario: four parts all named `leg`; every `primitives[].part: leg`
resolves, `part_ref` passes, and per-part findings name an ambiguous part.

**W7. `stage1b_brief.md` §3 and §4 `unstable`: two materials per primitive, and no stated density source.** v1 has
`parts[].material` and `primitives[].material`. `place` reads only the primitive's; nothing says what the part's is
for, whether a mismatch is a finding, or which one the centre of mass uses. The densities' source isn't named either;
the consumer that matches `place` is the material table (`maxim_overdrive.data.materials()`, `data/materials/core.yaml`,
whose hash the run header already records), and `place` counts overlapping volume twice in mass while the world keeps
only the later material (`imagination.py::_voxelize`). Failure scenario: a part says `wood`, its primitives say
`steel`; mass and M4 read steel, the model's plan reads wood, and `unstable` reads whichever its author picked.

**W8. `stage1b_brief.md` §5 S1, S2 and §6 B0: the structure check's inputs don't exist in B0.** B0 replies have no
`parts`, roles or `rests_on`, so every B0 primitive "names no listed part": `part_ref` fires on all of them, and
`loose`, `rest_mismatch` and `upside_down` are per part. "Reported per arm" then gives B0 an S1 of 0 by construction,
not by measurement. The brief must say how B0 (and stage 1's A3 samples, for drift) are checked, or that S1 and S2
are not reported for B0.

**W9. `stage1b_brief.md` §7 "An iteration is a versioned prompt pack ... Each run records the pack's hash": the pack
has no format, no path and no reader.** Stage 1's run header records `frozen` (`protocol.check_frozen`, a fixed
five-file list matched against `freeze.sha256`), and `score.py::read_run` refuses a run whose `frozen` isn't this
tree's, then re-derives every verdict from `raw` with the tree's one `arms.yaml` (`score.py::from_record`). With
several packs in one tree, the scorer needs to load each record's pack by its hash to re-run the conversion and the
structure check; the brief says only that the hash is recorded. "Versioned" here means numbered, not a format version:
no `version` field is given for the pack. Failure scenario: pack 2 changes the role list; scoring pack 1's runs with
pack 2 loaded re-derives different `upside_down` findings, or refuses every pack-1 file.

**W10. `stage1b_brief.md` §7: a sample's identity has no pack.** `score.py`'s `SampleKey` is (model, arm, prompt,
seed); `load` refuses a key that "appears twice", and `read_labels` refuses one "labelled twice". Iterations rerun the
same arms on the same tuning prompts and seeds, and §7 mixes B0 samples into each iteration's blind set. Failure
scenario: B1 pack 1 and B1 pack 2 on `f01` seed 0 can't be loaded together, and a B0 sample drawn into two
iterations' sets is refused at scoring, or must be labelled twice. Label ids are `r001`... per sheet
(`labelling.py::write_sets`), so two iterations' sheets share ids too. "Drift is read from the per-iteration sets"
(§8) has no key to join them.

**W11. `stage1b_brief.md` §8 labels and §9 item 5: the label formats are unversioned and the checkbox field is
unspecified.** Today the sheet row is `{id, prompt, label, question?}`, the key `{id, set, prompt_id, model, arm, seed,
m1_pass}`, and `score.py::read_labels` reads only `id` and `label`; none has a version (CLAUDE.md, "Every format is
versioned"). The brief adds checkboxes without naming their field, their value vocabulary (theme keys or labels; the
tag file `scores/posthoc_note_tags.json` has ten themes, `B E F H K M P R S V`, and §1 lists eight), or the reader that
refuses an unknown one. It also says labels are made "on the 3D page", which isn't in this tree (`labelling.py` writes
SVGs), so the page's output, the format the scorer reads, has no owner section. The key also needs the pack (W10).

**W12. `stage1b_brief.md` §1 and §7: cited evidence and a field not in this tree.** §1 cites `results.md`, "§6,
decided" and R-A3 0.167 [0.083, 0.267]; at e537564 `results.md` says "§6 is not decided", and no branch in this
repository carries the labels (`spikes/specgen/labelling/`, which the note-tag file's keys name). §7 deals the test
set "by family" and §3 fixes roles "from the prompt families", but no prompt file has a family field (fields: `id`,
`stratum`, `text`, `expect`, `template`, `single_ok`, `hard`, `breaks`); "family" exists only as `plan.md` follow-up
4's prose. Stage 1's metrics "carry over unchanged" only if the new prompts also carry `stratum`, `expect`,
`single_ok` and `hard` (M2(a), M2(b), M4, M6's `hard: shape` split, `labelling.draw`'s strata and M8's `impossible`);
the brief doesn't require them.

### NIT

**W13. `stage1b_brief.md` §9 item 2 (ruled): the ceiling arm runs "B2's pack" on a hosted model, but the pack's
schema is a llama.cpp grammar contract.** A hosted structured-output API accepts a different schema subset (patterns,
integer bounds, `maxItems` may be refused or ignored; unverified per provider), has no seed or llama-server `/props`, and
can't fill the header's `engine`, `weights_sha256` or `runtime` (`generate.py::check_server`, `check_weights`). The
brief should say which record fields the diagnostic leaves empty and that its M1 isn't comparable.

**W14. `stage1b_brief.md` §3: property order is load-bearing for H1 and unstated.** "Plan first" needs `parts`
emitted before `primitives`, and `part` first in a primitive. llama.cpp's converter fixes the key order from the
schema (unverified on build 10621 whether it follows `properties` order or `required` order); the brief should state
the order as contract, since H1 is read from it.

**W15. `stage1b_brief.md` §4 "What's fed back": the feedback string's format isn't given.** Stage 1 has one template
(`arms.yaml::feedback_template`, "The world refused that object: {agent_text}..."). The brief gives "the code and a
fixed sentence per code, plus the part names", but not the template, the joining of several findings, or a bound
(16 parts × the pattern's length). Bounded by the grammar's charset if W6's pattern carries the length.

**W16. `generate.py::parse_reply` and `parse_args`:** arms `B0`-`B3` reach the grammar branch only because
`arm != "A0"`, and `--arm` accepts only `A0`-`A3`; `labelling.TREND_ARMS` and `score.py::decision` hard-code `A3`.
Build-step items, listed so the "unchanged" claim for stage 1's code isn't read literally.

## The table

| Value / field | Producer | Format / units | Consumer | Refusal path | Verdict |
|---|---|---|---|---|---|
| `intent` | LLM under grammar | string ≤ 300 (maxLength, no pattern: enforced) | dropped by `convert` | n/a | ok |
| `name` | LLM | v0 pattern, ≤ 64 | `place` (`REGION_NAME`) | `bad_name` | ok, unchanged |
| `parts[]` (1..16) | LLM | list | structure check; must be dropped | none at `place` today: `unknown_field` (verified) | W4 |
| `parts[].name` | LLM | snake_case, "≤ 24", "unique" | `part_ref`, findings, feedback echo | grammar can't do unique or length-with-pattern; no code for duplicates or `floor` | W6, W15 |
| `parts[].role` | LLM | enum (fixed at freeze) | `upside_down` | grammar enum | ok; vocabulary from "families" undefined, W12 |
| `parts[].material` | LLM | enum, v0's five | nothing named | none; mismatch with primitive unhandled | W7 |
| `parts[].rests_on` | LLM | 1..4 of part name or `"floor"` | `part_ref`, `rest_mismatch` | existence: `part_ref`; self, `floor` collision: none | W6 |
| `primitives[].part` | LLM | part name | `part_ref`; must be dropped per primitive | `unknown_field` at `place` today (verified) | W1, W4 |
| `at_cm`, `size_cm` (H3) | LLM | int cm, 0..300, 1..300 | converter to `min_cm`/`max_cm`, then `v / 100` | far corner 301..349 cm: none (verified) | W4, W5 |
| `min_cm`/`max_cm` (non-H3) | LLM | int cm 0..300 | `convert` → `min_m`/`max_m` | `out_of_range` at `place` | ok, unchanged |
| converted spec | spike converter | metres, `name` + `primitives` only | `outside_world`, `place` | scorer bounds, `place` codes | W4 (drop contract changes) |
| structure check input | converted spec | authored metres | `structure.py` | n/a | ok (resolution rule held) |
| densities for `unstable` | unnamed | kg/m³ | `structure.py` | n/a | W7 |
| structure codes and order | `structure.py` | 6 codes, ordered | feedback, S2, loop | site of `part_ref` contradictory | W1 |
| B0 structure inputs | B0 reply (v0) | no parts | S1, S2 | `part_ref` on every sample | W8 |
| feedback text | spike | code + sentence + part names | next user turn | none | W15 |
| loop end and scored attempt | `loop_ends` | per attempt | M1, S1, S2, composite | undefined with findings; `too_small` unchecked | W2 |
| B0 definition | pack / `arms.yaml` | arm config | Δ in §8 rule (2) | n/a | W3 |
| pack | author | unversioned, "each hashed" | header, scorer re-derivation | none named | W9 |
| run header `frozen`, `version: 0` | `generate.py::header` | fixed 5-file list | `score.py::read_run` | refuses other frozen sets | W9 |
| per-attempt record | `run_attempt` | stage 1 keys | `from_record` re-derives | no finding fields or pack named | W9 |
| `SampleKey` | `score.py` | (model, arm, prompt, seed) | load, labels, draws | refuses duplicates across iterations | W10 |
| label sheet, key, labels | `labelling.py`, the page | unversioned JSONL; ids `r001`... | `read_labels` (`id`, `label` only) | unknown label refused; checkboxes unread | W10, W11 |
| failure checkboxes | owner on the page | unspecified | unspecified | none | W11 |
| test prompts | author, "by family" | needs `stratum`, `expect`, ... | M2, M4, M6, draws, power | no family field exists | W12 |
| §1 evidence | `results.md`, labels | cited | brief's premises | not in tree at e537564 | W12 |
| ceiling arm | hosted model | different schema subset | header, M1 | header fields unfillable | W13 |
| key order in reply | grammar | schema order | H1 | unstated | W14 |
