# Engine components, delta round: Trust boundary

## Scope

The fold commit 18dff99 against its parent 5a2b2b6: `git diff 5a2b2b6 18dff99 -- . ':!docs/design/reviews'`, read
against the commit message's claim list and the owner's rulings in O163 (in the diff). HEAD 216b98e's merge of main
is not under review. Inputs: `docs/code_review.md` (Trust boundary lens), CLAUDE.md, this folder's README and
`round1_trust_boundary.md`. Read at 18dff99: `docs/plans/engine_components_note.md` (whole; 2,080 words by `wc -w`,
under 2,500), the roadmap's "Engine components" section and OD-C17 row, O161 and O163, `boundaries.md` §5.3 and §8.2,
`tile_and_client.md` §1.3 and §6.2, `src/simcore/core/inputs.py` (`WorldDocuments`), `src/simcore/core/scene.py`,
`src/simcore/host/tokens.py`, `client/addons/engine/net/net_client.gd` (token intake), `scripts/gate_rows.py` (the
scene rows), `data/world/limits.yaml`. Searched the tree for a scenario format (`tests/scenarios`, `alley_exit`,
`scenario` in `gate_rows.py` and `schema.py`). Ran one Godot 4.7.2 probe for the Client lens (reported there); nothing
else run.

Reviewer: Trust boundary lens, delta round. Status is read from the tree, not from the commit message (O25).

## Round-1 findings: status

| Id | Sev | Status | Evidence (at 18dff99) |
|---|---|---|---|
| T1 | BLOCKER | **fixed** | EC1 "Validation is the server's" no longer claims the checks exist: "**Preconditions of the build**, none of which exists today: a thin-feature check, a scene cell budget before `Scene.build` allocates (T1-S6, partial in the gate registry), and a support rule for authored objects (D33 covers imagined ones, after Phase 2)". O163 (4) and the roadmap's EC1 bullet repeat it as the owner's ruling. Checked: `gate_rows.py:343-344` still marks `Scene.from_dict` "partial: no cell budget … (T1-S6)"; `scene.py` has no thin-feature or support check and `MAX_EXTENT_M = MAX_LENGTH_M`. The preconditions are accurate. Making them build preconditions is stronger than round 1's "not shipped to anyone but the owner". |
| T2 | SHOULD-FIX | **open** | EC1 now says "Scene and content documents only … never the action limits or the engine's material columns (`boundaries.md` §8.2)". Two gaps remain. (1) `world_limits` is not excluded: `WorldDocuments` has six fields and `data/world/limits.yaml` holds the fuel budgets "checked before allocation by scene build and imagine" (`max_objects`, `max_padded_nodes`, …). A creator pack raising them defeats the one allocation budget that exists. Round 1 named it. (2) "Content documents" is undefined: under §8.2, `chemistry`'s combustion tuning and the material calibrations are content, yet they must stay under the cross-tier gate. The note doesn't say that a creator-authored calibration passes that gate, or that a host given a pack takes the engine documents from its own `data/`. |
| T3 | SHOULD-FIX | **fixed** | EC1 Play-in-editor: "The launch's inputs (the document directory, token delivery, refusals back to the editor) get `boundaries.md` §5.3 rows in the design." All three inputs are named, and the owner (`authoring.md`) is named in EC1's Owner line. The rows themselves are the design's work, which is the right level for a plan. DT3 and DT4 add residue. |
| T4 | SHOULD-FIX | **fixed** | "An edit restarts the host: no live edit or hot reload, which would write outside the step window." DT3 records the stated reason as incomplete, and asks for the restart's session consequences to be named. |
| T5 | SHOULD-FIX | **open** | Partly folded: intents through §6.1's pipeline, expectations "a closed vocabulary of observers over frames (CC6)", and "N and the cost cap come from the harness, not the file". The version-and-gate half is not fixed: the note answers it with "`tile_and_client.md` §6.2's versioned input script … never a new format", and that format doesn't exist in the tree (DT1). No gate_rows row, no budget on intent count. |
| T6 | SHOULD-FIX | **fixed** | "A shared unit is data documents, never `.tscn`, `.tres` or `@tool` scripts, which can run code when opened (to verify by probe)." The probe is owed under EC1's "each Godot claim … gets a probe". DT2 is a new consequence of the move into `client/`. |
| T7 | NIT | **fixed** | "Its checks are advisory, its refusals are not shown by colour alone, and the server's refusal decides." |
| T8 | NIT | **fixed** | EC3: "creator audio only through CC8's gate". |
| T9 | NIT | **open** | The commit message leaves it ("belongs to CC7 on #125"), but nothing in the tree says so: no line in the note, and no trigger. The rule requires a deferral to be in the tree with its trigger. One clause under EC2's NPC half would make it **deferred** (trigger: CC7's design on #125). |

Counts: 6 fixed, 3 open (T2, T5, T9), 0 deferred, 0 rejected.

## New findings

### DT1 SHOULD-FIX: EC2's "never a new format" rests on a format that has no file, reader, schema or gate

