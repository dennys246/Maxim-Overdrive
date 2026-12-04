# Stage 1b of the spec generator spike: the build

The contract is `docs/design/research/specgen_spike/stage1b_brief.md`; the pre-registration draft is
`stage1b_plan.md`; the owner's build rulings are O103. Throwaway spike code: nothing in `src/` imports it, and it
imports stage 1's modules (`spikes/specgen/`) read-only, by their bare names, editing none of them. The gate runs
`tests/` and lints the package; it isn't type-checked by the gate (mypy's files are `src`, `tests`, `scripts`), so it
was held to `mypy --strict` by hand at the build.

## What's here

| Module | Does |
|---|---|
| `instrument.yaml`, `instrument.py` | the frozen instrument: `subcell_solids.md`'s commit and copied values, the 300 cm reach, retries, the `function` list, the ten `failures` themes, the seeds and sizes, the rule's arms, pairs and rule 1's bars (`P_q`, `C_max`), the pins of stage 1's A3 runs |
| `solids.py` | §4.1 contact, §4.2 overlap, §8.4's base, in integer micrometres |
| `reply.py`, `plan.py`, `rules.py`, `check.py` | steps 1–2, step 3, step 5 and the diagnostics, and all five as one pure function |
| `feedback.yaml`, `feedback.py`, `faults.py` | the frozen sentences, and messages built only from them and whole-number indices, except step 4's, which carry `place`'s engine-written `code` or `code (field)` (never model text: `Refused.field` is a name simcore wrote) |
| `arms.py`, `pack.py`, `packs/pack_01.yaml` | the arms table; packs (common text, disjoint deltas, three example forms, schemas) |
| `loop.py`, `runcell.py`, `hosted.py`, `serve.py`, `run.py` | the retry loop; what a run writes and which prompts it samples (frozen); what C2 is asked, how its reply is read, and its spend ledger (frozen; O109, O110); the host side (the only clock and connection); the entry points' argument parsing |
| `records.py`, `freeze.py`, `prompts.py` | run files and their keys; the freeze manifest; the slice and the sealed test set |
| `provenance.py`, `runset.py` | what a run ran on, and the check that the code tree hasn't moved (`provenance.drift`); one run set per scoring (one split and iteration, one pack across the B arms and C2, each run's kind matching its arm, each run's prompts the ones its kind samples) |
| `outcomes.py`, `stats.py`, `drift.py`, `scorer.py` | re-derived outcomes; plan §6's bootstrap; the A3 rerun against stage 1's replies; the metrics, the weighted composites, the rule |
| `labels.py`, `labelsets.py`, `labelpage.py` | the label formats; the seeded draws; the labelling page |
| `probe_grammar.py`, `recount_d6.py`, `measure_rule1.py` | checklist W14's probe for the mini; delta 1's D6 recount; stage 1 under rule 1 (O106) |

## Running (frozen: `freeze.sha256`, owner, 2026-11-30)

The runs and the scorer refuse a tree whose instrument doesn't match `freeze.sha256`, and the freeze is the owner's
call (plan §8). The manifest covers plan §7's instrument (`freeze.FROZEN`), `runcell.py` (what a run writes and which
prompts it samples) included; the entry points' argument parsing, the host side, the page and the one-off tools
(`freeze.UNFROZEN`) stay editable, so C2's client can be built after it. The page, the D6 recount and the grammar probe don't check the freeze (the probe runs before it). The scorer
reads one run set at a time and refuses runs made on another `src/`, data or lock unless `--rescore-on-this-tree`,
which its output names. Before scoring, run `scripts/check_lock.py` in the scoring environment: the scorer checks the
lockfile's digest a run recorded, not the packages installed (build delta 1, DD5). From `spikes/`, on the machine
that reaches the server:

