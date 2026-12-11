# Delta round, Executor

Diff: `bfe5365..3299cc1` (the fold) on `phase1/intent-log`. Read: the fold's source and test diff, `src/simcore/core/inputs.py`, `host/recorder.py`, `host/replay.py`, `host/intent_log.py` whole, the README's fold claims, the commit message.

How I tested: a scratch copy (`git archive 3299cc1`), run with the worktree's interpreter, `PYTHONDONTWRITEBYTECODE=1`, and `PYTHONPATH` pointing at the copy. Baseline `tests/test_intent_log.py tests/test_replay.py tests/test_inputs.py`: 110 passed. I planted 18 changes, one at a time, and restored the file from a byte copy after each. I also ran branch coverage of the touched modules under those three files, and three probe scripts. The worktree was not touched.

## Round-1 findings: status from the tree

- **B1, fixed.** The world part now comes from `Simulation.identity`, which only `from_documents` or `restore(documents=)` sets. The world check guards something: planting `if False:` over `replay`'s `differ` check turns `test_a_world_built_from_other_documents_is_refused_before_any_tick` red. Removing `_matching` turns the restore test red. Building without documents raises, and that is tested. What is left is a narrower hole, filed below as S1 and N1.
- **S1, fixed.** I re-planted my round-1 plant, `from simcore.adapters.sem.bridge import HAVE_MAXIM` in `host/replay.py`. `lint-imports --contract host-reaches-no-maxim` reports it BROKEN (`replay -> bridge -> maxim`). With the file restored, the contract is KEPT.
- **S2, partly fixed.**
  - Part 1 is fixed. The docstring and the assertions now agree: off the recording's bit entries, nothing is asserted.
  - Part 2 is half fixed. A lock or image drift now fails on CI's Linux jobs. But the docstring's "reports rather than asserts" is false (N2 below). And on an AVX-512 runner, and on every Mac, the exact check silently doesn't run.
- **S3, fixed in code, but untested.** Probe: `LogRecord(10, …, issued_tick=3)` now gives `observed_tick=2`, and `issued_tick=0` is refused `out_of_range`. Reverting the default (`apply - 1`) leaves all 110 tests green. See S2 below.
- **S4, fixed in code, but half untested.**
  - Case 1 (stepped around the recorder) is guarded. Disabling the tick comparison in `_check_open` turns `test_a_simulation_stepped_around_its_recorder_closes_the_log` red.
  - Case 2 is fixed. Probe: a `KeyboardInterrupt` raised from `Simulation._run`, then a retry, gets `RuntimeError: the log is closed`, and the log reads with a one-record tail.
  - Case 2 has no guard. Removing `self._closed = True  # until the tick's line is written` leaves all 110 tests green. See S3 below.
- **S5, fixed.** `test_a_replay_that_raises_where_the_recording_published_is_a_difference` covers the reverse case. `replay` catches `TickRaised`.
- **N1, fixed in code, but untested.** Probe: a record line rewritten with `"observed_tick":null` is refused with "not the line its record writes". But the check never runs under the tests, and removing it leaves them green. See S2 below.
- **N2, fixed.** `exact` requires `not self.unchecked`. Removing that turns `test_an_unpublished_tick_is_left_unchecked_and_the_replay_is_not_exact` red.
- **N3, fixed.** The `except TypeError` in `_decoded` is gone.
- **N4, fixed.** `build` reads every document and judges the fuel tables. Skipping `FuelCatalogue` turns `test_fuel_tables_their_own_types_refuse_are_refused_before_a_world_is_named` red, and unsorting the recipes turns `test_the_recipe_set_is_named_by_its_content_not_its_order` red.

Other commit-message claims I re-ran and found true:
- The line budget plant goes red.
- The log budget plant goes red.
- The writer's round-trip plant goes red.
- The `raised_name` sanitizer plant goes red.

## New findings

No BLOCKER.

### SHOULD-FIX

**S1. `src/simcore/core/simulation.py::_matching` / `::restore`: the documents' half of the binding is partly untested and partly unchecked**

*The limits half is untested.* Planting the condition down to the materials comparison alone (dropping `or inputs.limits != checkpoint.limits`) leaves all 110 tests green. `test_documents_other_than_the_checkpoints_run_are_refused_at_restore` only changes materials.

*Three documents are never checked.* `restore(documents=)` takes any chemistry, world limits, recipes or scene. Probe: I restored a run's checkpoint with world limits `max_objects` changed from 2000 to 1999. It was accepted, and `identity["content"]` differed from the run's in `world limits`. The same happens for another scene (ambient +5 °C).

The scene is the owner's O137 ruling: it is caught at the first tick digest. The other three are caught nowhere. Today the simulation doesn't consume them (`from_documents` passes only the scene, materials and action limits to `from_scene`). That makes recorder.py's claim "a log can't name documents its world wasn't built from" true only because nothing reads those documents yet.

