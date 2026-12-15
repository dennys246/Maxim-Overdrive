# Slice 2 build, round 1: Architecture

Reader: Architecture (charter row: root cause or band-aid, right layer and owner, standing rules, honest docs, one
job per unit). Against `docs/architecture.md`, `docs/roadmap.md`, CLAUDE.md, `docs/plans/slice2.md` and its brief
`docs/plans/next_steps/slice2.md`. Tree: `23f0bd1` (origin/main `f6b2e62`). Scope as briefed: 712c013, 9a9197b,
29e004f's wiring outside `spikes/slice2`, `git diff 29e004f 23f0bd1 -- spikes/slice2`, da5d852, and every commit
message in `origin/main..23f0bd1`. The verbatim copy of slice 1 was not re-reviewed.

Experiments ran in an export of `23f0bd1` under the scratchpad (`git archive | tar -x`), with the worktree's
interpreter and `PYTHONDONTWRITEBYTECODE=1`. Nothing in the worktree was edited, staged or committed except this file.

Counts: 0 BLOCKER, 5 SHOULD-FIX, 6 NIT.

## SHOULD-FIX

### A1. The rack's trip shuts off the room's only cooling path: the AI can stay down for half an hour, or for good under the plan's own rule

Location: `spikes/slice2/slice2_server/sim.py::Sim.fan_running`, `spikes/slice2/slice2_server/rack.py::step`.

The fan runs only while the rack is up (`fan_on and not rack.tripped`), and a tripped rack dissipates nothing, so its
core settles to the room's air. Once the room's air is at or above `trip_c` (80 C), every tick resets
`tripped_s = trip_s`, the fan never runs, and the room can cool only through `envelope_w_k`. 8a34f1c measured the
room at 105 C at 7 min with the dumpster lit, and calls the result "a tuning question for week 3, not a defect here".
It isn't only tuning. It is a lock built into the structure: the one actuator that can cool the room depends on the
temperature that actuator would bring down.

