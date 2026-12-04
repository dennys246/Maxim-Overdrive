# Stage 1b build, review round 1: Determinism and replay

Reviewed: 04837f2 (branch phase6/specgen1b-build) against origin/main 56609d1. Lens: given the same committed run files,
packs, instrument and labels, does the scorer give a bit-identical result and the same draws, whatever the hash seed,
the file order or the set of files passed, and is drift in what it re-derives with caught?

## Summary

The scorer is bit-identical across hash seeds, `--runs` order and line order within a run file, checked on a frozen copy
with varied replies, two models, four arms and fault codes: one digest for forward order, reversed order, shuffled
sample lines, and `PYTHONHASHSEED` 0, 1 and random. Label draws were byte-identical under hash seeds 1 and 2. Each
statistic's bootstrap generator depends only on its name and its sorted prompts. Resume refuses any header difference
except `machine`. Only `serve.py` reads a clock, and the wall time it records decides nothing.

Two things are wrong at the level of what gets scored. The outputs and draws depend on which set of files is passed,
and nothing refuses a wrong set: iterations, packs and splits merge silently. And most of the code and data the
re-derivation runs is outside both freezes, and the scorer never compares it with the header's record of it; stage 1's
scorer refused at least the data drift.

Counts: 2 BLOCKER, 2 SHOULD-FIX, 3 NIT.

## Findings

### BLOCKER

**DB1. `scorer.py::load`, `scorer.py::_cells`, `labelsets.py::iteration_items`, `labelsets.py::test_items`: a score and a
draw are functions of whichever files are passed, and nothing refuses a mixed set.** `Outcome` keeps no run identity,
so cells are keyed by (model, arm) only. `load` checks only `head["frozen"]`, never the split, the iteration or the pack;
stage 1's `score.read_run` refused a file of another split. The README shows `--runs <dir>/*.jsonl` beside
`--draw iteration:2`. Failure scenarios, run on a frozen copy (`exp.py`):
- Scoring iteration 2's files (pack 1) with iteration 3's (pack 2): no refusal. S/B0 holds 40 samples instead of 20,
  and S's objective goes from 0.4875 to 0.44375: two packs averaged into one number.
- `--draw iteration:2` with iteration 3's files in the glob changes S/B1's drawn items (b22 is replaced by f29): the
  pool takes samples from any pack whose prompts are in slice 2.
- A tuning run's header edited to `"split": "test"` scores to the same digest: the split is never read.

At the final test, `--draw test` and `--decide` take every B-arm sample passed: with one stray tuning file, tuning
samples join the test label set, the 25% draw shifts, and rule 1 and rule 2 run over the 178 test prompts plus the
slice's, with no message.

Fix (unverified): carry the header's run (`what`, `split`, `iteration`) and pack key into `Outcome`; refuse a scoring
whose files aren't one coherent set (one split; for B arms one pack per iteration); restrict an iteration draw to that
iteration's files and the dev A3 rerun, and the test draw and `--decide` to `split == "test"`.

**DB2. `scorer.py::load` (`head["frozen"] != frozen` is its only provenance check): verdicts can change after the freeze
with no signal.** Stage 1b's freeze covers only `spikes/specgen1b/*.py|*.yaml`; stage 1's `check_frozen` only its five
data files. The re-derivation also runs stage 1's code (`protocol.classify`, `authored`, `outside_world`,
`place_verdict`, `geometry.shape`, `score.Sample.degenerate`, which decides C0 and C1 candidates, and `score.rng_for` and
`score.SEED`, every interval), simcore's `place` and `refusals`, `data/materials/core.yaml`, and numpy through the lock.
The header records `spike_tree.stage1`, `src_tree`, `simcore_commit`, `data_sha256` and `lockfile`; the scorer compares
none. Stage 1's `score.read_run` refused a `data_sha256` mismatch; stage 1b dropped that check. Failure scenario, run:
every header's `src_tree`, `simcore_commit`, `data_sha256`, `spike_tree.stage1` and `lockfile.sha256` set to wrong
values; the scorer exits 0 with the same digest. The committed hash-seed test itself scores headers with
`src_tree: "111…"` and `data_sha256: "5"` (`PROV`). Plan §6 expects `src/` to change (the S steps, then rescoring) and
says the frozen numbers stay the pre-registered result; after that the frozen scorer silently gives different M1, C1
and rule verdicts, and the final `--decide`, after 8 to 10 hours of labelling over several sessions, may run on a moved
tree. Fix (unverified): at load, compare each header's `data_sha256`, `lockfile`, `spike_tree.stage1` and `src_tree`
with the current tree's and refuse on a difference, or add stage 1's code and the engine tree to the manifest; a
deliberate rescore under a new `src/` becomes an explicit flag, written into the output.

