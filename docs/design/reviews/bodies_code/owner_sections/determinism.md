# Determinism and replay lens: owner sections for step 5b (05c434f, O201)

Read: `git diff origin/main...05c434f`; boundaries §6.1–6.4; sim_core §9, §12, §14; sem_stimuli §4.5; npcs_and_sem §6.6;
the 5b brief; `src/simcore/core/intents.py`, `tick_digest.py`, `host/recorder.py`, `host/intent_log.py::TickRule`;
`tests/fixtures/replay/v0`, `v1`. One probe was run (D1). Nothing in the worktree was edited.

**Short answers.** The PR 2–3 window can't produce a wrong logged replay only if the v1 log really refuses the new
kinds. The code doesn't guarantee that today (D1). The window does produce determinism tests that can't fail for
bodies (D2), and a checkpoint that silently drops state (D3). No golden is recorded inside the window. The risk of a
golden that can't be reproduced sits between PR 3 and PR 4 (D5). R2's ranks give a total order only if each actor
has at most one lifecycle line of each kind per tick, and nothing states that yet (D6).

## D1 BLOCKER: O201::R3 "said plainly" (and sim_core §14): "the v1 log refuses the new kinds" isn't enforced

The log's reader takes its kind set from core's rank table: `intents.read_record` refuses a kind only when
`kind not in KIND_RANK`. `Recorder._line` calls the same reader. `KIND_RANK`'s own comment says a kind joins it "with
its payload type", and PR 2 makes `join`, `leave`, `kindle`, moves, grab and drop "core records". Once PR 2 adds those
kinds to `KIND_RANK`, the v1 log stops refusing them, though its header still says `vocabulary: 0`.

- Verified: I ran `read_record` on a `join` line. On main it gives `Refused unknown_kind`. With `join` patched into
  `KIND_RANK` it raises a bare `KeyError: 'join'` from `_PARAMS[kind]`, so the log gate crashes on untrusted input
  instead of refusing it.
- Failure scenario 1: PR 2 adds `_PARAMS` entries as well (the natural next edit). A recorded session can then carry
  joins and moves in a v1 log labelled vocabulary 0. It replays "bit-identically" every tick because body state is
  not a digest member, so a diverged body goes undetected.
- Failure scenario 2: PR 3's v1→v2 migration assumes v1 holds no body kinds, so it misreads a log like the one above.

Fix (unverified): R3 should say that through PR 2 the log's readable and writable kinds are vocabulary 0's, held as a
set per vocabulary version, separate from `KIND_RANK`. PR 2 should carry tests that a v1 line of each new kind is
refused `unknown_kind` by the reader and by `Recorder.step`, proven by adding the kind to the rank table and watching
the test go red.

## D2 SHOULD-FIX: O201::R3 (2): PR 2's determinism tests can't fail for bodies

PR 2 ships motion, walk grids and A\*, postures and gaze, but members 7–9 are in neither raw-1 nor the checkpoint.
`test_determinism`'s rerun and hash-seed tests, and every replay test, compare tick digests. Any body scenario they
run in PR 2 passes whatever the bodies do.

- Failure scenario: A\* breaks ties by iterating a `set` of nodes. Paths then differ between `PYTHONHASHSEED`s. Every
  PR 2 test stays green, and the defect first shows as an unexplained v2 golden mismatch in PR 3.

Fix (unverified): PR 2's determinism tests compare the actor, motion, item and pilot state directly across reruns and
across hash-seed processes, for example with a test-only hash over the stores. Prove it with that plant. PR 3 then
removes the helper as one of its marked sites.

## D3 SHOULD-FIX: O201::R3 "said plainly" / sim_core §9 "A checkpoint": the window should refuse, not omit

"Marks each site as a scheduled band-aid" doesn't say what the site does. If `Simulation.checkpoint()` simply leaves
bodies out:

- `restore` recomputes the member digests, finds them equal (bodies aren't members), and adopts a world with no
  bodies. That is silent loss of state.
- The host's actor-id counter is seeded from `last_actor_id`, which isn't checkpointed in PR 2. It restarts at 1, so
  ids are reused inside one lineage (boundaries §6.2 forbids that).

Fix (unverified): through PR 2, `checkpoint()` refuses while any body, item or pilot exists, under a
`TEMPORARY(phase1/...)` marker that PR 3 removes, with a test for the refusal.

## D4 SHOULD-FIX: O201::R3 "said plainly" leaves pilots out of the gap

PR 2's `kindle` writes pilots (boundaries §6.4's new row). In raw-1, `pilots` is a placeholder:
`tick_digest.py` refreshes it as `()`, "none yet". `PER_TICK = ("records", "pilots")` also keeps pilots out of
checkpoints. Yet a pilot lives until its `end_tick` (tile §2.2), and sim_core §9 says a checkpoint holds member 6.

