# Round 1: Executor

Reviewed `git diff origin/main...dbf966f` (966b69d, dbf966f) and both commit messages. Every run below was made in
my own export of dbf966f under `<scratchpad>/review-executor/`, with `PYTHONDONTWRITEBYTECODE=1`,
`-p no:cacheprovider` and `PYTHONPATH` set to the export's `src`. The interpreter was the worktree venv: Hypothesis
6.170.15, pytest 9.2.0, Python 3.12.

## Findings

### SHOULD-FIX 1: the reach the spike fuzz "won back" is held by nothing, and most of it comes from a reseed, not the examples

`spikes/specgen1b/tests/test_specgen1b_fuzz.py::test_every_reply_gets_a_verdict_and_every_fault_fed_back_has_its_sentence`

The commit says the three `@example` cases win back branches the fixed profile missed, "reached 4 and 12 times now, 0
before". Two problems:

1. **Nothing fails without them.** I deleted the three `@example(_RARE[...])` lines. The test still passed (`1 passed
   in 27.53s`). No floor in `REACHED_CAUSES` or `MIN_*` names any cause the examples reach, and spikes aren't under
   coverage (`src/` and `scripts/` only), so no gate notices that branch reach was lost. The causes the examples hit
   (`out_of_range/reach` among them) already have unit tests in `test_specgen1b_checks.py`, as the file's own comment
   at line 39 says. So this is reach for the fuzz's own sake, and no test holds it.
2. **The counts mostly come from a reseed.** Under `derandomize`, the seed is `function_digest(test)`, which hashes
   `inspect.getsource` of the decorated function, decorator lines included. Adding three `@example` lines therefore
   moves all 600 generated examples. I printed `reach` with and without the examples (same export otherwise):
   - `2/out_of_range/reach`: 12 with, absent without. An `@example` runs once, so at most 1 of the 12 comes from the
     example. The other 11 come from the new seed.
   - `4/missing_field/None`: 7 with, absent without. I couldn't map this to the commit's "4".
   - Elsewhere the reseed lost reach: `4/bad_shape/None` 10 → 1, `4/unknown_field/None` 43 → 15,
     `fed/r1/step5` 31 → 20 (floor 10), `3/plan_ref/duplicate_name` 19 vs 10.

   The next edit to this test's body reseeds it again, and the "won back" numbers can go back to 0 without anything
   turning red. The commit message credits the examples with a gain that is mostly a reseed, and it doesn't mention
   the reach the reseed lost.

Fix, *unverified*: assert inside the test that each `_RARE` reply produces its intended fault, or move the three
cases to `test_specgen1b_checks.py` as unit cases. In the commit message or the reach record, give the counts as an
effect of the seed, not of the examples.

### NIT 1: the profile guard test fails under `--hypothesis-verbosity`, the flag the commit used to measure

`tests/test_hypothesis_profile.py::test_every_test_runs_under_the_profile_with_fixed_examples_and_no_local_constants`

Hypothesis's pytest plugin handles `--hypothesis-verbosity=verbose` by registering and loading
`<current>-with-verbose-verbosity`, a copy of our profile under a new name. The test asserts that the name equals
`overdrive`, so it goes red even though every setting is still in force:
`AssertionError: assert 'overdrive-with-verbose-verbosity' == 'overdrive'` (ran it). Someone who reruns the suite
verbose to reproduce a failure, as the commit's own measurement did, gets a false red. The values the test checks
next (`derandomize`, `database`, `deadline`, the emptied pool) are the real invariant. Fix, *unverified*: drop the
name assertion, or accept names that start with the profile name.

### NIT 2: the scan misses a `derandomize` passed through `**` or inherited from a parent settings object

`tests/test_hypothesis_profile.py::_findings`

