# Slice 2 plan: the dumpster fire, a stall and a mind (folded with the owner's rulings, 2026-12-13 and 2026-12-17)

A second thin cut, after the first slice's verdict, to answer one question by playing: **does a shared threat
with conflicting stakes make the player spend heat, and make an NPC and an AI worth dealing with?** Slice 1's
answer was no objective, no pressure: in free play the owner held Overdrive 0.15 to 0.2 s a minute in two sessions
(`docs/design/reviews/slice_week4/playtests.md`), said heat "needs to be tangentially related to the objective",
and named talking to the vendor the highlight. Budget: this plan ≤ 2,500 words; the verdict ≤ 1,000.

The review (`docs/design/reviews/slice2/`, nine lenses) and the owner's rulings R1 to R9 on it
(`reviews/slice2/rulings.md`, filed as O117) are folded here. Where a ruling left a choice open, this plan makes one
and marked it **proposed**; the owner's rulings of 2026-12-17 (O136) settled those, and §10 lists what is left.

## 1. Decisions

| Id | Decision | Who, when |
|---|---|---|
| S2-1 | Slice 2 is a throwaway prototype in `spikes/` (O115) and changes nothing in `src/`. R2's moving and toggling region is its own core step, K1 (`kinematics.md` §7.1), after 5b; until K1 lands the door is cut (§7) | owner, R2 (O117) |
| S2-2 | The scenario: the alley with a wooden wall, a data center behind it holding an AI, and a dumpster fire that threatens both the room and the vendor's stall | owner, 2026-11-24 |
| S2-3 | The AI is scripted, not Maxim. No real Maxim agent runs before Phase 4's gate (O6, O15a, O29). It lists every input it reads, each an oracle or carried by a named component, and acts from a closed set. The player is a character in the world who influences the AI, never drives it: words reach it as requests mapped to that set, logged as data | owner, R1 (O117) |
| S2-4 | The player is a scientist with body modifications. Overdrive costs heat debt by default, and pain above a pain point below the trip (`world_v2.md` §10) | owner, 2026-11-24; R4 (O117) |
| S2-5 | The AI acts only through the SEM components wired to its motherboard, each push costing heat in its rack and raising its exposure | owner, 2026-11-24, shaped here |
| S2-6 | Time-box: four weeks from the first build commit (2026-12-13), to 2027-01-10; overruns cut scope (§7), never extend | owner, 2026-12-17 (O136) |
| S2-7 | The physics is the review's set: a ventilated room zone with a plume at the intake, line of sight for radiation, the stall as a fuel object, water with a cost. The wall is a barrier, not fuel; burn-through and smoke wait | owner, R3 (O117) |
| S2-8 | A glass window in the wall, drawn transparent and opaque to radiation's ray, which reads a property per material so transmittance can come later; a cut-away camera. Behind the glass the client draws a panel from the room's state in the snapshot (the rack's lights, the fan, the air's glow), never colour alone, since the room is a node, not cells | owner, R5 (O117); the panel, 2026-12-17 (O136) |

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

A null on H1 or H2 is a result: it says the objective is not the missing piece, and the verdict says what is. The
first fresh player plays slice 2 (R7, O112): session 1 is the owner's, sessions 2 and 3 two different players new
to the plan and the game, named before session 2 (O136).

## 3. What slice 2 adds

### 3.1 The space

Slice 1's alley, 0.2 m grid, with:
- **A wooden wall** on the north side (where the stall and the crate already stand), at least 0.4 m thick (two cells of the 0.2 m grid; CLAUDE.md, thin
  features), between the alley and the data center. It is a barrier, not fuel (S2-7).
- **A glass window** in the wall, so the player sees the room and the AI's acts, and a **cut-away camera** that
  lifts the wall's near face (S2-8).
- **The data center:** one room behind the wall, about 3 × 4 m, closed while the door is cut, with a rack (the AI's
  motherboard), a fan whose intake hangs at the end of a duct from the wall over the dumpster (O134), a sprinkler
  tank (§3.3) and a camera with a speaker on the alley face. The room is one air node, not cells (§3.3).
- **A dumpster** a metre off the wall, under the intake, so its fire rises as a free plume (O134): the fire's fuel,
  sized within the 500 kW cap (`actions.yaml`; the review's C3 gives at most 2.52 m² of exposed area).
- **The vendor's stall** as a fuel object, placed so a full dumpster fire reaches it with a stated margin (C5's
  critical distance, about 1.16 m at 500 kW). The puddle stayed where it was until session 5 moved it
  (`docs/design/reviews/slice2_build/playtests.md`).

### 3.2 Fire

Slice 1's fuel budget (`vertical_slice.md` §3.3), unchanged as a law. The dumpster and the stall are fuel objects;
the wall is not. No new fire law.

### 3.3 New physics, the least the dilemma needs

Each is a lumped node or an existing field, gamey and commented, as slice 1's heat debt was:
- **The room's air:** one thermal node, ventilated by the fan alone while the door is cut. The fan's air takes the
  plume's heat at the intake point in metres (Heskestad's correlations as CFAST's technical reference states them),
  never more than its share of the plume's entrained mass carries, and that heat leaves the fire's share for the
  cells (O134). It cools the room only while the intake is cooler than the room: a fire under the intake turns
  cooling into the threat. Nothing else ventilates the room; the heat field ends at the wall's back face (C1 shows
  conduction never reaches the room within a session).
- **The rack:** slice 1's heat-debt node with its own constants, heated by the AI's pushes (§3.5) and the room's air,
  tripping at its own limit. A tripped rack is the AI unable to act; the fan keeps its state (O134).
