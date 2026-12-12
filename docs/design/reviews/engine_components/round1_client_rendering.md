# Client and rendering lens: engine-components note, round 1 (`phase1/engine-components-note` at 5a2b2b6)

Scope: `git diff origin/main...HEAD`, which adds `docs/plans/engine_components_note.md` (EC1 to EC5, §4's questions), the
"Engine components" section of `docs/roadmap.md`, and O161. This is a design-level read: no client code changes, but EC1
(the editor), EC3 (audio), the prediction paragraph and EC5 will trigger this lens once built. Read against
`docs/design/client_rendering.md` (whole), `client_objects.md` §3 and §5, `decisions/client_rendering.md` (T8, T9),
`decisions/world_model.md` (D21), `tile_and_client.md` §2.2 (events), the `client/` tree, `scripts/godot_check.py`,
`client/tests/load_all.gd`, B5, B6, B7, B25, B26, and `origin/phase1/remote-client` (O155) for Phase 9.

One probe was run (Godot 4.7.2.stable.official.ed1daf0bf, headless, HOME moved into `<scratchpad>`): a throwaway
project with `client/project.godot`'s `[debug]` section copied in, two `@tool extends EditorPlugin` scripts under
`addons/ed/`, one typed and one untyped, loaded by a copy of `load_all.gd`'s check under `-s`. Results: the typed
plugin loads and `can_instantiate()` is true; the untyped one fails with "has no static return type (Warning treated as
error)" and "Variable "x" has no static type", and `can_instantiate()` is false; `ClassDB.class_exists("EditorPlugin")`
is true and `Engine.is_editor_hint()` false under `-s`. So the B6 load step *can* hold editor-plugin code, if the code is
inside the project it checks. Nothing about export templates, Play or audio was run.

## Findings

### SHOULD-FIX 1: `docs/plans/engine_components_note.md::EC1` (first bullet): the analogy puts the editor outside the B6 gate
**Defect.** EC1 places the plugin "in a separate Godot tools project, in the same way `tools/godot_probes/` is
separate". That precedent is exactly the code the gate does not check: B26 says `tools/godot_probes/` "is outside the
gate on purpose … so parse rot or a newly promoted warning there shows only at this rerun". `godot_check.py` checks one
project (`scripts_in(project)` walks `client/` only), and `tests/test_client_project.py` reads only
`client/project.godot`'s warnings. Note too that Godot's defaults exempt `res://addons` (§7.2), which is where an
`EditorPlugin` conventionally lives, so a new project created the ordinary way is untyped-by-default in exactly the
plugin's directory.

**Failure scenario.** The editor is built as a separate project with Godot's default `directory_rules`. Its `@tool`
scripts run untyped and are never loaded by the gate; a rename in `addons/engine/` that the editor reuses breaks the
editor silently until a creator opens it. CLAUDE.md's "GDScript is fully typed, with typed-GDScript warnings as errors"
then holds for the game and not for the one tool every creator uses.

**Fix (partly verified).** State in EC1 (and as a contract in `authoring.md` when written) that the editor's GDScript
is under the B6 gate: either it lives in `client/` (say `client/addons/<editor>/`, excluded from the export preset), where
the probe above shows the current load step already catches untyped plugin code (verified for load only, not for
`_enter_tree` running), or `godot_check.py` gains the tools project as a second checked project with its own
`project.godot` test. Which of the two is a design choice; the note should not cite the out-of-gate precedent.

### SHOULD-FIX 2: `EC1` ("Play-in-editor"): the process model is unstated and the separate project contradicts "the real client code"
**Defect.** "The editor starts a local host … and draws its frames with the real client code." In Godot 4, Play runs
the *open project's* main scene as a separate OS process (the editor can embed its window in recent 4.x releases;
from memory, to verify on 4.7.2). A separate tools project's Play runs the tools project, not `client/`. The real client
code then reaches the editor only by copying or linking `addons/engine/` into the tools project (two copies that drift,
and a `class_name` clash if both are imported) or by the plugin launching the client project as its own process
(`OS.create_process` with `--path client`). The note also says "That is the reason Unreal and Godot edit inside the
engine"; Unreal's play-in-editor runs in the editor process, Godot's does not, and for this game Godot's model (a
separate client process plus a separate host process, O155's "the host is its own process") is the one that fits.

**Failure scenario.** The editor vendors `addons/engine/` to make Play work. Step 8's shader changes land in `client/`
only; creators test their rooms against the old renderer and the old decoders, so "what a creator sees is the real
simulation" is false while every gate is green. Or the editor crashes and the host it started keeps running with its token and port.

