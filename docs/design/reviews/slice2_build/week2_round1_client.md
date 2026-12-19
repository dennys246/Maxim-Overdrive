# Slice 2 build, week 2, round 1: Client and rendering

Reader: Client and rendering lens (`docs/code_review.md`, its row). Diff: `git diff origin/main..HEAD --
spikes/slice2/godot` on `phase1/slice2` at 1aec19c: `shaders/voxel.gdshader` (the cut-away discard),
`shaders/glass.gdshader` (new), `scripts/voxels.gd` (a second, transparent MultiMesh for glass), `scripts/room_panel.gd`
(new: the room behind the window), `scripts/main.gd` (cut-away toggle, the AI's line label, the HUD's AI, tank and
exposure), `scripts/net.gd` (wire version). Server side read: `slice2_server/server.py::_welcome`, `_send_line`,
`_hear`, `view.py::client_state` and `SEE_THROUGH`, `alley.py` (room box, window, wall boxes), `data/ai.yaml`,
`data/npc.yaml`, `data/materials/core.yaml` (glass), `tests/test_slice2_room_readers.py`.

Everything ran in an export of HEAD under `<scratchpad>/review-client/export`, never in the worktree, with HOME and the
XDG directories moved into the scratch directory. Probes were edits to the export only, each restored and diffed
against the worktree after.

**Counts: BLOCKER 0, SHOULD-FIX 3, NIT 6.**

## What was run

