# Round 1: Wire integrity

Reader: Wire integrity. Diff: `origin/main...dbf966f` (966b69d, dbf966f). Runs were made in a private export of
dbf966f (and one of `origin/main` for comparison) under the scratchpad, with `PYTHONDONTWRITEBYTECODE=1`, the worktree's
venv (Hypothesis 6.170.15) and `PYTHONPATH=<export>/src`. Nothing in the worktree was edited apart from this file.

**Summary: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT.**

## The contracts and their neighbours

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after |
|---|---|---|---|
| Hypothesis settings every `@given` inherits (owner: O193; `tests/_hypothesis_profile.py`) | Hypothesis's import-time `default`, or `ci` when `is_in_ci()` → root `conftest.py` loads `overdrive` before any test module is imported | the 15 `@given` files in the five testpaths, and the nested `@given`s in `tests/test_extremes.py`, `spikes/specgen1b/tests/test_specgen1b_fuzz.py`, `spikes/specgen1c/tests/test_specgen1c_insert.py` (×2), `tests/test_hypothesis_profile.py::_examples` | Locally: random seed, example database, 200 ms deadline, `too_slow` live → derandomized, no database, no deadline, `too_slow` suppressed. On CI: `ci` (same, plus `print_blob=True`) → `overdrive` (no `print_blob`; W3). A test that sets `suppress_health_check` itself replaces the profile's list rather than extending it: `tests/test_validation.py:783` keeps `too_slow` live, before and after (W2). Every nested `@given` sets `derandomize=True` itself except the profile test's own probe, which inherits it. Verified by printing the effective settings. |
| The local-constants pool (`providers._get_local_constants`) | Hypothesis mines every imported non-test module of the tree → `_hypothesis_profile._no_local_constants`, an empty `Constants` | `HypothesisProvider._local_constants` (a module-global lookup, so the `setattr` reaches it); the pytest plugin's `pytest_collection_modifyitems` warm-up (a call-time `from ... import`, so it gets the replacement too); `CONSTANTS_CACHE` | Before: a pool that depends on what is imported. After: empty, so `CONSTANTS_CACHE` holds only the static `GLOBAL_CONSTANTS`, whatever the eviction order. |
| Collection hook | the Hypothesis plugin's own hook alone → plus the root conftest's `refuse_unfixed` | pytest's controller and every xdist worker (the gate runs `-n auto`) | A planted `derandomize=False` in `tests/test_wire.py` gives exit 4 naming the test, both without xdist and under `-n 2` (the commit's claim holds on the gate's path). `--hypothesis-profile=default` is refused (three tests named); `--hypothesis-profile=ci` runs (`ci` derandomizes) but fails the profile test's name check; `--hypothesis-seed=3` changes nothing, since `derandomize` wins over `global_force_seed` in `core.get_random_for_wrapped_test`. |
| Where the root conftest is found | none → `conftest.py` at the rootdir | `pytest` run from the root, from `spikes/slice2` with a relative path, and by the remote gate | All three load it: a probe run from `spikes/slice2` printed `overdrive True`. `scripts/remote_gate.py` ships a git bundle and checks out a worktree, so the new file travels with the commit; it holds no list of paths. |
| Ruff paths | `prepush.sh` lines 93 and 95; `tests/test_tooling_config.py::RUFF_PATHS` | `test_the_gate_lints_and_formats_every_path_it_tests`, `test_ruff_lints_every_tracked_python_file` | Both gain `conftest.py` in step. `tests/test_tooling_config.py` passes: 126 passed together with `test_isolation.py` and `test_hypothesis_profile.py`. |
| mypy `files` | `pyproject.toml` | `prepush.sh` (`mypy` with no arguments), `test_mypy_is_strict` | `conftest.py` is added, and it is checked strict because it isn't under the `tests.*` override. Clean: `mypy conftest.py tests/_hypothesis_profile.py tests/test_hypothesis_profile.py` reported no issues, and ruff passed. |
| CI workflows | `test.yml`, `nightly.yml` and `drift.yml` all run `scripts/prepush.sh`; `golden.yml` runs no pytest | the same | None of them calls pytest or ruff directly, and none passes `--hypothesis-profile`, so the one change they see is `ci` → `overdrive` (W3). On the drift job, if an unpinned Hypothesis removes the private function, `load()` raises at conftest import, so every pytest run fails at startup, as claimed. |
| Isolation and determinism scans | `tests/test_isolation.py::SCANNED` (`src`, `scripts`, `tests`, spike roots); `tests/test_determinism.py::scanned_files` (`src`, `tests`, spikes) | the new `conftest.py` and `tests/_hypothesis_profile.py` | `tests/_hypothesis_profile.py` is scanned: a planted `/tmp` write and `time.time()` turned both scans red. **The root `conftest.py` is scanned by neither**: the same plant left both green (W1). The profile scan, `_test_files`, adds it explicitly, so the author saw this escape for one scan only. |
| Hypothesis's example database | `.hypothesis/` in the working directory → none | `.gitignore:21` | That entry is now dead but harmless. No test or script reads the database. |
| Reach counts recorded in test comments (Claims) | measured under the pool → the fixed draw | readers of `tests/test_extremes.py:160-164,184`, `spikes/specgen1b/tests/test_specgen1b_fuzz.py:36-38`, `spikes/specgen1c/tests/test_specgen1c_insert.py:126-128` | The floors still pass. The numbers are stale in two of the three files (W4). |
| `tests/test_intent_log.py`'s flaky fuzz (author flag) | random locally → fixed | the gate | 85 passed under the fixed draw. The defect 458d0f8 fixes is now hidden deterministically rather than intermittently, which is the trade O193 records. |
| CLAUDE.md "Tests are deterministic" guard names | the new guard names | `scripts/lint_guards.py` | Both named tests exist in `tests/test_hypothesis_profile.py`. |

