# Slice 2 plan, design review: Wire integrity

Reader: Wire integrity lens (`docs/code_review.md` §"Wire integrity", "Design reviews"). Document: `docs/plans/slice2.md`
at `25fae2a`. Slice 1's code and notes read at `phase1/slice-week4` (`8302d03`) with `git show`, never checked out.
Paper review only: nothing was run.

Counts: **5 BLOCKER, 9 SHOULD-FIX, 4 NIT.**

## What I traced

| Contract | Producer (slice 1 → slice 2 as planned) | Consumer (slice 1 → slice 2 as planned) | What the consumer gets |
|---|---|---|---|
| `use` intent (wire, vocabulary) | none → client (§3.4) | none → `intents.parse`, `Sim._take` | unspecified keys, target rule and effect; no applier action exists for two of its three effects (B2) |
| AI acts (fan, sprinkler, door, talk) | none → AI tree (§3.5) | applier (§5) / lumped nodes / voice | only the sprinkler maps to an applier action (`Extinguish`); where talk's rack-heat cost is charged is unstated (B3) |
| `doused` event | `Fire.step` → `Fire.step` (vendor and sprinkler) | `Sim._after_fire`, `metrics.Observer` | every douse is booked to the vendor (S4) |
| `npc` event, `line` record | vendor → vendor and AI | `Observer.vendor_states`, `line_numbers`, client `npc_line` | no speaker field: two minds collapse into one (S3) |
| Session log (`slice-log-2`) | `server._log_line` → "extended" (§3.7) | `metrics.read_log`, `config.parse`, replay | version bump unstated; slice 1's logs refused if extended in place (S8) |
| `Sim.digest` | covers body, heat, vendor, fires, sources | replay MATCHES (§3.7, §5) | silent on room, rack, exposure, AI state, door, fan, tank (S2) |
| H1–H3 (claims) | §2 | the verdict (§8), from the log | H1's baseline misquotes the cited notes (B1); H3 can't be computed (B4); H2 has no stake in the world (B5) |
| Roadmap entries | §9 | `docs/roadmap.md` Phase 5 | §9.2 restates Overdrive differently from the roadmap (S9) |

## BLOCKER

**B1. §2 H1 and the opening paragraph: the baseline misquotes its own source.** The plan says "in free play the owner
held Overdrive 0.15 to 0.2 s a minute in two sessions" and sets H1's bar at "slice 1's highest free-play value (0.2
s/min)". The cited notes (`docs/design/reviews/slice_week4/playtests.md`, phase1/slice-week4) have three free-play
records, not two: session 1, 0.2 s/min; **session 2, 13.1 s/min, one trip, 216 s tripped (46% of the session)**; session
3's free part (ticks 0–4,410), 0.15 s/min. Session 2 is a playtest, not the directed check (the check run is a separate
log, `20261124T212542.jsonl`). And session 1 was played under the old rule (Overdrive only while moving); the notes say
its log "replays only on `a147467`", and that sessions 2, 3 and 4 are "the three replays on the current rules". So the
0.2 bar comes from a session under a superseded rule and drops the one free session on the current rules that ran
Overdrive hard. Failure scenario: a slice 2 player holds Shift for one second in the first minute (0.2 s/min is two
ticks), H1 "passes", and the verdict says the objective made the player spend heat. Session 2 already beat that bar by
65× without any objective. The sentence "the bar is the baseline's own spread" is untrue as written: two values, one
from another rule set, are not a spread. Fix (unverified): restate the baseline from sessions 2, 3 and 4 (4 isn't played
yet, S6) and derive the bar from them.

**B2. §3.4 `use`, §3.5 the door, S2-1 and §5: two of `use`'s three effects can't go through the applier without
changing `src/`.** `simcore.core.intents.Action` is `Strike | Ignite | Extinguish` (`src/simcore/core/intents.py:91`;
`RECORD_KIND_OF` at `:151`). Slice 1 changes the world only through those records (`spikes/slice/slice_server/sim.py`
`_run_engine_tick`, `_submit`). "Pull the dumpster away from the wall" moves a fuel object's cells and its fuel bounds
and centroid (`fire.py` fuels are built once from `scene.primitives`, `sim.py::_fuels`); "open or close the door",
if the door is cells, adds and removes solid. Neither is a record kind, and S2-1 says `src/` stays untouched. §5 then
promises "the AI's acts change the world only through the applier". Failure scenario: week 1 builds `use`, finds no
action for it, and the spike either writes cells or fuel geometry directly (breaking the lane's kept rule, `vertical_slice.md`
§2 "Kept") or makes the door and the dumpster's position spike-side flags that the world never sees, in which case the
dumpster's fire stays where the heat field and the radiation law put it and pulling it changes nothing physical. The
plan doesn't say which, and §5's applier test would pass vacuously for the fan and door because they never touch a cell.
The plan needs a contract per act: a cell write (which record kind), or a lumped-state write (outside the applier, so
§5's test doesn't cover it).

