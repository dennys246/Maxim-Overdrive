# Engine components: what a general engine has, and what this game must own

**What this is.** An input for the third planning session (`docs/roadmap.md`, "The next steps after `v0.1.0`"),
written 2026-12-11 at the owner's ask. It proposes; nothing here is a contract. Each component either points at the
document that already owns it, or names the design that would. The owner's questions are §4.

**The owner's idea (2026-12-11, paraphrased).** Creators should be able to build content and test it against Maxim
NPCs, which needs the components a general engine such as Unreal ships: a level editor, audio, animation and the
rest. The owner also wants to learn how each works while it is built.

**Checked** at Overdrive `19688e1` and Maxim `b96c6bc09`. The live Overdrive sessions were asked what they are
building, so this note links their work rather than restating it: the remote-play session (PR #124, its Phase 9),
the creator-content session (`docs/plans/creator_content_note.md` on `phase1/creator-content-note`, not yet merged;
cited as CC1–CC9) and the spec-generator session (PRs #122, #123; no overlap).

## 1. The split, and the verdict

A general engine bundles rendering, a game loop, physics, audio, animation, UI, input, an editor, an asset pipeline,
networking, saves and profiling. This game takes **Godot for the presentation half** and **owns the simulation half**
(`architecture.md`). Read that way, most of the list is already placed:

| Component | Who does it | Where it is owned | State |
|---|---|---|---|
| Rendering, UI, input, cameras, particles | Godot | `client_rendering.md` | built for one tile |
| Physics and destruction | ours (cells and laws) | `world_model.md`, `sim_core.md` | built, growing |
| World object model | ours (fields, laws, regions, SEM entities) | `sim_core.md` §5.1 | built |
| Save and load | ours (replay plus checkpoint) | `sim_core.md` §14, `boundaries.md` §6.2 | built (tier 1) |
| Automated tests | ours | `CLAUDE.md` | strong |
| Navigation | ours, below the agent | `tile_and_client.md` §2 | designed, step 5b |
| Animation | Godot draws, server poses | body standard; CC5 | proposed |
| Creator scripting | none: composed mechanisms | CC6 | proposed |
| Asset import | ours, a gate | CC8 | proposed |
| Multiplayer netcode | ours | Phase 9 (PR #124) | proposed |
| Packaging and export | Godot | PR #124 (Windows preset) | started |
| **Level editor** | — | **none** | **gap (EC1)** |
| **Content test harness** | — | **none** | **gap (EC2)** |
| **Audio playback** | Godot | **none** | **gap (EC3)** |
| **Profiling and budgets** | — | B5 | **open since Phase 0 (EC4)** |
| **Streaming far tiles** | — | Phase 8's seam bullet | **contract question open (EC5)** |

**Verdict.** We should not build an engine's subsystems where Godot has them. The work that is ours is five
bridges and one harness, listed in §3, plus decisions about places where the architecture and a creator's needs
pull against each other (§4).

## 2. Navigation: settled here; Maxim leaves it to the body

The owner asked first whether Maxim plans paths. **It doesn't, by design.**

- **Searched** Maxim `b96c6bc09`'s `src/`, `docs/plans/` (archive aside) and `DECISIONS.md` for: pathfind, path
  planning, navigat, navmesh, A\*, waypoint, locomot, occupancy, place cell, grid cell, cognitive map. Found:
  - `src/maxim/_data/components/bodies/minecraft_player.yaml`: `avatar.move_to {x, z}`, "Pathfind to the given x/z
    coordinates". The game's library does the walking (mineflayer's pathfinder, named in
    `src/maxim/simulation/minecraft.py`). A long path times out as an *unknown* outcome, not a failure
    (`embodiment/backends/minecraft.py`).
  - `src/maxim/spatial/spatial_map.py`: a reachability grid over *image* coordinates for gaze and arm reach. It
    is not a map of the world.
  - `docs/plans/bio_faithful_roadmap.md`: "Place/grid coding: OPEN … not before" the robot's 1.3 perception
    work. `docs/plans/deferred/retrosplenial_spatial_frames.md` notes Maxim has no persisted spatial frame at all.
- **Not run.** This is a negative finding from the source, not a measured one. A run would add nothing, since
  there is no code path to run.
- **What it means here.** Overdrive's design already puts the walker below the agent: a 0.1 m walk grid, an
  8-connected A\* and path walking on the server (`tile_and_client.md` §2, step 5b), with walking as a body
  affordance (T6). The body standard's R2 says the same: the game-side controller plays the spinal role that
  Minecraft's pathfinder plays. OD-C11 already asks Maxim for egocentric movement and targets by percept, because
  `move_to {x, z}` is a GPS no body has.

**Three gaps remain, none Maxim's to fill:**
1. **Paths across tiles.** A\*'s cap is one tile's 4,800 nodes. A path through a seam belongs to the seam contract
   Phase 8 already requires before a second tile.
2. **Moving obstacles.** Phase 1 replans only on `imagine` and admin `set_material`. Bodies blocking each other,
   crowds and doors need a replanning rule. That belongs to step 5b's successor once more than one body walks.
3. **Where an NPC remembers things are.** Without place coding in Maxim, an NPC can walk to what it perceives
   but has no learned map of the district. That is Maxim's open gap, which the owner made a parallel Maxim line
   (O161, OD-C17).

## 3. Proposals

### EC1. A level editor as a Godot editor plugin that writes scene documents

- **What it is.** An `EditorPlugin` in a separate Godot tools project, in the same way `tools/godot_probes/` is
  separate, so the shipped client carries none of it. It places materials, objects, spawns and zones in metres,
  and writes the world's documents (`simcore/core/inputs.py`), never cells.
- **Validation is the server's.** The editor's output is untrusted input like any scene file. It passes the same
  file gates, the thin-feature rule and the support rule (D33), and a refusal is shown in the editor.
- **Play-in-editor.** The editor starts a local host with the documents and draws its frames with the real client
  code. What a creator sees is the real simulation, not an editor-side preview. That is the reason Unreal and Godot
  edit inside the engine.
- **Owner:** a new design, `docs/design/authoring.md`, reviewed with Bio-faithful integration and Trust boundary
  among its lenses. **Trigger:** the scene format the content store freezes (CC2's names), and step 5b's actor
  table for spawns.

### EC2. A content test harness: a scenario, a run, a report

- **What it is.** A scenario file holds a world's documents, scripted intents and expectations, where an
  expectation is an observer over frames (CC6's "an objective is an observer"). The harness runs the scenario
  headless and writes a report.
- **Two halves, because NPCs are not deterministic.** A tier-1 replay reproduces the *world* bit for bit from a
  log. A fresh run with agents differs, because the agents' choices come from models (`boundaries.md` §6.3).
  - The **world half** is deterministic: physics outcomes, the asset checks CC8 runs at import, and
    reachability (can a body walk from the door to the counter?). It runs in CI.
  - The **NPC half** is statistical. It runs N times with recorded seeds, reports rates with intervals, and opens
    each run in the NPC inspector (`npc_inspector.md`). It is a tool, never a pytest test, since tests make no
    model calls.
- **Owner:** the same design as EC1, or its own section of it. **Trigger:** EC1's design.

### EC3. Audio playback on the client

- **What it is.** Godot's audio server mixes and positions sound. What's missing is a client section that says
  which snapshot channels and events make sound, and how.
- **Two sources, kept apart.** The *sound field* (Phase 2) is physics that NPCs hear. *Presentation sound* is
  the procedural impact and burn sounds of Phase 6, plus CC1's decoration if the owner rules for it.
- **The early case.** Fire already reaches the client as channels, so the client could play a crackle from them
  today. NPCs hear nothing until the sound field exists, so this would be a player-side divergence, which must be
  named as one (§4 Q4).
- **Owner:** a section in `client_rendering.md` written by a client step. Under the word budget, it moves text
  out rather than growing the document. **Trigger:** the owner's Q4.

### EC4. Profiling and budgets before tools that run the simulation live

- B5 has been open since Phase 0. The heat law alone costs about 0.7 s of CPU per 0.5 s of world time at
  1.92 × 10⁶ cells (`long_term_features.md`, Performance). Play-in-editor and the harness's N runs both multiply
  that cost.
- **Proposal:** B5's benchmark and regression gate land before EC1's build: deterministic work counters as the
  primary gate (`work.py`), wall time reported. **Owner:** B5. **Trigger:** EC1's design.

### EC5. What a tile no player is in does

- This is the classic streaming question. Engines unload what nobody sees, or simulate it more coarsely.
  World_model D21 rules out coarser far cells. NPCs living real lives rules out freezing them, and compute rules
  out running every tile at full fidelity in a large world.
- **Proposal:** Phase 8's seam contract also states a far-tile policy, measured on EC4's counters (Q5).

### What this note leaves to its owners

Animation (CC5, the body standard), creator scripting (CC6), asset import (CC8) and netcode (Phase 9) keep their
owners. Client-side prediction is already ruled out: `client_rendering.md` §3.1 (T9) allows interpolating drawn
motion behind a 100 ms buffer and forbids the client moving bodies itself. Phase 9 revisits only the buffer's length
over internet round trips, a latency number, not a new rule. Localization and accessibility beyond "never colour alone" wait
for the first player-facing text. Cinematics are dropped unless the story asks for them.

## 4. Questions for the owner

**Ruled (owner, 2026-12-11; O161):** Q1 to Q5 as recommended. Q6 is changed: the mental map becomes a parallel
Maxim line now, a new memory bio-system that extends vision (OD-C17), with a deep dive asked of Maxim's 1.3.6
merge-train session.

| # | Question | Recommendation |
|---|---|---|
| Q1 | The editor's form: a Godot editor plugin (desktop, creators and collaborators), an in-game build mode through intents (anyone on a server), or both? | The plugin first. An in-game build mode needs Phase 9's per-object permissions (CC9) and goes through `imagine`'s gate, so it comes later |
| Q2 | When to schedule EC1 and EC2 | The design after the third planning session places it, built after step 5b and EC4. Not before slice 2's verdict, since the scene format may still move |
| Q3 | What a creator's "it works with NPCs" means | A deterministic world half in CI plus a statistical NPC half with a cost budget per run. Never a pass/fail on one agent run |
| Q4 | Play presentation sounds, such as fire crackle from fire channels, before the sound field exists? | Yes, recorded as a named player-side divergence, removed or matched when the sound field lands. NPCs must not get a channel the player lacks, nor the other way round, without a record |
| Q5 | Far tiles: all at full fidelity, dormant until a body or a field crosses the seam, or caught up on entry? | Decide in Phase 8's tile design, from EC4's measurements. Lean: full fidelity while compute allows, dormancy only where a closed-form quiescence test proves nothing changes (fire_solid's quiescence question is the same physics) |
| Q6 | Where an NPC's learned map of places lives | Maxim's (place coding is its open gap). File under Phase 3 when Phase 4 NPCs first need to reach an unseen place; until then, targets by percept (OD-C11) |
