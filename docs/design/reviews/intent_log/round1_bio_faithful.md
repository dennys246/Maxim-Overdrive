# Step 6c round 1: Bio-faithful integration

Reviewer: Bio-faithful integration lens, read-only. Diff: `git diff origin/main..HEAD` on `phase1/intent-log` (HEAD
bfe5365). Maxim evidence read at its `origin/main` **a36dc17fc** (fetched 2026-12-07; never checked out), through
`git show` and `git grep`.

## Summary

No BLOCKER. Two SHOULD-FIX: the reserved SEM header slots are typed and compared in a way that contradicts
`sem_stimuli.md` §5's own replay rule, and bar 4's "maxim blocked" fixture misses the routes a replay would most
plausibly reach Maxim by. Four NITs. The `invocation` refusal is faithful to Maxim's G17 and is the right interim.
The log keeps agents' cognition out of the world's inputs. I found no Maxim decision this diff contradicts, so no new
Phase 3 item is due.

## What I checked and found sound

- **Cognition stays out of the world's inputs (boundaries §6.2).** The record kinds are `ignite`, `strike`, `douse`
  and `imagine` (`intents.py::KIND_RANK`). No prompt, thought, `ModulatorResult` or memory write is a record field
  (`intents.py::_FIELDS`). `observed_tick`, `issued_tick` and `invocation` are carried but read by nothing in `src/`
  (grep: no reader outside `intents.py`, apart from a docstring in `protocol/messages.py`). So they can't change world
  state, and the tick digest can't depend on them. Replay steps only `Simulation` (`replay.py::replay`) and holds no
  agent state, which is §6.2's "reproduces the world, never the agents".
- **`invocation` and G17.** Maxim's `DECISIONS.md` (G17, item 9) and `docs/plans/grounding.md` (the G17 row and the
  event-identity contract) say that GL2a ships no event id. The same decisions say that `PhysicalEventId(agent_id,
  session_id, seq)`, its sequencer and its session-id source land together at the post-fence resume stage, and that
  "records written before that stage carry no pid". `git grep PhysicalEventId origin/main -- src` finds nothing, so
  the type is not built. Typing the field `invocation: None` and refusing every non-null value with `not_a_pid` (in
  both `LogRecord.__post_init__` and `read_record`, tested with a uuid, `{"invocation_id": ...}` and `7`) is
  faithful. It refuses stand-ins rather than minting them, which is what G17 asks of Maxim's own records. The refusal
  class (`refusals.py`, stage 1, shape, logged) reads correctly.
- **The root id and Maxim's session id.** O43 and O45 derive `session_id` from the header's root id, the NPC key and
  the segment. G17 forbids a uuid or wall time in the session id, and `PhysicalEventId.__str__` joins its parts with
  `:`. `Opaque(64)` admits only the URL-safe base64 alphabet, so a root id can't hold `:`. A recorded root id is
  reproduced by replay whatever minted it. Who mints it is step 7's job, so I make no finding here.
- **No Maxim imports on the replay path today.** I appended a probe `forbidden` contract to a scratch copy of
  `pyproject.toml`: `simcore.host.replay` and `simcore.host.intent_log` must not reach `maxim` or
  `simcore.adapters.sem`. `lint-imports --config <scratch>` reports it KEPT. `tests/test_replay.py` and
  `tests/test_intent_log.py` pass: 86 tests in 5.1 s.
- **The golden replays exactly on its recording environment.** `replay(..., environment=capture())` on this arm64 Mac
  returns `Replay(ticks=14, first_difference=None, unchecked=(), environment=(), tail=0)`.

## Findings

### BF1 (SHOULD-FIX). The reserved `rows` and `lanes` slots are single digests compared exactly, which contradicts `sem_stimuli.md` §5

**Where:** `src/simcore/host/intent_log.py::SEM_SLOTS` (`rows`, `lanes`, `id_maps` as `Digest()`),
`intent_log.py::WORLD_KEYS` (which includes `"sem"`) and `src/simcore/host/replay.py::replay` (`ours[k] != v` over
the whole world part).