- **Radiation's line of sight:** one ray per source and target through the solid cells, each cell's material saying
  whether it passes; glass does not, for now. Open-air values are unchanged.
- **Water with a cost (O136):** one tank, two heads. The alley head douses the dumpster or the stall, as the
  vendor's douse does; the room head cools the room's air and wets the rack, which trips it. Either empties the tank. The room head is the conflict: the alley head alone saves both stakes.

Not in slice 2 (each is a Phase 2 field, and the question doesn't need it): smoke and visibility, sound, light,
convection as a field, the wall's burn-through and collapse. If a playtest shows the dilemma needs one, that is a
verdict finding.

### 3.4 The player

Slice 1's body, Overdrive and actions (`move`, `kindle`, `strike`, `say`). Above the pain point the player feels
pain, shown and logged; what pain costs beyond that is the planning session's, in its one owner (R4). `use` is cut
with the door (K1) and the dumpster's pull (K2, `kinematics.md` §7.2) until something within reach is left to use.
Talking: `say` names its listener, the vendor or the AI, chosen by the player; it reaches that listener within its own
range only, a slice simplification of speech heard by all in earshot (`npcs_and_sem.md` §5.2, `boundaries.md` §4.4
B-13). The server decides it when the words arrive, logs it and tells the player who heard (O199, `hearing.py`).

### 3.5 The AI: scripted, with a voice

A behaviour tree with a value table, written down in its data file so the playtest can read what it was told to
care about, and the list of inputs it reads (S2-3). Its acts, each through a component on its motherboard:
- run the fan (moves the room's air toward the intake's temperature, costs rack heat);
- fire the sprinkler, at the alley or the room (once, §3.3);
- talk, through the camera's speaker.

Each act raises the rack's heat and an **exposure** count. Exposure is a number in slice 2, shown on the HUD; what
it costs is out of scope (§7), and the verdict says whether it mattered. The voice is slice 1's: a local model writes
its lines, never its acts. A line can't become an act; that held for the vendor and holds here.

### 3.6 The vendor

Slice 1's vendor, with its stall as a thing it values: it douses a fire near the stall, flees the radiant heat around
obstacles to the refuge farther from it (O199), and answers what it is told. No homeostasis in slice 2 (§9.3 says where it goes).

### 3.7 Telemetry

Slice 1's log format, extended, at its own version: the AI's state changes, its acts, rack heat, exposure, the room's
air and the intake's temperature. Replay reads the log's data, as slice 1's does. A session is one of the three only
if its replay MATCHES.

## 4. Schedule

| Week | Builds | Exit |
|---|---|---|
| 1 | the space and window, the room's node and the plume, the rack, line of sight | a scripted run lights the dumpster, the fan draws the plume's heat into the room, and replay MATCHES |
| 2 | the AI's tree and voice, its acts, exposure, the sprinkler | the AI fans, sprinkles and talks unscripted by the player |
| 3 | tuning and three playtests | the verdict note |

## 5. Tests the lane keeps

Slice 1's (`vertical_slice.md` §5), plus: the room's node against its closed form (an exponential approach with
ṁc_p, piece by piece across the fan's switches); the plume against Heskestad's correlations as CFAST's technical
reference states them (validation, cited); a target behind the wall or the glass gets no radiation, and open-air values are unchanged; the stall
lights within its distance band at a margin; the sprinkler's state changes; the AI's acts change cells only
through the applier; a line never becomes an act; a session log replays bit-identically.

## 6. Reuse

Slice 1 lives in `spikes/slice/` and is deleted at step 10's close. Slice 2 either extends it or copies it to
`spikes/slice2/`. **Copy** (O133), under its own names, so slice 1's verdict replays stay reproducible
and its replay golden in `main`'s gate stays untouched (`next_steps/slice2.md` lists the wiring).

## 7. Cut list

Cut already: the door (until K1) and `use` (§3.4). In order, when time runs short (O136): the camera's speaker (the AI
talks only by the HUD); exposure's display; the cut-away camera; the room head, last because it carries the water's
conflict (§3.3). The fire, the wall and its window,
the room with its fan, the rack and one AI act are the floor.

## 8. The verdict

`docs/plans/slice2_verdict.md`, ≤ 1,000 words, the owner's words quoted: H1 to H4 with their numbers; which stakes
the player chose and why; what the scripted AI could not do that a Maxim AI would have to (the asks for Phase 3);
what physics the dilemma lacked.

## 9. Where the owner's direction went (R9)

§9's proposals are filed; each subsection points at its owner.

### 9.1 The game's premise and objective

`docs/roadmap.md`, "The game's premise and objective".

### 9.2 The AI's reach as a Phase 5 item

`docs/roadmap.md` Phase 5, "The AI's reach", for a design document.

### 9.3 An economy of needs

`docs/roadmap.md` Phase 5, "An economy of needs", with its closed scene first.

### 9.4 How Maxim values people

Phase 3's OD-C15 and OD-C16 (`docs/roadmap.md`), under Maxim's process; slice 2's value table is the baseline.

### 9.5 Tiles that combine

`docs/roadmap.md` Phase 8, the seam's contract in `tile_and_client.md` before a second tile.

## 10. Open for the owner

Ruled on 2026-12-17 (O136): the time-box (S2-6), the tank (§3.3), the cut list's order (§7), the players (§2), the
window's panel (S2-8), and slice 1's redacted logs, which stay in `spikes/slice/playtest_logs/` and are cited by the
commit that holds them, so step 10's deletion loses nothing git keeps. Copy or extend was ruled O133. Still open:
`use` cut with the door (§3.4), which the brief treats as cut and no ruling names.