On one owner per contract: O193 owns the rule. The module docstring restates its reasons and one number ("4 of 5 fuzz
tests measured"). That is a code comment citing its decision, not a second design statement, so I raise no finding.

## Findings

### W1 SHOULD-FIX: the root `conftest.py` escapes the isolation and determinism scans

`tests/test_isolation.py::SCANNED`, `tests/test_determinism.py::scanned_files`.

The root `conftest.py` is new code that runs in every pytest process and every xdist worker of every gate. Both scans
build their file lists from directories (`(ROOT / d).rglob("*.py")` for `src`, `scripts`, `tests` and the spike
roots), so a file at the repository root is never read.

**Failure scenario, run.** I appended a never-called function to the export's `conftest.py` that opens `/tmp/fixed-path`
for writing and returns `time.time()`. Then
`test_isolation.py::test_nothing_writes_outside_its_worktree_or_binds_a_fixed_port` and
`test_determinism.py::test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism` gave **2 passed**. The
same plant in `tests/_hypothesis_profile.py` turned both red ("a path outside the worktree ('/tmp/fixed-path')",
"imports time: the wall clock"). A later edit to the root conftest, the one file loaded before every test session, could
therefore read the clock or write to a fixed path with both CLAUDE.md guards green. The branch knew the file sits
outside the test paths: `test_hypothesis_profile.py::_test_files` adds `ROOT / "conftest.py"` by hand. Only the profile
scan got that line.

**Fix (unverified):** add the root conftest to both lists as a file, not as an `rglob` root, because `Path.rglob` on a
file yields nothing. Better, give `tests/_testroots.py` one helper that every scan of test code reads, so a fourth scan
can't miss it again. Prove it with the plant above.

### W2 NIT: one test keeps the wall-clock `too_slow` health check

`tests/test_validation.py::test_an_imagined_object_from_any_json_is_placed_or_refused_and_a_refusal_changes_nothing`
(line 783).

That test's `@settings(suppress_health_check=[HealthCheck.function_scoped_fixture])` replaces the profile's
`[too_slow]` rather than adding to it. I printed its effective settings: `(HealthCheck.function_scoped_fixture,)`. So
on a loaded machine, local or CI (the `ci` profile had the same gap), Hypothesis can still fail it for generation time.
The module docstring says the profile suppresses `too_slow` because it "could fail a run for the machine's load", and
the README and commit say "for tests that don't set those themselves", which is accurate. The gap is small, because
this strategy's generation is cheap.

**Fix (unverified):** add `HealthCheck.too_slow` to that list, and optionally have `unfixed()` also report a collected
test whose effective settings keep `too_slow` live or set a deadline.

### W3 NIT: CI loses `print_blob`

`tests/_hypothesis_profile.py::load`.

The commit says the profile carries "the values Hypothesis's own ci profile already set". `ci` also sets
`print_blob=True` (`hypothesis/_settings.py`, the `CI` settings), and `overdrive` doesn't. A property failure on GitHub
Actions now prints no `@reproduce_failure` blob. The cost is low: with `derandomize` and an empty pool, rerunning the
test alone draws the same examples, which is the step's point. The claim should still be exact.

**Fix (unverified):** either set `print_blob=True` in the profile, or say in the docstring and in O193 that it is
dropped.

### W4 NIT: reach counts in two test files are stale

The fixed draw changes what the derandomized fuzzers reach. I measured in the export, with `origin/main` (same
selection) for comparison:

- `tests/test_extremes.py:160-164` says "122 (30.5%), 94 (23.5%) and 10 (2.5%)" for examples constructed, valid and
  masked. dbf966f gives **128, 103, 20**; main gives 120, 95, 20. Line 184 says "107 of 300"; dbf966f gives
  **104**, main 106.
- `spikes/specgen1b/tests/test_specgen1b_fuzz.py:36-38` says r1 reached step 5 "58 times", step 5's faults were fed back
  "14 times", and the causes "were each reached at least 25 times". dbf966f gives `step5/r1` **59** (main 73),
  `fed/r1/step5` **31** (main 21), and `plan_ref/duplicate_name` **19** and `plan_rest/part` **19** (main 22 and 19).
  The "at least 25" was already false on main. Separately, the margin over `MIN_R1_STEP5 = 50` falls from 23 to 9.
  `4/out_of_range/None` (1 on main) is no longer reached; no floor names it.
- `spikes/specgen1c/tests/test_specgen1c_insert.py:126-128` matches exactly (157, 63, 37, 61, 55, 52, 57, 46, 72).

Before this branch these numbers depended on what else was imported. Now they are fixed, so for the first time they
can be stated truly.

**Fix (verified numbers, as above):** rewrite the two comments with the dbf966f counts and say they were measured under
the O193 profile.

## Claims checked

- "derandomize=False on a collected test (test_wire): pytest refused the run, exit 4, naming the test": **true**, and
  also under `-n 2`.
- "the profile never loaded / pool left full: guard tests went red": not re-run; that is the Executor lens's.
- "A lock move fails every run at startup": **true by construction** (`load()` raises at conftest import). Not run
  against a changed Hypothesis.
- "The root conftest.py joins ruff's and mypy's paths": **true**, and consistent across `prepush.sh`, `RUFF_PATHS` and
  `pyproject.toml`. It does not join the isolation or determinism scans (W1).