**Defect:** `sem_stimuli.md` §5 states that "replay compares lanes whose key is unchanged, refuses when a changed lane
is one an NPC in the log bound … and reports skipped lanes. Adding a row, or an unbound row's law swap, keeps goldens
green." It also says "adding a row is non-breaking". `boundaries.md` §6.3 lists the slot as "rows by sorted name with
unit, site set and version", which is a structured listing. The build reserves `rows` and `lanes` as one opaque digest
each, and `sem` sits in the world part, so any difference refuses the whole replay. A single digest can't tell which
lane changed or whether an NPC bound it. So the comparison §5 specifies can't be built on these slots without
changing their type. That type change is a header migration, which is the cost O123's reservation was meant to avoid.
The slot as reserved doesn't do the job §5 gives it.

**Failure scenario, verified:** the SEM 5a half fills `sem.rows` for one new, unbound row. I patched
`replay.EMPTY_SEM` in a scratch script so that `rows = digest(["skin_temperature"])`, then replayed
`tests/fixtures/replay/v0/alley.log`. Result: `Refused content_mismatch the replay's inputs are not the log's: sem`.
§5 says this case keeps goldens green. Instead, the first replay golden would be refused, and regenerating it for a
change that touched no physics conflicts with §6.3's "goldens are regenerated only on a recorded content change".