**Fix (unverified).** EC1 names the processes: editor, client (the shipped `client/` project, launched), host
(launched with a per-launch token, stopped on every editor exit path). It lists both launches and the host's lifetime
as probe items (SHOULD-FIX 9).

### SHOULD-FIX 3: `EC1`: the edit-time view is unspecified, leaving room for a client-side second construction
**Defect.** Play-in-editor is specified to use the real host. Placing objects *before* Play is not: what does the
editor's viewport draw for a wall the creator just dragged? The only truthful source of cells is the server's
construction (`scene.py`: volume overlap, the thin-feature and support refusals). An editor that rasterises its own
documents into a preview volume is a second implementation of construction on the client; it is not feedback in the
narrow sense (it writes documents, not cells) but it shows a world the server will not build.

**Failure scenario.** A creator draws a 0.15 m partition. The editor's preview shows it, because the preview
rasterises by cell centre; the host refuses it under the two-cell thin-feature rule at 0.2 m, or deposits it by
volume overlap into different cells. The creator learns the wrong geometry and files a "bug" against the server.
Picking (`dda.gd`) in the editor needs cells too, so the preview becomes the thing picks hit.

**Fix (unverified).** EC1 states that every cell the editor shows comes from a host frame (each edit round-trips through
the host's construction, or Play is the only cell view), and that anything drawn before that is a labelled gizmo or
proxy that is never rasterised to cells and never written.

### SHOULD-FIX 4: `§3 "What this note leaves to its owners"`: T9's scope is misstated, and §8's latency budget is a rule
**Defect.** The note says client-side prediction "is already ruled out: `client_rendering.md` §3.1 (T9) …" and that
"Phase 9 revisits only the buffer's length … a latency number, not a new rule". T9's record reads "No client-side
prediction **in Phase 1**" (`decisions/client_rendering.md`). It does not rule prediction out for Phase 9; it scoped it
away. And §8's "Input to photon ≤ 220 ms worst" is a budget derived for loopback (§3.1: 0–100 ms to the next tick,
100 ms buffer, 17 ms frame). Over a tunnel or the internet each `move` adds a round trip that no buffer length removes,
because the client waits for the server to move the body.

**Failure scenario.** A guest on the owner's tailnet (O155) at 80 ms round trip presses W. Worst input-to-photon is
about 300 ms, past §8's 220 ms bar; at 150 ms internet round trip, about 370 ms. Phase 9 reads this note, believes the
question is closed, tunes the buffer, and either ships a budget miss or loosens §8 without a decision.

**Fix (unverified).** Rewrite the paragraph: T9 holds for Phase 1; Phase 9's design decides input latency for remote
players, either by a new §8 budget for remote sessions (an owner decision) or by amending T9 to allow drawn-only
prediction of the player's own body. Note that §3.1's "may not" column forbids moving by the client's *own collision*
and *sending* positions; prediction that only draws and is reconciled to the server's actor table is visual, so the
lens does not object to it in principle, but it needs the owner's amendment of T9.

### SHOULD-FIX 5: `EC3` ("What it is"): impact sounds need data the wire does not carry, and no protocol owner is named
**Defect.** EC3 asks for "a client section that says which snapshot channels and events make sound". Checked what
exists:
- *Burn* sound is derivable from the wire: `segments` carries `ignited_fraction` and `surface_temperature_c` per
  segment (`client_objects.md` §3.3), and the object geometry rows place them. A crackle can be positioned and scaled
  from snapshot data alone. Clean.
- *Impact* sound is not: `tick` events are `arrived`, `path_blocked`, `pilot_ended` (`tile_and_client.md` §2.2); the
  `welcome` material table v1 carries "ids to names and colours" (§4.1), with no acoustic property; cell frames go only
  when the cells change, at most 2 Hz (§4.1).

`architecture.md` and Phase 6 promise "impact and burn sounds synthesized from material properties".

**Failure scenario.** A client step writes EC3's section and implements impacts by diffing `crack` between frames.
The sound lands up to 500 ms after the break (frames at 2 Hz), with no magnitude and no material pair, so every
impact sounds alike and late; a large audio-visual offset reads as lag, not as a sound. Or the client hard-codes
per-material sound parameters in `client/game/`, which is a second material table keyed by id that drifts from the
server's.