- Failure scenario: a kindle at tick T leaves a live pilot. A checkpoint at T+1 restores without it. Its deposit
  after T+1 differs from the live run, and the restore check passes because pilots hash as empty.

Fix (unverified): name pilots in "said plainly" and in D3's refusal. PR 3 removes `pilots` from `PER_TICK` and fills
member 6.

## D5 SHOULD-FIX: O201::R3 (3)/(4): "digest raw-2 with members reserved", then "filling those members"

Bodies and items exist from PR 2, so members 7 (the actor table, motion, `last_actor_id`) and 9 (items,
`next_item_id`) have content at PR 3. If PR 3 reserves them empty and PR 4 fills them, the bytes behind raw-2 change
with no scheme or header change.

- Failure scenario: a log recorded on a PR 3 build replays on a PR 4 build. Instead of being refused by name, it is
  reported as diverging at the first tick with a body. The `v2/` golden recorded in PR 3 has to be re-recorded.

Member 8 is safe: its fields are registry fields, so the header's `registry` digest refuses an old log loudly.

Fix (unverified): R3 should say PR 3 fills members 6, 7 and 9, and only member 8's fields arrive in PR 4. Separately,
and only a NIT: PR 4's new laws change the header's law tuple, so `v2/` is recorded twice on CI's image anyway.
Consider recording it in PR 4, or accept the re-record as a break named in PR 4's commit.

## D6 SHOULD-FIX: boundaries.md::§6.2 "join and leave lines … lifecycle lines alike": the order is total only if lines are unique

The "never tie" argument for joins and leaves rests on each id joining and leaving once. Lifecycle lines have no such
argument: two `agent_failed`, or two `agent_ready`, for one actor in one tick get equal keys.

- `TickRule.check` refuses `record.key <= previous.key`. A duplicate therefore makes `Recorder.step` refuse the whole
  tick's batch.
- Failure scenario: within one park the host sees both a refused frame and a dead worker, and logs `agent_failed` for
  each. The world can't step. That is a liveness failure, not a wrong replay.
- The edit grafts "lifecycle lines alike" onto the sentence that ends "never tie", which reads as a guarantee nothing
  gives.

There is also an ordering gap: with `leave` at rank 1 and `agent_ready` at rank 2, a tick holding `join`, `leave` and
`agent_ready` for one actor applies ready after leave. Nothing says what an `agent_ready` (or `agent_failed`) means
for an actor that has left or was never admitted.

Fix (unverified): state "at most one line of each lifecycle kind per actor per tick; the host refuses a second". Also
state that a lifecycle line for an absent actor is a refused record with its code. Test both. The owner could
instead rank lifecycle lines before `leave`, which is a ruling to ask for, not mine.

## D7 SHOULD-FIX: O201::R2 / sim_core.md::§9 member 5: do lifecycle lines reach `Simulation.step`?

Member 5 lists "join and leave lines among them", but not lifecycle lines. `Recorder.step` logs exactly the batch it
steps, so a lifecycle line can only be logged by being stepped. It then enters member 5 with an index, a refusal
number and zero effects, and it shifts the indices of the intents after it. sem_stimuli §4.5 gives lifecycle lines no
world effect, and nothing says how the step treats them.

- Failure scenario: PR 3's host logs `agent_ready` outside the step batch, or replay passes host records to the step
  while the live host didn't. Member 5 then differs on every tick with a lifecycle line, and replay fails at the first
  NPC's readiness.

Fix (unverified): one clause, in §6.2 or member 5: lifecycle lines are records the step receives as no-ops and counts
in member 5 (or the opposite), with a replay test over a tick with join, `agent_ready`, intents and leave.

## D8 NIT: checklists.md::Step 5b (line about 319) contradicts R2

The line "the `agent_ready` and `agent_failed` record kinds …, keyed on `body_key`" contradicts R2, which keys them on
`actor_id` and has them carry `body_key`. The commit didn't touch the line, so PR 3's author meets two keys.

## Checked and fine

- R2's ranks (2, 3) fit between `leave` (1) and `time` (10). They clash with no other rank and keep `apply_us` and
  `seq` at 0, so the key stays integer-only.
- `agent_failed(build)` on a refused join carries the id the join consumed. The counter isn't touched by lifecycle
  lines.
- No golden is recorded or moved inside the window, because the window logs only vocabulary-0 kinds. The `v1/`
  alley log holds ignite, douse, strike and imagine only, and `kindle` is its own module.
