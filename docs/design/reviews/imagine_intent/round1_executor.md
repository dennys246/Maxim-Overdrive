# Step 6b round 1: Executor lens

Diff read: `git diff origin/main...74b6c75`, merge base `2109aa1` (origin/main `721df8c`), head `74b6c75` (commits
3be03d9, 74b6c75), in `<worktree>`.

## What I ran

- `MAXIM_OVERDRIVE_ALL_TIERS=1 pytest` on `test_imagination`, `test_imagination_corpus`, `test_laws`,
  `test_tick_digest`, `test_extremes`, `test_simulation`, `test_ownership` and `test_lint_gates`: 458 passed, 3 xfailed
  (158 s). The corpus test ran in that set.
- `spikes/specgen/test_spike.py`, which is not in `testpaths` and so not gated: 75 passed. The worktree stayed clean.
- **The corpus fixture, recomputed on its own.** I extracted `git archive 2109aa1` into scratch, copied in this
  branch's `tests/_spec_corpus.py`, and ran `place_verdict` there (the old `place`, a fresh grid per call) with the
  test's line format. Result: 26,041 calls, the same counts and the same sha256 (`b07b8d73…60f8`) as
  `tests/fixtures/imagination/corpus_verdicts.json`. The fixture really is what `place` gave at 2109aa1, and head
  matches it.
- **score.py's M3 volumes**, base `place` against head `judge`+`requests`, on the first 400 M3 calls of stage 1's
  corpus (287 accepted): identical digest.
- **Fuzz reach** (a print planted in a scratch copy of the test): 400 examples, of which 122 constructed, 94 valid and
  10 masked. That matches the README and the comment exactly.
- **Branch coverage** of the touched core modules under the seven test modules: `imagination.py` and `physics.py`
  have no missed lines or branches. The misses in `applier.py` (51, 80) and `intents.py` are outside the hunks.
- **Plants** in scratch copies of the tree (`src`, `tests`, `pyproject`, `data` and `scripts` copied; pytest's
  `pythonpath = ["src"]` means a plant only counts in a full copy), each run against `test_imagination`,
  `test_constructors`, `test_extremes`, `test_laws` and `test_simulation`. Results are under E1, E3, E4 and E5.
- **Probes** of the shipped path through `Simulation.step`. Results are under E2. Also confirmed by probe: three
  imagine records in one tick behave as they should. The first is accepted; a second that overlaps it is refused
  `space_taken`; a third named `Imagined_Crate` is refused `name_taken`. Each record's stage 2 sees the earlier records'
  edits inside the window.
- The brief's exit-test greps pass.

## BLOCKER

None found.

## SHOULD-FIX

### E1. `src/simcore/core/imagination.py::judge`: stage 2's count budget runs under no test

`judge` re-checks the counts with
`_within_budget({"name": action.name, "primitives": action.primitives}, budget)`. This is what the README means by "a
looser one is refused at stage 2". It is also the only count check a hand-built `Imagine` meets, and 6c's log decoder
will build one by hand. **Plant:** I deleted that line. All 334 tests in the five modules stay green: `validate`'s
tests go through `parse`, which has already counted, and the stage-2 test (`test_stage_1_reads_no_world_and_stage_2…`)
uses only an over-mass object.

**Failure scenario (probe, run):** a hand-built `Imagine("many", (0,0,0), <40 small boxes>)` goes through `step`.

- At head it is refused `over_budget` ("too many primitives: 40, the limit is 32").
- With the plant it is accepted and painted, and no test notices.

The charter's question "would each test fail if the mechanism were deleted" fails for this branch, and imagination is
a trust boundary. The fix is a test of a hand-built `Imagine` over `max_primitives`, and of a name over
`max_name_chars` if a host's budget can be looser than the identity-key cap, through `act`. I did not verify this fix.

### E2. `src/simcore/core/imagination.py::judge` is not the whole judgement: Topology can still refuse an accepted object inside `step`, and that raises out of the tick

`judge` checks the name clash but not the region table's capacity. `grid._new_region` refuses id 65,536 with
`Refused(OUT_OF_RANGE)`. That refusal is raised inside `topology.apply`, inside `Physics.resolve_loads`, inside the
tick's window, and the applier catches only `SpecRejected` from `judge`.

**Failure scenario (probe, run on head):** fill the region table to id 65,535 at rest (in the probe only), then step
one tick holding actor 1's `ignite` on `wall` and an `imagine` of `CRATE`.