```
python -m specgen1b.run a3-rerun --model S --endpoint <url> --weights-sha256 <measured> --out-dir <dir>
python -m specgen1b.run b-arms --iteration 1 --model S --pack specgen1b/packs/pack_01.yaml --endpoint <url> ...
python -m specgen1b.run c2 --provider anthropic --hosted-model claude-fable-5-2 \
    --pack specgen1b/packs/pack_04.yaml --test <sealed file> --out-dir <dir>     # O109's $150; ANTHROPIC_API_KEY set
python -m specgen1b.run c2 ... --probe-iteration 4 --limit 5 --spend-cap-usd 5 --out-dir <dir>  # a probe (O110)
python -m specgen1b.scorer --runs <iteration k's files and the dev A3 rerun> --out <json> [--draw iteration:<k> --labels-dir <set>]
python -m specgen1b.labelpage <set> <set>/label.html
python -m specgen1b.scorer --runs ... --out ... --labels-dir <set> --labels <set>/labels.jsonl
```

At the final test, every B-arm and C2 run is on the frozen pack (`instrument.yaml` `final_test`, O107) and C2 on its
hosted model (O109): the run command refuses anything else before a request or a test prompt is read, and the
scorer refuses the file. C2's spend is held by a ledger (`hosted.py`): the final test's is one file per pack and model
in `runs/` (`run.C2_LEDGERS`), so run the final test from one checkout and commit the ledger after each run; a probe's
sits beside its file. Each call is reserved at
its worst case before it is made and settled at the tokens the API reports, a call that could pass the cap is never
made, and the final test's cap is the instrument's. A probe runs on tuning prompts under its own cap of at most $10,
into a file no scorer reads (O110). C2 ends a sample at a decline or an empty reply, and every C2 reply is held to the
arm's full schema, which the API can't enforce, with integers held to JSON integers and no key repeated (O110).

**Before C2's test run, the probe must show** (what no offline test can, C2 round 1 Executor S3): the API accepts
r1's transformed schema; at least one sample needs a retry and its next attempt is answered, so a retry that carries
the earlier reply as text, without its thinking blocks, is accepted; every reply names `claude-fable-5-2` as its
model; and the test's projected spend (the probe's mean cost per attempt × 178 samples × 2.6 attempts, iteration 4's
rate) is under $135, 90% of the cap. If any fails, the test run waits: a fix and, where it changes what C2 is asked, a
new freeze; or, for the spend, the owner's ruling on the cap.

A label set scores only its own run set (`kNN` iteration k's, `test` the final test's). At an iteration, C0 and C1 are
computed over the slice's samples only, the A3 rerun's included, since its labels are drawn from the slice; a cell
with a drawn item still unlabelled reports no estimate. A run is held to the instrument's sample seed; one that stopped short is scored and listed
under `run_set.incomplete_runs`, and plan §6's rule (`--decide`) refuses it (owner, 2026-11-30).

## How the cited laws are read

`instrument.yaml`'s `subcell_solids.readings` holds the three that decide step 5 verdicts, so every run header carries
them; the owner ruled the two that `subcell_solids.md` §8.4 leaves open (O104, which states them; not restated here).

- **Contact on a curved side.** §4.1's "overlap exceeds the tolerance along each face axis" is read, for a face
  touching a cylinder's side, as the stretch of the face within the tolerance of the cylinder. At a gap of exactly
  1 mm that stretch has no width, so a cylinder's side contact ends at a gap of about 998 µm, not 1,000 µm; and an
  exactly tangent cylinder is a line at zero tolerance, contact only through the tolerance. Stacked faces involving a
  disc use the footprints' penetration depth (for two boxes, §4.1's own words: both axes' overlap).
- **`plan_rest`** reads touching as step 5's joined (in contact or overlapping); `"floor"` holds when one of the
  part's primitives is in the base (O103).
