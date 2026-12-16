# Slice 2 build, round 1: Client and rendering

Reader: Client and rendering lens (`docs/code_review.md`, its row). Commit reviewed: 23f0bd1. Scope: the spike's Godot
project, `spikes/slice2/godot/`, against `spikes/slice/godot/` (the copy, 29e004f) and the build since (dc9f7a4's
`main.gd` room line; 8a34f1c's rack fields in it), with the server half it reads (`slice2_server/view.py::client_state`,
its `room` block) and the commit messages' claims about the GDScript.

Counts: BLOCKER 0, SHOULD-FIX 2, NIT 3.

## What changed in the client

`diff -r spikes/slice/godot spikes/slice2/godot`: the project name, the wire version string (`slice2-0`), the
"no server" hint's path, the HUD's first line, and one new block in `main.gd::_on_state` that formats `message["room"]`
into `_room_line`, which `_hud_text` adds as a line. `main.tscn`, `voxels.gd`, the shader and every `.uid` are
unchanged. `spikes/slice2/.gitignore` ignores `godot/.godot/` (the import cache present in the worktree is not tracked).

## What I checked and found sound

- **Only draws.** The new block reads `room` and builds a string; nothing it computes is sent (`_net.send` is reached
  only from input handlers, unchanged from slice 1). Nothing feeds back into the world.
- **Fully typed, warnings as errors.** The spike's `project.godot` sets every typed-GDScript warning to error (2), as
  `client/project.godot` does. Ran on my export (HOME and XDG inside the scratch dir): `--headless --import`, then
  `--check-only --script` on `net.gd`, `voxels.gd`, `main.gd`: no `ERROR` line. Planted in `main.gd`'s room block,
  each printed a `Parse Error ... (Warning treated as error.)` or a type error: `var fan = "off"` (untyped),
  `var fan: int = "off"` (type), an unused typed local, `var inf := room["air_c"]` (inference on Variant).
- **State is more than colour.** The room, fan and rack are words and numbers on the HUD Label: `fan on`,
  `on, stopped: rack down`, `TRIPPED`. No colour carries any of it.
- **Visuals come from the snapshot.** The line is formatted from the state message's fields only; the rack's trip limit
  comes from the server (`rack_trip_c`), not a client constant.
- **On the shipped path.** On a fresh export, `python -m slice2_server serve --no-llm` (port 0) and Godot 4.7.2 headless
  against it for 600 frames, with a print of `_room_line` added to the export's copy only: the HUD line read
  `room air 20.0 C   fan intake 20.0 C   fan on   rack 40.0 / 80 C`, then `room air 20.1 C ...`; no `SCRIPT ERROR`;
  the server logged `client dropped: client closed` at the quit.
- **None values.** `client_state`'s room block holds only Python floats and bools from the sim (`room_c`, `intake_c()`,
  `fan_on`, `fan_running()`, `rack.core_c`, `config.room.rack.trip_c`, `rack.tripped`); none can be `None`, and
  `wire.encode` uses `allow_nan=False`, so a non-finite value refuses at the server instead of reaching the client.
  For the record, a `null` reaching `SliceNet.num` prints a `SCRIPT ERROR` and goes on with 0.0 (probe below); a
  *missing* key is the case that matters (SF1).

## Findings

### SF1 (SHOULD-FIX) `slice2_server/view.py::client_state` (the `room` block) and `godot/scripts/main.gd::_on_state`

**Defect.** Nothing pins the seven keys `main.gd` reads from `message["room"]`, and a missing one stops `_on_state`
for every tick after it. No test in `spikes/slice2/tests` reads `client_state(...)["room"]`.

**Failure scenario.** Week 2 renames a room field in `view.py` (say `rack_trip_c` to `rack_limit_c`, or drops
`fan_running` when the AI owns the fan). Planted on my export (both edits together): `pytest spikes/slice2/tests`
gave **251 passed**. In Godot, a missing Dictionary key raises a runtime `SCRIPT ERROR: Invalid access to property or
key 'rack_trip_c'` and aborts the function (probe: a `SceneTree` script running the same block on a dict without the
key never reached the next line). In `_on_state` the room block sits before `_puddle = _make_puddle(...)` and
`_state_kb = ...`, so from the first state on, the puddle is never made and the KB/tick readout never updates, and the
room line stays empty, every tick. Nothing in the gate or the spike's tests sees it (SF2); the first to see it is the
playtester.

**Proposed fix (unverified).** A test in `spikes/slice2/tests` that `client_state(Sim(C))["room"]` has exactly the
keys `main.gd` reads, numbers finite and flags `bool`, and that after a trip `rack_tripped` is true and
`fan_running` false. Moving the room block after the puddle and `_state_kb` lines would also stop one bad field
taking unrelated cues with it, but the test is the root fix.

