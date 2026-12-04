# Slice 2 plan: the dumpster fire, a stall and a mind (draft for review, 2026-11-25)

A second thin cut, after the first slice's verdict, to answer one question by playing: **does a shared threat
with conflicting stakes make the player spend heat, and make an NPC and an AI worth dealing with?** Slice 1's
answer was no objective, no pressure: in free play the owner held Overdrive 0.15 to 0.2 s a minute in two sessions
(`docs/design/reviews/slice_week4/playtests.md`), said heat "needs to be tangentially related to the objective",
and named talking to the vendor the highlight. Budget: this plan ≤ 2,500 words; the verdict ≤ 1,000.

This draft also proposes the change to the roadmap the owner's direction asks for (§9). Both are reviewed before
any code (`docs/code_review.md`, "Design reviews").

## 1. Decisions

| Id | Decision | Who, when |
|---|---|---|
| S2-1 | Slice 2 follows slice 1's verdict and uses its lane rules (`vertical_slice.md` §2): a throwaway prototype, `src/` untouched | proposed |
| S2-2 | The scenario: the alley with one wall of wood, a data center behind it holding an AI, and a dumpster fire that threatens both the wall and the vendor's stall | owner, 2026-11-24 |
| S2-3 | The AI is scripted, not Maxim: a behaviour tree with a voice, as the vendor is. No real Maxim agent runs before Phase 4's gate (O6, O15a, O29) | proposed |
| S2-4 | The player is a scientist with body modifications; Overdrive stays slice 1's heat debt, on while held (owner, 2026-11-24) | owner, 2026-11-24 |
| S2-5 | The AI acts only through the SEM components wired to its motherboard, each push costing heat in its rack and raising its exposure | owner, 2026-11-24, shaped here |
| S2-6 | Time-box: three weeks from the day slice 1's verdict merges; overruns cut scope (§7), never extend | proposed |

## 2. The question, and what would answer it