Measured (export, `rack.step` and `room.step` chained at 0.1 s, the shipped `room.yaml`, room and rack at 105 C, fire
out, intake at 20 C, fan switched on):
- with the shipped `envelope_w_k: 50`, the rack comes back after **36.4 min**;
- with `envelope_w_k: 0`, which is what the plan says (§3.3 "ventilated by the fan alone while the door is cut", and
  the brief's "loses heat through the fan alone"), the rack is **still tripped after 240 min**, the room still at 105 C.

Failure scenario: in any playtest where the fire pushes the room past 80 C, the AI loses its fan, and with it its
only act until week 2's sprinkler, for the rest of the session. H3 ("the minds matter") then reads an AI that can't
act, and the verdict blames the AI rather than this coupling. Changing constants alone, short of raising `trip_c`
above any temperature the room can reach, doesn't remove the lock.

Fix (unverified): decide this now, in the plan, before week 2 builds the AI's tree on top of it. The options are the
owner's: the fan's power doesn't depend on the rack's trip; the trip has a restart rule that doesn't need the room to
cool first; or the lock stays as a deliberate stake, written down as one. Until then, record the measurement in plan
§3.3, not only in a commit message.

### A2. The room's envelope leak contradicts the plan and the brief, and the plan wasn't changed

Location: `spikes/slice2/data/room.yaml` (`envelope_w_k: 50.0`), `spikes/slice2/slice2_server/room.py` (module
docstring, `step`).

Plan §3.3 (folded in da5d852, from R2): "one thermal node, ventilated by the fan alone while the door is cut". The
brief says the same. d44ed7a and dc9f7a4 add a UA leak to the outdoor air. No commit message says the code departs
from the plan, and the plan still reads "fan alone". This matters because of A1: the leak is the only thing that ever
brings the rack back, so the departure is carrying weight.

Failure scenario: a reader checks the room against plan §3.3, or a later session "fixes" the code back to the plan by
setting `envelope_w_k: 0`, and the AI goes from 36 minutes down to down for good (A1's numbers), with no test going
red. `test_slice2_room.py` covers a sealed room, so it allows that setting.

Fix (unverified): either the plan's §3.3 says the room leaks through its envelope (with its UA, why it's there, and
that it's the trip's only way out), or the leak is removed. That choice comes after A1's.

### A3. The room is outside the grid, so plan §3.1's window and S2-8's purpose have nothing to show, and the plan doesn't say so

Location: `spikes/slice2/slice2_server/alley.py` (module docstring, `scene`), `docs/plans/slice2.md` §3.1, S2-8.

The scene ends at y = 4.0 m, the wood wall's back face. The alley docstring says: "The room itself is not in the
grid: it is one air node behind the wall, so nothing in the cells stands for its air." The rack, the room head and
the room's space are not cells either. S2-8 says the glass window is there "so the player sees the room and the AI's
acts", and §4 makes the window part of week 1's build. The client draws only snapshot channels ("Visuals come from
snapshot channels, not art", CLAUDE.md, Client standards). With the room outside the grid, glass cells in the wall
would show the void past the grid's edge.

This is a real architecture choice (the room as a closed form rather than cells), made in a docstring. The plan
doesn't record it, and it decides how the window, the cut-away camera and the room head get built.

Failure scenario: week 1's window goes in as glass cells, the player looks through it and sees no room, rack or fan.
Then either the room gets added as cells late, reworking `alley.scene`, the grid's shape and the client, or the room
is drawn as art outside the snapshot channels, which breaks a client standard.

Fix (unverified): before building the window, write the choice into plan §3.1: room cells that carry no physics (walls,
floor and a rack drawn from cells, with the air still the node's), or the window drops S2-8's "sees the room" part.
Either way, also fix §3.3's "Conduction through the wall stays the heat field's": the heat field ends at the wall's
back face, so it can't carry anything into the room. The C1 argument shows the coupling is negligible; it isn't
"left to the heat field" (`room.py`'s docstring repeats the same wording).

### A4. The committed logs' privacy check runs once at exit, and only on slice 1's folder

Location: `spikes/slice/playtest_logs/` (9a9197b), `docs/plans/next_steps/slice2.md` (Exit test),
`spikes/slice/tests/test_redact.py`.

O140's check ("reads every committed log and fails on any `say` or line text that is not placeholder only") exists
only in the brief's exit script, which runs once and isn't in `prepush.sh` or CI. It also scans only
`spikes/slice/playtest_logs/*.jsonl`. The brief says "Slice 2's own logs follow the same rule", and those will land in
slice 2's own tree. `test_redact.py` tests the tool on a fixture, not the committed files. 9a9197b's "a scan of every
string left in the copies" was done by hand.

Failure scenario: after the exit test has passed once, a later commit adds an unredacted log, by copying an original
or by a regression in `redact.py`. Every gate and CI job stays green, and the player's words go into the public
repository, which can't be undone (`playtest_data_note.md` §5).

Fix (unverified): move the placeholder scan and the `SHA256SUMS` check into a gate test over every
`spikes/*/playtest_logs/*.jsonl`, so it runs on every push. The exit script can then call it.

### A5. The redacted logs, the verdict's durable evidence, live in a folder the plan deletes

Location: `spikes/slice/playtest_logs/` (9a9197b), `docs/plans/slice2.md` §6 ("Slice 1 lives in `spikes/slice/` and
is deleted at step 10's close").

O139 chose option B so that "the verdict's evidence becomes durable and checkable by anyone reading the public repo"
(playtest_data_note §5). 9a9197b puts that evidence inside a folder that §6, a line this branch wrote in da5d852,
schedules for deletion. Git history keeps the files, but the README's own check (`git worktree add <dir> <commit>`)
assumes a reader starts from the tip, and at the tip the logs would be gone.

Failure scenario: step 10's close runs `git rm -r spikes/slice` as §6 says. The six logs, their sums and the README
are gone from the tip, and nothing records where they went.

Fix (unverified): one line in §6 (or the logs' README) saying where `playtest_logs/` moves at step 10's close, for
example `docs/design/reviews/slice_week4/`, or that it stays.

## NIT

### N1. S2-8 says ray opacity is a per-material property; the code hard-codes a list of names

Location: `spikes/slice2/slice2_server/los.py::PASSING`.

S2-8: the ray "reads a property per material so transmittance can come later". `PASSING = ("air",)` is a constant in
code. It isn't in the material table, and it isn't in the spike's `data/` (CLAUDE.md: "Tunables live in `data/`
YAML"). Scenario: whoever adds transmittance has to replace a set of names with a property, a change of contract
rather than a value. Fix (unverified): a `transmits` key per material in the spike's `fuel.yaml` materials block
(`src`'s table is out of bounds under S2-1), or the plan says a name list is enough for slice 2.

### N2. Two owners for the plume's convective share

Location: `spikes/slice2/slice2_server/room.py::virtual_origin_m` (hard-coded `0.7`),
`spikes/slice2/slice2_server/sim.py::_plume_fire` (`1 - radiant_fraction` from `fuel.yaml`).

The plume rebuilds total power as `convective / 0.7`, and the sim builds convective power from the fuel file's
`radiant_fraction`. They agree only while `radiant_fraction` is 0.3. Scenario: week 3's tuning changes
`radiant_fraction` to 0.4 (one change per session). Then the virtual origin uses `Q = 0.857 P` and the intake
temperature shifts, with no test going red, because the room's tests build `room.Fire` directly. Fix (unverified):
pass the total power (or the share) into `room.Fire`, so one value owns it.

### N3. The plume's geometry is decided in the orchestrator, not the plume's owner

Location: `spikes/slice2/slice2_server/sim.py::_plume_fire`.

Where a box's plume rises from (its top face), its diameter (a disc of equal footprint area) and its convective share
are physics choices marked gamey. They live in `sim.py`, outside `room.py`'s closed-form tests, and only the sim-level
test reaches them. Fix (unverified): move it to `room.py` beside `Fire`, where its tests are.

### N4. Sim gathers the data center's state across four places

Location: `spikes/slice2/slice2_server/sim.py::Sim` (`room_c`, `rack`, `fan_on`, `intake_c`, `fan_running`,
`_ventilate`, `digest`), `view.py::client_state`, `metrics.py::Observer`.

The room, rack and fan are three loose fields on `Sim`. The digest, the view and the observer each read them one by
one (`sim.config.room.rack.trip_c` from the view, for instance). Week 2 adds the sprinkler, exposure and the AI's
pushes to the same node. Each new piece of state has to be added in four places, and the digest is the one that
breaks replay if it's missed. The rack's digest omission was planted and caught (8a34f1c), so this is a growth risk,
not a defect today. Plan §3.5's "components on its motherboard" names the seam. `Sim` is at 376 lines against slice
1's 321.

### N5. The wire and `room.yaml` changed shape under an unchanged `slice2-0`

Location: `spikes/slice2/slice2_server/__init__.py::WIRE_VERSION`, `spikes/slice2/data/room.yaml`,
`godot/scripts/main.gd::_on_state` (`message["room"]`).

dc9f7a4 adds a `room` key that the client reads unconditionally, and 8a34f1c changes `room.yaml`'s `rack` section from
one key to six. Both stay `slice2-0`, the version the data files share with the wire (slice 1's design, inherited).
Old logs are refused by `LOG_VERSION`, so replay is safe. But a client from this branch talking to a server from
29e004f fails on a missing key instead of refusing the hello, and a dc9f7a4 `room.yaml` fails as "missing keys"
rather than "unknown version". In a spike that ships its client and server together this costs little. It is noted
against "Readers refuse versions they don't know, loudly". It's for Wire integrity to weigh.

### N6. Plan bookkeeping

- `docs/plans/slice2.md` §5 promises the plume "against Heskestad's published correlation (validation, cited)".
  d44ed7a says the handbook's 25 is "quoted from memory". That isn't a citation yet; the commit is honest about it, and
  the plan should be too.
- The copy ruling ("owner, 2026-12-13", §6, §10.2) has no decision record. The brief's file list doesn't let this
  branch write `docs/design/decisions/`, so name who files it (O133 to O136 are reserved for this step, O116).
- S2-6's time-box is "proposed three weeks from the first build commit". That commit (d44ed7a) is in, and the plan
  still reads "open". The brief asked for the owner's number before building.

## Checked, no finding

- **`src/` untouched:** `git diff origin/main...23f0bd1 -- src` is empty, as S2-1 and the brief require.
- **Gate wiring (29e004f):** `testpaths`, the per-file ignores, both ruff lines in `prepush.sh` and `SPIKE_HOST` /
  `MUST_SCAN_SPIKES` each name `spikes/slice2` beside slice 1's entries, as the brief lists. No process is spawned, so
  `ALLOWED_SPAWNS` is unchanged. mypy's `files` doesn't include spikes, so slice 2's "mypy clean" claims were run by
  hand, as slice 1's were. That is inherited, not new.
- **The copy's renames:** package, helper, test names and log and rules versions are all slice 2's own. The older
  fixtures stay committed and are refused by version.
- **Line of sight as an injected, required collaborator** (`Fire.sight`, keyword-only, no default) follows "push
  invariants into types". The fire never reads cells, and `Sim._sight` owns the read of the frame. That is the right
  owner.
- **Energy between the rack and the room:** `rack.step` returns `P - C dT/dt` over the tick, and `room.step` takes it
  as the rack's power. That is conservative by construction, and 8a34f1c planted a fault against it.
- **Redaction (712c013):** a slice-server command beside `replay` and `metrics`, as the brief asks. It refuses to
  overwrite, refuses unreadable records and writes nothing then. Same-length placeholders keep the `say` parser's
  bounds. Untouched records are copied byte for byte.
- **Plan fold (da5d852):** R1 to R5, R7 and R9 are folded as the brief lists. The wall moved to the north side and §3.1
  says so. The plan is 2,017 words, under its 2,500.
- **Commit claims compared against the tree:** the dumpster's bounds and 0.4 m wall (`alley.py`), the fan on all session
  (`Sim.__init__`), the room, fan and rack in the digest, client state and observer, the log and rules versions 2 and
  3 with their fixtures, and the `@example` for the 1.6 m walk (`test_slice2_los.py`). All match. I didn't rerun the
  measured temperatures; that is Executor's job.