- Result: `step raised Refused a world holds at most 65535 regions`, and the tick stays at 1.
- The whole tick rolls back, so the other actor's valid ignite is lost too, and the record gets no outcome.

Before 6b the same input raised the same un-coded `Refused` out of `place`'s own window, between ticks, and took no
other records with it. Inside `step` it now voids the whole tick. Once 6c logs records, a replay hits the same raise
at the same tick. CLAUDE.md requires that untrusted input "gets an error reply, never a crash". It is hard to reach
(65,535 regions), but it is the one remaining way an imagined object `judge` accepted can fail in stage 2. The fix
belongs in `judge`, beside the clash check, so stage 2 refuses with a code. I did not verify this fix.

## NIT

### E3. `tests/test_imagination.py::test_a_refused_imagine_leaves_the_next_physics_ticks_work_as_if_it_never_came`: the work assertion cannot fail on the shipped path

**Plant:** in `Applier._imagine`'s refusal branch, add `grid._rollbacks += 1`. This moves every field's
`field_version` key, which is the mechanism behind the original PR 4a deferral.

- Result: the test stays green.
- The reason: `Simulation._run` calls `self._physics.warm(...)` at the end of every tick's window, so a perturbation
  inside a tick is rebuilt in that same tick. The next physics tick's work then matches whatever the refusal did.

The material and `topology_version` asserts still carry the test. The work counters are equal by structure (every
input is a record) rather than because "stage 2 refuses before any request", as the docstring says. The docstring
should say what actually holds the property, or the test should measure something a refusal could move.

### E4. `src/simcore/core/physics.py::_one_batch`: the order of stage 2's requests against the laws' requests is untested

**Plant:** emit the laws' requests first and stage 2's after. All tests stay green.

`test_one_records_stage_2_and_its_loads_are_one_topology_batch` puts the crate (1.8, 1.8) and the strike (on the wall
at x 0.3) in disjoint cells, so order can't show. No shipped action has both halves today, so nothing breaks now.
Sim_core §5.1 says requests apply in emission order. The trigger is the first action with both a stage 2 and a load.
The same goes for the docstring's choice that every per-record law steps on the state before any of the batch
applies.

### E5. `src/simcore/core/imagination.py::parse`: the leading `finite_vector(origin_m, …)` inside `_malformed()` is untested

The call exists only to keep `place`'s order, where a bad origin is refused before bad primitives. **Plant:** delete
it. All tests stay green, and the corpus can't see it because every origin there is fixed. A spec with both a
non-finite origin and a malformed primitive now gets the primitive's code instead of `origin_m`'s. The fix is either a
test that has both faults, or dropping the duplicate if the order isn't contract.

### E6. `tests/test_extremes.py::test_an_imagined_object_with_any_numbers_is_placed_or_refused`: thin reach into stage 2, and the success path is unchecked

The numbers are as claimed: 10 of 400 examples reach a mask, so 10 examples get through stage 1 and stage 2's cheap
checks to the cells, against a floor of 8. On success the test asserts nothing (`outcome.success or …`). For example,
it doesn't check that the region exists or that unpainted cells are unchanged. This guards only "no crash, and a
refusal changes nothing", which is the test's stated job. I'm recording it so the 2% floor isn't read as stage-2
coverage.

### E7. `src/simcore/core/imagination.py`: a stale reference and a dead method

- The comment above `SPEC_KEYS` still says "each is checked by `_read` itself", and `_read` is gone (it is now `parse`).
- `Imagine.check` never runs on the shipped path, because `Applier.apply` returns through `_imagine` before
  `action.check`. Only `test_stage_1_reads_no_world…` calls it. If it exists only to satisfy the `Action` union, a
  comment saying so would stop the next reader from relying on it.

## Claims checked and found true

- `place` is gone from `src/` and `tests/`. `m5_golden_recorder.py` still imports it, and its header says it runs only
  inside `git archive c6d4f10`. The README's correction of the brief is right.
- The corpus digest is what `place` gave at 2109aa1, reproduced independently above.
- Fuzz reach is 122 / 94 / 10 of 400, as stated.
- `LogRecord` refuses an imagine record whose target isn't the object's name, and a non-imagine kind carrying an
  `Imagine` (both tested). A name with `:` is already refused by `REGION_NAME` at stage 1 (probe).
- The one-batch change runs every existing per-record path: strikes call `topology.apply` with no requests, which
  bumps nothing (no field is handed out, and `_edited` stays false). The destroyed-cell cross-check still raises on a
  misreporting law (`test_laws::test_a_per_record_law_whose_effects_disagree_with_topology_is_refused`).
