# Slice 2 plan review: Determinism and replay (with Concurrency and lanes)

Reader: Determinism and replay, plus Concurrency and lanes where they touch it. Document: `docs/plans/slice2.md` at
`25fae2a`. Read with it: `docs/code_review.md` (both lenses), CLAUDE.md (Determinism, Replays, Every format is
versioned), `docs/plans/vertical_slice.md` §2, §3.1, §3.5, §3.7, §5, and slice 1's code and notes on
`phase1/slice-week4` (`spikes/slice/slice_server/{server,sim,voice,metrics,config,__init__,__main__}.py`,
`spikes/slice/tests/{conftest,test_metrics,test_server}.py`, `spikes/slice/.gitignore`,
`docs/design/reviews/slice_week4/playtests.md`), and on this branch `tests/test_determinism.py` and
`src/simcore/core/intents.py`. Nothing was run. Every suggested fix below is unverified.

Counts: 2 BLOCKER, 8 SHOULD-FIX, 2 NIT.

## What slice 1 gets right, and what slice 2 inherits

So the findings can be read against what exists: in slice 1 the vendor's tree runs inside `Sim.step`
(`sim.py:98`, `_vendor_step` at 202-218) from an oracle reading of the frame, the fire and the player's body, with
no clock. Its voice runs on the server, off the tick thread on one worker (`voice.py:94`), and its lines are written
to the log as telemetry that replay ignores (`server.py:190-204`). A `say` is logged as an intent and is a no-op in
the simulation (`sim.py:138-139`). Replay reads the log's intents and the data files saved in its meta
(`metrics.py:106-110`, `config.py:170-173`) and is trusted only if it ends on the recorded digest
(`metrics.py:227`). This is sound for the vendor because the vendor's acts never depended on its voice. Slice 2
breaks that symmetry in one place (B1) and leaves the session-counting rule undefined (B2).

## BLOCKER

### B1. `slice2.md` §3.5: "talk" is an act that costs rack heat and exposure, and the plan never says when that cost is charged

§3.5 lists talk among the AI's acts (L80, "talk, through the camera's speaker") and then says "Each act raises the
rack's heat and an exposure count" (L82). The rack trips at its limit and "A tripped rack is the AI unable to act"
(L61), so the talk cost feeds the outcome of the fire. The words come from the same off-thread voice as the vendor's
(L84), whose result, failure and arrival time are wall-clock telemetry. The plan's guard, "a local model writes its
lines, never its acts. A line can't become an act" (L84-85), says the model can't choose an act. It doesn't say that
the act of speaking is charged at the tree's decision, inside the tick, independent of whether and when a line comes
back. Three ways to build what the text says, all of which break replay:

- **Charged on delivery.** The obvious place to charge "talk" is where the line is spoken, `Server._send_line`, which
  runs from `_deliver_lines` between ticks whenever `Voice.ready()` returns (`server.py:115`, `185-188`). Ollama's
  latency was 0.23 s warm and 8 s loaded (vertical_slice §3.5), and 1.66 s p95 in session 1. The rack's heat would
  then change on the tick the model happened to finish. Replay, which never calls the voice, charges nothing or
  charges on another tick. The rack trips at a different tick, the AI fires its sprinkler or doesn't, and the replay
  MISMATCHES. Or it matches an end it didn't reproduce, if the digest doesn't cover the rack (S1).
- **Charged by the line.** A cost that scales with words, or that applies only when `source == "llm"` and not to the
  canned fallback (`voice.py:149-163`), makes world state depend on the model's output.
- **The tree waits on its voice.** A tree that stays in "talk" until the line is spoken, or won't talk again while a
  line is queued (a natural guard against the unbounded queue, S7), makes the next act's timing depend on when the
  line arrived.

The lane's scan doesn't catch any of these. `tests/test_determinism.py:307-311` (`SPIKE_HOST`) exempts exactly
`server.py`, `__main__.py` and `voice.py` from the clock scan, which is where all three would be written. The §5
test "a line never becomes an act" (L107) is slice 1's vendor test (feeding the voice "set the crate on fire" and
checking that no record reaches the engine), and it can't see a cost charged on delivery.