*Failure scenario.* At 6.1, chemistry or world limits start to drive the solid. A step-9 segment restored with an edited chemistry file then records a header naming that file. Replaying that segment with the same wrong documents reports exact, so the bug report silently carries the wrong chemistry.

*Trigger.* At the latest, the step where a law first consumes chemistry, world limits or recipes. The untested limits half should be fixed now.

**S2. `src/simcore/core/intents.py::LogRecord.__post_init__` and `src/simcore/host/intent_log.py::_record`, `::read_log`: three fold behaviours have no test, and one of them was a bug fix**

1. *The S3 default.* `observed = issued - 1` is not tested: reverting it to `apply - 1` passes all 110 tests. CLAUDE.md requires that a bug fix ship with a test that reproduces it and fails.
2. *The record check.* `_record`'s check ("not the line its record writes", line 350) is never executed.
3. *The header check.* `read_log`'s check ("not the line its header writes", line 364) is never executed either.

Branch coverage of `host/intent_log.py` is 98%, and lines 350 and 364 are its only misses. Disabling either check leaves the tests green.

*Failure scenario.* A refactor drops the one-form check. A log carrying `"observed_tick":null`, or a header with an integer where a `Real` SEM constant goes, is read again. Two byte-different logs then replay identically, the very thing Trust N1 and Executor N1 were folded to stop, and nothing goes red.

*Fix (verified to reach the check).* A line rewritten with `"observed_tick":null` reaches it: my probe got exactly that refusal. I didn't run it as a test.

**S3. `tests/test_intent_log.py::test_an_interrupt_mid_step_leaves_the_log_ending_mid_tick`: S4 case 2's guard cannot fail**

The test raises `KeyboardInterrupt` once and reads the tail. It never retries. The mechanism that fixes case 2 is setting `_closed = True` before the records are written. With that line removed, the test passes, because the recorder isn't stepped again.

*Failure scenario.* The early `_closed = True` is dropped in a cleanup ("`_end` already sets it"). After a Ctrl-C inside the window, the host retries the same batch. Its records are written twice, and the log becomes unreadable ("records out of key order"), which is round-1 S4 case 2 exactly, while the gate stays green.

*Fix (verified by probe, not as a test).* After the interrupt, call `rec.step(session()[1])` again and expect `RuntimeError` "closed". The probe behaves that way on the fold.

### NIT

**N1. `src/simcore/core/simulation.py::restore`, the docstring and the README.** The README says restore refuses "a checkpoint's other material table or limits". Only the action limits are compared, not the world limits. Worth saying "action limits" explicitly, given S1.

**N2. `tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_where_its_bits_match`: "the test reports rather than asserts" is false**

Nothing is reported. Where `bits` is non-empty (every Mac, and an AVX-512 runner), the test passes silently: no warning, no output, no record of whether the exact comparison ran.

The module docstring promises a drifted environment "shows red rather than silently unchecked". That holds for the image entries on CI Linux, not for `cpu_features`. GitHub assigns runner CPUs per run, so on a given CI run nobody can tell whether the golden was compared at all.

**N3. Two Trust folds have no guard.**

- *Line-by-line reading (Trust S2).* Planting an eager split, `iter(text[:-1].split("\n"))` in place of `_lines(text)`, leaves `test_intent_log.py` and `test_replay.py` green (99 passed). The README's "refused at line 1, under 0.1 s, no memory added" is measured, not tested.
- *Every refusal names its line (Trust S1).* Changing `_at` to re-raise without the line prefix also leaves them green: no test asserts the message names its line.

These belong to the Trust lens to judge. I list them because a plant shows neither test can fail.

**N4. `src/simcore/host/environment.py::_os`: only the host's own branch runs.** On this Mac, lines 46-49 (Linux and other) are uncovered, and on Linux the macOS branch will be. `capture()["os"]` is not asserted anywhere. The `Linux-glibc-` assertion reads the golden's header, not `_os()`.

**N5. `src/simcore/host/intent_log.py::BIT_ENTRIES`: excluding `python` is unmeasured on 3.14.** CI's Linux 3.14 job will assert digest equality against a 3.12.3 recording, on numpy's cp314 wheel. If they differ, it fails loudly (it isn't silent), but nothing in the fold says it was measured. The drift job (`ubuntu-latest`, unpinned) will also go red on any numpy or scipy release through the image assertion. That is consistent with O32, but regenerating the lock now also means re-recording the golden in Docker. Worth one line in the regeneration note.

## Summary

The BLOCKER and the round-1 SHOULD-FIXes are fixed in behaviour. I measured each one by a plant or a probe, not taken from the author's claims. The fold's weak point is its tests: five fold mechanisms can be removed with the suite green:

- restore's limits comparison;
- the S3 default;
- both one-form checks;
- the early close.

Two Trust mechanisms also have no test. None of this is a BLOCKER, but S2 and S3 break CLAUDE.md's "a bug fix starts with a test" and "a test that cannot fail" rules, and should fold before hand-off.
