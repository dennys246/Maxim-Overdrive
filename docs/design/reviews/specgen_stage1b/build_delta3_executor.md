# Stage 1b build, delta round 3: Executor

**What I reviewed:** the diff 15f2f80..59d2dae (the fold commit 59d2dae), with the Executor lens. I traced each fold on the shipped paths:
- the scorer CLI: `scorer.score` → `runset.load` → `_check_file` / `_check_prompts` → `scorer._labels` → `labels.set_name`, then `require_complete`, `require_labels` and `labelled(pop=…)`;
- `run.main` → `_run` → `run_cell` and `a3_sampler`, which now take the seed from `inst`;
- `strict.read_jsonl`;
- `labelpage._items`, `_prim_ok`, `_number` and `_drawable`;
- `labels._key_row`.

**How I ran it:** two scratch copies, each a `git archive` of 59d2dae committed as its own repo, under `<scratchpad>/review/delta3/executor/`:
- `full/` ran the package's tests once: **348 passed** (339 s), with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider -p no:hypothesispytest`.
- `mut/` ran the mutations, one at a time, each against the targeted tests that guard it (`-x`). I started them while the full suite was still running in the other copy, so the two never shared a copy. `git status` in `mut/` was clean after the run.
- Evidence files: `tools/muts.py`, `tools/mutate.py`, `mut.log`, `mut.out`, `full.log`.

The worktree was never touched, and nothing under `_durable` was opened.

## Statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| SA1, WN1, DR1 | fixed | `run_cell` and `a3_sampler` read `inst.seeds["sample"]`, and neither takes a seed parameter any more. `b_arm_sampler` already did. `runset._check_prompts` refuses a sample at any other seed. Three mutations, all red: SA1-check (the seed refusal disabled), SA1-writer (`run_cell` writes seed+1; `run.main`'s test catches it) and SA1-a3 (`a3_sampler` samples at seed+1; the request-body assert catches it). Caveat, not a defect: the instrument's sample seed is 0, so swapping in a literal `0` for `inst.seeds["sample"]` would be an equivalent mutation. |
| TE1, WN2 | fixed | The `ValueError` from `run_ids` or `slice_ids` becomes `FileRefused` naming the file. Catching `KeyError` instead is red at 0, 11 and -1. The same handler also turns a `b-arms` run with no iteration into a refusal. |
| SA2 | fixed | `_check_prompts` returns how many prompts are missing. `Context.incomplete` carries it, and the output's `run_set.incomplete_runs` lists it. `require_complete` refuses a B-arm or C2 run that stopped short and exempts the A3 rerun. Six mutations, all red: the count forced to 0, the `short` refusal disabled (unit test, and the CLI test on its own), the A3 exemption removed, the `require_complete` call dropped from `_labels`, and the output forced to `{}`. Disabling the `ctx.split != "test"` refusal, which now lives only in `require_complete`, is red too. |
| XN1 | fixed | The new parametrized case (B2 labelled `a3-rerun` on `stage1-a3`) is red under TD3d (`"a3-rerun": a3_pack`). |
| XN2 | fixed | Dropping `math.isfinite` from `_number`'s float branch is red: the NaN and Infinity rows. |
| XN3 | fixed | Mutating `_a3_outcome` to `finish = last["finish"]` is red: `test_an_overflowed_a3_attempt_is_re_derived_as_truncated`. |
| XN4 | fixed | Hard-coding iteration 1 into `choose_prompts` is red on the k=3 parameter. |
| XN5 | fixed | `TEST_IDS` are now possible dev ids outside slice 2. AD1-testexp (`expected = prompts.slice_ids(2, inst)` for a test run), green in delta 2, is now red. |
| XN6 | fixed | `require_complete` refuses an absent arm before `decision` can raise `KeyError`. The unit mutation (`if absent:` disabled) is red. The same mutation stays green against the CLI tests, because no CLI test scores a test A3 rerun alone with `--decide`. That is acceptable: the unit test guards the branch, and the call site is guarded (SA2-call red). The delta 1 account's WD2 row is corrected in place and now matches the code (`labels.set_name("test", None) == "test"`). |
| TE3 (page, key) | fixed, with a test gap (NIT N2) | The `type(v) is int` branch in `_number` forced to `True` is red. Dropping `w < 2**53` in `_key_row` is red, and so is `isinstance` letting `True` through. Relaxing `abs(v) < 2**53` to `<=` is **green** (N2). |
| TE5 | fixed | Five mutations, all red: box `<=` and `any`, cylinder `r >= 0`, `z` `<=`, `_drawable` dropped, and the empty-items check removed. |
| TE2 | fixed, with a claim overstated (N1) | Each part of the fold is red when deleted: the repeated-key hook, `parse_constant`, `RecursionError`, `OSError` and `UnicodeDecodeError`. The docstring's "strict as the wire protocol's JSON" is not true (N1). |
| NA1 | fixed | `set_name` returning `None` is red. `pop = None` always is red: the XD1 CLI assertion catches it. |
| DR3 | fixed | Making the test draw's blinding seed depend on `hash("x")` is red at the two-hash-seed comparison. |