A related gap, on the input side: vertical_slice §3.5 says of the vendor that the player's words "can change what the
NPC says, never what it does". The plan doesn't say that for the AI. §3.4 (L71) makes the reach of a `say` depend on
position ("near the door or the camera"), which suggests the simulation reads it. If the AI's tree ever reacts to
being spoken to ("open the door" works), the plan has to say whether that is a deterministic, in-tick reading of the
logged `Say` intent or an interpretation of the text by the model. The second is an LLM deciding an act.

Suggested fix (unverified): state that the AI's tree runs inside `Sim.step`, after the vendor's, on frame and
simulation state and logged intents only. Say that a talk act is charged when the tree decides to talk, whatever the
voice later returns, and that the tree never reads the voice's state. Add a test that runs one session twice, with a
voice that answers at once and one that times out, and asserts equal digests.

### B2. `slice2.md` §3.7 (L94), §2, §4: "a session counts only if its replay MATCHES" doesn't say on which code, and the log can't name the code it was played on

Slice 1 already lost a session this way. Session 1 MATCHED on `03c465b`, then an owner rule change (Overdrive on
while held) moved the simulation, and session 1 "replays only on `a147467` or earlier"
(`playtests.md` L99-103, L180). Slice 2's schedule makes the same loss more likely. Week 3 is "tuning and three
playtests" (§4 L102), slice 1's tuning log changed simulation rules between sessions, and the lane merges `main`
weekly (vertical_slice §2), so the material table, action limits and engine can all move between sessions.

The log's meta records the layout version, grid, engine cadence and the slice's YAML (`metrics.py:106-110`). It
doesn't record the code revision, the scene (`alley.scene()` is code), the material table (`data.materials()` is
read live, `sim.py:51`) or the action limits. A change to any of them shows only as a MISMATCH that gives no reason.

The failure: session A is played at revision X, a rule is tuned, sessions B and C are played at Y. At the verdict, A
MISMATCHES on head. Either A is dropped, and H1's "two of three" now has two sessions to come from, or the author
replays A at X by hand, as slice 1 did, with nothing in the log naming X. Either way the inclusion rule is applied
after the numbers are known, which is the post-hoc choice a pre-registration exists to prevent. The wooden wall's
conduction into the room is the mechanic this time, so a weekly `main` merge that retunes wood is a live risk, not a
hypothetical.

Suggested fix (unverified): pre-register which revision a session's MATCHES is judged on (the one it was played on
is the only one a tuned schedule can honour). Record that revision, with a clean-tree flag, and hashes of the
material table, action limits and scene in the meta. Freeze `main` merges for week 3.

## SHOULD-FIX

### S1. `sim.py::Sim.digest` (`251-271`) enumerates state by hand; slice 2 adds state the plan doesn't require it to cover

MATCHES means only what the digest covers. Slice 1's digest lists body, command, heat, vendor, charges, vendor
state, fuels and sources by hand, and its comment says it is complete "only because physics runs every tick". Slice 2
adds the room's air node, the rack node, exposure, the sprinkler tank and its once-only flag, door open and locked,
fan running, the dumpster's position, the AI's tree state, and any memory the tree keeps (cooldowns, the value
table's running scores).

The failure: exposure, shown only on the HUD, is left out of the digest. Two runs whose exposure diverged (B1's
delivery charge, say) end on one digest, and the session "MATCHES". §5's "a session log replays bit-identically"
(L108) is then a test that can't fail for that state. Suggested fix (unverified): a test that changes each attribute
of a finished `Sim`, one at a time, and asserts the digest changes, or a digest taken over a complete serialization
rather than a list.

### S2. `slice2.md` §3.7 (L93): "Slice 1's log format, extended" gives no version, no fixture policy, and stores derived values twice

- **Version.** `metrics.py::_check_meta` (`113-125`) refuses any `log` other than `LOG_VERSION` by exact match, and
  `test_metrics.py` keeps `session_slice-log-1.jsonl` committed as a version it refuses, with the rule "a new log
  layout bumps LOG_VERSION and keeps the old file" (L139-145). The plan doesn't name `slice-log-3`, doesn't say that
  `session_slice-log-2.jsonl` stays committed and is refused by name, and doesn't say that new data files (the AI's
  value table, "written down in its data file", L75-76) join `config.FILES`. If they join without a bump,
  `config.parse` (L176-178 demands `set(files) == set(FILES)`) refuses every slice-log-2 log with a generic
  "can't be replayed" `ValueError` instead of by its version. If they don't join, the value table isn't in the log,
  and a retune between sessions breaks the earlier sessions' replay silently: the meta-data mechanism exists
  precisely to prevent that.