- **The slice** draws from the dev pool's possible strata only (plan §4's owner line).
- **A parse failure** is fed back and retried (brief §4's loop ends only at a pass, a truncation or the third retry),
  with `feedback.yaml`'s `parse_failure` sentence; stage 1's A3 ended there. Under the grammar it is rare.
- **Step 2's own outcomes** (`out_of_range`'s `domain` cause and `plan_form`) are O105's; an integer past Python's
  digit limit is a parse failure, so no reply can crash a check (build round 1, TB1).
- **C0 and C1 from labels** weight each labelled candidate by the inverse of its chance of being drawn: four of a
  cell's candidates at an iteration, all C1 candidates and a quarter of the step 5 faults at the final test. A cell
  whose draw can't support a composite reports None and why: C0 for an iteration's B arms (only C1 candidates are
  drawn), and C0 for C2 (its step 5 faults are never drawn; O105).
- **Rule 1** is brief §8's, at the instrument's bars (O106): `scorer.rule1_arm`, with `stats.precision` (exact) and
  `stats.calls_per` (bootstrap); `measure_rule1.py` scored stage 1's runs under it (`evidence/rule1_stage1.json`).
- **The replay** (`drift.py`, scored as `drift_vs_stage1`) holds the dev A3 rerun to stage 1's seed-0 replies, prompt
  by prompt (plan §4); it is reported and decides nothing (O106).

## D6 recounted with exact cylinders (`python -m specgen1b.recount_d6`)

The last attempt of every dev M1 pass of stage 1's runs, under step 5 (delta 1's approximated counts in brackets):

| Run | M1 passes | `parts_overlap` | `parts_disconnected` | either |
|---|---|---|---|---|
| R-A3 | 1,125 | 643 (643) | 134 (137) | 710, 63.1% (713) |
| S-A3 | 683 | 325 (325) | 29 (30) | 344, 50.4% (345) |
| R-A2 | 814 | 453 (453) | 107 (109) | 512, 62.9% (514) |

The 1 mm tolerance decides 58 of 106,546 pairs (each an exactly tangent curved side, apart at 0 and touching at
1 mm) and 7 of the 2,622 specs' step 5 verdicts (4, 1, 2).

## Verified outside the gate, and what isn't

- **The grammar on the frozen llama.cpp build** (W14): `probe_grammar.py` ran on the mini (build 10621, model S, pack
  1): 40 replies through B1's and B3's grammars, 0 violations of key order, integer ranges or patterns
  (`evidence/probe_grammar_S.json`). That run didn't count truncated replies apart; the fold added the count.
- **C2's probe** (2026-12-03, owner's Mac, main at a45ffed, SDK 2.16.0; `evidence/c2_probe/`): 5 iteration-4
  prompts on pack 4, 7 calls, $0.63 of a $5 cap. Each condition above held: the transformed schema was accepted;
  2 samples (f16, f34) needed a retry and both retries were answered and accepted; every reply named
  `claude-fable-5-2` (the client refuses any other); projected test spend $0.090 × 178 × 2.6 = $42 (every sample
  at 4 attempts at the dearest call, $0.133: $95), under $135. Both first-attempt failures were r1's part-name
  pattern (`stretchers`, `threshold`: over 8 characters), which the API can't enforce and B2's grammar makes
  impossible; C2 spends an attempt where B2 can't fail. Completion tokens track reply length (about one per
  character), so adaptive thinking at effort `high` thought little or not at all on these prompts.
- **The labelling page** in headless Chrome: a save (label, two themes, a note) read back by `labels.read_labels`;
  and the resume: stage 1's headerless labels refused, a good file loaded, a file with one unknown theme refused
  whole. The gate holds the page's build and that it carries the strict handler, not its JavaScript.
- **The test prompts' format** is the sealed file's own, read from its key names and value types only, never its
  content (2026-11-30): version 0, a `split` name and `prompts`, each with the plan's fields; the reader follows it
  (owner, 2026-11-30), tested on stand-in files of that shape.
- **Not yet: the cross-check against `src/`'s `place`** once the S steps land (delta 1, D4; O104's readings).