**B3. §3.5 and §3.7: where the cost of the AI's talk is charged is unstated, and the obvious place breaks the replay
rule.** §3.5 lists "talk, through the camera's speaker" as an act and says "each act raises the rack's heat and an
exposure count". Slice 1's speech runs outside the simulation: a line is requested in `server._ask_for_lines` and
`server._answer` (on a `say`, at message-handling time, between ticks), produced on the voice's worker on the wall
clock (`voice.py`, `clock=time.monotonic`), and logged at the tick it is *delivered* (`server._send_line`,
`{"line": ..., "tick": self.sim.tick}`). `Sim._take` drops `Say` entirely ("never the simulation"). If talk's cost is
charged when the line is spoken or answered, rack heat depends on model latency and on whether the model answered or
fell back, and replay (which runs intents only, `metrics.observe`) can't reproduce it. Failure scenario: a session
with any AI speech ends with a rack temperature the replay doesn't reach; either the digest includes rack heat and the
session is not MATCHES, so it can't count (§3.7), or it doesn't (S2) and the session counts with unreplayable numbers.
Separately, if the AI's answer to the player's `say` costs rack heat, the player's words change world state, which is
the "a line can't become an act" rule §3.5 claims holds. The plan must say: talk's cost is decided in the sim, at the
tree's state change (and for an answer, from the logged `say` intent at its tick), independent of whether a line ever
arrives.

**B4. §2 H3 can't be computed from the log as §3.7 defines it.** "A line, then a change of course within 10 s":
- *Which mind spoke:* the line record has `text, state, source, latency_s, queued_s, why_canned, reply` and a tick
  (`server._send_line`); no speaker. With two minds, "talks to the AI or the vendor" isn't separable (S3).
- *"About the fire":* a semantic judgement on free text. No rule is pre-registered (keyword list, owner's tagging,
  a blind rater).
- *"Change of course":* undefined. The client sends a new `move` whenever its message changes
  (`godot/scripts/main.gd::_send_move`, lines 491–506), and `dir` is camera-relative, so every orbit (Q/E or mouse
  drag) is a new direction. Worse, opening the say box sends a stop (`main.gd:432`, "stand still while typing"), so
  every exchange is followed by a stop and a restart within seconds by construction.
- *"Within 10 s":* the line's tick is the delivery tick, which moves with model latency and queueing; under time
  dilation (`server.run`) ticks and wall seconds differ. Which clock is unstated.
Failure scenario: H3 passes in every session because typing a line forces a stop and walking off is a "change of
course", whatever was said. Pre-registration requires a computable definition before building (the plan says so in §2's
first line).

**B5. §3.1, §3.2, §3.6 and H2: the stall is not a thing the fire can threaten, so one side of the dilemma has no world
state.** S2-2 makes the dilemma "a dumpster fire that threatens both the wall and the vendor's stall". §3.2 names the
fuel objects: "the dumpster and the wall". In slice 1 the stall is a point (`data/npc.yaml` `stall_x: 4.6, stall_y:
3.0`), not a `Box` in `alley.scene()`, and not in `fuel.yaml` `objects` (crate, crate_far, pallet). §3.6 calls it "a
thing it values" without making it a thing. Failure scenario: the player saves the wall by pulling the dumpster toward
the stall; nothing in the world burns or degrades at the stall, the log records no loss, and H2's "the log shows an
action that served one stake at the other's cost" has no cost to read. The verdict would infer the stall's stake from
the player's interview alone. §3.7's telemetry list (AI state, acts, rack heat, exposure, room air) has no stake
outcome for either side: neither the wall's burnt fraction nor the stall's damage.

## SHOULD-FIX

**S1. §2 H2: no rule maps actions to stakes.** Even with a stall object, "an action that served one stake at the
other's cost" needs a pre-registered mapping: which `use` targets and AI acts serve which stake (pull the dumpster, in
which direction; the sprinkler at the wall or the dumpster; opening the door, which vents the room and exposes it). The
`use` intent as §3.4 states it has no target or direction field, so a dumpster pull's direction must be derived from
the body's facing in replay; say so.

