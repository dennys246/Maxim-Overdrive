## Trust boundary and Determinism and replay: r1drift (origin/main..ce58286)

**What ran.** I read `docs/code_review.md`, the diff (drift.py, instrument.py/yaml, scorer.py, freeze.py, tests), and the code the diff depends on: `records.read_run`/`_check_header`/`_sample_key`/`_check_attempt`, `runset.load`/`_check_prompts`/`_check_what`, `stats.rate`/`rng_for`, `provenance.drift`, `strict.read_jsonl`, and `scorer.main`'s except clause. I ran three probes under `PYTHONDONTWRITEBYTECODE=1` with the worktree `.venv`. They import `_support` and `specgen1b` read-only and write files only to `<scratchpad>/review/r1drift/trust/` (probe1.py, probe2.py, probe3.py). I ran no pytest. The worktree stays clean (`git status --porcelain` empty).

**What holds (probed):**
- Both pinned stage 1 files hold seed-0 attempts for exactly the 150 dev-pool prompts: none missing, none extra, no empty attempt list, every attempt has a text `raw`. So on the shipped path, `runset.load` stops `reference[pid]` from raising `KeyError`. The header ids must equal the pool, the seed must be the sample seed, and stray prompts are refused ("load stray -> FileRefused ... samples of prompts its run doesn't sample").
- `stage1_replies` refuses a missing file and a changed file (existing tests, and my reading).
- After `read_run`, `compare` only touches `a["raw"]` (a str) and `last.get(...)` on non-empty attempt lists, and `read_run` enforces all of that. Malformed attempts are refused before `compare` sees them.
- `P_q`/`r_min`: int 1, int 0, `true`, `0.0`, `1.0`, `.nan`, `'0.8'`, null, missing key and the old `P` key are all refused with `FileRefused`.
- Rule 1's generators are named `rule1/precision/{model}/{arm}` and `rule1/cost/{model}/{arm}`, seeded by `stats.rng_for(seed, name)`. No other statistic in `scorer.py` uses those names (`m1/`, `s1/`, `c0cand/`, `c1cand/`, `seen*/`, `rule2/`, `{comp}/`). Each interval depends only on its own values and name, not on what else was scored.
- By inspection, nothing in `compare`'s output depends on the hash seed. It iterates no set, sorts samples by `prompt_id`, keeps `class_differs` in that order, and sorts models. This holds for a single file per model; see finding 2 for what happens otherwise.

### Findings

**1. BLOCKER: `spikes/specgen1b/drift.py::stage1_replies` and `drift.py::compare`. A run file whose model id isn't `R` or `S` crashes the scorer with a `KeyError` traceback.**
No reader checks `head["model"]["id"]` against the models: not `records._check_header`, not `runset`, not `outcomes`, not `provenance.COMPARED`. `drift` is the first code to use it as a key, in `inst.stage1_a3_runs[model]`, and `scorer.main` catches only `FileRefused`, `FileExistsError`, `FreezeRefused` and `FrozenMismatch`.
- Scenario, probed: a dev A3 rerun file with `model.id = "r"` (lowercase) passes `runset.load` ("load lowercase r -> OK"). On macOS's case-insensitive filesystem, `runs/r-A3-dev.jsonl` opens R's pinned file, and then `inst.stage1_a3_runs["r"]` raises `KeyError 'r'`.
- `model.id = "../runs/R"` resolves to an existing file the same way and gives `KeyError '../runs/R'`. That is also a path built from untrusted text, though the hash check stops it from reaching content.
- `model.id = "Q"` is refused, but with a misleading message: "Q-A3-dev.jsonl: stage 1's A3 run can't be read (FileNotFoundError)". It blames stage 1's file, not the run's model id.
- The root cause is upstream of the diff, in the run header gate, but this diff is the first consumer to turn it into a traceback.
- Proposed fix (unverified): refuse a model id outside the instrument's pinned models at the header or `runset` gate, so that `compare`'s lookups can't miss. Add a rejection-path test plus a gate-registry row.