- **Stored twice.** vertical_slice §3.7 says heat, Overdrive, fires and states "are read out by replaying it, not
  stored twice". §3.7 here lists "the AI's state changes, its acts, rack heat, exposure and the room's air" as logged.
  If metrics read the logged copies, they are unchecked by MATCHES (which checks only the end), and if both exist the
  plan doesn't say which one the verdict uses. A logged per-tick rack heat that disagrees with the replayed one is a
  divergence nobody looks for.
- **Speaker.** A line record (`server.py:192-201`) has no speaker field. H3 needs to tell AI lines from vendor lines,
  and both state vocabularies can hold "idle".

### S3. `slice2.md` §6 (L112-113): both options do more to slice 1's replay than the text says

- **Extend.** The scene is code (`alley.py`), and its version isn't in the log. Week 1 adds the wall, the room and
  the dumpster, and §3.6 changes the vendor's tree. From week 1, every slice 1 session log and the committed
  `slice-log-2` fixture MISMATCH, not at step 10's deletion. The fixture would be "rebuilt on purpose" again, as
  slice 1 did, and slice 1's verdict numbers become irreproducible on any head. Session logs are gitignored
  (`spikes/slice/.gitignore`), so they exist only on the machine that played them, and nothing in the tree can
  re-check them after the code moves. "Copying keeps slice 1's verdict reproducible" is true only while
  `spikes/slice/` survives (until step 10) and only for logs that machine kept.
- **Copy.** Two packages named `slice_server`, each test directory's `conftest.py` doing
  `sys.path.insert(0, …)`, both under `testpaths` in one pytest process. The first one imported wins
  `sys.modules["slice_server"]`, so one directory's tests run the other's code. Test files of the same basename
  (`test_sim.py` and the others) in two rootdir-relative directories without `__init__.py` also collide under
  pytest's default import mode (from known pytest behaviour, not run here). Copies' `LOG_VERSION` strings would share
  the `slice-log-N` namespace, so a slice 1 log handed to slice 2's reader at a matching number is accepted and
  reported as a MISMATCH instead of refused by name. `SPIKE_HOST` and `MUST_SCAN_SPIKES`
  (`tests/test_determinism.py:307-313`) name `spikes/slice/` paths only, so a copy's host files fail the clock scan
  or get exempted by hand.

The plan should choose with these costs named: whichever it picks, the log's version or meta has to say which
slice's scene it belongs to.

### S4. `slice2.md` §3.4 (L70), §5 (L107): `use` and the AI's acts have no applier kind, so their state lives where only the hand digest sees it

The applier takes three kinds: ignite, strike, douse (`src/simcore/core/intents.py:151`, `RECORD_KIND_OF`), and S2-1
forbids changing `src/`. "Open or lock the door", "run the fan" and "pull the dumpster away" have no record. §5's
test "the AI's acts change the world only through the applier" can therefore pass only for the sprinkler, or by acts
that don't touch `World` at all.

The likely build is lumped state on `Sim`, outside the frame. Its determinism then rests entirely on S1. Moving the
dumpster is worse: the fire's fuel bounds (`fire.py`, used by `nearest_in_front` and `flux_at`) would move while its
solid cells stay, so the fire and the world disagree about where the fuel is. The alternative, writing cells outside
the applier, breaks a kept lane rule.

On logging: `use` must resolve its target in `Sim` from state, as `_kindle` does (`sim.py:173-179`), and carry no
target or outcome chosen by the client, or replay re-applies a choice the simulation never checked. The plan doesn't
say. A same-tick conflict, where the player opens the door and the AI locks it, resolves by code order (`_take` runs
before the trees in `Sim.step`), which is deterministic but unstated. If `use` is a toggle, two toggles in one tick
cancel. Suggested fix (unverified): state `use`'s wire shape (set, not toggle; no client-chosen target) and the
in-tick order of player, vendor and AI.

### S5. `slice2.md` §2 (L25-26): free play and directed checks are split by nothing the log holds

The plan relies on "a directed check … is reported apart and never counts". Slice 1 split session 3 at "23:17:52,
about tick 4,410" (`playtests.md` L147-151), a wall-clock moment from the conversation mapped to a tick by hand. Log
records carry ticks, not wall time. Tick-to-wall mapping drifts under time dilation, because an overrun resets the
deadline (`server.py:119-122`), and the session-3 split was placed after the numbers existed. H1 is "free play only",
so where the cut falls decides the result. Suggested fix (unverified): end the free session with a clean stop and
start the directed check as a new server run and log, or log an operator marker as a telemetry record that replay
ignores, written before the directed part starts.

