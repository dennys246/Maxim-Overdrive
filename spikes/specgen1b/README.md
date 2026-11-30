# Stage 1b of the spec generator spike: the build

The contract is `docs/design/research/specgen_spike/stage1b_brief.md`; the pre-registration draft is
`stage1b_plan.md`; the owner's build rulings are O101. Throwaway spike code: nothing in `src/` imports it, and it
imports stage 1's modules (`spikes/specgen/`) read-only, by their bare names, editing none of them. The gate runs
`tests/` and lints the package; it isn't type-checked by the gate (mypy's files are `src`, `tests`, `scripts`), so it
was held to `mypy --strict` by hand at the build.

## What's here

| Module | Does |
|---|---|
| `instrument.yaml`, `instrument.py` | the frozen instrument: `subcell_solids.md`'s commit and copied values, the 300 cm reach, retries, the `function` list, the ten `failures` themes, the seeds and sizes, the rule's arms, pairs and P |
| `solids.py` | §4.1 contact, §4.2 overlap, §8.4's base, in integer micrometres |
| `reply.py`, `plan.py`, `rules.py`, `check.py` | steps 1–2, step 3, step 5 and the diagnostics, and all five as one pure function |
| `feedback.yaml`, `feedback.py`, `faults.py` | the frozen sentences, and messages built only from them and whole-number indices |
| `arms.py`, `pack.py`, `packs/pack_01.yaml` | the arms table; packs (common text, disjoint deltas, three example forms, schemas) |
| `loop.py`, `serve.py`, `run.py` | the retry loop; the host side (the only clock); the entry points |
| `records.py`, `freeze.py`, `prompts.py` | run files and their keys; the freeze manifest; the slice and the sealed test set |
| `outcomes.py`, `stats.py`, `scorer.py` | re-derived outcomes; plan §6's bootstrap; the metrics, composites and rule |
| `labels.py`, `labelsets.py`, `labelpage.py` | the label formats; the seeded draws; the labelling page |
| `probe_grammar.py`, `recount_d6.py` | checklist W14's probe for the mini; delta 1's D6 recount |

## Running (nothing runs before the freeze)

Every entry point refuses a tree without a `freeze.sha256` that matches it, and the freeze is the owner's call (plan
§8). From `spikes/`, on the machine that reaches the server:

```
python -m specgen1b.run a3-rerun --split dev --model S --endpoint <url> --weights-sha256 <measured> --out-dir <dir>
python -m specgen1b.run b-arms --iteration 1 --model S --pack specgen1b/packs/pack_01.yaml --endpoint <url> ...
python -m specgen1b.scorer --runs <dir>/*.jsonl --out <json> [--draw iteration:2 --labels-dir <set>]
python -m specgen1b.labelpage <set> <set>/label.html
python -m specgen1b.scorer --runs ... --out ... --labels-dir <set> --labels <set>/labels.jsonl
```

## How the cited laws are read (for review to judge)

- **Contact on a curved side.** §4.1's "overlap exceeds the tolerance along each face axis" is read, for a face
  touching a cylinder's side, as the stretch of the face within the tolerance of the cylinder. At a gap of exactly
  1 mm that stretch has no width, so a cylinder's side contact ends at a gap of about 998 µm, not 1,000 µm; and an
  exactly tangent cylinder is a line at zero tolerance, contact only through the tolerance. Stacked faces involving a
  disc use the footprints' penetration depth (for two boxes, §4.1's own words: both axes' overlap).
- **Overlap joins.** For `parts_disconnected` (§8.4's "contact path"), overlapping parts count as joined;
  `parts_overlap` reports the overlap itself. So one bad joint is one fault, not two.
- **`plan_rest`** reads touching as step 5's joined (in contact or overlapping); `"floor"` holds when one of the
  part's primitives is in the base (O101).
- **The slice** draws from the dev pool's possible strata only: the test set holds no impossible prompt (plan §3).
- **A parse failure** is fed back and retried (brief §4's loop ends only at a pass, a truncation or the third retry),
  with `feedback.yaml`'s `parse_failure` sentence; stage 1's A3 ended there.

## D6 recounted with exact cylinders (`python -m specgen1b.recount_d6`)

The last attempt of every dev M1 pass of stage 1's runs, under step 5 (delta 1's approximated counts in brackets):

| Run | M1 passes | `parts_overlap` | `parts_disconnected` | either |
|---|---|---|---|---|
| R-A3 | 1,125 | 643 (643) | 134 (137) | 710, 63.1% (713) |
| S-A3 | 683 | 325 (325) | 29 (30) | 344, 50.4% (345) |
| R-A2 | 814 | 453 (453) | 107 (109) | 512, 62.9% (514) |

The 1 mm tolerance decides 58 of 106,546 pairs (each an exactly tangent curved side, apart at 0 and touching at
1 mm) and 7 of the 2,622 specs' step 5 verdicts (4, 1, 2).

## What the build did not verify

- **The grammar on the frozen llama.cpp build** (W14): `probe_grammar.py` and its checker are built and tested; the
  probe runs on the mini, which waits on the owner.
- **The labelling page's resume** (loading a saved file): its save was run once in headless Chrome (label, tick two
  themes, add a note, save) and the file read back by `labels.read_labels`; loading wasn't driven. The gate holds the
  page's build, not its JavaScript.
- **The test prompts' key names** (`family`, `seen`): `prompts.read_test_prompts` reads the plan's fields, written
  against fixtures; the sealed file's names wait on the owner's confirmation.
- **The cross-check against `src/`'s `place`** once the S steps land (delta 1, D4): a checklist item for then.