The collection hook catches both cases on a collected test. The scan exists for nested `@given` the hook can't see,
and there it only matches a literal `derandomize=` keyword. I planted
`@settings(max_examples=400, deadline=None, **{'derandomize': False}, ...)` on the nested `@given` at
`tests/test_extremes.py:138`. `test_no_test_file_seeds_derandomizes_off_or_loads_another_profile` passed, and so did
the 65 tests in `test_extremes.py`, which drew unfixed examples. A parent passed positionally
(`settings(settings.get_profile("default"))`) would get through the same way (*unverified*). Nobody writes either form
by accident, so this is a NIT. Note it in the scan's docstring, or flag `**` inside `settings(...)` and any positional
argument to it.

## The commit's guard proofs, rerun

| Claim | Planted | Result |
|---|---|---|
| Pool left full: profile test and import test red | deleted `setattr(providers, _POOL, ...)` | both red; the import test diverged at example index 33 |
| Hook not handed to pytest: profile test red | deleted the conftest's `pytest_collection_modifyitems` line | profile test red (`AttributeError`) |
| Profile never loaded: three guard tests red | deleted `_hypothesis_profile.load()` | 3 red: profile, import, hook tests |
| `derandomize=False` on a collected test: exit 4, naming it | `tests/test_wire.py:179` | exit 4 with the node id; **also exit 4 under `-n 2 --dist loadgroup`**, the gate's xdist mode |
| `derandomize=False` on a nested `@given`: scan red | `tests/test_extremes.py:138` | scan red, `line 138: derandomize=False` |
| Hypothesis removes the pool function: load raises | (the test's own `monkeypatch.delattr`) | the test passes, and it would go red if `load` stopped checking, because `setattr` alone succeeds |

All six claims hold.

## The shipped paths

- **Gate (pytest-xdist):** each worker imports the root conftest, and the hook refuses the run with exit 4 (above).
  `test_every_test_runs_under_...` finds the conftest plugin by its path string, which also works on a worker.
- **A spike's tests on their own:** I planted `derandomize=False` on the collected test at
  `spikes/specgen1b/tests/test_specgen1b_loop.py:150` and ran from the repository root, from `spikes/specgen1b`, and
  from `spikes/specgen1b/tests`. All three refused with exit 4. Rootdir resolves to the repository's `pyproject.toml`,
  so the root conftest loads, and `from tests import _hypothesis_profile` resolves to the root `tests` package (no
  spike `tests/` has an `__init__.py`).
- **One module alone:** `tests/test_hypothesis_profile.py` alone gives 12 passed.
  `tests/test_validation.py -k non_mapping` gives 24 passed: 4 sections (core.yaml `materials`; actions.yaml
  `ignite`, `strike`, `imagine`) × 6 values. rig.yaml has no mapping section, so it contributes none. That's correct,
  not a gap.
- **Mechanism:** `HypothesisProvider._local_constants` calls `_get_local_constants()` by its global name in
  `providers`, so the `setattr` takes effect. `CONSTANTS_CACHE` is only filled through that call, so it holds no
  mined literals. `derandomize` beats `--hypothesis-seed` in `core.get_random_for_wrapped_test` (read).
  `--hypothesis-profile=<other>` loads after the conftest. The hook catches it whenever that profile leaves
  `derandomize` off.
- **Coverage:** `tests/_hypothesis_profile.py` and the root `conftest.py` are outside the coverage source, so
  diff-cover doesn't see them. By reading, every branch runs under a test: `unfixed`'s `continue` (the `plain` item),
  the seed and derandomize branches, `refuse_unfixed`'s raise and its pass, and `load`'s raise and its normal path.
- The claim about `test_the_material_table_refuses_duplicate_ids` and `_requires_air_at_id_zero` holds: both exist on
  this tree (`tests/test_validation.py:82`, `:88`).

## Summary

No BLOCKER. One SHOULD-FIX: the spike fuzz's "won back" reach has no guard, and most of it comes from the reseed that
adding the examples causes. Two NITs: a false red under `--hypothesis-verbosity`, and the scan missing a
`derandomize` passed through `**` or a parent settings object. Every guard proof in the commit message reproduces,
under xdist too.
