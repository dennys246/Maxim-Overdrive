# Bio-faithful integration review: step 5b PR (2), world state and formats

## What I read and ran

Read: the brief; `docs/code_review.md` (the Bio-faithful lens row); O221 (R1 to R6); `pr2.diff` for
`src/simcore/adapters/sem/bridge.py`, `tests/test_sem_bridge.py`, `tests/test_sem_lanes.py`; in `tree/`:
`src/simcore/core/acts.py`, `applier.py`, `lines.py`, `kindle.py`, `body/stage2.py`, `body/held.py`,
`body/motion.py`, `body/paths.py`, `body/store.py`, `body/world.py`; `bodies.md` §3.3, §5.3, §6.1 to §6.3;
`tile_and_client.md` §3.1, §3.2; `sem_stimuli.md` §3.1 (thermoregulation), §4.5, §6.2; `npcs_and_sem.md` §6.6's
efference paragraph; the known gap on the human archetype's reach; roadmap rows 5b code, 6.1b, OD-A16, OD-C12; the
v2 replay golden `tests/fixtures/replay/v2/alley.log`.

Maxim, read-only from the local clone's existing `origin/main` ref (745b61322; nothing fetched or run):
`docs/plans/thalamic_relay.md` §5.2 (the one pid join rule, `caused_by`) and the GL4 contract paragraph ("events that
are not this invocation's own transduction carry their own pids ... and join through `caused_by`").

Ran, in my own copy (`<scratchpad>/review-pr2/bio-copy`, import path confirmed as the copy's `src`), two probe files
`tests/test_zz_bio_probe.py` and `tests/test_zz_bio_probe2.py`, through `Simulation.step` on the alley fixture:

- kindle (seq 2), then the same actor drops the torch, grabs the extinguisher and douses the pilot (seq 9): the douse
  is applied (`intent=(1, 9)`), the pilot is gone, and the tick's only event is
  `Event('pilot_ended', actor_id=1, cause=(1, 2))`, the kindle's id.
- `move dir=(1000, 0)`, then `agent_failed(crashed)`: five quiet ticks later the body has walked from x=880 to
  x=1580 mm, `motion=1` (held); a `gaze` from the failed actor afterwards is applied.
- body at (1500, 900, 400) mm in the alley: `kindle` at (1500, 0, 1300) mm, the outer face of `wall_south` (a 0.4 m
  concrete wall), is applied with target `wall_south`.

## Counts

BLOCKER 0, SHOULD-FIX 3, NIT 2.

## Findings

### SHOULD-FIX 1: a douse's effect carries the kindle's id, so the efference copy names the wrong intent

`src/simcore/core/body/held.py::douse` (and `stage2.py::leave`, `motion.py::step`'s path_blocked through `replan`).

Failure scenario (run, above): actor 1 kindles at seq 2 and douses its own pilot at seq 9. The `pilot_ended` event
carries `cause=(1, 2)`. Under Maxim's join rule (`thalamic_relay.md` §5.2, GL4 contract: the forward model's
`(context, action, consequence)` row is joined on the invocation pid), the consequence "pilot ended" joins to the
kindle, and the douse, the act that ended it, gets no consequence at all. With two actors it is worse: B douses A's
pilot, A receives `pilot_ended` carrying A's own kindle id, so an exafferent event (another agent's act) arrives
labelled reafferent. That is the exact case `npcs_and_sem.md`'s staleness rule ("a non-self-caused event on a tracked
right") must tell apart, and the one the efference copy exists for. The same class: a `path_blocked` caused by
another actor's `imagine` carries the blocked actor's own `move_to` id.

Why it is this PR's: tile §3.1 says each event "carries it [the intent's id] as `cause`", without saying which intent
when one actor's act ends another intent's effect; 5b "owns both" and step 7 freezes `cause`. The choice now goes into
the frame and the digest, and is cheap to change only before step 7. No Maxim change is needed: Maxim already has the
two-slot shape (own pid plus `caused_by`).

Proposed fix (*unverified*): decide in tile §3.1 (its owner) that an event's `cause` is the intent whose apply produced
it (the douse's `(actor, seq)` for a doused pilot; the expiry keeps the kindle's), and, if the ended intent must stay
joinable, add the ended pilot's id as a second field rather than overloading `cause`. `held.douse` then needs the
record's `(actor_id, seq)`, as `kindle` already takes it. Add a test with two actors asserting B's douse id on A's
`pilot_ended`. For `path_blocked` from a world change, record the decision either way (it is arguably the move_to's own
consequence), so the choice is named, not accidental.

### SHOULD-FIX 2: an agent that failed keeps driving its body; the world has no notion of an agent's life

`src/simcore/core/applier.py::Applier._line` (AgentReady/AgentFailed apply as a no-op), `body/motion.py::_hold`.

Failure scenario (run, above): an NPC holds `move dir=(1000, 0)` and its worker crashes (`agent_failed(crashed)`).
The body walks on every tick, 700 mm in five ticks, sliding along whatever blocks it, until someone sends a `leave`.
A held direction "applies every tick until replaced", and nothing replaces it once the controller is gone. Biologically
and in play this is a body whose motor command outlives its brain: a corpse that keeps walking. The same applies before
`agent_ready` (sem_stimuli §4.5 says such a body is "inert", but a `move` record for it applies) and to intents after
failure: the v2 golden itself has actor 2's `agent_failed(hung)` at tick 12 followed by a `regulate` from actor 2 at
tick 13, which the world takes as a normal intent.

