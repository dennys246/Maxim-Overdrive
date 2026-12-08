# Slice 3 plan review, delta round 1: Determinism and replay

Lens: Determinism and replay (`docs/code_review.md`), a pre-code design review, delta round. Under review: the fold
of round 1, `git diff 04ae842..c9aef60` (`docs/plans/slice3.md`, `docs/design/reviews/slice3/fold.md`). Round 1's
report: `determinism.md` in this folder. Statuses are set from the tree at `c9aef60` (O25), not from `fold.md`.

Evidence read: the diff; `spikes/slice/slice_server/{server,metrics,view,__main__}.py`;
`spikes/slice/tests/{conftest,test_metrics}.py`; `reviews/slice2/rulings.md` R1; `docs/plans/slice2.md` (no word
mapping stated there). Nothing was run this round; every proposed fix below is **unverified**.

The owner's ruling that needs bite through fast-forwarded rests (2026-12-07) is taken as decided. The findings below
are about how §3.8 specifies it, not whether to do it.

**Verdict:** six of eight round-1 findings are fixed in the tree; D8 is open (the rule is pre-registered, the means
to apply it is not); none is deferred or rejected. The fold's new text adds the rest, the slice's first unpaced
run, in one sentence that doesn't say where the rest lives or what the server loop does during it. Replay will
probably still match, because the server logs each intent at the tick it is applied. But the plan's "so replay is
unchanged" holds only if the rest is an ordinary intent (DD1), and the server loop, built for paced ticks, breaks in
three ways at 1,000 ticks a second (DD2). The §5 voice test, partly from my own round-1 wording, asserts something
false (DD3).

**Counts:** 0 BLOCKER, 3 SHOULD-FIX, 3 NIT (new); round 1: 6 fixed, 1 open, 0 deferred, 0 rejected (D1 to D8).

## Status of round 1's findings

| Id | Sev | Status | Evidence from the tree |
|---|---|---|---|
| D1 | BLOCKER | fixed | §3.1: the AI reads "only the player's logged request record … at its tick", the act "is decided inside the simulation step", and rack heat is charged "when the tree decides". §3.7 adds request records to the log. The contract I asked for is there. The §5 test that was meant to guard it is worded wrongly (DD3, new) |
| D2 | SHOULD-FIX | fixed | §3.7: "Everything timed (relights, rests, a drill's end, slowdowns) counts ticks inside the simulation step"; S3-4 says "one clock". A drill's end is now tick-counted. Queued slowdowns are covered by D3's full serialization |
| D3 | SHOULD-FIX | fixed | §3.7: "The digest covers a full serialization of the state, tested by changing each field" |
| D4 | SHOULD-FIX | fixed | §3.7: collapse is "an ended state at its tick, with a stated precedence"; no exception, so no `crashed` record. The server keeps running and metrics stop at the collapse tick. That differs from my proposed fix (stop the server), but it closes all three scenarios: (a) no crash; (b) metrics stop at collapse, so the minutes aren't diluted; (c) precedence. The end digest still comes from the operator's clean stop (`__main__.py` SIGINT → `stop` → clean `close`) |
| D5 | SHOULD-FIX | fixed | §2: predictions are "read in free play by replaying the log"; the per-tick store and band records are gone from §3.7's log additions. A new derived copy appears in the added text (DD4, NIT) |
| D6 | SHOULD-FIX | fixed | §4 week 2's exit: "a committed replay fixture, on test data, that reaches every band, collapse and a dispense". My ask also had a relight; that and the new rest are missing (DD6, NIT). The fixture can't exercise the server's rest path (DD2) |
| D7 | SHOULD-FIX | fixed | §3.7: `slice3_server`, `slice3-log-1`, data versioned on its own; §5: "each spike's tests import their own package". A distinct log version string makes `metrics._check_meta` refuse a slice 2 log by name |
| D8 | SHOULD-FIX | open | §2 pre-registers "on the revision each session was played on", and §3.7 puts "every tunable" in the config's file list. Nothing records which revision that was: the meta still carries only `config.raw()` (`metrics.log_meta`), with no commit, no clean-tree flag, and no hash of the scene (`alley.py`), material table or action limits (read live through `data.materials()`, which is not in the config's file list and can't be without moving `src/` data). Week 3's freeze narrows the window but doesn't close it: a code fix in week 4 between counted sessions reproduces round 1's scenario exactly. Closes with one sentence in §3.7: the meta records the commit, a clean-tree flag and those hashes |

## New findings

### DD1 (SHOULD-FIX). `docs/plans/slice3.md::§3.8`, `§3.7`: the rest's replay contract is unstated, so "replay is unchanged" is a hope, not a rule