### SF2 (SHOULD-FIX) the gate (`scripts/godot_check.py`, `scripts/prepush.sh`): nothing loads the spike's GDScript

**Defect.** `godot_check.py` and `tests/test_godot_gate_fixtures.py` cover `client/` only; `prepush.sh` adds
`spikes/slice2` to ruff and pytest but nothing Godot. Both commits (dc9f7a4, 8a34f1c) say so honestly ("nothing in the
gate loads the spike's scripts"). CLAUDE.md's client standard ("GDScript is fully typed, with typed-GDScript warnings
as errors", Guard `scripts/godot_check.py`) therefore holds for the spike only by the author running a check by hand,
and no backlog row or known gap records that (grep of `docs/standards_backlog/` and `docs/known_gaps/` for spike
GDScript: nothing).

**Why the hand check is weaker than it reads.** `Godot --check-only --script` **exits 0 on a parse error** in 4.7.2:
on my export, the planted `var fan: int = "off"` printed three `Parse Error` lines and exited 0; the clean script also
exited 0. So the commit message's "a planted type error there fails it" is true only if the author read the output,
not its status; a script or a hurried rerun that trusts the exit code passes anything. `godot_check.py` already scans
for `SCRIPT ERROR|Parse Error|ERROR:` for exactly this reason (its docstring, line 15).

**Failure scenario.** A week-2 edit to `main.gd` (the AI's acts, exposure on the HUD) with an untyped local or a bad
key; the gate prints PASS; the first playtest session opens on a client that fails to load or stops in `_on_state`.
Playtest sessions are the slice's scarce resource (three, R7).

**Proposed fix (unverified).** Either a `godot_check` step (or a `slow` test under `MAXIM_OVERDRIVE_GODOT=1`) that runs
`run_godot` with `godot_env(home)` on each `spikes/*/godot` project, `--import` and then loads every script, failing on
`ERROR_LINE`; a few seconds by my runs. Or, if the owner rules spikes stay outside the gate (vertical_slice.md §3.6
says "out of `client/`'s gate and goldens", which reads as goldens and client rules, not "unchecked"), a backlog row
naming the gap and the manual check's output-scan step. Slice 1 had the same posture; slice 2 adds HUD code to it.

### N1 (NIT) `main.gd::_on_state`: the client restates the server's rule for why the fan stopped

`fan = "on" if room["fan_running"] else "on, stopped: rack down"` infers the cause from `fan_on and not fan_running`,
which is `sim.py::fan_running`'s rule copied into the client. Today it is the only cause, and the same line already
says `TRIPPED`. If week 2 adds another reason the fan stops while switched on (the sprinkler, the AI's own choice),
the HUD names the wrong cause. Proposed (unverified): print `on, stopped` and let `TRIPPED` carry the cause, or have
the server send the reason.

### N2 (NIT) `main.gd::_show_disconnected`: the room line keeps showing the last values as current

Slice 1's rule, in that function's comment: "the cues stop rather than keep showing the last state as if it were
current"; `_vitals` gets a `(no longer updating: disconnected)` prefix. The room line does not, though it sits in the
same Label whose first line then says `DISCONNECTED` (and `_fire_lines` share this posture). Proposed (unverified):
clear `_room_line` or prefix it in `_show_disconnected`.

### N3 (NIT) `main.gd::_hud_text`: an empty line before the first state

`_room_line` starts as `""`, so the HUD has a blank line between the burning line and the controls until the first
state arrives. Cosmetic; e.g. start it as `room: waiting for the server`.

## Commit-message claims checked

- dc9f7a4, "The HUD's GDScript parses under Godot 4.7.2 --check-only, and a planted type error there fails it":
  reproduced on 23f0bd1's tree (clean: no error line; planted: `Parse Error` lines), with the caveat in SF2 that the
  status is 0 both times.
- 8a34f1c, "The HUD's GDScript parses under Godot 4.7.2 --check-only": reproduced.
- dc9f7a4, "The room and the fan are in ... the client's state (shown on the HUD)": true on the shipped path (the live
  run above); unpinned by any test (SF1).

## Probes run (all on exports under the scratch dir, never the worktree)

- `git archive 23f0bd1` of the Godot projects and of the whole tree; Godot with HOME, XDG_CONFIG/DATA/CACHE in the
  scratch dir.
- `--import`, then `--check-only --script` on the three scripts; four mutations of the room block, each restored.
- A `SceneTree` probe script (in the export's project, removed after) for the missing-key and `null` paths.
- `pytest spikes/slice2/tests` with `view.py`'s `rack_trip_c` renamed and `fan_running` dropped: 251 passed; file
  restored from `git archive` after.
- `slice2_server serve --no-llm` plus headless Godot for 600 frames, with a print of `_room_line` in the export only.
