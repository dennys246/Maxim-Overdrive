# Determinism and replay review: step 5b PR (2), world state and formats

Reader: Determinism and replay lens (charter, "The situational lenses"). Tree: `tree/` at f55bfbbc; diff `pr2.diff`
against da1593aa.

## What I read

- `src/simcore/core/body/`: `world.py` (BodyContent, Navigation, BodyTick, BodyState, snapshot and restore),
  `store.py`, `motion.py`, `paths.py`, `stage2.py`, `held.py`, `digest_rows.py`; `core/walk.py` (blocked predicate,
  `step_of`, slide, `rest_z`, WalkGrid, A\* and its tie-break, pruning); `core/items.py`, `core/kindle.py`,
  `core/lines.py`; `core/intents.py` (KIND_RANK, VOCABULARIES, the record key); `core/applier.py`;
  `core/simulation.py` (step, `_run`, `busy`, quiet ticks, rollback path, checkpoint, restore, identity);
  `core/checkpoint.py`; `core/tick_digest.py` (sha256/raw-2, members 6, 7, 9, MemberDigests' keys); `core/grid.py`'s
  `field_version`, window, rollback counter (what the Navigation cache keys on).
- `src/simcore/host/`: `intent_log.py` (TickRule, the reader's one-form check), `recorder.py` (`_line`),
  `replay.py`, `log_step.py`; `BodyInstance` in `core/body/spec.py`.
- Tests: `tests/_log.py` (the scripted session), `tests/test_replay.py` (bar 4, the v2 golden),
  `tests/test_determinism.py` (the hash-seed guard and its scenario), `tests/test_bodies.py` (names).

## What I ran

All in my own copy (`<scratchpad>/review-pr2/determinism-copy`, `PYTHONPATH` set to it, `PYTHONDONTWRITEBYTECODE=1`;
`import simcore` confirmed to come from the copy). Every plant restored and diffed against `tree/`.

1. **Hash seeds, scripted session.** `tests._log.session()` (40 ticks, the v2 golden's records) recorded under
   `PYTHONHASHSEED` 0, 1, 12345 and random: the log text and the concatenated per-tick digests were identical in all
   four processes (log sha256 `5c1e5c62…`, digests sha256 `8c304f5a…`).
2. **Restore from every tick, scripted session.** Checkpoint before each of ticks 1 to 40, restore with the documents,
   run to tick 40: every tick's digest, work counters and published bodies part equal the live run's (0 mismatches of
   40 restores). Replay of the recorded log against a fresh world: `exact`.
3. **A second schedule** I wrote to reach paths the scripted session doesn't (traced tick by tick to confirm each
   happened): a held direction pushed into `wall_north` (slides, then stops against it), a 5-tick pilot that expires
   at its end tick (`pilot_ended` at tick 20), an `imagine` that blocks a live path (replanned at tick 32,
   `replanned=True`, `path_version` 3), a drop onto the crate's top and a strike that destroys the crate and part of
   the floor under it (the item re-rests from z 1000 to z 200 in the strike's tick; `rested_version` follows the
   topology version 2 to 3). 80 ticks. Results:
   - four hash seeds (0, 7, 999, random): identical digest chains;
   - restore from every tick 1 to 80: 0 mismatches in digest, work counters, outcomes or bodies part;
   - rollback at every tick: `Physics.run_tick` made to raise once inside the window (after stage 2 and the motion
     step have changed the drafts and possibly rebuilt the walk cache), then the tick retried: every running tick's
     retry gave the uninterrupted run's digest, work counters, outcomes and frame (the 15 quiet ticks never reach the
     plant and were skipped).
4. **Plant: restore drops the pilots' ready ticks** (`BodyState.restored` passes `{}`): restore refuses with "the
   checkpoint's state does not match its digests". Restored after.
5. **Plant: a seed-dependent join** (`appearance_version = 1 + (hash(body_key) & 1)`): my probe's digest chain differs
   between seeds 0 and 3; the suite's `test_runs_in_processes_with_different_hash_seeds_agree` stays green (2 passed);
   the static scan `test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism` goes red because it bans
   builtin `hash()`. Restored after.
6. **The recorder against its own reader** with a directly constructed `BodyInstance` (finding S1), then with the
   fix described there.
7. `pytest tests/test_determinism.py tests/test_bodies.py tests/test_checkpoint.py tests/test_tick_digest.py
   tests/test_replay.py tests/test_walk.py` under `PYTHONHASHSEED` 0 and 4242: 256 passed each time. On this Mac the
   v2 golden's digests aren't compared (bit entries differ from the Linux recording, the known gap), so its
   cross-machine equality is CI's to show; I didn't run it.

## Targets checked, with no finding

- **Ordering key and apply order.** Lines key `(apply_tick, rank, 0, actor_id, 0)` with ranks 0 to 3, intents
  `(apply_tick, kind_rank, apply_us, actor_id, seq)` with ranks 20 and 30, host commands 40: lines always precede
  intents in a tick, a second line of one kind for one actor in one tick has an equal key and the strict-order check
  refuses it (Simulation `_check_batch` and `TickRule.check` both). A join's id must exceed `last_actor_id` and the key
  orders joins by id, so in-key-order joins are consistent. A leave (rank 3) applies before that actor's acts (rank
  20 and up) in the tick: deterministic, and covered by the session's tick 38.