sem_stimuli §4.5's table says only "tissue goes on" for `agent_failed`; it is silent on motor state and on intents
after failure. Because lifecycle lines are now in log v2 and in digest member 5 (O221 R3), what `agent_failed` does at
apply is part of the format's replay semantics: deciding later that it stops a held move changes how every v2 log with
one replays (the golden included), so it needs a version bump then.

Proposed fix (*unverified*): an owner ruling in sem_stimuli §4.5 before this PR merges: either `agent_failed` clears
the actor's held direction and path (motor output stops, tissue goes on), tested and planted, or the current behaviour
is stated as the contract with its reason. Either way, state whether the host drops a failed or not-yet-ready agent's
intents (then the golden's tick-13 `regulate` models something the host never logs and should be from a ready actor),
or the world refuses them by code.

### SHOULD-FIX 3: reach passes through solid walls, and this divergence is not named

`src/simcore/core/body/paths.py::in_reach` (used by `grab`, `drop`, `kindle`, `douse`).

Failure scenario (run, above): a body standing 0.5 m north of `wall_south` kindles the wall's outer face, on the far
side of 0.4 m of concrete; the kindle is applied and the pilot's heat source stands there. By the same check an NPC can
grab an item or douse a fire on the other side of any wall thinner than about 1 m, and drop an item into a closed room
whose wall it stands against (`drop` checks only that the point itself is open). Reach is a pure distance from the
shoulder sites, with no test that the arm's straight line from shoulder to point is clear of solid cells.

The known gap (`the-human-archetypes-lean-and-crouch-are-not-from-cited-data`) names the sphere's overhead (0.39 m) and
backward excesses with numbers, and O221 R1 keeps the fixed envelope until a moving arm, but neither names reaching
through solids. For an NPC this is a world handing it an act no body could do: the effect (a fire it lit, a held thing
it took) then arrives as stimuli as if the act were physical, so what Maxim learns about reach is wrong in exactly the
places walls exist.

Proposed fix (*unverified*): either check a shoulder-to-point segment against the solid truth cells (decided in whole
micrometres from authored geometry, as `kindle.target` is, so it doesn't move with the grid), or record it now as a
Known gap with its numbers (reach through up to `reach_m` of solid) and a closes-at trigger (the moving arm), plus a
test that pins the current behaviour so the gap's closure flips it.

### NIT 1: gaze turning with the body is an unlabelled divergence

`src/simcore/core/body/motion.py` module docstring; `bodies.md` §3.3. Gaze is held relative to `facing`, so every
path waypoint that turns the body moves where an NPC looks; a real eye-head system holds a fixation in the world
(vestibulo-ocular reflex and gaze holding). bodies.md §3.3 states the behaviour as contract but does not tag it as an
ANALOG divergence. When the sight row lands, an NPC fixating a fire while walking past it loses it at each turn.
Proposed: tag it ANALOG in §3.3's next edit (one clause), so the vision lane knows to revisit it.

### NIT 2: the bridge's removal of `ignite`/`extinguish` leaves NPCs with no fire act until `phase1/agents`

`src/simcore/adapters/sem/bridge.py::StructureModulator`. This is as ruled (bodies.md §6.1, fire_model §5.4) and the
bridge test now asserts only `strike` is offered and that `ignite`, `extinguish`, `kindle` and `move` are `unknown_kind`
with no record and no tick (verified in the diff). The early `unknown` return correctly stops a structure from
accepting body acts that stage 1 now knows. Noted only so the hand-off says it plainly: between this merge and
`phase1/agents`, no Maxim agent can light or put out a fire through the membrane, so any game-side NPC fire behaviour
evidence (OD-A16's douse forward-model note) cannot be re-measured in that window.

## Checked, no finding

- `regulate` refused `no_regulation` after `no_body` (`stage2.regulate`): matches bodies.md §6.1 and sem_stimuli §3.1;
  the divergence (ANALOG stand-in controller until Maxim drives effectors) is named, and the Maxim side is already
  OD-C12 with its future bar T17. The receipt mapping (`no_regulation` → `accepted`, the builder offers no `regulate`)
  is sem_stimuli §6.2's and belongs to `phase1/agents`.
- Held acts are capability-only (`held._offered`): no record of which acts an actor "knows" (O171 R2); `kindle`'s
  `no_igniter` for both first refusals per tile §6.2; douse spends its charge even when nothing burns (O221 R6).
- Lifecycle lines: `agent_ready`/`agent_failed` carry `actor_id` and the reason's number into member 5 (O221 R3),
  are never a `cause` (lines.py docstring), and change no world state.
- The kindle's derived target region (`Outcome.region`) stays host-side; target-dependent results are withheld from
  NPC receipts by sem_stimuli §6.2, so no existence or footprint oracle is opened by this PR.
- `Port.tick_us` is stage 1's parse context for the membrane, not a value handed to an agent.
- Reach from shoulder sites turned by `facing`, in integers: matches bodies.md §3.2 and O221 R1; the sphere's
  overhead and backward excesses are a named Known gap with numbers.
- Phase 3: no finding here needs a Maxim change. Maxim already has the two-slot attribution (`pid` plus
  `caused_by`) that SHOULD-FIX 1 asks the game's contract to mirror; walking (OD-C11) and regulation (OD-C12) are
  already listed.