Pre-registered here, before anything is built, from slice 1's numbers. Each is read in free play only; a directed
check (slice 1's checklist, session 3) is reported apart and never counts.

- **H1, heat gets spent.** Overdrive seconds per minute in free play above slice 1's highest free-play value
  (0.2 s/min), in at least two of three sessions. The bar is the baseline's own spread, not a round number.
- **H2, the dilemma is felt.** The player's answer to "what were you trying to save, and why?" names a choice, and
  the log shows an action that served one stake at the other's cost.
- **H3, the minds matter.** The player talks to the AI or the vendor about the fire, and at least one exchange
  changes what the player does next (read from the log's order: a line, then a change of course within 10 s).
- **H4, the budgets hold:** no tick overrun, voice p95 under its timeout, as in slice 1.

A null on H1 or H2 is a result: it says the objective is not the missing piece, and the verdict says what is.

## 3. What slice 2 adds

### 3.1 The space

Slice 1's alley, 0.2 m grid, with:
- **A wooden wall** on the south side, at least 0.4 m thick (two cells of the 0.2 m grid; CLAUDE.md, thin
  features), between the alley and the data center.
- **The data center:** one room behind the wall, about 3 × 4 m, with a rack (the AI's motherboard), a fan, a
  sprinkler head, a door to the alley and a camera over it.
- **A dumpster** beside the wall, 2 m from the stall: the fire's fuel.
- The vendor's stall and the puddle stay where they are.

### 3.2 Fire

Slice 1's fuel budget (`vertical_slice.md` §3.3), unchanged as a law: the dumpster and the wall are fuel objects,
the wall with a burnable share of its box. The wall's burning is what threatens the room. No new fire law.

### 3.3 New physics, the least the dilemma needs

Each is a lumped node or an existing field, gamey and commented, as slice 1's heat debt was:
- **The room's air:** one thermal node fed by the wall's inside face (through the heat field, which already
  conducts) and by the rack, losing heat through the fan when it runs and through the door when it is open.
- **The rack:** slice 1's heat-debt node with its own constants, heated by the AI's pushes (§3.5) and the room,
  tripping at its own limit. A tripped rack is the AI unable to act.
- **Water:** the sprinkler is the vendor's douse at a fixed place, on the AI's command, with one tank.

Not in slice 2 (each is a Phase 2 field, and the question doesn't need it): smoke and visibility, sound, light,
convection, structural collapse of the wall. If a playtest shows the dilemma needs one, that is a verdict finding.

### 3.4 The player

Slice 1's body, Overdrive and actions (`move`, `kindle`, `strike`, `say`), plus:
- **`use`** on a thing within reach: open or close the door, run the fan, pull the dumpster away from the wall.
- Talking to the AI: `say` near the door or the camera reaches it, as near the vendor reaches the vendor.

### 3.5 The AI: scripted, with a voice

A behaviour tree with a value table, written down in its data file so the playtest can read what it was told to
care about. Its acts, each through a component on its motherboard:
- run the fan (moves heat out of the room, costs rack heat);
- fire the sprinkler (once, at the wall or the dumpster);
- open or lock the door;
- talk, through the camera's speaker.

Each act raises the rack's heat and an **exposure** count. Exposure is a number in slice 2, shown on the HUD; what
it costs is out of scope (§7), and the verdict says whether it mattered. The voice is slice 1's: a local model writes
its lines, never its acts. A line can't become an act; that held for the vendor and holds here.

### 3.6 The vendor

Slice 1's vendor, with its stall as a thing it values: it douses a fire near the stall, flees the radiant heat, and
answers what it is told. No homeostasis in slice 2 (§9.3 says where it goes).

### 3.7 Telemetry

Slice 1's log format, extended: the AI's state changes, its acts, rack heat, exposure and the room's air. Replay
reads the log's data, as slice 1's does. A session is one of the three only if its replay MATCHES.

## 4. Schedule

| Week | Builds | Exit |
|---|---|---|
| 1 | the space, the room's node, the rack, `use` | a scripted run lights the dumpster and the wall heats the room; replay MATCHES |
| 2 | the AI's tree and voice, its acts, exposure | the AI fans, sprinkles and talks unscripted by the player |
| 3 | tuning and three playtests | the verdict note |

## 5. Tests the lane keeps

Slice 1's (`vertical_slice.md` §5), plus: the room's node against its closed form (an exponential approach, as the
heat-debt node's); the AI's acts change the world only through the applier; a line never becomes an act; a session
log replays bit-identically.

## 6. Reuse

Slice 1 lives in `spikes/slice/` and is deleted at step 10's close. Slice 2 either extends it before then or copies it
to `spikes/slice2/`. Extending is less code; copying keeps slice 1's verdict reproducible. Open for review (§10).

## 7. Cut list

In order, when time runs short: the camera's speaker (the AI talks only by the HUD); the door; the fan; exposure's
display. The fire, the wall, the room, the rack and one AI act are the floor.

## 8. The verdict

`docs/plans/slice2_verdict.md`, ≤ 1,000 words, the owner's words quoted: H1 to H4 with their numbers; which stakes
the player chose and why; what the scripted AI could not do that a Maxim AI would have to (the asks for Phase 3);
what physics the dilemma lacked.

## 9. The change to the roadmap this asks for

The owner's direction (2026-11-24, quoted in `playtests.md`), proposed as roadmap entries, each recorded as a
decision once step 4 merges (O81):

### 9.1 The game's premise and objective

The novel ends with the creation of an AI; the game begins there. The player is a scientist with body modifications.
The AI reaches out through motherboards and the SEM components wired to them; slow or guarded networks (a
government's, a corporation's) cost it time, and every push risks exposure. Objectives are missions that touch the
world's entropy and the NPCs' homeostasis. Slice 2 is its first test. This belongs in `docs/roadmap.md` as a short
section ahead of the phases, and in `docs/book_to_world.md`'s handoff.

### 9.2 The AI's reach as a Phase 5 item

Phase 5 already holds hacking as a `target_effect` on another body's sensors. Proposed: a motherboard as an SEM
entity whose components it controls, its reach set by network, its pushes paid in rack heat. Overdrive generalises:
any SEM embodiment component can be overcharged, paid in heat (owner, 2026-11-24).

### 9.3 An economy of needs

Phase 5's action energy and homeostasis, extended: an NPC earns money, buys food, and turns it into the energy its
actions draw on. Risk named now: needs-driven NPCs with open goals did harm in shipped games until they were bound;
the first test is a closed scene with numbers, before any NPC in the open world runs on needs.

### 9.4 How Maxim values people

The owner's research aim: a person is the most important thing Maxim assigns value to, and the game is a safe place
to see how it does and to tune it. Proposed as a Phase 3 item, under Maxim's own process (a pre-registration and its
reviews; game runs never on Maxim's ledger), after a search of Maxim's `origin/main` for what it has and plans on
valuing external entities. Slice 2's scripted value table is the baseline it is compared with.

### 9.5 Tiles that combine

A tile, once finished, should stitch to another so both can be played across the seam. Proposed: the tile design
(`docs/design/tile_and_client.md`) states the seam's contract (what crosses, in what units, each tick) before a
second tile is built, and two stitched tiles must give the outcome one tile of their union gives.

## 10. Open questions for the review

1. Is slice 2 worth building, or does slice 1's verdict already say enough to go straight to Phase 2 and 4?
2. Extend `spikes/slice/` or copy it (§6)?
3. Does the dilemma need a physics measure §3.3 leaves out (smoke hiding the fire's size, sound carrying the alarm)?
4. Is a scripted AI a fair stand-in, or does it teach the wrong lesson about what a Maxim AI would add?
5. Are H1 to H3 measurable as written, and are their bars derived honestly?
6. Is §9 the right home for each idea, and does any of it duplicate what the roadmap or Maxim already plans?