- **Body motion.** Bodies move in ascending `actor_id` and don't block each other; every quantity is an integer
  (`step_of`, `slide`, `rest_z`, `in_reach`'s floor division, `isqrt` landing). Floats appear only where a pilot's
  point becomes a `HeatSource` (`mm / 1000`) and in `douse`'s reach (`round(v * 1e6)`), both IEEE-deterministic and
  carried exactly by the checkpoint.
- **A\* tie-breaking.** Heap entries `(f, h, j, i)`, fixed neighbour order, a parent replaced only on a strictly
  smaller g, `nearest_free` ties by `(d², j, i)`, pruning scans from the far end: a total, seed-independent order.
- **Dict and set iteration.** No set or frozenset is iterated anywhere in the body, item, pilot, line or digest code
  (grep, and the four-seed probes). Tables are `MappingProxyType(dict(sorted(...)))` at every commit and restore;
  archetypes are numbered in name order, postures by the list order the content digest covers (a list, so order is
  digested); `kindle.target` and `douse` iterate `sorted(...)`.
- **sha256/raw-2.** Members 6, 7, 9 are rehashed on their table's `version`, a per-instance counter that bumps only on a
  commit that changed content, so no stale key can be reused; a restore starts a new `StateDigest`, so keys reset with
  it. Member insertion order is the same in a live run, in `checkpoint()`'s fresh digest and after restore (1 to 4, 5,
  then 6, 7, 9). Every field of `Body`, `Item` and `Pilot` that decides a later tick is in a row (held direction,
  waypoints, cause and `replanned` included; absent values have a form no present one has), and the trailers carry
  `last_actor_id`, `next_item_id`, `rested_version` and the live-pilot count. `_value` takes exact types only, so a
  numpy integer would raise rather than hash differently.
- **Checkpoint and restore.** `BodySnapshot` carries every table and counter; the walk cache is rebuilt, not carried,
  and is keyed on `(field_version("material"), topology_version)`, whose rollback counter never goes back, so a cache
  built inside a rolled-back window is never served again. The checkpoint refuses a state its digests don't reflect,
  and restore recomputes and compares members (plant 4 shows it bites). Runs 2 and 3 found no divergence.
- **Quiet ticks.** `BodyState.busy` derives only from state (moving bodies, a due pilot, resting items whose
  `rested_version` lags the topology), so a restored run skips exactly the ticks the live run skips.
- **Unrecorded values reaching World.** None found. `actor_id` is host-stamped and logged; `agent_ready` and
  `agent_failed` carry host timing but are logged lines and change no world state (only member 5's rows); a kindle's
  target region is recomputed at stage 2 on replay; replay imports no `maxim` and calls no clock or model.
- **Intent log v2 and its golden.** The header names `body_instance`, the navigation constants' digest, vocabulary 1
  and the body content's three digests, so a replay against other body content or walk constants is refused before
  any tick. The v0 and v1 goldens are kept and refused, naming the bodies-era differences.

## Counts

BLOCKER 0, SHOULD-FIX 2, NIT 3.

## Findings

### S1. SHOULD-FIX: the recorder logs a `join` line its own reader refuses

`src/simcore/host/recorder.py::_line` with `src/simcore/core/body/spec.py::BodyInstance` and
`src/simcore/core/lines.py::Join.document`.

`TickRule`'s promise is that "a writer can't log a batch its reader refuses". The recorder checks that the record
read back equals the record (`read_record(...) != record`). The reader (`intent_log._record`) checks something
stricter: that the line is the one its record writes, byte for byte. `BodyInstance`'s constructor is open to code (its
docstring says so) and normalises nothing, while `BodyInstance.read` sorts `initial_stores` and makes each value a
`float`. Dataclass equality ignores mapping order and treats `37 == 37.0`, so the recorder's check passes, but
re-encoding gives a different line and the reader refuses it.