**2. SHOULD-FIX: `spikes/specgen1b/drift.py::compare`. Two dev A3 rerun files for one model: last one wins, so the output depends on argument order and half the prompts are silently dropped.**
`out[model] = {...}` overwrites per file. `runset.load` accepts two partial files for the same model on disjoint prompts: their keys never collide, and `_check_prompts` allows a short run ("load split R -> OK", 150 samples scored).
- Probed: R split into `Ra` (75 prompts) and `Rb2` (the other 75, one last reply changed). `compare([Ra, Rb2])` gives `prompts 75, replies_identical 74, class_differs ['g09']`. `compare([Rb2, Ra])` gives `prompts 75, replies_identical 75, class_differs []`.
- So the same run set gives two different `drift_vs_stage1` outputs depending on argv order. Both outputs silently cover only 75 of the 150 prompts, while the rest of the scoring reads all 150.
- Proposed fix (unverified): either refuse a second dev A3 rerun file per model in `runset` (one file per run, which records.py's docstring already states), or accumulate across files. Which one is a design call.

**3. SHOULD-FIX: `spikes/specgen1b/tests/test_specgen1b_scorer.py::test_the_scorer_scores_and_draws_alike_under_two_hash_seeds`. The new output's hash-seed independence is untested.**
That test runs tuning B-arm runs with no dev A3 rerun, so `drift_vs_stage1` is `{}` there. The gap is wider than the brief's premise, though: the test never compares the scorer's result JSON across the two hash seeds at all. It writes `d1.json` and `d2.json` but compares only the three drawn label files. So under two seeds, neither `drift_vs_stage1` nor `cells` nor rule 1's output is compared.
- `test_the_cli_draws_an_iteration_set_and_scores_its_labels` does exercise `drift_vs_stage1` on the shipped CLI path with a 150-prompt rerun, but under one hash seed only.
- By inspection, `compare` is hash-seed independent today. The risk is regression: a later `set` in `compare` or in `protocol.classify`'s code choice would not be caught.
- Proposed fix (unverified): include a dev A3 rerun in that test's run set, and assert the result JSON bytes are equal across `PYTHONHASHSEED` 1 and 2, as it already does for the drawn files.

**4. NIT: `spikes/specgen1b/instrument.py::read_instrument` (the `stage1_a3_runs` check). A malformed pin is accepted, and the refusal comes later and blames the wrong file.**
`_HEX64.match(str(h))` uses `$`, which matches before a trailing newline, and `str()` turns any value into text.
- Probed: a pin of `"<64 hex>\n"` is ACCEPTED. A pin that is a 64-digit YAML integer is ACCEPTED, stored as an `int` in a `dict[str, str]`.
- Either one later fails in `stage1_replies` as "R-A3-dev.jsonl isn't the stage 1 run instrument.yaml pins", which blames stage 1's run instead of the instrument.
- Uppercase hex, a list value, and an extra or renamed model key are refused.
- `instrument.yaml` is now frozen (it's in `FROZEN`), so exposure is low.
- Proposed fix (unverified): `type(h) is str and _HEX64.fullmatch(h)`.

**5. NIT: `spikes/specgen1b/scorer.py::score` and `drift.py::compare`. Each run file is read and parsed twice.**
`compare` calls `read_run` again on files `runset.load` already validated, but none of `runset`'s checks (prompts in the dev pool, sample seed, kind against arm) are reapplied.
- Scenario: if a file changes between the two reads (a rerun still appending to it, say), `drift_vs_stage1` describes bytes nobody validated, and a stray prompt id raises `KeyError` inside `compare`.
- Probed directly: `compare` on a file holding a prompt outside the pool raises `KeyError 'zz-not-a-prompt'`, where `runset.load` refuses it.
- `compare` is public and its docstring doesn't say it relies on a prior `runset.load`.
- Proposed fix (unverified): pass `compare` the heads and samples `runset.load` already read, instead of the paths.

**Counts:** 1 BLOCKER, 2 SHOULD-FIX, 2 NIT.
