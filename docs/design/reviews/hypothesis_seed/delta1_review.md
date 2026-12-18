# Hypothesis profile: delta round 1 (Executor, Architecture, Wire integrity, Determinism and replay)

Reviewed: the fold `git diff 6eac67e b33c441`, the merge df1cdeb only where it touches this branch's files, and the
uncommitted `round1_fold.md`. Ran in the export at df1cdeb with `PYTHONPATH=<export>/src:<export>`, since `simcore`
otherwise resolved to the worktree's editable install. Python 3.12.12 from the worktree venv; Hypothesis 6.170.15.

## Verdict

No BLOCKER. The fold's mechanisms hold. Every guard proof the commit names went red when I broke its mechanism and green
when I restored it, and the collection hook refuses nothing in the tree. One SHOULD-FIX: the narrowed cross-version
claim ("reproduces on the gate's Python, 3.14") is false, because the gate also runs on 3.12. Three of the fold's
claims are inaccurate at NIT level. The stop rule says no further round follows; the SHOULD-FIX is a wording fold.

## Statuses

| Finding | Status | What in the tree shows it |
|---|---|---|
| Arch S1 | fixed | `docs/standards_backlog/B72-*.md` exists with `lands_with` triggers for both items, is in the generated index, and O193 item 5 points to it |
| Arch S2 | fixed | The `tests/_hypothesis_profile.py` docstring and O193 item 2 name every private symbol the module uses. Unlisted, and trivial: `LRUCache.cache` (`CONSTANTS_CACHE.cache.clear()`). If a release renames it, `load` still raises `AttributeError` loudly |
| Arch N1 | deferred | NIT, left. Trigger: the next edit of `tests/test_hypothesis_profile.py` |
| Arch N2 | deferred | NIT, left. Trigger: a conftest-skipping invocation added to a script or workflow |
| Arch N3 | fixed | CLAUDE.md's Layout has the new conftest/profile line |
| Arch N4 | deferred | NIT, left. Trigger: the owner's decision to post it |
| Exec SF1 | fixed | `git diff origin/main df1cdeb -- spikes/specgen1b/tests/test_specgen1b_fuzz.py` shows only the comment changed. The correction is recorded first in round1_fold.md |
| Exec NIT1 | fixed | `pytest --hypothesis-verbosity=verbose tests/test_hypothesis_profile.py`: 19 passed |
| Exec NIT2 | open (NIT) | `**` and positional settings are flagged. The row's premise, "a parent settings object is a positional argument", is false: `settings.__init__(self, parent=None, *, ...)` accepts `parent=` as a keyword, and `_findings("@settings(parent=loose)\ndef t(): ...")` returns `[]`. See N1 |
| Wire W1 | fixed | `_testroots.root_test_files` is read by all three scans. A plant in the root conftest (a `/tmp` write, `time.time()`, `@settings(deadline=200)`) turned the isolation, determinism and profile scans red. With `root_test_files` returning `()`, the same plant passed all three |
| Wire W2 / Det SF1 | fixed | The hook checks `deadline` and `too_slow`, and `test_validation` suppresses `too_slow`. Removing the two hook checks turned `test_the_collection_hook_refuses_a_test_that_draws_unfixed_examples` red. Removing `too_slow` from `test_validation` made collection exit 4, naming both parametrizations |
| Wire W3 | open (NIT) | `print_blob` is kept off. The stated reason ("rerunning on the gate's Python reproduces") rests on the claim SF1 below shows false for CI's 3.12 legs |
| Wire W4 | open (NIT) | The `test_extremes` counts match my measurement exactly (128/103/20 of 400; 104/85/84). The spike comment's 66 and 20 match, and `domain` at 8 matches. But "the causes below were each reached at least 19 times (plan_rest/part)" is wrong: `3/plan_ref/duplicate_name`, one of `REACHED_CAUSES`, was reached 10 times. See N2 |
| Det SF2 | open | It was measured (the author's numbers, which I could not rerun: no 3.14 venv with dependencies), but the narrowed claim is false. See SF1 |
| Det NIT1 | fixed | `load` clears `CONSTANTS_CACHE.cache`. Removing that line turned `test_loading_the_profile_clears_constants_a_draw_cached_before_it` red. It matters: `_maybe_draw_constant` reads cached local constants without calling the pool again |
| Det NIT2 | fixed | The scan refuses `use_true_random` set to anything but `False`. Tested both ways |
| Det NIT3 | fixed (row overstates) | The module docstring lists Python version, body or signature, nested decorators, data files and shrinking. The row says O193 also says it. O193 states only the Python-version part. See N3 |

## New findings

**SF1 SHOULD-FIX: `tests/_hypothesis_profile.py` (module docstring) and `O193-*.md` ("Why")**

Both say a failure the gate finds "reproduces on the gate's Python (3.14, O188)". O188 says the reverse in two places:

- CI's pull-request and nightly 3.12 jobs run the gate, without coverage, and ubuntu 3.12 stayed merge-blocking.
- "A worktree's venv stays 3.12 or 3.14."

This worktree's own venv is 3.12.12, so its local `prepush.sh` runs the gate on 3.12.

Failure scenario: one of the 7 text-drawing tests fails on CI's ubuntu 3.12 leg. Its author reruns it alone on the mini
(3.14, per O188 item 2) or in a 3.14 worktree, draws different examples, and sees green. That is exactly the
non-reproduction O193 exists to stop.

The claim should be "on the same Python minor version as the run that found it" (unverified wording). That also weakens
W3's reason for dropping `print_blob`. Whether a blob replays across 3.12 and 3.14 for text draws is unverified.

The merge adds two chemistry fuzzes that weren't in the 30-test cross-version measurement. Whether they draw text is
unmeasured.

**N1 NIT: `tests/test_hypothesis_profile.py::_findings` misses `settings(parent=...)` as a keyword**

Failure scenario: a nested `@given` inside a test body, which only the scan sees, decorated
`@settings(parent=LOOSE)`, with `LOOSE` defined in another module, passes the scan. So do `settings.get_profile("x")`
and a bare `@S` decorator. (An inline `parent=settings(derandomize=False)` is caught, because the inner call is itself
flagged.)

Collected tests are still held by the hook, so this reaches only nested tests. Fix, unverified: treat `kw.arg ==
"parent"` like a positional argument. Trigger if left: the next edit of the scan.

**N2 NIT: `spikes/specgen1b/tests/test_specgen1b_fuzz.py` reach comment**

1. The "at least 19 times" floor is wrong: measured, `duplicate_name` is reached 10 times, so the true minimum is 10.
2. The rewrap leaves a stray line, "...floor sits\n# above the 41\n# that the generator...".

Failure scenario: a later author sets a floor from the comment's 19 and the test goes red on unchanged code.

**N3 NIT: `round1_fold.md` rows**

- **Det NIT3:** the row says "The profile's docstring and O193 say it". Only the docstring does. O193 holds just the
  version point, which is acceptable, since O193 names the module as the holder of the reasons. The row should say so.
- **Exec NIT2:** the row's "a parent settings object is a positional argument" is false. See N1.

**N4 NIT: `tests/test_hypothesis_profile.py::test_loading_the_profile_clears_constants_a_draw_cached_before_it`**

It calls `load()` mid-session, which reloads the plain `overdrive` profile.

Failure scenario: under `--hypothesis-verbosity`, later tests in that worker silently lose the verbose copy. Examples are
unaffected, because verbosity isn't in the seed. The guard test still passes because of `startswith`. The test could
restore `settings.get_current_profile_name()` afterwards (unverified).

**Not a finding: O193 item 4 after the merge**

It still reports the pre-merge reach measurement (15 files, four branches). The chemistry fuzzes' 14 missed branches,
two of them reached by every seed, are recorded only in round1_fold.md. That is consistent with B72's "lost search". The
arithmetic checks: 305 = (317 − 14) + 2.

## What I ran

1. `pytest tests/test_hypothesis_profile.py`: 19 passed, and also with `--hypothesis-verbosity=verbose`.
2. `pytest --collect-only -q` (all testpaths): 8244 collected, no refusal. `tests spikes/specgen1b/tests`: 6666
   collected, no refusal.
3. Guard plants, each restored and `cmp`-checked against the worktree:
   - The hook without its deadline and `too_slow` checks: the hook test went red.
   - `load` without the cache clear: the cache test went red.
   - `test_validation` without `too_slow`: collection exited 4.
   - The root-conftest plant: three scans went red.
   - The same plant with `root_test_files` returning `()`: green.
4. Reach was instrumented by printing `reach`:
   - the spike fuzz;
   - `test_extremes`' two fuzzes.
5. `_findings` probes: `parent=`, `get_profile`, `HealthCheck.all()` (flagged: a false positive, but deprecated), a
   comprehension, `phases` and `database`.
6. Read Hypothesis 6.170.15's `providers.py` (`_get_local_constants`, `_maybe_draw_constant`) and `settings.__init__`.
7. Not run:
   - 3.14, so the 7/30 figure is the author's.
   - Chemistry's reach.
   - Coverage.
   - The full suite.
