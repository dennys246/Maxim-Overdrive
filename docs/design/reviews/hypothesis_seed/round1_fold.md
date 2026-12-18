# Round 1's fold

The author's folds of round 1's findings, at the fold commit after the four round 1 reports. The status column is the
delta reviewer's, read from the tree (O25), transcribed from `delta1_review.md`; what was done about each `open` is in
`delta1_fold.md`.

## A correction first

The build commit, 966b69d, claimed the three `@example` cases in `spikes/specgen1b/tests/test_specgen1b_fuzz.py`
raised two rare reply branches from 0 hits to 4 and 12. That was false (Executor SF1). Most of the change came from a
reseed: a `@given` nested in a test keeps its decorators in the source Hypothesis hashes for the derandomize seed, so
adding `@example` moved every draw. The examples themselves held nothing, and specgen1b's other tests already reach
those branches (`reply.py` 134→135, 159→160, 182→183). The fold restores the file to `origin/main`'s code and only
rewrites its reach comment with counts measured under the profile.

## Findings

| Finding | Author's fold | Status |
|---|---|---|
| Arch S1 SHOULD-FIX: O193's two "Not done" items have no home or trigger | Backlog row B72 holds both (the lost search, the private patch) with its `lands_with` triggers: the owner's ruling on a scheduled unfixed run, or a public Hypothesis setting appearing at a lock move. O193 item 5 points to it | fixed |
| Arch S2 SHOULD-FIX: the private-API surface is understated | The profile module's docstring and O193 item 2 list every private name used: `_get_local_constants`, `CONSTANTS_CACHE`, `constants_ast.Constants`, `_hypothesis_internal_use_seed`, `_hypothesis_internal_use_settings` | fixed |
| Arch N1 NIT: the scan exempts its own file | Left: the fixtures must hold the forbidden settings. Trigger (reviewer's): the next edit of `tests/test_hypothesis_profile.py` | deferred: next edit of the test file |
| Arch N2 NIT: `--noconftest` or a low `--confcutdir` skips the profile | Left: nobody runs those flags, and the reviewer's `-p` plugin fix is unverified. Trigger (reviewer's): a conftest-skipping invocation added to a script or workflow | deferred: a conftest-skipping invocation |
| Arch N3 NIT: CLAUDE.md's Layout doesn't list the root conftest or the profile module | CLAUDE.md's Layout gains one line naming both | fixed |
| Arch N4 NIT: the upstream draft sits in a review folder | Left: posting is the owner's call ("Draft it, don't post"). Trigger (reviewer's): the owner's decision to post it | deferred: the owner's decision to post |
| Exec SF1 SHOULD-FIX: the spike fuzz's won-back reach is held by nothing, and mostly a reseed | The three examples and their helpers removed; the file's code is `origin/main`'s; its comment gives the profile's counts. The correction above records the false claim | fixed |
| Exec NIT1: the guard test fails under `--hypothesis-verbosity` | The test checks the profile name with `startswith`, since the verbosity flag loads a copy named after it | fixed |
| Exec NIT2: the scan misses `**kwargs` and a parent settings object | The scan flags a `settings` call with positional arguments or `**`; a parent settings object is a positional argument | open: `parent=` as a keyword is missed |
| Wire W1 SHOULD-FIX: the root conftest escapes the isolation and determinism scans | `tests/_testroots.py::root_test_files` names it; both scans read it. Proved by a plant: a `/tmp` write and a clock read in the root conftest turned both scans red, then removed | fixed |
| Wire W2 NIT, Det SF1 SHOULD-FIX: `test_validation`'s settings keep `too_slow` on, and the hook doesn't check it | That test now suppresses `too_slow`. The collection hook refuses a test whose settings keep a deadline or leave `too_slow` out of its suppressions, and the scan refuses the same in source. Proved by plants: the hook without both checks turned the hook test red; `test_validation` without `too_slow` made collection refuse the run (exit 4, naming both parameters) | fixed |
| Wire W3 NIT: CI loses `print_blob` | Kept off, and said so in the profile's docstring and O193 item 1: with fixed examples, rerunning the test alone on the gate's Python reproduces the failure | open: its reason rests on delta SF1 |
| Wire W4 NIT: stale reach counts in two test files | `tests/test_extremes.py` and the spike fuzz's comments carry the counts measured under the profile | open: the spike floor is 10, not 19 |
| Det SF2 SHOULD-FIX: "every machine" unmeasured across 3.12 and 3.14 | Measured: every `@given` file run verbosely on 3.12 and 3.14 (3.14.6, the 3.14 lock). 23 of 30 tests drew the same examples, 7 differed, each one drawing text (each version ships its own Unicode tables). The claim is narrowed in the docstring and O193: a failure the gate finds reproduces on the gate's Python, 3.14 (O188) | open: the narrowed claim is false (delta SF1) |
| Det NIT1: `load` doesn't clear `CONSTANTS_CACHE` | `load` clears it; `test_loading_the_profile_clears_constants_a_draw_cached_before_it` holds it. Proved by a plant: without the clear, that test went red | fixed |
| Det NIT2: the scan doesn't refuse `randoms(use_true_random=True)` | The scan refuses `use_true_random` set to anything but `False` | fixed |
| Det NIT3: what "fixed" can't promise is unstated | The profile's docstring and O193 say it: another Python version; a change to a test's body, signature, or a nested test's decorators; a change to a data file its strategy reads; and on a failing run, the shrunk example, since shrinking reads the wall clock | fixed in the docstring; the row overstates O193 |

## Context from the build

- **The loader's rare branches** (966b69d). Without the local-constants pool, the loader fuzz lost branches the pool had reached
  by luck. A bias on its path choice won them back and lost others, so it was reverted. Instead
  `test_every_section_of_a_data_file_replaced_by_a_non_mapping_is_refused` enumerates them: 24 cases, each refused
  with `BAD_SHAPE`. The duplicate-id and air-at-zero rules are held by their own unit tests.
- **Not touched:** `tests/test_intent_log.py`. Its fuzz's fix is 458d0f8 on the panel branch; its reach is recounted
  on that version after the panel PR merges.
- **Chemistry v1's two fuzzes** (merged from `main` at 6e48771), measured after the fold. Run alone, the fixed draw
  of `test_the_chemistry_loader_builds_or_refuses_any_edit_of_a_good_file_never_crashes` and
  `test_the_catalogue_builds_or_refuses_any_edit_of_good_recipes_never_crashes` reaches 305 branches. Five random
  seeds (the same profile with `derandomize` off) reach 305 to 311 each and 317 together. The fixed draw misses 14 of
  those 317, two of which every random seed reached (`checks.py` 137→138, `fuel_catalogue.py` 420→421), and it
  reaches 2 that no seed did. The whole default suite reaches all 14 through other tests (its `src` coverage stays at
  100%). So no branch goes untested, but these fuzzes search less than a random run would, which is B72's lost search.
- **The intent-log fuzz on 458d0f8's version** (merged from `main` at a961fda, #160), the recount the brief asked
  for. Both `@given` tests in `tests/test_intent_log.py` pass under five random seeds as well as the fixed draw, so
  the fixed seed isn't what makes them pass; 458d0f8 is. Run alone, the fixed draw reaches 469 branches; the seeds
  reach 468 to 474 each and 481 together. The fixed draw misses 12 of those, two of which every seed reached
  (`checks.py` 156→157 and `intent_log.py` 347→348, a line that isn't the one its record writes). The whole default
  suite reaches all 12 through other tests.
