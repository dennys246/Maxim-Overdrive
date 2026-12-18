# Round 1: Determinism and replay

Reader: Determinism and replay lens (`docs/code_review.md`, the situational lenses). Diff: `git diff origin/main...dbf966f`
(966b69d, dbf966f). Hypothesis 6.170.15 from the worktree's `.venv` (Python 3.12.12), source read there. Every
mutation ran in my own export of dbf966f (`git archive`), with `PYTHONDONTWRITEBYTECODE=1`, never in the worktree.

## Verdict

No BLOCKER. The central claim holds where I could measure it: on one Python version, each Hypothesis test draws the
same examples whatever the hash seed, test order, xdist scheduling or selection. Two SHOULD-FIX: one test runs with
the wall-clock health check back on, against the profile's stated purpose, and the "on every machine" claim is
unmeasured across the two CI Pythons. Three NITs.

## What I measured

Method: a scratch pytest plugin, outside the tree, wraps `_hypothesis_pytestplugin.StoringReporter.__call__` and
appends every verbose report line to a file per process (this works under xdist, where `-s` output is lost). A parser
groups the `Test case: name(...)` blocks and their `Draw N:` lines per test and normalizes `0x…` addresses,
`pytest-N` and `_basetemp=` (fixture reprs). The selection was ten `@given` tests: both in `tests/test_text.py`,
`test_records.py::test_record_text_is_the_readers_inverse`, three in `test_wire.py` (decoder text, encoder round trip,
stage-1 one-field change), the intent-log fuzz, the two data-loader fuzzes and the scene-from-JSON fuzz in
`test_validation.py`, and `spikes/specgen1c/tests/test_specgen1c_rounds.py`. That is 2,308 examples per run, `st.data()`
draws included.

| Run, against a base run (PYTHONHASHSEED=1, file order) | Identical tests |
|---|---|
| PYTHONHASHSEED=999 | 10/10 |
| items reversed (a trylast `pytest_collection_modifyitems`) | 10/10 |
| `-n 4` (xdist), PYTHONHASHSEED=7 | 10/10 |
| each test alone, in its own process | 10/10 |
| `--hypothesis-seed=5` (5 tests) | 5/5: derandomize wins over `global_force_seed` (`core.py` line 722 before 725) |
| `--hypothesis-profile=ci` (5 tests) | 5/5 |
| `--hypothesis-profile=default` (serial and `-n 2`) | refused at collection, exit 4 |

The only raw difference was the first example of `test_every_data_loader_loads_or_refuses_one_change_to_its_real_file`,
whose `tmp_path_factory` repr reads `_basetemp=None` before its first use. That is a fixture repr, not a draw.

Guard check: with `setattr(providers, _POOL, …)` removed from `load` in my export,
`test_every_test_runs_under_the_profile_with_fixed_examples_and_no_local_constants` and
`test_a_tests_examples_do_not_depend_on_which_local_modules_are_imported` both went red (2 failed, 10 passed). This
agrees with the commit message.

Mechanisms I read and cleared:
- Example database: `derandomize=True` implies `database=None`.
- Wall clock in the engine: `perf_counter` and `monotonic` feed only statistics, the `too_slow` health check, the
  300 s shrink limit and the 10 s "keep looking after the first bug" window. The last two act only after a failure, so
  a passing run's draws never read the clock (NIT 3 covers the failing case).