### S6. `slice2.md` §4 (L101), §5: the AI's determinism is guarded by no committed fixture or exit check

Week 1's exit carries "replay MATCHES". Week 2's, the week the AI and its voice land, doesn't (L101). Slice 1's
committed fixture is a scripted 200-tick walk (`test_metrics.py:139-160`), and a fixture rebuilt in week 1 has no AI
act in it. The parts most likely to break replay (B1, S4) would then be covered only by live sessions, which are
judged at the verdict, too late. The slice 1 practice of rebuilding the fixture "on purpose" on every intended change
means the fixture guards only accidental changes. Suggested fix (unverified): week 2's exit is a fixture in which the
AI fans, sprinkles, talks and trips, replayed to MATCHES, with a voice that times out on one run and answers on the
other.

### S7. Concurrency: one voice worker with an unbounded queue, now shared by two minds (`voice.py:94`, `124-133`)

`ThreadPoolExecutor(max_workers=1)` has an unbounded queue. `ready()` delivers in order, so a finished line waits
behind an unfinished earlier one. Slice 1 already recorded "Not bounded: a player who types faster than the model
answers queues lines" (`playtests.md` L142). Slice 2 adds a second speaker whose talk is an act, plus answers to a
`say` near the camera, and the plan doesn't say whether the AI gets its own worker or shares the vendor's.

The failure: during the fire both minds change state every few seconds, and the player asks the AI something. Lines
queue for seconds and arrive after the event they describe. H3's "a line, then a change of course within 10 s" is
measured from a late line. H4's "voice p95 under its timeout" compares `latency_s`, which includes queueing
(`voice.py:41-43`), with a timeout that bounds only the model call, so a queue can fail H4 with no request ever
timing out. Any fix that throttles the AI's talk by the queue reintroduces B1's third case. The plan should say
which lane each voice runs on, the queue's bound, and what happens to the overflow.

### S8. `slice2.md` §2 H1 (L28-29): the baseline comes from a replay that no longer runs on current rules

The 0.2 s/min bar is session 1's, measured while Overdrive counted only while moving. Session 1 held Shift standing
still in 38 move intents (`playtests.md` L94), which the current rule counts. That log replays only at `a147467`
(L102-103, L180), so the baseline can't be recomputed on the rule slice 2 measures with. Slice 1's other free play,
session 2 at 13.1 s/min (L109-110), isn't cited at all, and "the highest free-play value" is then not the highest.
The Executor lens owns the number. The replay point is mine: a pre-registered bar should come from a replay that
MATCHES on the code the comparison runs on, and this one can't.

## NIT

### N1. The slice's simulation has no different-hash-seed replay test

`tests/test_determinism.py::test_runs_in_processes_with_different_hash_seeds_agree` (L105-116) runs `src`'s
`run()`, not the slice's `Sim`. The slice files get only the static scan (no clock, RNG or builtin `hash`). A value
table whose stakes are iterated as a set (`{"wall", "stall"}`) to break a tie would replay differently in another
process, and nothing would catch it. Worth one subprocess replay of the fixture under two seeds.

### N2. H3 times its window from a telemetry tick that MATCHES doesn't check

A line's `tick` is the tick of delivery (`server.py:202`), a wall-clock artefact that replay can't reproduce. The
10 s window starts at delivery, not at the request, and queueing reached a 1.09 s p95 in session 1. That's
acceptable for a reading of the player's response, but the verdict should say that H3's timing is telemetry and not
replayed, and log the request tick beside the delivery tick so the delay can be subtracted.

## Checked and found sound

- Pacing from outside, whole ticks before a stop (`server.py:108-122`, `test_server.py:105-124`, `175-185`).
- Intents logged raw before the step and re-parsed on replay (`server.py:150-152`, `metrics.py:168-169`); `use`
  inherits this if S4's target rule holds.
- Crashes keep their tick; damaged logs are refused by name (`test_server.py:208-238`, `test_metrics.py:202-210`).
- The sprinkler reuses `Fire.douse`, an ask committed in the fire's step (`sim.py:216-217`): deterministic if the
  AI's decision is (B1).
