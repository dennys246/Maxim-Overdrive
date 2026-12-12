# Engine components, delta round: Client and rendering

## Scope

The fold commit 18dff99 against its parent 5a2b2b6: `git diff 5a2b2b6 18dff99 -- . ':!docs/design/reviews'`, read
against the commit message's claims and O163. HEAD 216b98e's merge of main is not under review. Inputs:
`docs/code_review.md` (Client and rendering lens), CLAUDE.md, this folder's README and `round1_client_rendering.md`.

Read at 18dff99: `docs/plans/engine_components_note.md` (whole), the roadmap's "Engine components" section,
`client/project.godot` (`[debug]`, `directory_rules`), `scripts/godot_check.py` (`scripts_in`, the import, load and
test steps), `client/tests/load_all.gd`, `client/addons/engine/render/cell_volume.gd` (`use_palette`),
`client/addons/engine/net/net_client.gd`, `client_objects.md` §3 and §5.4, `tile_and_client.md` §2.2's events row,
`src/simcore/protocol/` (searched for `segments`, `ignited`, `fuel`), B25, and `origin/phase1/remote-client`'s
`client/export_presets.cfg` and B27 (#124). `client/export_presets.cfg` does not exist on this branch or on main.

**Probe run** (Godot 4.7.2.stable.official.ed1daf0bf, headless, HOME and XDG moved into a throwaway directory under
`<scratchpad>`, deleted afterwards). The throwaway project had:
- `addons/ed/plugin.gd`, a typed `@tool class_name EdPlugin extends EditorPlugin` whose `_enter_tree` prints and
  writes `res://addons/ed/marker.txt`, enabled in `project.godot`'s `[editor_plugins]`;
- a game main scene that prints `ProjectSettings.get_global_class_list().size()`;
- a "Windows Desktop" preset with `exclude_filter="addons/ed/*"`.

Results:
1. **First `--headless --import` on a fresh copy:** the plugin's `_enter_tree` did **not** run, and no marker was
   written.
2. **Second `--headless --import`:** it **ran** ("Initializing plugins… PROBE: plugin _enter_tree ran,
   editor_hint=true"), and it wrote `marker.txt` into `res://`.
3. **`--export-pack "Windows Desktop"`** (no export templates installed) also ran `_enter_tree`, and produced a pack.
   - The pack holds `game/*`, `project.binary`, `.godot/global_script_class_cache.cfg` and `uid_cache.bin`, and no
     `addons/ed/plugin.gd`.
   - The only trace of the plugin is the string `res://addons/ed/plugin.cfg` under `editor_plugins/enabled` in
     `project.binary`.
4. **Running that pack** (`--main-pack`): no error, and the global class list size is **0**, so `EdPlugin` is not
   registered in the exported game.

## Round-1 findings: status

| Id | Sev | Status | Evidence (at 18dff99) |
|---|---|---|---|
| SF1 | SHOULD-FIX | **fixed** | EC1: "An `EditorPlugin` in `client/addons/`, excluded from export … stays under the typed-warnings gate". Checked: `client/project.godot` sets `gdscript/warnings/directory_rules={}`, so Godot's default exemption of `res://addons` is off. `scripts_in` collects every `*.gd` under `client/` outside `.godot/`, so `load_all.gd` loads `addons/<editor>/` scripts. Round 1's probe showed that a typed `@tool extends EditorPlugin` loads and instantiates under `-s`, and an untyped one fails. The gate covers the editor's compile and types. It does not cover its lifecycle (DC1). |
| SF2 | SHOULD-FIX | **open** | Half folded. The process model is now right and coherent with the move: "Godot's Play runs `client/` in its own process; the editor starts a local host". The other half of round 1's fix is missing: the host's lifetime ("stopped on every editor exit path") and the launches as probe items. Nothing says what happens to the host, its port and its token file when the editor quits or crashes. Trust DT3 adds the token side. |
| SF3 | SHOULD-FIX | **fixed** | "The editor draws no construction of its own, so a creator sees the real simulation." One ambiguity remains: "shares the real renderer" with no construction leaves the pre-Play viewport's content unstated (gizmos only, or host frames). It is a reading question for `authoring.md`, not a defect here. |
| SF4 | SHOULD-FIX | **fixed** | "`client_rendering.md` §3.1 (T9) rules out client-side prediction in Phase 1 … Over internet round trips §8's 220 ms input-to-photon budget breaks, so Phase 9 decides prediction, not only a latency number." |
| SF5 | SHOULD-FIX | **fixed** | EC3 "What the wire carries": "Impact sounds need events the wire lacks (… arrived, path_blocked and pilot_ended), acoustic material columns, and timing finer than 2 Hz frames: a protocol change, owned by the audio step's design." The event list matches `tile_and_client.md` §2.2. DC4 is an accuracy NIT on the burn half. |
| SF6 | SHOULD-FIX | **fixed** | "`client_objects.md` §5.4 owns what the player perceives that no NPC does; an early crackle is added there (O161 Q4). Matching it later needs a sound channel at the listener on the wire, and occlusion … (to verify)." One owner named, and the listener channel named. §5.4's heading still reads "sees"; whoever adds the crackle widens it. |
| SF7 | SHOULD-FIX | **fixed** | EC5 now cites D21 as written ("sleeps only where results are bit-identical … otherwise the whole world dilates"), and Q5 is "Superseded by D21 (O163)". "While compute allows" is gone. |
| SF8 | SHOULD-FIX | **open** | EC1 now names the editor's half, but the half it names creates the dependency B25 forbids (DC3). EC3 still doesn't name audio's half (the channel-to-sound mapping is engine; per-material settings and assets are game, rights reserved). B25's check is not a precondition of EC1. |
| SF9 | SHOULD-FIX | **fixed** | EC1: "each Godot claim it relies on gets a probe in `tools/godot_probes/` (B26)"; T6's and EC3's occlusion claims are marked "to verify". The rule is general rather than round 1's list, which is acceptable for a plan whose design isn't written. DC1 and DC2 are two items the list must include. |
| N1 | NIT | **fixed** | EC4 names "B5's client rows (bricks, `region_cell_bounds`) run over their 3 ms budget". |
| N2 | NIT | **fixed** | "Its refusals are not shown by colour alone." |
| N3 | NIT | **fixed** | "A second producer of the scene format, so the design adds a Python and GDScript round trip with committed fixtures". |
| N4 | NIT | **fixed** | EC5: "The client half of streaming belongs to the same design." This gives it a different owner than round 1 suggested (`client_rendering.md` §4), but it is a named owner. |
| N5 | NIT | **fixed** | EC3: "The design states the test method and that audio is the same at every tier." |
| N6 | NIT | **fixed** | EC3 Owner: "`client_rendering.md` is frozen (T13), so it needs the owner's unfreeze and a review." |

Counts: 13 fixed, 2 open (SF2, SF8), 0 deferred, 0 rejected.

## New findings

### DC1 SHOULD-FIX: an enabled editor plugin runs in every editor-mode launch of `client/`, and the gate never runs it

**Anchor:** `docs/plans/engine_components_note.md::§3 EC1 "Where it lives"` ("stays under the typed-warnings gate")
and "Play-in-editor" ("the editor starts a local host").

**Defect (measured, probe results 1 to 3).** Moving the editor into `client/` puts its plugin in the project that
every Godot step opens, which a separate tools project would not have done. An `EditorPlugin` enabled in
`project.godot` runs `_enter_tree` whenever Godot starts in editor mode on an already-imported project. That includes
headless `--import` and `--export-pack`, with `Engine.is_editor_hint()` true. The probe's plugin ran in both and wrote
a file into `res://`.

`godot_check.py` imports a *fresh* copy (its step 2), and on that first import the plugin did not run. So the gate's
`import_changes` check, which exists to catch an editor rewriting the project, cannot see a plugin's writes, and no
gate step ever executes the plugin's lifecycle code. The load step (`-s load_all.gd`) proves only that the code
compiles.

**Failure scenario.** The build makes the plugin start the play-in-editor host from `_enter_tree` or `_ready`, as
convenience code does. It might also write a default room document into the project. Then:
- Each developer's `--import` in `client/` spawns a Python host, or rewrites a committed file.
- #124's export (an `--export-pack` or export run on a CI image whose project was imported once already) spawns a host
  on the CI runner, or fails because no interpreter is found.
- The gate stays green throughout, because its only import is the first one.

A host spawned this way is also a process started outside `tests/test_isolation.py::ALLOWED_SPAWNS`' reach, since that
scan reads Python, not GDScript.

**Proposed fix (partly verified: the behaviour is measured, the fix is not).** EC1 (as contract in `authoring.md`)
states:
- the plugin's `_enter_tree`, `_exit_tree` and `_ready` start no process and write no file; a host starts only on a
  creator's explicit action;
- whether the plugin is enabled in the committed `project.godot` or per user is a design decision recorded there.

Add a probe item, and a gate step that opens the imported project in editor mode a second time and runs
`import_changes` (and a process check) after it.

### DC2 NIT: "excluded from export" is achievable on 4.7.2, but the mechanism is unnamed and nothing holds it

**Anchor:** `engine_components_note.md::§3 EC1 "Where it lives"`; roadmap "Engine components", EC1 bullet.

**Verified (probe results 3 and 4).** A preset `exclude_filter` on the plugin's folder keeps its scripts out of the
pack, and the exported game registers no global class from it. The only trace is the `editor_plugins/enabled` path
string in `project.binary`, which the export runtime ignores.

The gap is that nothing currently does or checks this:
- this branch and main have no `client/export_presets.cfg`;
- #124's Windows preset excludes only `tests/*`, and its check
  (`tests/test_client_project.py::test_every_export_preset_keeps_the_tests_out_of_player_builds`, B27) asserts only
  `tests/`;
- if the editor sits under `addons/engine/` (the shipped engine half) rather than its own `addons/<editor>/`, the
  filter has to carve a subfolder out of shipped code.

**Fix (unverified):** EC1 names the editor's own folder, `client/addons/<editor>/`, outside `addons/engine/`. It also
says that every preset's `exclude_filter` covers that folder, and that B27's test grows to assert it.

### DC3 SHOULD-FIX: "engine half; it reads the game half's palettes" states the dependency B25 forbids

**Anchor:** `engine_components_note.md::§3 EC1 "Where it lives"` ("It is engine half; it reads the game half's
palettes"); round 1 SF8.

**Defect.** B25 (open, `lands_with` Phase 1 step 7): "The engine half (`client/addons/engine/`, Apache-2.0) must not
depend on the game (`client/game/`, rights reserved) … Check: no `res://game/` path … referenced from
`addons/engine/`".

Today the engine renderer gets its palette by injection: `cell_volume.gd::use_palette(ids, colours)` is called by the
game or by test scripts (`tests/golden.gd`, `tests/cutaway_check.gd` and others load `palette.tres`). An editor plugin
has no game-side caller to inject anything. "It reads the game half's palettes" therefore means the plugin loads
`res://game/palette.tres`, `recipe_palette.tres` and `cutaway.tres` itself, which is exactly the dependency B25's check
is to refuse. Round 1 asked that B25's check become a precondition of EC1. The fold instead wrote the violation into
the plan.

**Failure scenario.** The editor ships as Apache-2.0 engine code for creators, and it references `res://game/*.tres`
(rights reserved). Either:
- B25's check, when it lands, fails on the editor and forces a redesign after build; or
- the check is scoped to `addons/engine/` and the editor, under `addons/<editor>/`, escapes it, so the engine's
  open-source editor cannot run without the game's rights-reserved data.

**Proposed fix (unverified).** EC1 names an injection that keeps the direction. The editor's material colours come
from the host's `welcome` material table, whose `color_rgb` is engine and presentation data, Apache-2.0
(`boundaries.md` §8.2), and it is a host the editor starts anyway. Alternatively, a game-side resource path is named
by a project setting the game sets. B25's check becomes a precondition of EC1 and covers the editor's folder. EC3
names the halves for audio the same way.

### DC4 NIT: burn crackle is not available on the wire "today"

**Anchor:** `engine_components_note.md::§3 EC3 "What the wire carries"` ("Burn crackle can come from the fuel tables'
`ignited_fraction` and segments today").

The fuel tables (`client_objects.md` §3) are designed, and the client decodes them from fixtures
(`fuel_snapshot.gd`, `client/tests/fixtures/fuel/`). The server sends none of them: `src/simcore/protocol/` has no
`segments`, `ignited` or `fuel` at 18dff99 or on main, and `checklists.md` lists the fuel tables as a later step's item.
The sentence is true of the design and false of the wire. Planning reads "today" as "no server work". **Fix
(unverified):** "can come from the fuel tables' `ignited_fraction` once the server sends them (`client_objects.md`
§3)".

## Summary

| Id | Severity | Location | One line |
|---|---|---|---|
| DC1 | SHOULD-FIX | `engine_components_note.md::§3 EC1` | Enabled plugin's `_enter_tree` runs on every editor-mode launch after the first import, `--export-pack` included (measured); the gate's fresh import never runs it |
| DC2 | NIT | `engine_components_note.md::§3 EC1` | Export exclusion works on 4.7.2 (measured), but no preset or test names the editor's folder |
| DC3 | SHOULD-FIX | `engine_components_note.md::§3 EC1` | "Engine half; reads the game half's palettes" is the engine-to-game dependency B25 forbids; name an injection |
| DC4 | NIT | `engine_components_note.md::§3 EC3` | Fuel tables aren't on the wire yet; "today" overstates |

No BLOCKER. Under the stop rule, nothing goes to the owner from this lens.
