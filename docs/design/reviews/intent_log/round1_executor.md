# Step 6c round 1: Executor

Diff: `origin/main..HEAD` on `phase1/intent-log` (head `bfe5365`). Read: the brief, the review README, the charter's
Executor questions, CLAUDE.md, and every changed source and test module.

What I ran:
- The exit test: both greps hit, `tests/test_intent_log.py tests/test_replay.py tests/test_refusals.py tests/test_formats.py` (1874 passed), and `scripts/lint_standards.py` exits 0.
- Branch coverage of the touched modules under those four test files. `host/replay.py` and `host/environment.py` come out at 100%. `host/intent_log.py` reaches 99%: only lines 215-216 are missed (NIT 3).
- The recorded environment in `tests/fixtures/replay/v0/alley.log` equals `capture()` on this machine, under pytest too. So the golden is checked digest for digest here, and only here (SHOULD-FIX 2).
- Planted probes in a scratch copy (`git archive HEAD`, run with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH` pointing at the copy). Each is described in its finding.

## BLOCKER

### B1. `src/simcore/host/replay.py::replay` (and `::world`, `intent_log.py::Recorder.__init__`): the content check never binds the simulation to the documents

**Defect.** `world(documents, simulation)` takes `scene` and `content` from `documents`, and only `identity` (dx, config, laws, scheme, registry, budget) from `simulation`. `replay` takes any caller-built `Simulation`. A simulation built from other materials or another scene than the documents passes the "content" comparison. The commit says "Replay refuses another world (content_mismatch)". The module docstring says "a replay of any other world is refused before it steps a tick". Both are false on this path. The tick digest doesn't catch the difference either. It covers state, not the material table, so a property change shows only once it has moved a temperature.

**Measured** (scratch probe, the session from `tests/_log.py`). I recorded the log with the shipped documents. Then I called `replay(log, build(changed), documents(), ...)`, where `changed` doubles wood's `conductivity_w_mk`:
- Over 14 ticks: `Replay(ticks=10, first_difference=10)`. It was not refused, and the difference surfaced only at tick 10.
- Over 9 ticks: `Replay(ticks=9, first_difference=None, environment=())`, so `exact == True`. That is a replay of a different world reported as exact.
- Another scene (ambient +5 °C): caught only as `first_difference=1`, not refused.

The recording side has the same hole. `header(documents, simulation, ...)` digests `documents`, not what `simulation` was built from. `Recorder.__init__` checks only `first_tick` and `config` against the simulation. A header built for simulation A (another dx or law tuple) is accepted for simulation B, and the log it writes says something false.

**Failure scenario.** A step-7 host builds its simulation from a checkpoint or a tweaked table. It hands replay the shipped `WorldDocuments`. The bug report then "replays exactly" with the wrong conductivity.

**Test gap.** `test_a_replay_given_other_content_is_refused_before_any_tick` changes the documents and the simulation together, so it only exercises the documents half. No test hands replay mismatched documents and simulation.

## SHOULD-FIX

### S1. `tests/test_replay.py::no_maxim`: bar 4's "maxim blocked" guard cannot fail on an eager dependency

**Defect.** The fixture puts `None` into `sys.modules["maxim"]` at test time. By then `simcore.host.replay` and everything it imports at module level have already been imported, during collection. Only a lazy `import maxim` inside a call is caught.

**Proof (planted).** In a scratch copy I added `from simcore.adapters.sem.bridge import HAVE_MAXIM` at the top of `replay.py`, and `if not HAVE_MAXIM: raise ImportError(...)` inside `replay`. That is a replay that needs maxim to run. Result: `tests/test_replay.py` and `tests/test_input_allowlist.py` both pass, 100 tests. The import-linter allows host to reach adapters. So nothing holds bar 4's condition, "replay with maxim blocked from import" (sim_core §11).

A direct `import maxim` in `host/` is caught, but by the allowlist tests, not by this fixture.

**Failure scenario.** A later step routes a replay helper through the SEM bridge. Bar 4 stays green.

**Fix (unverified).** Run the bar-4 replays in a process where maxim is blocked before `simcore` loads.

### S2. `tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_on_its_environment`: what it asserts depends on the machine, and part of that is accidental

**Defect, part 1: the docstring and the test disagree.** On any environment other than the recording one (CI's Linux runners, the 3.14 job, a Python patch bump on this Mac, any `PYTHONHASHSEED` setting), the only assertion is `result.ticks == 14`. `replay` returns `ticks` equal to the first differing tick. So that line actually asserts equal digests on ticks 1-13, and no comparison on tick 14. The docstring says a foreign environment "promises only the outcome class".

**Consequence.** One of two things happens:
- CI's digests differ before tick 14, and the test goes red on CI. That contradicts its docstring and the author's flag that this is unmeasured.
- Or a break that happens exactly at tick 14 passes silently.

**Defect, part 2: the exact check can quietly stop running.** The exact check runs only where all ten environment entries match, including `python: 3.12.12` and `numpy: 2.5.5`. A lock move or a Python patch upgrade turns it off on every machine with no signal. After that, no committed test compares the golden's tick-14 digest anywhere.

**Failure scenario.** A lock regeneration bumps numpy. The golden test stays green everywhere, and the first-golden bar has quietly stopped checking anything exactly.

### S3. `src/simcore/core/intents.py::LogRecord.__post_init__`: `observed < issued` is broken when only `issued_tick` is given

**Defect.** The code comment says "observed < issued <= applied". But `observed` defaults to `apply - 1` independently of a supplied `issued_tick`.

**Measured.** `LogRecord(10, 0, 1, 1, "ignite", "crate", Ignite(2e4, 0.3), issued_tick=3)` builds with `observed_tick=9, issued_tick=3`. `read_record` accepts the same thing from a log line with `"observed_tick": null, "issued_tick": 3`.

**Test gap.** `test_a_frame_precedes_its_intent_and_an_intent_its_application` always passes both ticks, so this branch is untested.

**Failure scenario.** A step-7 client protocol fills `issued_tick` but not `observed_tick`. Logs then record a frame observed after its intent was issued, and 5b's lanes read it as true.

### S4. `src/simcore/host/intent_log.py::Recorder.step`: the recorder's tick and the simulation's drift apart after an interrupt, and the log is mislabelled

**Defect.** `Recorder` keeps its own `_Ticks` counter and never checks it against `self._sim.tick`. After a `BaseException` it neither closes the log nor resyncs, although the code comment says "its tick ends the log".

**Measured (scratch probe), case 1: an interrupt after the commit.** A `KeyboardInterrupt` is raised from `_publish` during tick 1. The tick committed and `sim.tick == 2`, but the recorder still expects tick 1. `recorder.step([])` is accepted. It steps simulation tick 2 and writes a tick line that says `tick: 1, published` and carries tick 2's digest, after tick 1's records. `read_log` accepts the log. Replay steps tick 1 and reports `first_difference=1`, a false difference. A non-empty next batch is refused instead (apply_tick 2 against expected 1), so the recorder is stuck.

**Measured, case 2: an interrupt inside the window, then a retry.** The window rolls back and `sim.tick == 1`. Retrying the same batch is accepted, and its records are written a second time after the tail. The log is then unreadable: `read_log` refuses it with "records out of key order".

**Failure scenario.** Ctrl-C during a session, then the host carries on. That is exactly the session a bug report needs, and its log is either refused or misattributed.

### S5. `src/simcore/host/replay.py::Replay` / `::replay`: "or the reverse" is not implemented

**Defect.** The `Replay` docstring says `first_difference` covers a tick "committed where the log rolled back, **or the reverse**". In `replay`, a published or unpublished batch runs as a bare `simulation.step(batch.records)`. If the replay's step raises where the recording committed, the exception propagates. No `Replay` is returned and nothing names the tick. No test covers it. The only rolled-back tests cover the recorded-rolled-back side.

**Failure scenario.** An engine change makes tick 7 of a recorded log raise. Replay raises from inside the loop instead of reporting `first_difference=7`, and the report loses the ticks that did match.

## NIT

### N1. `src/simcore/core/intents.py::read_record` / `host/intent_log.py::_decoded`: one record, two spellings

`_decoded`'s docstring promises "one form per document, so two logs that say the same thing are the same bytes". But `observed_tick: null` / `issued_tick: null` and their explicit default values both read to equal `LogRecord`s (measured: `read_record(doc_with_nulls) == read_record(doc)`). The writer always writes the explicit values (`asdict` after `__post_init__`). So the reader accepts lines no writer writes, and two byte-different logs replay identically.

### N2. `src/simcore/host/replay.py::Replay.exact`: true when the last tick was never compared

A log whose final tick is `unpublished` has no later digest to cover it. `exact` ignores `unchecked`, so it reports exact even though the final state was never compared.

### N3. `src/simcore/host/intent_log.py::_decoded` lines 215-216: an unreachable handler

These are the only lines in the module that never run. `strict_json.decode` returns only str, int, float, bool, None, dict and list, all of which `canonical` encodes. I probed -0.0, 1e300 and 5e-324, and a lone surrogate is refused at decode. So the `except TypeError` looks unreachable. It counts against diff coverage, and it is a fallback no input reaches.

### N4. `src/simcore/host/replay.py::WorldDocuments.simulation`: content is validated unevenly

The method builds `Chemistry.from_document` "so a document its type refuses can't be logged as content". But `world_limits` (`WorldLimits.from_document`) and `recipes` are digested into `content` without being built. If the claim matters for chemistry, it applies to them too.

## Claims checked and found true

- The one-ulp plant gives `first_difference == 5`. The test runs it, and it goes red when the digest comparison is removed, per the commit and the test's own structure.
- The reader and the writer share the tick rule (`_Ticks`).
- A non-null `invocation` is refused with `not_a_pid` for a uuid, an `invocation_id` mapping and an int, in both the constructor and the reader.
- Each outcome carries `(actor_id, seq)` (test checks ids in order).
- The refusal artifact is checked byte for byte, and built and planned classes are held to the producers in `src/`.
- The format goldens round-trip.
- A log ending mid-tick keeps its tail, and the tail is still held to the tick rule.

Housekeeping: my coverage run wrote an ignored `.coverage` file into the worktree, and I deleted it afterwards.