1. **Does `godot_check` cover the spike? No.** `scripts/godot_check.py` defaults to `--project client`, and
   `prepush.sh` calls it with no argument. `spikes/slice2/godot/project.godot` says so on purpose ("separate from
   client/ so its code stays out of the client's gate"). The gate's only reach into the spike's GDScript is
   `tests/test_slice2_room_readers.py`, which regex-reads `room["..."]` keys out of `main.gd`; it never parses it.
   This is already open as **B62** (`docs/standards_backlog/B62-...`, lands with step 10; until then "each spike branch
   loads its own project by hand and reads the output"). Not a new finding. Week 2 widens what B62 leaves uncovered:
   a new class (`SliceRoomPanel`) and a new shader. I did B62's interim check by hand, below.
2. **`godot_check.py --project spikes/slice2/godot`** on the export: the import step is clean (no `ERROR` line, no file
   created outside `.godot/`); the load and tests steps fail only because the spike has no `tests/load_all.gd` or
   `tests/run.gd`. With `client/tests/load_all.gd` copied into the export's spike project: the load step passes, all
   scripts load with every typed-GDScript warning an error (the spike's `project.godot` sets them all to 2). The only
   remaining findings were "created `tests/load_all.gd.uid`" (my copy) and the missing `run.gd`.
3. **The guard is live.** A probe in the export's `room_panel.gd` that left `show_room`'s `air_c` unused printed
   `Parse Error: The parameter "air_c" is never used ... (Warning treated as error.)`, `main.gd` failed to compile,
   and the client came up as a blank grey frame. So warnings-as-errors holds, and a slip like that would reach a
   playtest with the gate green (B62's scenario, now shown on week 2's code).
4. **On the shipped path.** `python -m slice2_server serve --no-llm` (port 0) in the export, then Godot 4.7.2
   (windowed, the capture needs a renderer) with `-- --capture=<png> --frames=30` at several `--orbit` and `--look`
   values. Seven captures, no `SCRIPT ERROR`, `SHADER ERROR` or `Parse Error` line (only Godot's exit-time leak
   reports from the capture quitting). The welcome's `see_through`, `room_box` and `ai_camera` were read, the HUD
   showed `AI idle   tank full   exposure 0`.

## Findings

### SF1 SHOULD-FIX `room_panel.gd::build` (the `_lamp` and `_air` OmniLight3Ds): the room's light spills into the alley through the wall

**Defect.** Both room lights are `OmniLight3D` with `omni_range = size.length()` (about 6.4 m for the 4 × 3 × 4 m
room), no shadows and no cull mask. An omni light without shadows lights every surface in range that faces it,
walls or not. The lamp sits at server y 5.5 and the alley's floor, crates, stall and the bodies are 2 to 5.5 m away.

**Measured.** Probe: `_air.light_energy` plus 3.0, what `show_room` gives at 120 °C room air (0.03 per degree over
20). From the same camera (`--orbit=0 --look=4.4,3.0,1.9`), against the unprobed frame: the alley floor in front of the
wall, the crates' sides and the window's sill turn visibly orange-pink; inside the window the room barely changes.
The north faces of the alley's south wall are blue-tinted by the lamp at rest (frames from orbit 180).

**Failure scenario.** The dumpster burns, the room's air climbs. An orange wash spreads over the alley floor and the
stall, which reads as the fire's glow (the glow channel is the fire's own visual) or as heat at the stall, and it
appears through a solid wall whether or not the player looks through the window. The panel's air cue ends up shown
mostly outside the room, where it misreports what is hot. Not a feedback path (display only), but a visual that
says something false about the world.

**Proposed fix (unverified).** Put the panel's meshes on their own render layer and give both lights
`light_cull_mask` for that layer only (no shadow cost), or shrink the range to the room's half-diagonal and accept
some edge falloff. Re-run the same probe frame.

### SF2 SHOULD-FIX `room_panel.gd::_build_rack` and `_build_fan`: from the play camera the panel's state cues are out of sight

**Defect.** The window spans server z 1.2 to 2.4 in a wall at y 3.6 to 4.0. The camera sits 5.5 m from its target at
35° pitch by default (3.15 m above the body's chest-plus), so its sight lines through the window fall steeply. The
rack's six LEDs are at server z 1.5, 1.75 and 2.0 on its face at y 5.75; the fan is on the back wall at z 0.78 to
1.42, x 4.40 to 5.04, and the rack (x 3.9 to 4.5) stands in front of its west part.

**Measured.** Geometry: with the body 0.6 m from the wall, the highest sight line through the window's top inner edge
meets the rack's face at about z 1.57, so at best the lowest LED row shows; from 2 m out, about z 0.6, none. Captures
from the default camera (`--orbit=0`, body at spawn), from `--look=4.4,5.0,1.8` and from `--look=4.4,3.0,1.9`: through
the glass, the room's floor and a dark slab of the rack's lower half; no LED, lit or dark, in any frame; the fan at
most as a sliver. The panel itself is right: from a camera inside the room (`--look=4.4,9.0,-1.0`) the LEDs blink lit
and dark, the fan turns, the rack covers the fan's west third.

**Failure scenario.** The playtester stands at the window to see whether the rack is in trouble (plan S2-8: the rack's
lights, the fan, the air's glow). At the default tilt they see the floor and a black box; blink rate and darkness on
trip, the panel's two "not by colour alone" cues for the rack, never reach the screen unless they drag the tilt down
to near 10°. The HUD line still carries the numbers, so the state is readable, but the panel's purpose is lost at
the camera the game ships with.

**Proposed fix (unverified).** Put the cues where the sight lines land: LEDs low on the rack's face (around z 0.6 to
1.0) or on a low unit, the fan clear of the rack's x span; or move the rack nearer the window. Check with captures from
the default camera at 0.6 m and 2 m from the wall.

### SF3 SHOULD-FIX `voxels.gd::show_cells` (`_glass_is_one_box` false branch): one cracked or lost glass cell turns the whole pane into a striped artefact

**Defect.** The intact window is drawn as one box because, as the file's own doc says, cube-per-cell glass "z-fight[s]
into a sawtooth". The fallback runs whenever any glass cell has `crack != 0`, or any is gone (the bounding box no
longer fills), and then draws every glass cell, uncracked ones included, as the artefact-prone cubes. Glass can crack
in this slice: `core.yaml` gives it `fracture_energy_j_m3: 1.0e+6` and `degrade_above_c: 500`, and the player has a
strike.

**Measured.** Probe: the one-box branch disabled in the export (`and false`), same camera as SF1. The pane renders as
horizontal bands of light and dark blue-grey with vertical light streaks across all 96 cells, and the rack behind it
is lost. With the branch on, the pane is clean.

**Failure scenario.** A strike or the fire cracks one corner cell to crack 0.05. The next state flips the whole window
to the striped look, which reads as "the whole pane is shattered", while the cracked cell itself shrinks only 1.75%
(the glass shader ignores `INSTANCE_CUSTOM`, so no shading change), so the one cell that did crack is the least
visible. State shown by an artefact, not by the channel.

**Proposed fix (unverified).** Keep the intact cells merged (one box per maximal intact run, or the one box minus the
cracked cells' footprint drawn as separate shrunk cubes), and give cracked glass a shading change from
`INSTANCE_CUSTOM.y` (more opaque, darker edges) on top of the shrink. Alternatively draw the glass cubes with
`depth_draw_opaque`/`depth_prepass_alpha` and check whether the stripes are depth-order rather than coplanar
fighting: with `cull_back`, two neighbours' shared faces are never both front-facing, so the stripes are likely
instance-order dependent depth writes, not z-fighting (see N2).

## NITs

### N1 `voxel.gdshader`, `glass.gdshader`, `room_panel.gd::set_cut`: three cut-away rules that disagree

The voxels discard per cell above `cut_height`. The glass one-box is a single instance, so `v_centre` is the whole
pane's centre (server z 1.8, above the 1.6 m cut for a body on the 0.4 m floor): from a camera north of the wall the
entire pane vanishes, including its lower 0.4 m, leaving a slot between wall stubs that stay. In the per-cell
fallback the lower two rows stay. The panel's walls hide whole, with no height test, while the 2 m rack and the floor
never hide. Also, the doc and README say "walls between the camera and the body", but the rule is a half-space:
everything above the waist more than 0.5 m toward the camera goes, the stall and the south wall included when the
camera swings that way. Fine for a spike if the README says half-space.

### N2 `glass.gdshader` header comment: the stated reason for `depth_draw_always` is wrong

"depth_draw_always keeps the slab's own back faces from blending twice over its front ones" — `cull_back` already
removes back faces whatever the depth mode. What `depth_draw_always` actually does here is make the glass occlude
transparent things drawn after it (sorted by object centre); in this scene that is harmless (the flames and labels
are on the alley side), and in per-cell mode it makes the result depend on instance order (SF3). Fix the comment so
the next reader doesn't rely on it.

### N3 `main.gd::_build_scene` and `_on_welcome`: the AI's camera is never drawn

`_ai_speaker` is a bare `Node3D`; the plan's "camera with a speaker on the alley face" (§3.1) has no mesh, so the
player has nothing to walk up to, and the say box's "or to the AI near its camera" points at nothing. The server routes
words by distance to that point (3 m, `ai.yaml`); Wire B1 and Architecture A1 already report that the stall lies
inside that range (I get 1.4 to 2.3 m from chest points around the stall). The client half: draw the camera (a small
box at `ai_camera`), and the routing becomes at least visible. Display only.

### N4 `main.gd::_on_welcome`: the welcome's new keys have no reader test

`test_the_hud_reads_exactly_the_room_keys_the_server_sends` holds the state's `room` keys to `main.gd`, but nothing
holds `see_through`, `room_box` or `ai_camera` (only the server's `ai_camera` value is tested). A rename on either side
is a runtime error in `_on_welcome`, which stops before `_status = "connected"`, and the gate stays green (B62). The
same regex test over `message["..."]` in `_on_welcome` against `_welcome()`'s keys would close it.

### N5 `room_panel.gd::show_room`: the blink baseline is 20 °C, the rack rests at 40 °C

`_rack_heat` runs from 20 °C to the trip, so a rack at rest already blinks at 2.7 Hz and the "hotter, faster" range is
2.7 to 6 Hz. The server sends no rest temperature; a client constant for it (or the room's start) would give the cue
its full range. Also: at a steady 16 fps (or 8) the 4-blade fan at 4 rev/s advances exactly 90° a frame and looks
stopped (wagon-wheel), so "fan on" reads as "fan off" on a slow machine. A non-commensurate rate (say 3.3 rev/s)
avoids it.

### N6 `main.gd::_place_camera`: `--look` with fewer than three numbers errors every frame; the AI label sits 0.1 m off the wall

`p[0..2]` on a short `split_floats` result is an out-of-bounds error each frame (a capture aid; refuse it once in
`_ready`). Separately, `_ai_speaker` is at server y 3.5, 0.1 m from the wall's face at 3.6, and the label billboards
toward the camera with depth testing on: a wrapped three-line reply (about 0.5 m tall, 2.4 m wide) leaning back 35°,
or a camera orbited 30° or more off the wall's normal, puts part of the text inside the wall, where it is hidden.
Unverified (no AI line in my captures); `no_depth_test = true` on that label, or 0.5 m of standoff, would settle it.

## Checked and found sound

- **Nothing feeds back.** No new `_net.send` call. The cut-away, `--orbit`, `--look`, the panel and the glass are
  display only; the only new send-side text is the say box's placeholder.
- **Coordinates.** `SliceVoxels.to_godot(x, y, z) = (x, z, -y)` is used for `room_box`, the rack and fan bases, and
  `ai_camera` (through `SliceNet.vec3`). The room box (server x 2 to 6, y 4 to 7, z 0.4 to 4.4) lands behind the
  wall's back face at y 4.0; the panel's back wall at Godot z -7 is north; the LEDs at local +z 0.51 face the window;
  the fan's housing sits 0.02 m in front of the back wall with the blades in front of it. Confirmed in the inside
  capture. The glass one-box corners `lo·dx` and `(hi+1)·dx` match `_fill`'s `(i+0.5)·dx` centres. The AI label lands
  at camera z + 0.35 m (speaker 1 m down, label 1.35 m up).
- **The cut-away discards on the shipped path.** From a camera north of the wall (`--orbit=180`) the wall's cells
  above the waist are gone and its lower part shows; the panel's back and side walls are hidden. `MODEL_MATRIX`
  carries the MultiMesh instance transform in the GL Compatibility renderer, so `v_centre` is the cell's centre.
- **Transparency.** Glass is its own `MultiMeshInstance3D` with a `blend_mix` material, so it goes in the transparent
  pass after the opaque voxels and panel; an opaque cell beside glass counts as exposed (`_opaque`), so the wall's
  reveal and the room behind show through. Shadows are off on every light, so the cut's discard changes no shadow.
- **Not colour alone.** Rack: blink rate and dark on trip (motion and brightness); fan: rotation; air: light energy;
  glass: Fresnel edge brightening; AI, tank and exposure: words and numbers on the HUD. Cut-away and heat view state
  are words on the HUD.
- **Typing.** Every new declaration is typed; the two integer divisions carry `@warning_ignore`; Variant reads go
  through typed locals as `net.gd` prescribes; the load step above passed with every warning an error.
- **The pin.** The project's features are `"4.7", "GL Compatibility"`; I ran the pinned 4.7.2 build.