- Order and process state: `CONSTANTS_CACHE` holds only global constants once the pool is empty, and DataTrees are
  per test. Hypothesis seeds the global `random` (and numpy's, when registered) per test case.
- The parametrize key: `_hypothesis_internal_add_digest` is `item.nodeid`. It is the same under xdist and on every
  checkout (rootdir-relative).
- Set order in strategies: every `sampled_from` over a collection that might be unordered goes through `sorted(...)`
  or a literal list or tuple. `_mutation_paths` walks dicts in insertion order. Nothing in the 16 `@given` files uses
  `st.randoms`, `register_random`, `from_type`, stateful machines or `find`.

## Findings

### SHOULD-FIX 1: one test runs with `too_slow` on, so a wall-clock read stays in the suite

`tests/test_validation.py::test_an_imagined_object_from_any_json_is_placed_or_refused_and_a_refusal_changes_nothing`
sets `suppress_health_check=[HealthCheck.function_scoped_fixture]`. An explicit list replaces the profile's
`[too_slow]`; it doesn't add to it. The pytest plugin's re-wrap for parametrized fixtures adds only
`differing_executors`.

Measured: a scratch collection hook printed every collected Hypothesis test whose settings lack `too_slow`. Over all
7,300 collected tests, exactly two items: that test at `[0.2]` and at `[0.1]`, with `[HealthCheck.function_scoped_fixture]`.

Failure scenario: under heavy load (the full gate with all tiers and xdist on a busy machine), that test's cumulative
draw time passes `max(1 s, 5 × 6 s)` = 30 s, and it fails `FailedHealthCheck(too_slow)` on one run and passes on the
rerun. The draws are tiny, so this is unlikely today. But the profile docstring and O193 say both wall-clock checks are
off for every test, and for this test that is false. The collection hook checks only `derandomize` and `@seed`, so
nothing stops the next test from doing the same.

Fix, partly verified: add `HealthCheck.too_slow` to that test's list. Have `unfixed` also refuse a test whose
settings lack `too_slow` in `suppress_health_check`, or whose `deadline` is not `None`. The scratch hook above is the
check: it finds exactly the two items today, and the profile's other `@given` tests pass it. I did not run the
amended hook inside the tree's tests.

### SHOULD-FIX 2: "on every machine" is unmeasured across 3.12 and 3.14, and two version-dependent inputs aren't guarded

The profile module's docstring says a test "draws the same examples on every run, on every machine". O193 implies the
same. CI runs Python 3.12 and 3.14. I couldn't run Hypothesis on 3.14 here: 6.170.15 ships a compiled `_native`
module, and this venv has only the cpython-312 build. With no network, I checked the version-dependent inputs one at
a time instead:

- **The derandomize seed.** `function_digest` is the sha384 of `_clean_source(getsource(test))`, plus
  `repr(signature)`, plus the nodeid for parametrized items. I ran Hypothesis's `_clean_source` verbatim under
  python3.12 and python3.14 on all 31 `@given` functions in the test paths: all 31 identical. Signature repr:
  identical for files with `from __future__ import annotations`, which is 15 of the 16, and
  `spikes/slice2/tests/test_slice2_los.py` annotates only `-> None`. It does differ where annotations are evaluated
  and use `Optional[...]`: 3.12 prints `flag: Optional[bool]`, 3.14 prints `flag: bool | None`. A future test file
  without the future import that writes `Optional` would draw different examples on the two CI Pythons.
- **Unicode data.** 3.12 ships Unicode 15.0.0 and 3.14 ships 16.0.0, and Hypothesis builds its charmap from
  `unicodedata`. I built the Unicode-16 charmap with python3.14 and placed it as the 3.12 cache file in a scratch
  directory. The suite's alphabets drew identically: `st.text()`, `test_records`' utf-8 alphabet excluding
  Cs/Cc/Zl/Zp, integers, floats and the recursive JSON strategy (100/100 each). These only exclude categories that
  Unicode 16 didn't grow. But `st.text(st.characters(categories=["Lo"]))` did draw differently. A future test that
  includes categories splits the two CI Pythons.

Failure scenario: a property test fails in the remote gate, which runs on 3.14 (O188), or in the 3.14 CI job. The
author reruns it in a worktree's 3.12 venv (this one is 3.12.12), a different draw passes, and the failure "doesn't
reproduce": the case O193 exists to prevent.

Fix, unverified: either measure it, with a test or CI step that writes a digest of each `@given` test's drawn
examples and compares the 3.12 and 3.14 jobs, or narrow the claim in the docstring and O193 to "on one Python
version" and name the two inputs above. The first is the root fix. The second at least makes the claim true.

### NIT 1: `load` doesn't clear `CONSTANTS_CACHE`, so a draw made before it keeps local constants

`tests/_hypothesis_profile.py::load` swaps `_get_local_constants`. But `providers.CONSTANTS_CACHE` memoizes the
(global, local) constant tuples for each choice key, and the replacement never clears it; the original clears it only
when it finds new constants.

Measured, verified: a local module with 10 string literals, one derandomized `st.text(max_size=4)` test drawn once,
then `load()`, then the same test again. 5 of 300 examples were the module's literals after `load`. With no draw
before `load`: 0. Adding `providers.CONSTANTS_CACHE.cache.clear()` after the `setattr`: 0.

There's no trigger in the tree today: the root conftest is the first thing to draw in every process, xdist workers
included. The hazard is a plugin, or a later call of `load`, that draws first; then every test's examples depend on
it. The `test_a_tests_examples_do_not_depend…` guard wouldn't see it, because its module is imported after `load`.
Fix (verified as above): clear the cache in `load`.

### NIT 2: the scan doesn't refuse `st.randoms(use_true_random=True)`

`tests/test_hypothesis_profile.py::_findings` refuses `seed(...)`, non-`True` `derandomize` and profile calls.
`st.randoms(use_true_random=True)` draws from true randomness even under `derandomize`. It isn't used today, and
`tests/test_determinism.py`'s scan looks for the stdlib and numpy RNGs, not this keyword.

Failure scenario: a later fuzz test uses it, and its examples differ every run while both guards stay green.

Fix, unverified: add `use_true_random` to `_findings`' keyword check, with a parametrized case.

### NIT 3: what "fixed examples" can't promise, unstated in O193

These are by design, but the record should say them so no one reads more into "fixed":
- **Edits move the draws.** A test's examples move when its body (comments and decorators aside), its signature,
  its nodeid (a parametrize id, a renamed file) or anything it reads through `st.data()` changes. The data-loader
  fuzz draws paths from the real shipped data files, so editing `data/` moves its examples. A fuzz going red right
  after an unrelated data edit is expected.
- **A failure's report can still vary.** The 300 s shrink limit and the 10 s bug-search window are wall-clock, so on
  a failing run the minimal example reported can differ under load. The first failing example doesn't vary.

Fix: one sentence each in O193's "Why" or "Not done". Unverified, documentation only.

## Status

All findings are `open`. A reviewer sets their status after the fold (O25).
