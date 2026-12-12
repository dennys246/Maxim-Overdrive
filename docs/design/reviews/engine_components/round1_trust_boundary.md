# Engine components, round 1: Trust boundary

Scope: `phase1/engine-components-note` at 5a2b2b6 against `origin/main` (20492e9): the new plan
`docs/plans/engine_components_note.md`, its roadmap section ("Engine components") and decision O161. Read:
`docs/code_review.md` (Trust boundary lens, "Design reviews"), CLAUDE.md, the diff, `boundaries.md` §5.3, §5.4, §6.1
and §8.2, `src/simcore/core/inputs.py`, `scene.py`, `imagination.py` (budget and world rules), `grid.py`
(`REGION_NAME`), `geometry.py` (`MAX_LENGTH_M`), `src/simcore/adapters/loaders.py`, `src/simcore/host/tokens.py`,
`scripts/gate_rows.py` (the scene rows), `scripts/lint_gates.py`, `world_model.md` §1.1 and D33, D36,
`client_rendering.md` (the `tick` message's events, §3.1), Phase 9 on `phase1/remote-client` and the creator-content
note on `phase1/creator-content-note` (CC1, CC6, CC8). Ran Python read-only against this worktree's `src/` (with
`<repo>/.venv`'s interpreter, nothing installed), under T1.

Reviewer: Trust boundary lens, as a design review. The design will trigger this lens once EC1 and EC2 are built:
an editor's output, a play-in-editor launch, a scenario file and creator audio are all inputs from someone else's
machine once creators share content.

## What holds

Checked and not raised:

- **The editor writes documents, never cells** (EC1). That keeps `Scene.build` → `topology.apply` inside
  `constructing` as the only way authored geometry becomes cells, and keeps `imagine` (stage 1 `parse`, stage 2
  `judge`) as the only way geometry arrives mid-run.
- **No second simulation.** Play-in-editor "starts a local host with the documents and draws its frames with the
  real client code". There is no editor-side preview simulation, and the note says why. Client-side prediction stays
  ruled out by `client_rendering.md` §3.1 (T9), which the note cites correctly.
- **The editor is a separate tools project**, like `tools/godot_probes/`, so the shipped client carries none of it.
- **The in-game build mode is deferred** behind Phase 9's per-object permissions and `imagine`'s gate (Q1, O161).
  That is the right order: an in-game editor is a guest input and must be an intent kind under §6.1.
- **Whatever a host loads is named.** `inputs.build` reads all six documents by their formats, judges the fuel
  tables together, and records each one's name, version and digest in `Identity`, so a log's header can't hide which
  documents a world was built from. The scene format is versioned (`scene` v1, checked by running it), strict, and
  counts `MAX_PRIMITIVES` (4,096) and `MAX_SPAWNS` (64) before anything is built.
- **Names a creator types** (regions, spawns) pass `REGION_NAME`, a `schema.Text` under IDNA2008 rules
  (`core/text.py`). Spawns also pass `entity_key` uniqueness and the Maxim self-alias refusal.
- **The NPC half is never a pytest test** (EC2), which keeps model calls out of the suite.
- **EC4 and EC5** add no input surface.

## Findings

### T1 BLOCKER: EC1 claims the server already holds an editor's output to the thin-feature and support rules, and that the scene gate is enough; it isn't

**Anchor:** `engine_components_note.md::§3 EC1 "Validation is the server's"`; the roadmap's "Engine components"
exit; O161 (Q1, Q2) rests on it.

**Defect.** EC1 says the editor's output "passes the same file gates, the thin-feature rule and the support rule
(D33), and a refusal is shown in the editor". Against the code at 5a2b2b6:

1. **No thin-feature check exists for scenes, or anywhere in `src/`.** `grep -i "thin.feature\|thin_feature"` over
   `src/`, `tests/` and `scripts/` finds only record fixtures and `records_hand.yaml`. `world_model.md` §1.1 states
   the rule, but first-party scenes meet it by authorship and review. Run: `Scene.from_dict` with a 1 cm concrete box
   (`min_m [0,0,0]`, `max_m [0.01,0.01,0.01]`) was accepted.
2. **D33 isn't a scene rule, and isn't built.** D33 reads "an imagined object meets the support rule when it is
   placed ... once Phase 2's support lands, `place` refuses". It governs `imagine`, not authored scenes, and waits
   for Phase 2's statics (D36 (5), `subcell_solids.md` §8.4). No support check exists on either path today.
3. **The scene gate itself is registered as partial.** `scripts/gate_rows.py` marks `Scene.from_dict` as
   `"partial: no cell budget before Scene.build allocates the grid, until step 5a's memory budget (T1-S6)"`.
   `MAX_EXTENT_M` is `MAX_LENGTH_M` = 1,000 m per axis. Run: `Scene.from_dict` accepted `extent_m [1000, 1000,
   1000]`. At the truth grid (0.1 m) that is 10¹² cells. I did not run `build`; the allocation follows from
   `MaterialGrid.empty(extent_m, dx_m=...)` with no budget in front of it.

`boundaries.md` §5.3 puts scene files from "strangers' machines" behind "the strictest gate (world_model F14): no
pickle, **budget before allocation**, all-or-nothing". EC1 makes strangers' scene files routine: its roadmap exit is
a collaborator building a room and sharing it, and the creator-content note's marketplace builds on that.

**Failure scenarios.**
- A shared room with `extent_m [1000, 1000, 1000]` and one primitive passes every reader. The recipient's host, or
  the editor's play-in-editor host, or the CI world half of EC2, calls `Scene.build` and tries to allocate 10¹²
  cells. The process dies, or the machine swaps.
- A creator's 5 cm concrete partition passes, renders, and becomes a wall that one cell breaches at 0.1 m and
  survives at 0.05 m. That is exactly the outcome difference the thin-feature rule exists to prevent. EC2's world
  half reports it "passes" because it checks outcomes at one grid.
- A floating slab passes today and, once D33 lands, still passes, because D33 is wired into `place`, not
  `Scene.build`.

**Why BLOCKER.** The owner ruled Q1 and Q2 on a note that says the authoring path is already gated. The planning
session will schedule EC1 behind step 5b and B5 (Q2), neither of which adds the missing checks. Three of the four
checks EC1 cites are absent or partial, and a design written from this text would inherit the false premise.

**Proposed fix (unverified; the author words it).** Replace the sentence with what the scene gate does today, and
list as preconditions of EC1's build, each with its owner:
- (a) a cell budget before `Scene.build` allocates (gate_rows' T1-S6, step 5a's memory budget);
- (b) a thin-feature refusal on scene primitives, judged in metres from the authored geometry at 0.2 m, with
  `fire_solid.md` §1.3's fuel exemption, as a new refusal code and a gate_rows row;
- (c) D33's support rule extended from `place` to `Scene.build`, or a recorded decision that authored scenes are
  exempt and why.

Then state that the editor is not shipped to anyone but the owner until all three land.

### T2 SHOULD-FIX: "writes the world's documents" includes the engine's physics tables and safety ceilings

**Anchor:** `engine_components_note.md::§3 EC1 "What it is"` ("writes the world's documents
(`simcore/core/inputs.py`)").

**Defect.** `WorldDocuments` is six documents: `scene`, `materials`, `chemistry`, `recipes`, `world_limits` and
`actions`. `actions` is `world/actions.yaml`, the physics-safety ceilings (`boundaries.md` §8.2, §6.1 rule 3).
`materials` holds the engine's physical columns. §8.2 says the material split exists "so content (later, mods) can
never set a physical property", and the calibrations stay under the resolution gate. Read literally, EC1 gives a
creator's editor write access to all six documents.

**Failure scenario.** A creator's pack ships its own `actions.yaml` with a ceiling raised a thousandfold and a
`materials` table with a tuned conductivity, both of which pass their schemas. Play-in-editor and EC2's world half
build the world from them, and the harness reports "world checks pass". `Identity` names the changed digests, but
nothing refuses them, and the recipient's host loads them unless something says otherwise. The report has
certified a world running on physics nobody verified, which is what §8.2's cross-tier gate on content tables was
meant to prevent.

**Proposed fix (unverified).** EC1 names the documents a creator may author: the scene, and, once CC2 and CC8 define
them, content-side calibrations under §8.2's split and its cross-tier gate. It states that `actions`,
`world_limits` and the engine's material columns are never creator documents: a host given a creator pack takes
them from its own `data/`.

### T3 SHOULD-FIX: play-in-editor is a new launch path with three unnamed inputs

**Anchor:** `engine_components_note.md::§3 EC1 "Play-in-editor"`; `boundaries.md::§5.3` (the table has no row for it).

**Defect.** "The editor starts a local host with the documents" adds a launcher that isn't the game's own. Today the
host's documents come through the game's data locator, which hands out only `DataPath`s (`loaders.py`), and §5.3's
operator inputs are the `MAXIM_OVERDRIVE_*` variables and the rig flag. The plan doesn't say:
1. **where the host reads the editor's documents.** This is a creator-chosen directory, so a path from outside the
   data locator: an operator input with no §5.3 row and no `DataPath`.
2. **how the per-launch token reaches the editor's client.** `tokens.py` and §5.3 require a 0600 file or the
   environment, never argv. An `OS.create_process` call with the token on the command line is the easy path in
   Godot.
3. **how "a refusal is shown in the editor".** No wire message carries a load refusal today: `hello` comes first,
   and a refused load happens before any session exists. A plugin that parses the host's stderr is an unversioned
   channel, and one that adds a message is a protocol change with no registry entry.

**Failure scenario.** The build step does the obvious thing in each case: passes the directory and token as argv,
and greps stderr for the refusal. The token then shows in `ps` for every local user. The path escapes the locator's
allowlist, which `tests/test_input_allowlist.py` and `lint_inputs.py` exist to hold. The refusal text crosses
unbounded, since `shown` limits echo only where it is applied.

**Proposed fix (unverified).** `authoring.md` gets §5.3 rows for (1) the document directory, as a host config input
resolved to a `DataPath`-like token by a file gate; (2) token delivery, the existing 0600 or environment rule; and
(3) a load refusal, as `{code, field}` from the reader's closed `RefusalCode` vocabulary, over a registered
protocol message or the process's exit status. Each row gets a `gate_rows.py` entry when built.

### T4 SHOULD-FIX: nothing rules out live editing of a running world

**Anchor:** `engine_components_note.md::§3 EC1 "Play-in-editor"` ("That is the reason Unreal and Godot edit inside
the engine").

**Defect.** In Unreal and Godot, a play-in-editor session takes edits while it runs: move an actor, see it move. The
note cites them as the model and says nothing about edits during play. A live edit would be a write outside
`Simulation.step`'s window and outside §6.1's closed `record.kinds`. `admin set_material` and `imagine` are the only
mid-run world edits, and both are intents through stage 1, the log and stage 2.

**Failure scenario.** The build adds "apply this edit to the running host" for convenience, as a hot-reload of the
scene document or a direct call into the world. The edited world no longer replays from its log and documents,
because its `Identity` names the pre-edit scene. A creator's harness report then comes from a world nobody can
reproduce, and the same channel is an unlogged write path the ownership scans would have to catch after the fact.

**Proposed fix (unverified).** EC1 states that an edit restarts the host from the edited documents, as a new world
with a new identity and log. Any mid-run change is an existing intent kind (`imagine`, admin `set_material`) through
§6.1's pipeline, or a new kind added to `record.kinds` by its own design.

### T5 SHOULD-FIX: EC2's scenario file is a new input format with no gate, version or pipeline named

**Anchor:** `engine_components_note.md::§3 EC2 "What it is"` and "Two halves".

**Defect.** A scenario holds documents, scripted intents, expectations and, implicitly, N and seeds. Creators will
share scenarios with their rooms (that is the exit test). The note names no version, no schema, no gate_rows row,
and no route for the intents. Three parts need a stated rule:
- **Scripted intents** must enter as §6.1 rule 1 requires: decode, stage 1, log, stage 2. The intent log's records
  and reader (`host/intent_log.py`) already do this, and a second parser would be a second gate.
- **Expectations** ("an observer over frames") must be a closed declarative vocabulary. "Observer" reads as code,
  and CC6 rules that creators never ship code.
- **N, and the model-call budget,** must be the harness's, not the file's. O161 (Q3) says "a cost budget per run",
  but the note doesn't say who sets it.

**Failure scenario.** A shared scenario sets `runs: 100000` with real agents, or scripts 10⁶ intents at one tick.
The harness, which a creator runs on the recipient's machine, spends the recipient's model budget or memory.
Alternatively, an expectation field accepts an expression that the harness evaluates.

**Proposed fix (unverified).** The scenario is a `schema.Format` with a version and a gate_rows row. Its intents are
read as intent-log records by the existing reader. Its expectations come from a closed vocabulary of observers the
engine defines. N, seeds and the cost cap come from the harness's own configuration, with the file allowed only to
ask for less.

### T6 SHOULD-FIX: a shared creator project must never be loaded as Godot resources

**Anchor:** `engine_components_note.md::§3 EC1` (an `EditorPlugin` in a Godot tools project).

**Defect.** The editor is a Godot project. If a creator's shareable unit is anything Godot loads as a resource (a
`.tscn`, `.tres`, an editor project folder), opening it can run code. Godot resources can embed script
sub-resources, and `@tool` scripts run inside the editor on open. CC6's "creators never ship code" holds only if
the editor reads a shared room as data, through a strict parser, and never through `ResourceLoader`. I have not
verified Godot 4.7.2's exact behaviour for every resource type, so the scenario is unverified.

**Failure scenario.** A collaborator sends a room as a Godot scene, for convenience. The recipient opens it in the
editor, and an embedded `@tool` script runs with the recipient's filesystem access, outside every gate this
repository has.

**Proposed fix (unverified).** EC1 states that the shareable unit is the world documents only, read by the editor as
data with no resource loading. The editor's own Godot files are ours and never come from a creator.

### T7 NIT: editor-side checks must be advisory

**Anchor:** `engine_components_note.md::§3 EC1`.

The plugin will want instant feedback (overlap highlighting, snapping to 0.2 m alignment). That is fine as a purely
visual aid, but the note should say the server's refusal decides, so that no editor-side rule becomes a gate that
the server lacks. Otherwise the editor and the server drift apart, as a second validator of untrusted input always
does.

### T8 NIT: EC3 audio, decoration sound needs CC8's gate

**Anchor:** `engine_components_note.md::§3 EC3 "Two sources"`.

Sounds keyed to snapshot channels and to the `tick` message's events (`client_rendering.md`, the events row) consume
only what the server sends, and feed nothing back. That holds. CC1's decoration sound is different: it comes from
creator audio files, which Godot's importers and decoders would parse on players' machines. The note should say
decoration audio enters only through CC8's asset gate, never as a raw file the client imports.

### T9 NIT: free-text creator content reaching prompts needs a named gate

**Anchor:** `engine_components_note.md::§3 EC2 "NPC half"`.

Names already pass IDNA2008 (`REGION_NAME`). EC2's NPC half runs real agents on creator worlds, and later content
(CC7's place context, CC3's metadata) is free text that may reach a prompt through percepts. §5.3 has one gate for
guest text that can reach a prompt (`player_text`). The authoring design should say which gate creator text passes,
or that none reaches a prompt.

## Summary

| Id | Severity | Location | One line |
|---|---|---|---|
| T1 | BLOCKER | `engine_components_note.md::§3 EC1` | Claims thin-feature, D33 support and file gates already hold editor output; none exists for scenes, and the scene gate has no cell budget (1,000 m³ scene accepted, run) |
| T2 | SHOULD-FIX | `engine_components_note.md::§3 EC1` | "World's documents" includes action limits and the engine's physics tables, which content must never set (§8.2) |
| T3 | SHOULD-FIX | `engine_components_note.md::§3 EC1 Play-in-editor` | New launch path: the document directory, token delivery and refusal channel have no §5.3 rows |
| T4 | SHOULD-FIX | `engine_components_note.md::§3 EC1 Play-in-editor` | Live edits of a running world aren't ruled out; they'd write outside the step window and record kinds |
| T5 | SHOULD-FIX | `engine_components_note.md::§3 EC2` | Scenario file: no version or gate row; intents, expectations and N have no stated pipeline or bound |
| T6 | SHOULD-FIX | `engine_components_note.md::§3 EC1` | A shared Godot resource can run code; the shareable unit must be data documents only |
| T7 | NIT | `engine_components_note.md::§3 EC1` | Editor-side checks advisory; the server's refusal decides |
| T8 | NIT | `engine_components_note.md::§3 EC3` | Decoration audio only through CC8's gate |
| T9 | NIT | `engine_components_note.md::§3 EC2` | Name the gate for free-text creator content reaching prompts |