### SHOULD-FIX

**DB3. `labelsets.py::iteration_items`, `labelsets.py::test_items`: one generator is threaded through every cell or
sample, so a cell's draw depends on the other cells.** `rng.permutation(len(pool))` uses as many draws as the pool has
items, so later cells' picks depend on every earlier cell's presence and size; a missing cell is skipped silently, not
reported short. Run: drawing iteration 2 without S/B3's file changes 9 of R's 12 items, with no warning. In
`test_items`, S's 25% draws depend on R's count of eligible fault samples (R sorts first) and on any other B-arm file
passed. The cut test only shows removing S after the draw leaves R alone. The scorer's statistics avoid this (one
generator each, `rng_for`); the draws don't. Fix (unverified): each cell's generator from its seed and the cell's name,
and each test sample's coin from its seed and key; or refuse unless the expected cells are present. The instrument's
"default_rng(2000 + k)" comment must still describe the code.

**DB4. `tests/test_specgen1b_scorer.py::test_the_scorer_scores_and_draws_alike_under_two_hash_seeds`: this guard can
hardly fail.** Its name says "draws", but `--check` refuses `--draw`, so no draw is compared across hash seeds. Its
fixture has one model and one reply per arm on all 20 prompts; checked (`exp2.py`): the crate and `CLEAN` replies get
no fault in any arm, so every sample is identical and `s2_fault_mix` is empty. Run: on a copy, `s2_fault_mix` changed
to `list({f.code …})` (order from set iteration) and frozen again; on a varied fixture, `--check` printed FAIL with two
digests. Not run: the same mutation on the committed fixture (inferred to pass there, the set being empty in both
processes). Fix (verified on a varied fixture, `exp.py`): both models, replies producing several fault codes and both
candidate kinds; plus a separate two-hash-seed comparison of a drawn set's `sheet.jsonl`, `key.jsonl` and
`items.jsonl` (byte-identical in my run).

### NIT

**DB5. `outcomes.py::_b_outcome`: the pack is looked up by hash and never used.** `constrained` comes from
`head["schema_digest"]` and is never compared with `digest(pack.schema(arm))`; a header whose schema digest disagrees
with its pack scores silently. Fix (unverified): compare and refuse; drop the unused parameter.

**DB6. `instrument.yaml::seeds.bootstrap` is read by nothing.** The bootstrap seed is stage 1's `score.SEED`
(`stats.py` calls `score.rng_for`). Fix (unverified): use `inst.seeds["bootstrap"]` and assert it equals `score.SEED`,
or delete the key.

**DB7. `scorer.py::check`: the subprocesses run with `cwd=spikes/`,** so relative `--runs` and `--labels` resolve against
`spikes/`; run from elsewhere it crashes with a `CalledProcessError` traceback (loud). Fix (unverified): resolve paths
before spawning.

## Checked list

| Question | Result |
|---|---|
| Bit-identical under `PYTHONHASHSEED` 0, 1, random | yes (one digest; `exp.py`) |
| `--runs` order reversed | yes, same digest |
| Sample lines shuffled within each file | yes (`load` sorts by `SampleKey`) |
| dict and set order in the output | sorted; `json.dumps(sort_keys=True)` |
| Bootstrap: one generator per statistic | yes: `rng_for(name)` over sorted prompt keys; names unique per cell and statistic |
| Slice draw depends only on seed, k and the frozen dev file | yes |
| Iteration and test label draws depend only on seeds and their own cell | **no** (DB1, DB3) |
| Blinding | seed plus k over a deterministic order; byte-identical under two hash seeds |
| Clock, randomness or environment that could change a verdict | none: only `serve.py` (`time.monotonic`, cost only) |
| Filesystem reads | `packs/` glob, sorted, by hash; a stray malformed pack refuses scoring loudly |
| Stage 1b code drift after the freeze | caught (`freeze.check` plus the header's `frozen`) |
| Stage 1 code, `src/`, data, lockfile drift | **silent** (DB2) |
| Resume mixing configurations | refused: `MUST_MATCH` is every header key but `machine` |
| Package tests; the two-process test | 211 passed; PASS |

Scratch: `<scratchpad>/review/determinism/exp.py`, `exp2.py`. No edits to the worktree; no gate run.