**Anchor:** `docs/plans/engine_components_note.md::§3 EC2 "What it is"` ("A scenario is `tile_and_client.md` §6.2's
versioned input script with expectations, never a new format").

**Defect.** `tile_and_client.md` §6.2 *designs* the script as `tests/scenarios/alley_exit.yaml`. At 18dff99 there is no
`tests/scenarios/`, no reader, no `schema.Format`, and no gate_rows row: the search for `alley_exit`, `scenarios/` and
`scenario` in `src/`, `scripts/` and `tests/` returns nothing. §6.2 also designs the script as a repo-only test input,
with its assertions in the test (its table's "Assert" column), not in the file. So the fold changes three things at
once:
- the script becomes a strangers'-machines input, which `boundaries.md` §5.3's row for scene files, saves and logs
  puts behind "the strictest gate … budget before allocation, all-or-nothing";
- expectations are added to the file, which is a format change by any reading of "every format is versioned";
- the assertions move from test code into data.

"Never a new format" tells the planning session that no gate work is needed. Round 1's T5 asked for a version, a gate
row and a bound on intents. The fold dropped those in favour of a citation that can't carry them.

**Failure scenario.** The harness is built on the §6.2 script as written, a test fixture read by test code. A shared
scenario that scripts 10⁶ intents at one tick, or a deeply nested expectation, reaches a reader with no budget. The
harness runs it on the recipient's machine, which is the exit test's own setting. No gate_rows row exists, so
`lint_gates.py` has nothing to hold.

**Proposed fix (unverified).** Say that the scenario is a format still to be built, on §6.2's design and extended with
expectations: versioned, a `schema.Format` with a gate_rows row, and an intent-count and per-tick budget checked before
anything runs. Its intents should be read as intent-log records by `host/intent_log.py`'s existing reader rather than a
second parser. Keep "not a second, unrelated format" if that is the intent.

### DT2 SHOULD-FIX: with the editor inside `client/`, a creator's documents must live outside `res://`

**Anchor:** `engine_components_note.md::§3 EC1 "Where it lives"` and "Play-in-editor" (the document directory).

**Defect.** The fold moved the editor from a separate tools project into `client/addons/` (O163 (4)). The Godot editor
scans everything under the open project's `res://`. It imports each file a recognised importer claims (images, audio,
scenes) and registers `class_name` scripts. The note says that a shared unit is data documents, never Godot resources
(T6), but it doesn't say where those documents sit. The natural place to keep "my room" while editing it is a folder
inside the project the editor has open.

**Failure scenario.** A creator unpacks a collaborator's pack under `client/rooms/`. The pack holds an image or audio
file next to its YAML, an asset that would otherwise have gone through CC8's gate. The editor's next scan runs Godot's
importer and decoder on it, on the creator's machine, before any of our gates. That is T8's concern, reached by a side
door. A `.tscn` or `.gd` in the same folder is listed and can be opened with one click. Before the fold, a separate
tools project kept the creator's files out of the shipped client's `res://`. Now nothing does.

**Proposed fix (unverified: from Godot's documented `.gdignore` behaviour, not probed on 4.7.2).** T3's
document-directory row states that the directory lies outside the client project's `res://`, or under a folder
marked `.gdignore`, and that the editor reads it only through the strict parser. Add the scan behaviour to the probe
list.

### DT3 NIT: "an edit restarts the host" needs its session consequences, and its reason is off

**Anchor:** `engine_components_note.md::§3 EC1 "Play-in-editor"`.

The direction is right. Two things are left unsaid:
- **The session.** Each launch mints fresh tokens (`Tokens.fresh`). `NetClient.token_from_environment` reads the
  token once, from the environment or the 0600 file it names. A restarted host therefore orphans the running Play
  client, which holds the old token. The design should say that an edit restarts the play session (host and client
  process, a new token file), and that the host's token file and port are released on every editor exit path,
  including a crash (Client round 1 SF2 has the same gap).
- **The reason.** "Which would write outside the step window" is not why a hot reload is wrong: a reload could be
  done inside `constructing`. The reason is O152 and O153: a world is named by the documents in its `Identity`, and a
  world edited in place no longer replays from its log and documents. Cite that.

**Fix (unverified):** two clauses in EC1, or rows in T3's set.

### DT4 NIT: the launch's input list omits the program the editor spawns

**Anchor:** `engine_components_note.md::§3 EC1 "Play-in-editor"`.

"The editor starts a local host." It starts one by running a Python interpreter and the engine's host entry point,
found from some editor or project setting. That path is an operator input that runs code, of the same class as
§5.3's `MAXIM_OVERDRIVE_*` row, and it is the input most likely to come from a shared project file. Add it to the
three inputs T3 names. **Fix (unverified):** the host program comes from the creator's own editor settings (per
user, never `project.godot`), with a §5.3 row.

## Summary

| Id | Severity | Location | One line |
|---|---|---|---|
| DT1 | SHOULD-FIX | `engine_components_note.md::§3 EC2` | "Never a new format" cites §6.2's script, which has no file, reader, schema or gate row; it becomes a strangers' input with expectations added |
| DT2 | SHOULD-FIX | `engine_components_note.md::§3 EC1` | With the editor in `client/`, shared documents under `res://` get Godot's importers run on them; the directory must sit outside `res://` or be `.gdignore`d |
| DT3 | NIT | `engine_components_note.md::§3 EC1 Play-in-editor` | Restart orphans the Play client's token; name session restart and host cleanup; the reason is identity, not the window |
| DT4 | NIT | `engine_components_note.md::§3 EC1 Play-in-editor` | The host program the editor spawns is an unnamed launch input |

No BLOCKER. Under the stop rule, nothing goes to the owner from this lens.