**Fix (unverified).** EC3 says plainly that impact sound needs a protocol change: an event or table carrying the
impact's position, magnitude and materials, and acoustic columns in the material table (or a server-derived sound
asset per material, Phase 6). Owner: the wire as the client reads it (`client_rendering.md` §4.1, with
`tile_and_client.md` §3.3 for events), versioned under §4.1's bump rules. Only burn sound is available "today".

### SHOULD-FIX 6: `EC3` and `§4 Q4`: the divergence record has an owner already, and "matched" later is unspecified
**Defect.** Q4 (ruled in O161) says presentation sound plays as "a named player-side divergence" but names no place.
`client_objects.md` §5.4 ("What the player sees that no NPC senses") already owns exactly that list: four visual cues,
each OPEN against OD-C8, with the rule that a perception bar must cite it. A second list elsewhere would break "one
owner per contract". Then "removed or matched when the sound field lands": matching needs either a per-listener sound
channel on the wire (the player's ears read the server's field, as an NPC's do) or the client running propagation
itself. Godot's `AudioStreamPlayer3D` attenuates by distance and does not occlude through geometry by default (from
memory, to verify), so a client-positioned crackle is heard through a wall that the Phase 2 field would block.

**Failure scenario.** The player hears a fire through a concrete wall that an NPC beside them cannot hear. The player
concludes the NPC is deaf or broken, and a playtest finding blames Maxim's audio localisation for a divergence the
client created.

**Fix (unverified).** EC3 records the crackle (and through-wall hearing) in `client_objects.md` §5.4's list, widened
from "sees" to "senses" by its owner, and states that when the sound field lands the player's audio is driven by a
server channel at the listener, a wire addition owned as in SHOULD-FIX 5, not by client propagation.

### SHOULD-FIX 7: `EC5` and `§4 Q5`: D21 is misread in both directions, and the lean makes fidelity depend on the machine
**Defect.** EC5 says "World_model D21 rules out coarser far cells" and "compute rules out running every tile at full
fidelity". D21 reads: "A machine's time budget may coarsen or sleep only regions where the outcome is provably
unchanged; otherwise the world dilates and says so." So D21 allows coarsening under proof, and its answer to "compute
doesn't allow" is dilation, which the note never mentions. Q5's lean, "full fidelity while compute allows", makes what
a far tile simulates depend on the host's hardware unless it is held to D21's proof.

**Failure scenario.** A host on a laptop sleeps tile B because it is short of compute; a host on a rig runs it. A fire
smouldering in B grows on the rig and not on the laptop. Two hosts of the same world diverge in outcome class, which
breaks "every machine simulates one truth" (world_model D20) and turns a rig profile into a physics profile.

**Fix (unverified).** EC5 cites D21 as written: far tiles may sleep or coarsen only where a quiescence proof holds, the
same on every machine; otherwise the world dilates. Drop "while compute allows" from Q5's lean, or tie it to dilation.

### SHOULD-FIX 8: `EC1`, `EC3`: the engine/game split is unstated for the editor and for audio
**Defect.** `client/addons/engine/` is Apache-2.0 and must not depend on `client/game/` (rights reserved); the check is
still open (B25: global `class_name` makes the dependency free). The editor needs game data (`palette.tres`,
`recipe_palette.tres`, `cutaway.tres`) to draw materials and walls, and audio splits the same way: the mapping from
channels to sound parameters is engine, while per-material sound settings and any sound assets are game
(`ASSETS_LICENSE.md`: audio is rights reserved, apart from `content/poc/`). The note does not say which half either
lives in.

**Failure scenario.** A generic editor (which creators would reasonably expect to be Apache-2.0 engine code) refers to
`Palette` by `class_name`; it parses, B25 has no check, and the engine half now cannot ship without the game's
rights-reserved data.

**Fix (unverified).** EC1 and EC3 name the half each piece belongs to, and B25's check becomes a precondition of EC1's
build.

### SHOULD-FIX 9: whole note: no Godot claim is marked for a probe
**Defect.** The note's Godot claims are few and general ("an `EditorPlugin`", "Godot's audio server mixes and positions
sound"), but EC1 and EC3 rest on behaviour this project has learned to measure before relying on (B26,
`research/godot_probes.md`; several §9 rows found engine defaults that differ from the documentation). None is marked
*to verify* or routed to `tools/godot_probes/`.

**Failure scenario.** `authoring.md` is designed on "the plugin's files are excluded from the export" and "the plugin
can start and stop a host process", neither measured on 4.7.2; the first build step finds otherwise and the design
reopens after review.

