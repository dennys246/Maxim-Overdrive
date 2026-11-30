# Stage 1b build, delta round 2: Determinism and replay

Reviewed: the fold 1de3889..15f2f80, read from the worktree at 15f2f80. Lens: given the same committed run files, packs, instrument and labels, does the scorer give bit-identical output and draws whatever the hash seed, file order and set of files passed, and is drift refused?

## Summary

All five delta 1 findings in this lens hold in the tree, and so does round 1's DB4. I confirmed DD1 by mutation. The `s2_fault_mix` set-order mutation that passed in delta 1 now turns the two-hash-seed test red, and `--check` printed FAIL with two different digests. The derandomized fuzz test gives identical reach counts under two hash seeds, and they match the author's 58 and 14.

There is one new SHOULD-FIX, and it is in the same class as AD1. The frozen choice fixes which prompts a run samples, but not the seed it samples them at. That seed comes from the unfrozen `run.py`, and the scorer never checks it. A run file that holds each prompt at two seeds is accepted and counted twice (measured). There are also two NITs.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT.

## Delta 1 and round 1 statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| DB4 (round 1) | fixed | Same defect as DD1. The scoring half (`--check`) now fails on round 1's mutation (see DD1). |
| DD1 | fixed | `test_the_scorer_scores_and_draws_alike_under_two_hash_seeds` changes: B1's mix is `[OVERLAP, HEAVY×4, CLEAN]`, R's replies are rotated, and it asserts `max(len(s2_fault_mix)) >= 2` and `S/B1 != R/B1`. Run on scratch copies with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`. Unmutated copy: passes (249 s). With `"s2_fault_mix": list({c for o in outs for c in o.s2_codes})`: red at line 795, `--check` returned 1 with two digests (…`c4a93a80…`). Residual: see NIT DR3. |
| DD2 | fixed | `runset._one_pack` gives one `pack.key` across every non-A3 head in the context. Covered by `test_a_run_set_reads_one_pack_across_its_b_arms_and_c2` (B0 and B1 on two packs are refused). The new `_check_what` also ties each kind to its arm and pack. |
| DD3 | fixed | `scorer._labels` requires `label_set == "k{iteration:02d}"` for tuning and `"test"` for test. For a scoring of the A3 rerun alone, `wanted` is None, so every label set is refused. Test at `test_specgen1b_scorer.py:682`. |
| DD4 | fixed | `labelsets.iteration_items` sets `short[cell] = want` for an absent cell. Test at `test_specgen1b_scorer.py:557` expects all ten cells short by 4. |
| DD5 | deferred (accepted) | Reason: low risk (PCG64 streams and percentile defaults are stable). Trigger: the final test's scoring. Until then, line 32 of the README tells the scorer to run `scripts/check_lock.py` in the scoring environment first. A reviewer accepts the deferral because it has a named trigger and a written interim step. It is not a check. |

## Checked and holding

- **`prompts.run_ids` and `runcell.choose_prompts`.** `slice_ids` uses `default_rng(1000+k).permutation`, with the chosen set used only for membership, and returns ids in the pool's file order. `choose_prompts` filters the pool in file order, so `chosen` and the header's `ids` come out in the same order. The A3 rerun's ids are the pool in file order. A test run's ids are the sealed file in its own order, which `scorer.prompt_meta` hands to `runset._check_prompts` in that same order. `_check_prompts` compares the lists exactly and reports strays sorted. Nothing here depends on hash order.
- **Freeze manifest.** `__init__.py` and `runcell.py` are now in `FROZEN` and out of `UNFROZEN`. `check_stage1` runs at import, so a stage 1 name that resolves outside `spikes/specgen/` is refused.
- **`scorer.labelled` and `estimable`.** `pop` and `drawn` are sets used only for membership. Cells come from `_cells`, sorted by key. Counters are emitted through `dict(sorted(...))`, and the output is written with `sort_keys=True`.
- **`runset.load`.** Outcomes come back as `[out[k] for k in sorted(out)]` and `moved` is sorted, so the output doesn't depend on the order the files are passed. Only which refusal message appears first depends on argument order, and that has no effect on the output.
- **Clock, `hash()` and sets.** No builtin `hash()` and no clock read in the scorer's modules. Every `set(...)` in `scorer`, `outcomes`, `runset`, `labelsets`, `labels`, `stats`, `provenance`, `records`, `runcell` and `prompts` is used for membership or passed through `sorted` before use. The only time value, `wall_s_per_sample`, is summed from recorded `wall_s`, in sorted key order.
- **Fuzz test.** `derandomize=True` implies `database=None` in Hypothesis 6.170.15 (`_settings.py:686`), so no stored examples are replayed. I measured the reach on scratch copies under `PYTHONHASHSEED=1` and `=2`. Both runs were identical: `step5/r1` 58, `fed/r1/step5` 14, and every cause in `REACHED_CAUSES` present, with `2/out_of_range/domain` reached exactly once. Hypothesis is pinned to the same version in both lockfiles. I didn't run Python 3.14, which CI also runs.

## New findings

### SHOULD-FIX

**DR1. `runset._check_prompts` / `runset.load`: a run's sampling seed is never held to the instrument, so a run file with each prompt at two seeds is scored as twice the population.**

- **Where the seed comes from.** `run.py`, which stays unfrozen after the freeze (`freeze.py` docstring), passes `seed=inst.seeds["sample"]` to `runcell.run_cell`.
- **What the scorer doesn't check.** `_check_prompts` holds the prompt ids to the frozen choice but doesn't look at `key.seed`.
- **Why a resume adds samples.** `records.done` resumes by (prompt, seed), and the header records no sample seed. So a resume at another seed appends a second sample for each prompt to the same file.
- **What I ran.** A scratch test (`<scratchpad>/review/delta2/determinism/probe/spikes/specgen1b/tests/test_zz_probe.py`) calls `run_cell` twice on one B1 file, at seeds 0 and 7, over two slice prompts. `load([out])` accepted it and returned 4 outcomes, seeds `[0, 7]`, context `('tuning', 2)`.
- **Failure scenario.** A post-freeze edit to `run.py` changes or loops the seed. Editing `run.py` is allowed, for C2. Or an operator resumes after such an edit. Rates, composites and the bootstrap then read each affected prompt twice, `iteration_items` draws from a doubled pool, and the verdict changes. Nothing is refused. This is the gap AD1 closed for prompts ("what a run writes and which prompts it samples are frozen"), still open for seeds. Plan §2 says every sample runs at seed 0.
- **Fix (unverified).** Refuse a sample whose `key.seed` isn't `inst.seeds["sample"]`, or move the seed choice into frozen `runcell`. Add a test with a second seed.

### NIT

**DR2. `tests/test_specgen1b_fuzz.py::REACHED_CAUSES`: a reach floor on a cause hit exactly once.** `2/out_of_range/domain` is reached once in 600 derandomized examples (measured, and the file says so). The derandomized example stream changes whenever the test function's source changes or Hypothesis is upgraded. The weekly drift job runs unpinned, so a Hypothesis release can drop that one example. The test then goes red with no regression in the code under test, and may push someone to retune the strategy until the hit returns. The cause also has its own unit test (TD4, 10,001 cm). Fix (unverified): drop `domain` from the fuzz floor, since the unit test guards it, or raise its reach until the floor has margin.

**DR3. `tests/test_specgen1b_scorer.py::test_the_scorer_scores_and_draws_alike_under_two_hash_seeds`: "draws" covers only the iteration draw.** The test compares `--draw iteration:2` under two hash seeds, but never `--draw test`. The test draw (`labelsets.test_items`, per-key coins, and the `blind(…, 4000)` order) is hash-independent by construction: it sorts by key and seeds each coin from sha256. But no test runs it under two hash seeds, so delta 1's m4 (`test_items` iterated in `hash()` order) would still pass. I didn't rerun m4 here. This was the unverified second half of DD1's proposed fix, and the fold didn't take it. Fix (unverified): add a test-split fixture and compare the three files of a `--draw test` set under the two seeds.

## Method

- **Scratch copies.** Everything ran on clones under `<scratchpad>/review/delta2/determinism/`: `base` (unmutated), `m1` (the set-order mutation) and `probe` (the seed probe and the fuzz test with reach printed).
- **How tests ran.** The worktree's `.venv` was used read-only, with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider` and `PYTHONPATH` pointing at each copy.
- **What I didn't touch.** No edits to the worktree, no gate run, nothing opened under `.worktrees/_durable/`, and no network.