Failure scenario (run 6): `Join(..., instance=BodyInstance(skin_lab=..., clothing_lab=..., initial_stores=
{("warmth","core"): 1.5, ("energy","glycogen"): 2.5}))`, stepped through `Recorder.step`. The tick is logged and
applied. `read_log(tape.text)` then raises `Refused: intent log line 2: not the line its record writes`. The same
happens with one int-valued store, `{("warmth","core"): 37}`. The session's log, its bug report and its replay, is
unreadable from that line on, and the world went on running as if it were recorded. No shipped code builds a
`BodyInstance` by its constructor today: the host's join path comes in step 7. So this is latent, but it sits in the
format's writer/reader contract, and `initial_stores` starts to matter in PR 3.

Fix, *verified*: in `recorder._line`, also require `encode_line(record_document(back)) == line`, which is the reader's
own rule. With that change both scenarios are refused at the recorder ("its reader reads it as another record") before
anything is logged, and `tests/test_intent_log.py tests/test_replay.py` still pass (197 passed). The root fix may also
belong in the type: `BodyInstance.__post_init__` could sort the stores and coerce the values, so a constructed
instance is already in its one form (*unverified*). Both together close it for any later record type too.

### S2. SHOULD-FIX: the hash-seed guard CLAUDE.md names doesn't run any 5b state

`tests/test_determinism.py::test_runs_in_processes_with_different_hash_seeds_agree` with its `run` and `digest`.

CLAUDE.md, "Determinism", names this test as the guard for seed-independent state. Its scenario is a bodiless
`Scene` with an ignite and a strike. Its `digest()` hashes the cells, regions, sources and clock, but neither the tick
digest nor any body, item, pilot or line. No other subprocess-under-several-seeds test covers the new tables; bar 4
and the golden run in one process.

Failure scenario: a later change iterates a set of strings in the body code (body keys, region names in
`kindle.target`, item type names). The actor or item rows' order, or which candidate wins, then depends on
`PYTHONHASHSEED`, and every test stays green. The static scan catches only a builtin `hash()` call (plant 5: it went
red, while this test passed with the plant in). Today the code has no such dependence: runs 1 and 3 found none.

Fix, *verified in shape*: give the subprocess test a second scenario, the scripted session `tests._log.session()` run
from `tests._log.start()`, comparing the joined per-tick `TickReport.digest` (sha256/raw-2, which covers members 6, 7
and 9) under seeds 0, 3 and 4. My `det1.py` probe has exactly this shape, and it separated seeds 0 and 3 under
plant 5. I didn't build a plant that uses set iteration to show the proposed test failing without the static scan's
help.

### N1. NIT: the bar-4 session and the v2 golden don't reach replan, slide, pilot expiry, re-rest or a body rollback

`tests/_log.py::session`.

The 40-tick session never blocks a path (no replan and no `path_blocked`). Its held direction never meets a wall. Its
pilot is doused rather than expiring. No item re-rests after a topology change, because the imagined shed and the
strike are away from the items. Some of these are covered elsewhere: `test_bodies.py` has a test for each, plus one
mid-walk checkpoint. But the golden is the only cross-environment comparison, and bar 4 (from construction and from a
checkpoint) runs only this session. My run 3 covers them on this machine: every restore, every rollback retry and four
seeds were equal. Consider folding a blocked path and an expiring pilot into the session at the golden's next
re-record (it is re-recorded on CI anyway).

### N2. NIT: `TickReport`'s docstring still names `sha256/raw-1`

`src/simcore/core/simulation.py::TickReport`: "the tick's digest (§9, ``sha256/raw-1``, 32 bytes)". The scheme is
`tick_digest.SCHEME`, now `sha256/raw-2`. Name the constant instead of the version so the text can't go stale again.

### N3. NIT: restore doesn't check `BodySnapshot.content` against the documents

`src/simcore/core/simulation.py::Simulation.restore` / `_check_documents`.

Given `documents`, restore checks the identity, the material table and the limits against the checkpoint, then adopts
`checkpoint.bodies.content` without comparing it to `build(documents).body`. A checkpoint is an in-memory value with
no file format (O113), so only code that assembles one by hand can make the two disagree: the content digests in
`named` would say one archetype set while the rows' archetype numbers index another. Worth closing when step 9 gives
checkpoints a file form; until then it is a note for that step's trigger.