**Fix (unverified).** The note (or `authoring.md`'s first section) lists the probes owed before contract: plugin code
excluded from the Windows preset (PR #124's) and absent at runtime; `OS.create_process` for host and client from the
plugin, and the host's fate when the editor quits or crashes; Play's process and window on macOS and Windows at 4.7.2;
`AudioStreamGenerator` fed from GDScript (samples per frame before the 16.7 ms frame budget suffers); the audio driver
under `--headless` and in the golden image (goldens must not depend on it); `AudioStreamPlayer3D` occlusion. My probe
above settles only the load-and-type half of the first item.

### NIT 1: `EC4`: B5's client rows go unnamed, and play-in-editor draws through them
EC4 names only the server's deterministic counters (`work.py`). B5 already carries the client's §8 rows, measured
broken: `VolumeTextures.bricks` 14–46 ms and `CellSnapshot.region_cell_bounds` 98–166 ms against a 3 ms
decode-and-upload budget. Play-in-editor and the harness's visual runs draw through that path, so a creator's first
impression is a 2 Hz stutter. **Fix (unverified):** say that "B5 lands before EC1" includes its client rows. The EC4
figure (about 0.7 s of CPU per 0.5 s at 1.92 × 10⁶ cells) matches `long_term_features.md`, Performance, and B5: checked
clean, and stated as measured.

### NIT 2: `EC1` ("a refusal is shown in the editor"): never by colour alone applies to the editor too
A refused placement tinted red, or zones told apart by hue, is state shown by colour alone in the tool creators use
most. **Fix (unverified):** the refusal is shown with its code and text (`refusals.py` codes), and zones and spawns by
outline or glyph as well as colour; say so in EC1.

### NIT 3: `EC1` ("writes the world's documents"): a GDScript writer is a second implementation of a versioned format
The documents are read by `simcore/core/inputs.py` through `schema.py`; a GDScript writer is a second producer of each
format. §3's WT-S11 already found `JSON.stringify` writes `5500.0` for a float. **Fix (unverified):** `authoring.md`
requires a round-trip fixture through the Python reader for each document the editor writes, and the editor writes
the format's current version and refuses to open an unknown one.

### NIT 4: `§1` table ("Streaming far tiles") and `EC5`: the client half of streaming is not separated
"Streaming" in engines usually means what the *client* loads and draws; EC5 is about what the *server* simulates. The
client half (what a client is sent from tiles other than its own, under §4.3's 3.5 MiB join cap, with delta frames and
partial uploads still unsettled in §11) has no owner in the note. **Fix (unverified):** name it as Phase 8's client
question, owned by `client_rendering.md` §4, and keep it display-only (a reduced view sent to a client changes no
physics, D20).

### NIT 5: `EC3`: no test method for audio, and no tier statement
Goldens are images; the audio driver is a dummy headless. **Fix (unverified):** the mapping from channels to sound
parameters is a `RefCounted` with unit tests (§7.1's pattern), and EC3 says whether tiers change only voice count and
quality ("same apart from detail").

### NIT 6: `EC3` ("a section in `client_rendering.md`"): that document is frozen
`client_rendering.md` is "v3, frozen (owner T13, 2026-11-18)", and §11 lists audio as not settled there. A new section
is a design change to a frozen document: it needs the owner's unfreeze and a design review (this lens, Wire integrity,
Bio-faithful), not only a client step. **Fix (unverified):** say so in EC3's owner line, or give audio its own short
design that `client_rendering.md` §11 links to.

## Checked clean

- **Nothing in the note lets the client compute something that feeds back.** Play-in-editor uses the real host
  (EC1); the editor writes documents that pass the server's gates, never cells; the harness's world half runs headless
  on the server. SHOULD-FIX 3 is about what the editor *shows*, not what it writes.
- **Animation row** ("Godot draws, server poses"): agrees with §3.1's "Interpolate poses; animate from `facing` and
  motion" and CC5 (`origin/phase1/creator-content-note`: animations "play only within the server's current posture").
 
- **The prediction paragraph's description of §3.1** (a 100 ms interpolation buffer; the client may not move bodies by
  its own collision) is accurate; only its scope (T9 is Phase 1) and the "not a new rule" claim are not.
- **Rig profiles:** nothing in EC1 to EC4 adds physics per tier; EC5's lean is the one place it could (SHOULD-FIX 7).
- **Word budget:** the plan is 1,916 words (`wc -w`), under 2,500.