**S2. §3.7 and §5: the digest's coverage of slice 2's state is unstated.** `Sim.digest` hashes cells, body, command,
heat, vendor, charges, the vendor state's index, fuels and sources (`sim.py::digest`), and its docstring says it is
complete "only because" of what it lists. Room air, rack heat and its trip, exposure, the AI's state, door, fan and
the sprinkler's tank are all state later ticks depend on. Failure scenario: the AI tree diverges on replay (say, a
float order change in the room node) but cells and body happen to agree; the digest MATCHES and §3.7 admits the
session. §5's "a session log replays bit-identically" should name the digest as covering every new state.

**S3. §3.5–§3.7: one speaker vocabulary for two minds.** `metrics.Observer._count` books every `npc` event into
`vendor_states`, `line_numbers` pools every line, and the client keeps one `_vendor_state` and labels lines as the
vendor's (`main.gd:53`, `:234`, `:524`). If the AI's state changes are emitted as `npc` events (the natural reuse), H4's
voice numbers and the vendor's state counts merge with the AI's, and `NPC_STATES.index` in the digest fails on an AI
state name the vendor doesn't have. The log and wire need an actor field on `npc` events and lines; §3.7 doesn't list
one.

**S4. §3.3 water and slice 1's `_after_fire`: every douse is the vendor's.** `Sim._after_fire` decrements
`self.charges`, sets `event["by"] = "vendor"` and moves the vendor to `doused` for every `doused` event ("only the
vendor douses"). §3.3 makes the sprinkler "the vendor's douse at a fixed place". Failure scenario: the AI fires the
sprinkler; the vendor's charge goes to 0 (or negative after its own), the vendor bark "Out. Don't do that again." plays,
`Observer.douses` counts it as the vendor's, and the AI's act is never attributed to the AI in metrics. §3.7's "its
acts" needs an actor on the douse.

**S5. §3.1 vs §3.5: the sprinkler is in the room, its targets are outside.** §3.1 puts "a sprinkler head" in the data
center, behind the wall; §3.5 fires it "at the wall or the dumpster". The dumpster is in the alley "beside the wall".
A room sprinkler reaches the wall's inside face at most. Which targets it reaches decides whether the AI has any act
that protects the stall, which is the dilemma's lever for H2. Also, slice 1's vendor douses from within `douse_reach_m:
1.2` of the fire; "a fixed place" with two targets needs its reach stated.

**S6. Opening paragraph, S2-6, §10 Q1: slice 1's verdict doesn't exist yet.** No `docs/plans/vertical_slice_verdict.md`
on `main` or on `phase1/slice-week4`; session 4 (the cooling readability change) is listed in the tuning log with no log
file, and `roadmap.md:91` has the verdict "due 2026-12-18". The plan cites "slice 1's answer" and "slice 1's verdict" as
given, takes its H1 baseline from before session 4, and starts its time box from the verdict's merge. Failure scenario:
session 4's Overdrive number lands outside 0.15–13.1 and H1's pre-registered bar is stale on the day it's written.

**S7. §2 "free play only": the log has no marker for where free play ends.** Slice 1 cut session 3 at "about tick
4,410", estimated from a wall time (23:17:52) because the log carries ticks only, and the metrics tool has no prefix
option (the free part was "replayed alone" by hand). Under time dilation the wall-to-tick mapping drifts. Also,
`replay_matches` compares only the session's end digest, so a prefix's numbers are trusted only through the whole
session's MATCHES; the plan should say that is the rule. Fix (unverified): a logged, sim-side marker (an intent or a
server record at a tick) that the metrics tool reads.

