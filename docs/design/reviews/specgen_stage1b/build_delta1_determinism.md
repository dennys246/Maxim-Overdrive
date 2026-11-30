# Stage 1b build, delta round 1: Determinism and replay

Reviewed: the fold 04837f2..1de3889. Lens: given the same committed run files, packs, instrument and labels, does the
scorer give bit-identical output and draws whatever the hash seed, file order and set of files passed, and is drift
refused?

## Summary

Most of the fold holds up. `stats.rng_for` is seeded by sha256 of the name, so it doesn't depend on the hash seed; each
iteration cell's draw (`2000+k`, `"<model>/<arm>"`) and each test sample's coin (`3000`, the full key) has its own
generator; composites sum in sorted order, and the weights round-trip exactly through JSON. One split and iteration per
scoring, the matching A3 rerun, duplicate keys refused; draws and `--decide` tied to the context. Drift in `src_tree`,
the lock, data and stage 1's tree is refused unless `--rescore-on-this-tree`, and then the output names each moved file.
The package tests pass in place (283); the tree is clean.

Two things are still wrong: the two-hash-seed test's scoring half still can't catch round 1's mutation (at most one S2
code per cell, and S and R get identical replies); and the run-set rule is one pack per (model, arm), not one pack per
iteration, so an iteration that mixes packs across arms is still averaged into one objective.

Counts: 0 BLOCKER, 2 SHOULD-FIX, 3 NIT.

## Round 1 statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| DB1 | fixed (residual DD2) | `runset._context` refuses more than one (split, iteration), and an A3 rerun of the wrong split; `_draw` and `_labels(--decide)` refuse a run set of another context; `Outcome.run` carried. Tests: `test_a_run_set_is_one_split_one_iteration_and_one_pack_per_cell` and the CLI tests. Not covered: packs mixed across arms (DD2) |
| DB2 | fixed | `provenance.drift` compares `src_tree`, `lockfile`, `data_sha256` and `spike_tree.stage1` with `engine()`, refusing on a difference unless `--rescore-on-this-tree`; `run_set.rescored_on_a_moved_tree` names the files. A parametrized test covers each field with and without the flag; `engine_tree` refuses an uncommitted or borrowed `src`. Residual: DD5 |
| DB3 | fixed | `iteration_items` draws per cell with `rng_for(2000+k, model/arm)`; `test_items` tosses each coin from `rng_for(3000, pack/model/arm/prompt/seed)`; pools and their order are deterministic, so no cell's draw depends on another. Residual: a whole missing cell is still silent (DD4) |
| DB4 | open | The draw half is new and works (catches a hash-ordered pool, m2, and a `hash()`-seeded `rng_for`, m3); the scoring half (`--check`) still passes with round 1's exact mutation, `s2_fault_mix = list({...})` (m1, run). DD1 |
| DB5 | fixed | `outcomes._b_outcome` refuses when `schema_digest != digest(pack.schema(arm))` |
| DB6 | fixed | `stats.rng_for(inst.seeds["bootstrap"], name)`; a test pins it to stage 1's `score.rng_for` |
| DB7 | fixed | `scorer._with_out` makes `--runs`, `--test-prompts`, `--labels-dir` and `--labels` absolute and replaces `--out` |

## New findings

### SHOULD-FIX

**DD1. `tests/test_specgen1b_scorer.py::test_the_scorer_scores_and_draws_alike_under_two_hash_seeds`: the `--check` half
still can't fail on an order bug in the scoring output.** Measured on a frozen copy (`once.json`): every cell's
`s2_fault_mix` holds at most one code (B1 `{parts_overlap}`, B3 `{over_budget}`, B0 and B2 `{}`); the new "≥2 codes"
assertion counts across cells, not within one. S and R are byte-identical (both get `mix[a]`). Mutations, each on its
own copy: m1, `s2_fault_mix` from set iteration order: the test passes, `--check` prints PASS. m3, `rng_for` seeded by
builtin `hash(name)`: `--check` still prints PASS with one digest; the test goes red only at the draw comparison (with
binary per-prompt values over 20 prompts and 10,000 resamples, the percentile bounds sit on 0.05 atoms whatever the
generator, so this fixture can't expose a hash-seeded bootstrap generator). m4, `test_items` iterated in `hash()` order:
passes; the final test's draw is never compared across hash seeds, though the test's name says "draws". Failure
scenario: a future edit building any per-cell mapping or list from set order ships green, and plan §7's two-process
check certifies a scorer whose output differs between hash seeds. Fix (verified: on copy f0 the test passes; on copy f1,
the same fixture with m1 applied, `--check` printed FAIL with digests 7646855e… and c4a93a80…): set
`mix["B1"] = [OVERLAP, HEAVY, HEAVY, HEAVY, HEAVY, CLEAN]` so one cell gets both `parts_overlap` and `over_budget`;
feed R a rotated mix so S ≠ R; assert `max(len(cell["s2_fault_mix"])) >= 2`. Also compare a `--draw test` set's three
files under the two seeds, which needs a test-split fixture (that part unverified).

**DD2. `runset.py::_one_pack_per_cell`: a run set may mix packs across arms and models; DB1's "one pack per iteration" is
enforced only per (model, arm).** Run, in process: heads for iteration 3 with S/B0 on pack p2, S/B1 on p3, R/B0 on p1;
`_one_pack_per_cell` accepts them and `_context` returns `('tuning', 3)`. Failure scenario: an operator mistypes `--pack`
for one arm, or reruns one arm on the next pack under the old `--iteration`; `objective()` averages S's B arms over
different packs (DB1's two-packs-in-one-number failure), and `iteration_items` draws labels across packs. Plan §4 and §6
run one pack per iteration across all B arms and both models; at the test, C2 runs B2's pack, so the same pack. Fix
(unverified): one `pack.key` across every non-A3 head in the context (B arms and C2); extend the run-set test with two
arms on two real packs.

### NIT

**DD3. `scorer.py::_labels`: the label set is never held to the run set.** `--labels` accepts any set: `kNN` labels can
score iteration k′'s runs. `SampleKey` carries no iteration; if a pack is rerun in a later iteration, or an iteration
re-run into a new file, k02's labels attach to new replies with the same keys and feed `labelled()` silently. Not run.
Fix (unverified): require `label_set == f"k{ctx.iteration:02d}"` for a tuning set and `"test"` for a test set.

**DD4. `labelsets.py::iteration_items`: a missing (model, arm) cell is still skipped with no report.** The docstring says
"the shortfall is reported", but the `continue` for an absent cell adds nothing to `short`. Failure scenario: an
iteration drawn without one arm's file writes a 36-item set, which can't be overwritten, with no warning. Fix
(unverified): report a model's absent arm as `short[cell] = labels_per_cell`, or refuse.

**DD5. `provenance.py::engine`: the lockfile's digest names the environment the run should have had, not the one that
scores.** A venv whose numpy or simcore dependencies drifted from `constraints/py3.x.txt` scores with no signal. Low
risk: PCG64 streams and the percentile defaults are stable. Not run. Fix (unverified): have `engine()` run
`scripts/check_lock.py`'s comparison, or record and compare installed versions.

## Checked

Drift refusal and the rescore flag (code and the parametrized test); the context rules (code, tests); `_coin` and the
cell generators (deterministic, independent); `rng_for` sha256-based and pinned; composites' order and weights;
mutations m1 to m4 and the DD1 fixture fix (f0 passes, f1 FAILs), on copies under `<scratchpad>/review/delta/`; the
package tests in place (283). No edits to the worktree, no gate run, nothing read under `_durable`.
