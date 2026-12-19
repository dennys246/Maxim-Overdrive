# Determinism delta review: step 5b PR (2), the fold

Reader: Determinism and replay lens, delta round. Tree: `tree/` at f4cb1514; fold diff `fold.diff`
(f55bfbbc..89e3f7b8 and 08ca758f..f4cb1514). First-round report: `pr2_state/determinism.md`.

## What I read

The fold's `src/` changes in full: `body/motion.py` (`_rest` re-resting bodies), `body/world.py` (`busy`,
`Navigation.tally`), `body/stage2.py` (`lifecycle`, `acting`, `join`'s `body_key` check, `drop`), `body/held.py`
(`kindle`'s `pilot_live` per region, `douse`'s cause), `body/digest_rows.py` (`failed` in member 7), `body/store.py`,
`body/paths.py` (`check_placements`, the tally), `walk.py` (`WalkTally`, `blocked_at`, the vectorised build,
`PRUNE_AHEAD` in `NAVIGATION`), `simulation.py` (construction's placement check, the planning delta), `work.py`,
`host/recorder.py::_line`, `lines.py`, `refusals.py`. Tests: `test_determinism.py` (the new bodies scenario),
`test_intent_log.py` (the S1 test), `test_bodies_guards.py`'s digest-row tests, `tests/_log.py`, the re-recorded
`v2/alley.log` and header fixture. `fold.md`, O224, `checklists.md` step 5b and step 9.

## What I ran

All in my copy (`<scratchpad>/review-pr2-delta/determinism-copy`, `PYTHONPATH` set to it,
`PYTHONDONTWRITEBYTECODE=1`; `import simcore` printed the copy's path; after every plant the file was restored and
`diff -rq` against `tree/src` and `tree/tests` came back empty).

1. **Scripted session, hash seeds.** `det1.py digests` under `PYTHONHASHSEED` 0, 3, 4, 12345: log text and per-tick
   digest chain identical (log `d90f52c7…`, digests `bdace60b…`).
2. **Scripted session, restore from every tick 1–40** and replay of the recorded log: 0 mismatches in digest, work
   counters (now including `planning`) and the published bodies part; replay `exact`.
3. **A new 90-tick schedule (`det5.py`)** that reaches what the fold added, each traced tick by tick to confirm it
   happened: two bodies walking at once (ticks 3–7); `agent_failed` halting body 2 mid-walk (tick 8, motion 0,
   path_state 0), its `move` refused `agent_down` (tick 9), `agent_ready` (12) and a new `move_to` (13); a kindle
   pilot expiring; a held direction sliding; an imagined blockade (replan for body 1, `path_blocked` for body 2);
   a drop and a crate strike (item re-rests 1000 → 200 → 0); a floor strike under body 1 at tick 70 that drops the
   body from z 400 to z 0 in the strike's tick (O224 R10), then an `unreachable` `move_to` from the crater.
   - seeds 0, 3, 4, 999: identical digest chains (`d8d034fd…`);
   - restore from every tick 1–90: 0 mismatches (digest, work, outcomes, bodies part);
   - rollback at every tick (`Physics.run_tick`, which runs on every running tick after stage 2 and the motion
     step, raises once; the tick is retried): every running tick's retry equals the uninterrupted run in digest,
     work (the planning delta included), outcomes and frame. The 21 quiet ticks never reach the plant.
4. **The golden against this Mac.** Recording the session here gives the committed `v2/alley.log`'s 22 record lines
   byte for byte, the same 40 tick lines' ticks and statuses, and 39 of 40 digests equal; only tick 3 (the strike)
   differs, the known cross-machine gap. The header differs only in `environment`. I can't check the author's
   "twice, byte-identical" Linux recording.
5. **Plants** (each restored):
   - S1: drop `or encode_line(record_document(back)) != line` from `recorder._line`: both cases of
     `test_a_join_whose_line_its_reader_would_not_write_again_is_refused_before_anything_is_logged` go red (2
     failed). Without the plant, my first-round probe `det4.py` is refused at the recorder for both stores.
   - S2, the author's plant as the test's docstring states it (iterate the live bodies through a set of their
     `body_key`s in `motion.step`): the new `[bodies-0.2]` case **stays green** (3 passed); the scripted session's
     chain is identical under seeds 0, 3, 4, and so is `det5.py`'s, with two bodies walking at once, under seeds
     0–4. See S-1 below.
   - S2, my first-round plant 5 (`appearance_version = 1 + (hash(body_key) & 1)` in `stage2.join`):
     `test_runs_in_processes_with_different_hash_seeds_agree[bodies-0.2]` goes red; the cells cases stay green. So
     the new case can fail.
   - `Body.failed` dropped from `digest_rows._actor`: `test_bodies_guards.py::test_every_body_field_reaches_its_digest_row[failed]`
     goes red.
6. `pytest` on `test_determinism`, `test_bodies`, `test_bodies_guards`, `test_checkpoint`, `test_tick_digest`,
   `test_replay`, `test_walk`, `test_intent_log`, `test_walk_perf`: 491 passed, 1 xfailed under `PYTHONHASHSEED` 0
   and again under 4242.

## Targets checked, with no finding

- **`Body.failed`** is in member 7's row, carried by the snapshot (a `Body` field), written only through the draft
  (`stage2.lifecycle`), so a raising tick rolls it back (run 3, ticks 8 and 12). The lifecycle lines that set it are
  logged records, so replay reproduces it; no host producer exists yet.
- **Re-rest.** `_rest`'s early return and `busy` are the same condition (`(bodies or resting items) and
  rested_version != topology_version`), so a quiet tick and a running one leave the same state, and a restored run
  skips exactly the live run's quiet ticks (run 3 restores across tick 70). Bodies re-rest in `sorted` order;
  `rested_version` was already in member 9's trailer.
- **The planning meter.** `WorkCounters` aren't digested. `planning` is a per-tick delta of a cumulative tally read
  before and after the tick, so the tally's survival through a rollback and its reset on restore don't show; the
  state-dependent counts (plans, A\* nodes, pruned segments) matched in every restore and rollback retry;
  `grid_builds`, which depends on the cache, is kept out of them, as its docstring says.
- **Order.** `douse` iterates `sorted(t.pilots.live)` (a list, so ending pilots in the loop is safe); `kindle`'s
  per-region check is an `any`; `join`'s `body_key` check is an `any`; no new set iteration.
- **Formats.** `prune_ahead` joins `NAVIGATION`, so the header's navigation digest moves and an old log is refused
  before any tick; `agent_down` is appended at the end of `RefusalCode` and `CLASSES`.
- **The recorder's new check** is the reader's own one-line rule (`encode_line(record_document(back)) == line`), so it
  refuses no line the reader would accept.

## Status of the first round's findings

| Finding | Author's claim | Status (reviewer) | Evidence |
|---|---|---|---|
| S1 recorder logs a join its reader refuses | fixed | **fixed** | `recorder._line` re-encodes; test in `test_intent_log.py`; plant red (2 cases); `det4.py` refused at the recorder before logging or stepping. |
| S2 hash-seed guard runs no 5b state | fixed | **fixed**, with a false proof | The `[bodies-0.2]` case runs the scripted session under seeds 0, 3, 4 and can fail (plant 5 red). The plant its docstring records doesn't go red: new finding S-1. |
| N1 bar 4 and the golden don't reach replan, slide, expiry, re-rest, rollback | deferred to PR (3)'s re-record | **deferred** (NIT, the author's call) | Trigger real: PR (3) re-records `v2/`. But this fold re-recorded the golden without the additions, and the deferral is written only in `fold.md`, not in step 5b's PR (3) item in `checklists.md`, so PR (3)'s author won't see it. My `det5.py` covers these paths on this Mac. |
| N2 `TickReport` names raw-1 | fixed | **fixed** | Says `sha256/raw-2`. It still names the version, not `tick_digest.SCHEME`, so it can go stale again; fine for a NIT. |
| N3 restore doesn't check body content | deferred to step 9 | **deferred** (NIT) | The trigger (step 9 gives checkpoints a file form) is real, but step 9's checklist (`checklists.md` "Step 9, save v0") doesn't list it; it lives only in `fold.md`. |

## New findings

BLOCKER 0, SHOULD-FIX 1, NIT 1.

### S-1. SHOULD-FIX: the hash-seed test records a plant proof that doesn't hold

`tests/test_determinism.py::test_runs_in_processes_with_different_hash_seeds_agree` (docstring), and the fold commit's
"each guard proven by a plant that went red".

The docstring says: "Plant (bodies): iterate the live bodies through a set of their keys in `motion.step`, and a
seed disagrees (red)." I applied exactly that (`keyed = {b.body_key: a ...}; for key in {*keyed}: ...`) and the
`[bodies-0.2]` case passed. It can't go red. In the scripted session only actor 1 ever moves (actor 2's agent fails
in its join tick), and even with two bodies walking at once (my `det5.py`, seeds 0–4) the digest chain doesn't move.
Bodies don't block each other, so the order of `motion.step`'s loop changes only the order of the tick's events, and
events aren't in any digest member. They go to the published bodies part, which this test doesn't compare. The test
itself is a real guard: a seed-dependent value in state turns it red (plant 5). But the proof it records is false. A
reader who trusts it will believe ordering among bodies is guarded, and nothing in this test guards it. Charter rule:
prove a guard by breaking what it guards and say so truthfully (B10).

Failure scenario: a later change makes event order, or which of two bodies' events wins, depend on a set's order
(say a `set` of arrivals in `motion.step`). NPC stimuli then differ between processes. The test stays green while
its docstring says this exact case is red.

Fix, *verified* for the first half: record a plant that does go red here. `appearance_version = 1 +
(hash(line.body_key) & 1)` in `stage2.join` turned `[bodies-0.2]` red in my copy. Also state plainly that event
order isn't covered by this test's digest. If seed-independence of the published events matters (they're stimuli),
extend `seeded("bodies", …)` to hash each tick's published `frames.latest.bodies` part too, with a schedule where two
bodies act in one tick (*unverified*). That second half is a scope call for the author.

### N-1. NIT: two NIT deferrals are recorded only in the fold table

`docs/plans/checklists.md`, step 5b (PR (3)'s golden re-record) and "Step 9, save v0".

Det N1's trigger ("the golden's next re-record, PR (3)") and Det N3's ("step 9's checkpoint file form") are real
steps, but neither checklist names them, so whoever builds those steps will only find them by reading this review's
`fold.md`. One bullet in each would make the deferrals findable. NITs are the author's call.