**S8. §6 and §10 Q2: extending `spikes/slice/` in place breaks slice 1's replays, which §6 says it wants to keep.**
The log header refuses any version but `LOG_VERSION = "slice-log-2"` (`metrics._check_meta`), and `read_log` re-parses
the data files embedded in the header with strict top-level keys (`config.py::parse_fuel`'s `_top(raw, {"version",
"materials", "objects", "fire"})`; likewise body). Slice 2's new state needs new data sections (the AI's value table,
the room, the rack), new scene boxes and a new `use` intent, any of which changes the digest. Extending therefore needs
a log version bump, after which sessions 2, 3, 4 and the check run, and the committed fixtures
`tests/fixtures/session_slice-log-{1,2}.jsonl`, replay only at a tag. §6's "copying keeps slice 1's verdict
reproducible" is the real distinction, but extending can too if a tag is cut first; the plan should state which tag.
Copying has its own collision: both trees import the package name `slice_server`.

**S9. §9.2 restates Overdrive against the roadmap.** `docs/roadmap.md` Phase 5 (lines 409, 412) defines Overdrive as
"forcing an action through a part below its integrity limit, paid for in pain" and "spending past [homeostasis], paid in
pain". §9.2 proposes "any SEM embodiment component can be overcharged, paid in heat" and calls it a generalisation; it
is a different payment. Proposed as a roadmap entry beside the existing text, the roadmap would hold two definitions
(one owner per contract, B36). §9 should say it replaces Phase 5's line, or keep pain and heat as distinct costs.

## NIT

**N1. S2-2 and S2-3: the decision table paraphrases the owner's words.** `playtests.md` (last paragraph) quotes "a
data center holding Maxim". S2-2 records "a data center ... holding an AI", attributed to the owner, and S2-3 then
proposes it is not Maxim. S2-3 is a fair proposal (Phase 4's gate), but the paraphrase hides that it departs from what
the owner said; the table should quote the owner and let S2-3 state the departure.

**N2. §4 vs §7: the cut list removes what week 2's exit needs, and the client is unscheduled.** Week 2's exit asks that
the AI "fans, sprinkles and talks"; the cut list's first and third cuts are the speaker and the fan, so after cuts the
exit is unreachable as written. Cutting both the door and the fan also removes the room node's only losses (§3.3),
leaving no "exponential approach" for §5's closed-form test, only unbounded heating. No week builds the Godot side:
the `use` key, the room, rack and door drawn, the rack and exposure HUD, a second speaker's lines. The floor's "one AI
act" doesn't say which survives (after the listed cuts: the sprinkler, and talk by HUD).

**N3. §3.1: the room is outside slice 1's world.** The south wall is concrete at y 0–0.4 m across x 1.2–12 m
(`alley.py`), at the grid's edge (`EXTENT_M = (12.0, 4.0, 4.8)`). A 3 × 4 m room behind it extends the extent (and
the snapshot) and leaves the question of whether the whole 10.8 m wall becomes one wooden fuel object, burning as a
unit, or only the stretch the room sits behind. Also, a room in the grid has air cells the heat field conducts into; a
player who walks in through the door reads those (`sim.py::air_mean_c`), while the rack reads the lumped node: two
temperatures for one room.

**N4.** Commit `25fae2a` says it drafts "the roadmap change"; it touches only `docs/plans/slice2.md` (§9 is correct).

## What checked out

- §6's "deleted at step 10's close" matches `roadmap.md:91`. §9.2's "hacking as a `target_effect` on another body's
  sensors" matches `roadmap.md:408`; §9.3's "Phase 5's action energy and homeostasis" matches `:410–415`; S2-3's O6,
  O15a, O29 match `:380–383`. §9's "recorded as a decision once step 4 merges (O81)" matches the notes' "Records wait
  for step 4 (O81)". §9.5's seam is correctly framed as new: `tile_and_client.md` has no seam text.
- H4's two bars match slice 1's pre-flight bars (tick under 0.1 s, zero overruns; voice p95 under `timeout_s` 2.5 s).
- H1 as a quantity is computable: `metrics.session_metrics` gives `overdrive_s_per_min` from replay. Only its bar is
  wrong (B1).
- Replay against the voice in slice 1 is sound: lines are telemetry, replay ignores them, and `say` never reaches
  `Sim`. Slice 2 keeps that only if B3 is settled.

## The plan's §10 questions, from this lens

1. Not this lens's call, but B1 bears on it: slice 1's session 2 already showed heat spent heavily (13.1 s/min) without
   an objective, while the owner's quote says heat didn't change behaviour. The question slice 2 tests should be stated
   against that pair, not against 0.2 s/min.
2. Either works for the wire if a tag is cut first (S8). Extending without one loses every slice 1 replay.
3. Outside this lens.
4. Outside this lens, except: a scripted AI's value table logged in its data file is replayable and comparable, which a
   Maxim AI would not yet be (Phase 4's gate); that part of S2-3 holds.
5. **No.** H1 is computable but its bar is misderived (B1). H2 lacks the stall as world state (B5) and an action-to-stake
   rule (S1). H3 is not computable as written (B4). "Free play only" has no log marker (S7).
6. §9.2 conflicts with the roadmap's existing Overdrive (S9); the rest of §9's claims about the roadmap are accurate.
   I didn't read Maxim.
