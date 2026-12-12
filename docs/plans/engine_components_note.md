# Engine components: what a general engine has, and what this game must own

**What this is.** An input for the third planning session (`docs/roadmap.md`, "The next steps after `v0.1.0`"),
written 2026-12-11 at the owner's ask. It proposes; nothing here is a contract. Each component either points at the
document that already owns it, or names the design that would. The owner's questions and rulings are §4.

**The owner's idea (2026-12-11, paraphrased).** Creators should be able to build content and test it against Maxim
NPCs, which needs the components a general engine such as Unreal ships: a level editor, audio, animation and the
rest. The owner also wants to learn how each works while it is built.

**Checked** at Overdrive `19688e1` and Maxim `b96c6bc09`; review round 1 (six lenses,
`docs/design/reviews/engine_components/`) rechecked the Maxim facts at `cfc563733`. Two owners cited here are
proposed in open PRs, not on main: the remote-play phase (PR #124, its Phase 9) and the creator-content note
(PR #125, cited as CC1–CC9). The spec-generator work (#122, #123, #127) does not overlap.

## 1. The split, and the verdict

A general engine bundles rendering, a game loop, physics, audio, animation, UI, input, an editor, an asset pipeline,
networking, saves and profiling. This game takes **Godot for the presentation half** and **owns the simulation half**
(`architecture.md`). Read that way, most of the list is already placed:

| Component | Who does it | Where it is owned | State |
|---|---|---|---|
| Rendering, UI, input, cameras, particles | Godot | `client_rendering.md` | built for one tile |
| Physics and destruction | ours (cells and laws) | `world_model.md`, `sim_core.md` | built, growing |
| World object model | ours (fields, laws, regions, SEM entities) | `sim_core.md` §5.1 | built |
| Save and load | ours (replay plus checkpoint) | `sim_core.md` §9, §14 | replay and in-memory checkpoint built; save to disk is step 9 |
| Automated tests | ours | `CLAUDE.md` | strong |
| Navigation | ours, below the agent | `tile_and_client.md` §2 | designed, step 5b |
| Animation | Godot draws, server poses | body standard; CC5 (#125) | proposed |
| Creator scripting | none: composed mechanisms | CC6 (#125) | proposed |
| Asset import | ours, a gate | CC8 (#125) | proposed |
| Multiplayer netcode | ours | Phase 9 (#124) | proposed |
| Packaging and export | Godot | #124 (Windows preset) | proposed |
| **Level editor** | — | **none** | **gap (EC1)** |
| **Content test harness** | — | **none** | **gap (EC2)** |
| **Audio playback** | Godot | **none** | **gap (EC3)** |
| **Profiling and budgets** | — | B5 | **open since Phase 0 (EC4)** |
| **Streaming far tiles** | — | D21; Phase 8's seam bullet | **one question open (EC5)** |

**Verdict.** We should not build an engine's subsystems where Godot has them. The work that is ours is five
bridges and one harness (§3), plus decisions where the architecture and a creator's needs pull apart (§4).

## 2. Navigation: settled here; Maxim leaves it to the body

The owner asked first whether Maxim plans paths. **It doesn't, by design.**

- **Searched** Maxim `b96c6bc09`'s `src/`, `docs/plans/` and `DECISIONS.md` for pathfind, navigat, navmesh, A\*,
  waypoint, locomot, place, location, landmark, place cell, grid cell, cognitive map. Found:
  - `minecraft_player.yaml`: `avatar.move_to {x, z}`, "Pathfind to the given x/z coordinates", walked by
    mineflayer's pathfinder (`simulation/minecraft.py`); a long path times out as an *unknown* outcome
    (`embodiment/backends/minecraft.py`).
  - `spatial/spatial_map.py`: a reachability grid over image coordinates for gaze and reach, and a gaze memory
    behind the dormant `SpatialMemoryBridge` (D45); `similarity/place_code.py`, a sound-azimuth tuning code behind a
    flag, with no path integration (Exp 46); `memory_2s_d_situation_cue.md`'s same-place recall tier.
  - `deferred/retrosplenial_spatial_frames.md`: no persisted spatial frame today; its §3 proposes a transform
    layer over `memory/spatial.py`, "not a new bio-system with its own store", and excludes a metric map and grid
    cells. Its §4 triggers include T1 (place memory across motion), which nothing schedules, and T3
    (return-to-place), which `roadmap_1_4.md` says "fires at E2's DESIGN"; its §5 is a re-validation registry.
  - `bio_faithful_roadmap.md`: place and grid coding OPEN, "not before" the 1.3 perception fabric, itself
    deferred, so that wait has no date; its rows 42 and 87 give place coding two statuses.
    `modality_resolution_and_alignment.md` and `grounded_word_binding.md` hold the biology of frames and names.
- **Not run:** there is no code path to run.
- **What it means here.** The walker sits below the agent (`tile_and_client.md` §2, step 5b), with walking a body
  affordance (T6). OD-C11 decided to ask Maxim for egocentric moves and targets by percept (no draft yet), because
  `move_to {x, z}` is a GPS no body has.
- **A divergence, named (O163).** A planner over the true walk grid finds routes through places the NPC never saw.
  Route planning is hippocampal and prefrontal work, not the spinal role the body standard's R2 gives the
  controller, so this is an ANALOG: the body knows the map. With an allocentric target (`move_to {x, z}`, OD-C11)
  the agent still holds where; with a free route it doesn't hold how. It stays until the place memory (OD-C17)
  lands; then the planner plans only over places the NPC knows, by a game-side mask of what it perceived or by a
  channel from Maxim's memory, a choice OD-C17 asks. Maxim's Minecraft body has the same gap through mineflayer, a
  pushback in OD-C17. Step 5b's checklist carries it; lesson 66.

**Three gaps remain:**
1. **Paths across tiles:** the seam contract Phase 8 requires before a second tile.
2. **Moving obstacles:** bodies blocking each other, crowds and doors need a replanning rule, in step 5b's
   successor once more than one body walks.
3. **Where an NPC remembers things are:** Maxim's, as questions to its retrosplenial plan (OD-C17, O163).

## 3. Proposals

### EC1. A level editor as a Godot editor plugin that writes world documents

- **Where it lives.** An `EditorPlugin` in `client/addons/`, excluded from export, so the shipped game carries none
  of it while it shares the real renderer and stays under the typed-warnings gate (a typed `@tool` plugin loads
  under the client's settings; round 1, Client and rendering). It is engine half, so the game half injects its
  palettes, as `use_palette` does today; B25's check is a precondition.
- **What it writes.** Scene documents and the content documents CC2 names (`simcore/core/inputs.py`), in metres,
  never cells, and never `world_limits`, the action limits or the engine's material columns (`boundaries.md` §8.2). It is a second producer of the
  scene format, so the design adds a Python and GDScript round trip with committed fixtures, and amends
  `tile_and_client.md` §1.3's "repo-only" premise. A shared unit is data documents, never `.tscn`, `.tres` or
  `@tool` scripts, which can run code when opened (to verify by probe), and shared documents sit outside `res://`
  or under a `.gdignore`, so Godot's importers never run on them.
- **Validation is the server's.** The editor's output is untrusted input. Its checks are advisory, its refusals
  are not shown by colour alone, and the server's refusal decides. **Preconditions of the build**, none of which
  exists today: a thin-feature check, a scene cell budget before `Scene.build` allocates (T1-S6, partial in the
  gate registry), a support rule for authored objects (D33 covers imagined ones, after Phase 2), an export filter
  with a check that keeps the plugin out of a build, and a gate step that runs the enabled plugin's lifecycle code,
  which runs on every editor launch after the first import, where a fresh-import gate never sees it.
- **Play-in-editor.** Godot's Play runs `client/` in its own process; the editor starts a local host with the
  documents. The editor draws no construction of its own, so a creator sees the real simulation. An edit restarts
  the host and the Play session with a fresh token: no live edit or hot reload, which would change the world with
  nothing in the log to replay. The host dies with the editor. The launch's inputs (the host program, the document
  directory, token delivery, refusals back to the editor) get `boundaries.md` §5.3 rows in the design.
- **Owner:** a new design, `docs/design/authoring.md`, reviewed with Bio-faithful integration, Trust boundary and
  Client among its lenses; each Godot claim it relies on gets a probe in `tools/godot_probes/` (B26). **Trigger:**
  the content store's frozen scene format (CC2) and step 5b's actor table.

### EC2. A content test harness: a scenario, a run, a report

- **What it is.** A scenario extends `tile_and_client.md` §6.2's input script, which has no reader yet, into one
  versioned format with a schema and a gate row, since scenarios come from other machines. Its intents pass `boundaries.md` §6.1's pipeline, expectations are a closed vocabulary of observers over
  frames (CC6), and N and the cost cap come from the harness, not the file.
- **Two halves, because NPCs are not deterministic.** A tier-1 replay reproduces the world bit for bit; a fresh run
  with agents does not (`boundaries.md` §6.3).
  - The **world half** is deterministic: physics outcomes, CC8's asset checks and reachability. It runs in CI.
  - The **NPC half** is statistical: N runs, rates with intervals, each run open in the NPC inspector. Recorded
    seeds identify runs; they don't reproduce them (OD-I13). Each rate is paired with a deterministic check that
    the membrane carried the stimulus. It is a tool, never a pytest test. It needs Phase 4's NPCs and meets
    OD-C14's several-agent process. Free text a scenario hands an NPC passes CC7's gate.
- **Owner:** EC1's design. **Trigger:** EC1's design.

### EC3. Audio playback on the client

- **Two sources, kept apart.** The *sound field* (Phase 2) is physics NPCs hear. *Presentation sound* is the client's
  (Phase 6's impact and burn sounds; creator audio only through CC8's gate).
- **What the wire carries.** Burn crackle can come from the fuel tables' `ignited_fraction` once they reach the
  wire (`client_objects.md` §1, §3, designed, not built).
  Impact sounds need events the wire lacks (`tile_and_client.md` designs only arrived, path_blocked and pilot_ended), acoustic material
  columns, and timing finer than 2 Hz frames: a protocol change, owned by the audio step's design.
- **Parity** (O161 Q4): no NPC gets a channel the player lacks, nor the other way round, without a record. The
  audio design keeps that record beside `client_objects.md` §5.4's sight list, which closes against OD-C8, not the
  sound field. Matching it later needs a sound channel at the listener on the wire, and occlusion: Godot's 3D
  audio could let the player hear through walls NPCs can't (to verify).
- **Owner:** a client section; `client_rendering.md` is frozen (T13), so it needs the owner's unfreeze and a
  review. The design states the test method and that audio is the same at every tier.

### EC4. Profiling and budgets before tools that run the simulation live

- B5 has been open since Phase 0. The heat law alone costs about 0.7 s of CPU per 0.5 s of world time at
  1.92 × 10⁶ cells (`long_term_features.md`), and B5's client rows (bricks, `region_cell_bounds`) run over their
  3 ms budget. Play-in-editor and the harness's N runs multiply that cost.
- **Proposal:** B5's benchmark and regression gate land before EC1's build: deterministic work counters
  (`work.py`) as the gate, wall time reported. **Owner:** B5. **Trigger:** EC1's design.

### EC5. What a tile no player is in does

- This is the classic streaming question. Engines unload what nobody sees, or simulate it coarsely. Here
  `world_model.md` §1.2 (D21) already rules: a quiet chunk sleeps only where results are bit-identical, a law earns
  budget freedom only through its convergence test, and otherwise the whole world dilates, reported.
- **Open, for Phase 8's tile design** (O163): does whole-world dilation still work with many tiles, measured on
  EC4's counters, or must D21 be revisited there? The client half of streaming belongs to the same design.

### What this note leaves to its owners

Animation (CC5, the body standard), creator scripting (CC6), asset import (CC8) and netcode (Phase 9) keep their
owners. `client_rendering.md` §3.1 (T9) rules out client-side prediction in Phase 1 and allows interpolating behind
a 100 ms buffer. Over internet round trips §8's 220 ms input-to-photon budget breaks, so Phase 9 decides
prediction, not only a latency number. Localization and accessibility beyond "never colour alone" wait for the
first player-facing text. Cinematics are dropped unless the story asks for them.

## 4. Questions for the owner

**Ruled (owner, 2026-12-11; O161):** Q1 to Q5 as recommended. Q6 is changed: the mental map becomes a parallel
Maxim line now (OD-C17). **Ruled after review round 1 (owner, 2026-12-12; O163):** Q5's options are withdrawn,
superseded by D21 (EC5); OD-C17 becomes questions to Maxim's retrosplenial plan; O163 amends O161; the planner's map knowledge is a
named divergence (§2); EC1's preconditions and place stand, with Q1 and Q2 unchanged.

| # | Question | Recommendation |
|---|---|---|
| Q1 | The editor's form: a Godot editor plugin (desktop, creators and collaborators), an in-game build mode through intents (anyone on a server), or both? | The plugin first. An in-game build mode needs per-object permissions (CC9, routed to Phase 9 by #125's Q7) and `imagine`'s gate, so it comes later |
| Q2 | When to schedule EC1 and EC2 | The design after the third planning session places it, built after step 5b, EC4 and EC1's preconditions. Not before slice 2's verdict |
| Q3 | What a creator's "it works with NPCs" means | A deterministic world half in CI plus a statistical NPC half with a cost budget per run. Never a pass/fail on one agent run |
| Q4 | Play presentation sounds, such as burn crackle, before the sound field exists? | Yes, recorded as a player-only cue, removed or matched when the sound field lands |
| Q5 | Far tiles | Superseded by D21 (O163); Phase 8 answers EC5's one question |
| Q6 | Where an NPC's learned map of places lives | Maxim's, as questions to its retrosplenial plan and E2 (OD-C17) |