## New findings

No BLOCKER. No SHOULD-FIX.

### NIT

**N1. `records.py::_check_attempt` (`wall_s`) and `strict.py::read_jsonl`: TE3's overflow class is closed at two of its three sites, and `read_jsonl` is not as strict as the wire's JSON, although its docstring says it is.**
- **The crash.** `_check_attempt` tests `isinstance(wall, (int, float)) … and math.isfinite(wall)`. A `wall_s` written as a bare integer past a float's range, such as a 401-digit literal (well under the 4,300-digit limit `read_jsonl` now refuses), raises `OverflowError: int too large to convert to float`.
  - Measured: I called `records._check_attempt` directly, on the 59d2dae copy, with `wall_s=10**400`, and got that `OverflowError`.
  - The path: `_check_attempt` is reached through `read_run` → `_sample_key`, and so through `runset.load` on the scorer CLI. `scorer.main` catches only `FileRefused`, `FileExistsError`, `FreezeRefused` and `FrozenMismatch`.
  - Failure scenario: a hand-edited or corrupted run file ends the scorer in a traceback instead of `refused: <file> line N`. This is the same class TE3 fixed in `labelpage._number` and `labels._key_row`.
  - The line predates this diff, so this is not a fold regression. But the fold's account presents the class as fixed.
- **The overclaim.** `read_jsonl`'s new docstring says "Strict as the wire protocol's JSON: … no NaN or Infinity". It passes neither `parse_float` nor `parse_int`. Measured: `{"a": 1e999, "b": 123456789012345678901234567890}` reads as `{'a': inf, 'b': 1234…}`. The wire's `simcore/protocol/strict_json.py` refuses both, with `_real` (finite) and `_integer` (`JSON_INT_MAX = 2**53 - 1`). Today every consumer I traced refuses `inf` further down (`wall_s`, the key's weight, `labelpage._number`), so the overstated claim causes no crash beyond the integer case above.
- Fix (unverified): apply the wire's integer and real limits once, in `read_jsonl`, through `parse_int` and `parse_float`, so every reader inherits them. Or, at minimum, give `_check_attempt` the TE3 rule and correct the docstring.

**N2. `tests/test_specgen1b_labelpage.py::test_a_primitive_the_page_cannot_draw_is_refused`: the 2**53 boundary of `_number` is untested.**
- Mutation TE3-page-bound (`abs(v) < 2**53` → `abs(v) <= 2**53`) stays green: 33 passed.
- The cause: the row meant to test the boundary is `{"min": [2**53, 0, 0], "max": [2**53 + 1, 1, 1]}`. Its `max` (2**53+1) is refused under either comparison, so `min`'s 2**53 is never what decides the outcome.
- Failure scenario: an off-by-one refactor accepts 2**53 as a coordinate, which a double can't tell from 2**53+1, and no test notices. That is the wire's own reason for `JSON_INT_MAX`.
- Fix (unverified): a row in which 2**53 is the only out-of-range value, for example `{**BOX, "min": [-(2**53), 0, 0]}`.

## Mutation tally and counts

I ran 37 mutations: 35 red, 2 green.
- **Green:** TE3-page-bound (reported as N2) and XN6-absent against the CLI tests only. That second one is expected, since the same mutation is red against its unit test; I counted it separately to show which test guards the branch.
- **Retried:** two of my first patterns matched in two places (`if short:` also appears in `_draw`), so they were not run. I re-ran them with a unique pattern, and both are red. They are counted once, in the 37.
- **Overlap with the author's 27:** the author's claims hold wherever my mutations overlap theirs. Each item below is red in my run: SA1 (check, writer), TE1, SA2 (count, CLI, rule), XN6, TE2 (constant, repeated key, nesting, directory or OSError, UTF-8), TE3 (page, key), XN2, TE5 (box, radius, z, empty), XN1, XN3, XN4, XN5, NA1, DR3.
- **Not re-run:** TE2's digit-limit and NaN rows, TE4 and DR2. Those belong to the Determinism lens's fuzz floor.

**Counts:**
- Findings: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT (N1, N2).
- Statuses: every delta 2 Executor finding (XN1–XN6) is set to fixed. So are SA1/WN1/DR1, TE1/WN2, SA2, TE2, TE3, TE5, NA1 and DR3. TE2 and TE3 carry the two NITs above.
- Package tests: 348 passed.