§3.8: "`rest` steps the world unpaced, through the same simulation step, to the next drill's tick". §3.7 adds "rest
choices" to the log in the same list as collapse causes, which are derived. The plan doesn't say whether a rest is
an intent that `Sim.step` applies (parsed, logged in the tick's `intents`, its wake tick held in `Sim` state and so
in the digest) or a server-side mode whose "choice" is logged beside the intents as telemetry, as the server already
does with `line`, `client` and `stats` records. It also doesn't say what happens to intents that arrive during a rest,
although S3-4 says "with no input".

Failure scenarios:
- (a) The rest is built in the server, the natural home for "unpaced" (pacing is the server's concern). The server
  works out the wake tick from the drill schedule in its data, sets a flag on `Sim` (`sim.resting = True`, which
  selects the resting metabolism and the shelter rule) and logs `{"rest": {...}}` beside the intents. Replay
  (`metrics.observe`) feeds `Sim.step` only the parsed `intents`, so it never sets the flag. `L` and `D` drain at
  the wrong rates in replay, and the session MISMATCHES. Every session has three rests, so no session counts.
- (b) The builder sees (a) fail and teaches replay to read the `rest` record too. Now there are two input channels,
  and the second doesn't go through `parse`'s refusals or the slice's intent gate.
- (c) Intents keep arriving during the rest: the client is still connected, and Godot sends `move` every frame while
  a key is held. If they're appended to `_pending` and applied, the player walks during a "rest", and whether they
  did depends on wall timing. Replay still matches, because each one is logged at its applied tick, but the rule the
  player played under is undefined. If the server drops them instead, they aren't logged, so it's deterministic,
  but it's an unlogged server-side rule that no replay or test sees.
- (d) N3 excludes rests from played minutes and N5 asks where the player rested. If the rest window isn't simulation
  state, metrics have to read it from the telemetry record. That's a second copy of the shift's structure that
  replay never checks (round 1's D5 again).

Fix (unverified): one sentence in §3.8. `rest` is an intent, logged in its tick's `intents` like any other. `Sim`
applies it, entering a resting state whose wake tick (the next drill's, from data) is part of the state and the
digest. Until the wake tick, `Sim` refuses every other act with a reason. Metrics read the rest windows by replay.
The server's only part is pacing: it doesn't wait between ticks while `Sim` reports that it's resting. "Rest
choices" in §3.7 then means the logged `rest` intents, not a new record kind.

### DD2 (SHOULD-FIX). `docs/plans/slice3.md::§3.8`, `§2` N6: the unpaced run meets a server loop built for paced ticks, and the plan says nothing about it

`spikes/slice/slice_server/server.py::Server.run` paces with a wall-clock `deadline`. It counts an overrun and resets
the deadline whenever it falls more than one tick behind (time dilation). Every `_tick` encodes and sends the full
`client_state`, cells included (`view.py`). Sockets, the voice's ready lines and `stop` are serviced only between
ticks, in `run`'s loop. At about 1 ms a tick (§3.8), a one-hour rest is about 36,000 ticks in about 36 s, and §10 Q3
leaves the rest's length open at "hours".

Failure scenarios:
- (a) **N6 gets the wrong number.** Built as a temporarily tiny `wall_tick_s`, nearly every rest tick satisfies
  `clock - deadline > wall_tick_s`, so `meter.overruns` counts in the tens of thousands per rest. Built as an inner
  loop that leaves `deadline` alone, the first paced tick after waking is 36 s or more late, which counts one
  overrun per rest. Both versions fail N6's "no tick overrun" in every session for reasons that have nothing to do
  with tick cost, or the builder starts excluding rest overruns by hand.
- (b) **The client is dropped mid-rest.** At about 1,000 ticks a second, the per-tick state message (unmeasured size,
  a full cell frame) goes to a Godot client that drains its socket once per rendered frame. `_send` drops a client
  whose outbox passes `MAX_OUTBOX` (8 MB) with "client is not reading". The server logs `client: left`, and the
  session's player is gone mid-shift. `metrics` then counts minutes only up to `left`, so the rest of the shift is
  lost. If the rest runs as an inner loop that never reaches `_flush` through the selector, the outbox only grows.
- (c) **Stop and the voice stall.** If the rest is an inner loop inside `_tick` (handling the `rest` intent), `stop`
  (SIGINT) isn't seen until the rest ends, minutes later for a long rest. Voice lines queue undelivered. The vendor's
  state changes during the rest call `_ask_for_lines` hundreds of times a second, and the voice's single worker
  queues model requests whose answers arrive after waking, describing a world hours old. They're telemetry, so
  replay is untouched, but voice p95 (N6) is measured on them.
- (d) **No golden covers it.** Slice 1's committed fixture is built by stepping `Sim` directly
  (`test_metrics.py::_build_fixture`), and week 2's fixture will follow that pattern. So the server's fast-forward
  path, the only new code between the player and the log, is in no replay test.

Fix (unverified): §3.8 states the server's side of a rest. It keeps running `run`'s own loop, one `_tick` per
iteration, servicing the selector without waiting, so `stop`, sockets and voice lines are handled between ticks as
usual. It sends state at a decimated rate during a rest (display only). It meters rest ticks apart from paced ticks
and resets the deadline on waking, so N6's overrun count covers paced play only. It doesn't ask the voice for lines
while resting. §5 adds one test that drives a `Server` (on a test clock, per `_no_real_pacing`) through a scripted
rest with a client connected, then asserts that the client stays connected, that the log's replay MATCHES, and that
paced overruns are zero.

### DD3 (SHOULD-FIX). `docs/plans/slice3.md::§5` ("an instant voice and a timed-out voice give the same digest"), `§3.1`: the test asserts a falsehood or guards nothing, depending on who maps words

§3.1 says requests are "words mapped to the closed set at its tick, ruling R1", but neither this plan nor slice 2's
says what does the mapping. Ruling R1 says only "mapped … logged as data". Read as two live runs, the §5 test
requires both runs to end on one digest.
- If the voice's model maps words (the reading round 1's D1 assumed), the instant voice yields a `dispense` request
  and the timed-out voice yields none. The digests differ by design, so the test can't pass. The likely "fix" is a
  canned fallback mapping on timeout, which is a behaviour change made to satisfy a test.
- If a deterministic parser on the tick thread maps words, voice timing never touches the request. The test passes
  trivially and guards nothing about voice timing.

Either way it doesn't test D1's hazard: a request produced off the tick thread at a wall-clock moment has to be
logged at the tick it is applied, and replay has to read it rather than re-derive it. My round-1 fix text ("replays
to the same digest with a voice that answers at once and one that times out") was ambiguous in the same way. That's
on me, and the fold copied it.

Fix (unverified): §3.1 names the component that maps words to a request, and the thread it runs on. §5's test
becomes: drive a server with a fake voice that maps a `say` to `dispense` after N ticks of a test clock, then assert
that the log carries the request in the `intents` of the tick it was applied, and that replaying the log with no
voice at all MATCHES its own end digest. Run it once with N = 0 and once with N past the voice's timeout, and assert
that the second carries no request and also MATCHES.

### DD4 (NIT). `docs/plans/slice3.md::§3.7` ("the log adds … collapse causes")

The collapse cause is simulation state, set in the tick under §3.7's stated precedence. Logging it is a second copy.
N2's interview comparison should read the cause by replay, as §2 now says every prediction does. If the copy is kept
for the operator's convenience, the verdict should state that metrics checked it against the replayed cause.

### DD5 (NIT). `docs/plans/slice3.md::§5`, `§3.8`: replay cost at faithful rest lengths

An hour of rest is about 36,000 ticks, so an 8-hour rest is about 288,000 ticks, about 5 min of replay at the
measured 1 ms a tick. A shift with three rests is about 15 min per replay, before fire and room-air cost. §5's "a
replay under two hash seeds agrees" and "a shift's log replays bit-identically" should name their input: week 2's
test-data fixture with short rests (a rest's length is data, so this isn't the scaling S3-4 forbids), with a
faithful shift only behind the `slow` tier.

### DD6 (NIT). `docs/plans/slice3.md::§3.8`, `§4` week 2

(a) The plan doesn't say what happens when a player asks to rest after the next drill's tick has already passed,
or never asks: a zero-length rest, a skip to the following drill, or a relight while awake. Each is deterministic
once written, but the choice should be written down. (b) Week 2's fixture list ("every band, collapse and a
dispense") leaves out a relight from the ordered list and a rest, the two shift mechanisms most likely to move
replay.

## Checked and found sound in the fold

- "Through the same simulation step" excludes a closed-form jump over the rest (an integrator that replay wouldn't
  run). That was the worst way a fast-forward could break bit-identity, and the text rules it out.
- Nothing is scaled (S3-4), so the round-1 scale-copy NIT (D12) is moot. The meta's data is the only copy of every
  rate.
- §3.4's margin bands and §3.5's extinction ramp are pure functions of state. They add no randomness and no clock.
- §3.7's ordered relight list, skipping burnt-out objects, makes drill relights deterministic (round 1's D10).
- Two hash seeds and per-package imports are now §5 tests (round 1's D11, D7).