**Fix (unverified):** type `rows` and `lanes` to carry what §5's comparison needs, each lane's key and binding status
(§6.3's "name with unit, site set and version"). Then let `sem` be compared lane by lane rather than as part of the
exact world part. Alternatively, record the ruling that 5a bumps the header and reads absent lanes as none. Either
way, the current text "§5's slots, reserved" over-claims.

### BF2 (SHOULD-FIX). Bar 4's `no_maxim` fixture blocks only imports made during the test body

**Where:** `tests/test_replay.py::no_maxim`, used by `test_bar_4_replay_from_construction_equals_every_tick`,
`test_bar_4_replay_from_a_checkpoint_equals_every_tick` and
`test_the_committed_golden_replays_digest_for_digest_on_its_environment`.

**Defect:** the fixture sets `sys.modules["maxim*"] = None` after collection. A lazy `import maxim` inside a replay
would raise and be caught, so the test can fail. But three realistic routes pass it:

1. **Already-bound references.** Suppose a module that imported Maxim earlier in the session (`simcore.adapters.sem.bridge`,
   imported by any earlier test) is called from replay. It still holds Maxim's classes. Verified:
   `import simcore.adapters.sem.bridge as b`, then I blocked `maxim*` as the fixture does. `import maxim` raised
   `ImportError`, but `b.SensorReading.__module__` was still `maxim.embodiment.sem`.
2. **Module-load imports.** Anything in replay's import graph that imports Maxim at module scope did so at
   collection, before the fixture ran.
3. **The bridge's own fallback.** `bridge.py` (lines 36–41) catches `ImportError` and swaps in `_compat`, so a replay
   that lazily imported the bridge with Maxim blocked degrades silently instead of failing.

The static contract `maxim-through-adapters` doesn't close these routes: it protects `maxim` from direct importers
only, and the layer contract allows `simcore.host` to import `simcore.adapters.sem`. So "replay calls nothing live
… tested by replaying with `maxim` blocked" (§6.2) is held only against the one route least likely to occur.

**Failure scenario:** step 7 or the SEM 5a half has replay rebuild frames through `bridge.to_readings`, say to check
a lane. The suite runs `test_sem_*` first, or any test that imports the bridge. Bar 4 stays green while replay runs
Maxim's types. Or replay runs `_compat`'s mirror instead, and nobody learns that replay is now coupled to the
membrane.

**Fix (partly verified):** add a `forbidden` import contract from `simcore.host.replay` and `simcore.host.intent_log`
to `maxim` and `simcore.adapters.sem`, with indirect imports checked. I verified it is KEPT today. I did not verify
that it catches a planted import, because the worktree is read-only to me. Optionally, also run replay in a fresh
interpreter at one of `tests/test_isolation.py::ALLOWED_SPAWNS`'s sites and assert that no `maxim*` or
`simcore.adapters.sem*` module appears in `sys.modules` (unverified).

### BF3 (NIT). `observed_tick` defaults to a guessed value that the log then records as if it were measured

**Where:** `src/simcore/core/intents.py::LogRecord.__post_init__` (`observed = apply - 1` when `None`).

**Defect:** §6.2 refuses a stand-in for `invocation` so the log never states what it doesn't know. `observed_tick`
does the opposite. A record built without timing gets `apply_tick - 1` written into the log as a concrete integer,
indistinguishable from a measured one. That's true of submit-and-step, but it's false for a thinking NPC whose
intent comes from a thought started many ticks earlier. Tier-2 reruns and §5's "a frame precedes its intent" reason
from this field.

**Failure scenario:** the first host that records agent intents (the SEM 5a half's port, or step 7) doesn't pass
`observed_tick`. Its logs then claim a one-tick perception latency for every LLM-paced intent, and a rerun can't tell.

**Trigger:** the first recorder caller that carries agent intents. At that point, make the tick a required keyword
for that path (see CLAUDE.md, "Push invariants into types"). The author flagged the defaults, and no shipped caller
records today, so I rate this a NIT.

### BF4 (NIT). Which receipt version `receipt_version` means is ambiguous

**Where:** `intent_log.py::SEM_SLOTS.receipt_version`.

**Defect:** `sem_stimuli.md` §5 uses two receipt versions: the bound lane is keyed by the "receipt-vocabulary
version", and the version rules list "receipt" as a format with its own version. `boundaries.md` §6.3 says "the
BoundFrame and receipt versions". The slot holds one integer and names neither. The header also has two unrelated
`vocabulary` keys: the top-level record vocabulary (an integer) and `sem.vocabulary` (a digest).

**Failure scenario:** 5a fills the slot with the receipt format's version. A change to the receipt vocabulary then
changes bound lane keys while the header slot stays the same.

**Trigger:** the SEM 5a half.

### BF5 (NIT). Checklist "Step 5a" still lists the header slots as wholly undone

**Where:** `docs/plans/checklists.md`, line 217 ("header slots (schema, `BoundFrame` and receipt versions, … DP3-N3,
DP-F-S3)").

**Defect:** 6c reserved these slots, and the brief asks that "Step 5a" be updated as state. The diff touches lines
121, 139, 194, 207 and 293 but not this item.

**Failure scenario:** the session that runs the SEM 5a half rebuilds or re-reserves slots that already exist.

### BF6 (NIT). Lesson 54 is reserved and unused

**Where:** `docs/lessons/` (no file numbered 54) and `docs/plans/next_steps/6c_intent_log.md` ("Reserved ids").

**Defect:** whether 6c taught a lesson is the author's call. One candidate is BF2: blocking `maxim` after import
doesn't prove a world path never touches the agent library, because bound references and the membrane's ImportError
fallback get past the block. That is a lesson about putting Maxim into a game. If the author decides on no lesson,
the hand-off should say so, so the id doesn't silently lapse.

## Statuses of the SEM fold rows the brief gives this lens

- **DP3-N3** (the event byte budget as a header constant, refused at start unless below the socket buffer): the
  slot is reserved and typed (`_SEM_CONSTANTS.event_byte_budget`, `Whole(1, 2**31-1)`, null today). The value and
  the start-time refusal are not built. Status: **deferred**. Reason: no event lane exists yet. Trigger: the SEM 5a
  half.
- **DP-F-S3** (above the maximum emitter count no value changes; the count is logged and the counters read it): the
  slot is reserved (`_SEM_CONSTANTS.max_emitters`). The behaviour is not built. Status: **deferred**. Trigger: the
  SEM 5a half.

## Pushback and Phase 3

I searched Maxim `origin/main` a36dc17fc for `PhysicalEventId`, `event_id` (in `src/`) and the G15 and G17 rows. The
only `src` hits are unrelated `event_id` strings (`advisor/_session.py`, `bridges/pain_bridge.py`). Overdrive's
existing items already cover the dependencies: OD-A18 (the pid depends on G17), OD-A7 (ids outside the fence), and
the world-clock draft's D-WC1 ("G17 stands"). Nothing in this diff contradicts a Maxim decision, so no new item is
needed.

Outside my lens, for the Determinism reader: `test_the_committed_golden_replays_digest_for_digest_on_its_environment`
asserts nothing about digests whenever any environment entry differs. That covers CI's Linux runners and the 3.14
lockfile.
