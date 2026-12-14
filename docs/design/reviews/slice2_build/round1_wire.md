# Slice 2 build, round 1: Wire integrity

Reader: Wire integrity (`docs/code_review.md`). Branch `phase1/slice2` at `23f0bd1`, base `origin/main` `f6b2e62`.
Scope as briefed: `712c013` and `9a9197b` (redaction and the redacted logs), `29e004f`'s wiring outside
`spikes/slice2`, `git diff 29e004f 23f0bd1 -- spikes/slice2`, `da5d852`, and every commit message as a claim.
Experiments ran in exports under the scratchpad (never the worktree), with `<worktree>/.venv/bin/python`,
`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`.

Counts: **0 BLOCKER, 3 SHOULD-FIX, 6 NIT.**

## Contracts the diff adds or changes

| Contract (type) | Owner | Producers, before → after | Consumers, before → after | What each consumer gets |
|---|---|---|---|---|
| `client_state()["room"]`, seven keys (payload, wire) | none written; `view.py::client_state` is de facto | none → `view.py` | none → `godot/scripts/main.gd::_on_state` | Keys match one for one (`air_c`, `intake_c`, `fan_on`, `fan_running`, `rack_c`, `rack_trip_c`, `rack_tripped`), checked by hand. No test couples them: W1 |
| `WIRE_VERSION` `slice2-0` (wire) | `slice2_server/__init__.py` | unchanged | client hello, every data file | A `dc9f7a4`-or-earlier client on this server, or this client on a `29e004f` server, both say `slice2-0`; this client indexes `message["room"]` unconditionally. Same-tree only in practice: W8 |
| `room.yaml` (persisted, data) | `slice2_server/config.py::parse_room` | none → `data/room.yaml` (rack section reshaped in `8a34f1c` at the same `slice2-0`) | `config.raw` → log header → `config.parse` in `metrics.read_log`, `__main__` serve and replay | Loads and validates in `test_slice2_config`, `test_slice2_rack`. Rack reshape not versioned at the file: W7 |
| `config.FILES` + `"room"` (persisted, log header) | `config.py` | 3 files → 4 | `log_meta`, `read_log`, `__main__` | Older logs refused first by `LOG_VERSION`, and would be by `set(files) != FILES` too |
| `LOG_VERSION` `slice2-log-1 → -2 → -3`, `RULES_VERSION` `-1 → -3` (persisted) | `__init__.py` | bumped twice | `metrics._check_meta`, `_why_not`; fixtures | Old fixtures `slice-log-2`, `slice2-log-1`, `slice2-log-2` kept and each refused by version (`test_an_older_committed_log_is_refused_by_its_version`, ran green). The comment around them is stale: W5 |
| `Sim.digest()` + `room_c`, `fan_on`, `rack.*` (persisted: log end digest) | `sim.py::digest` | grown | `replay`, `metrics`, committed fixture | Fixture rebuilt with `_build_fixture`; replays MATCH. The fixture never reaches the plume, the trip or a blocked ray: W4 |
| `fire.Sight` and `Fire(..., sight=)` required, `fuels` default dropped (call) | `fire.py` | none → `Sim._sight` | `Fire.flux_at` (player chest in `heat_debt` step, HUD `flux_w_m2`, vendor perception), `Fire._flux_on` | Every `Fire(` caller passes `sight=` (grep: `sim.py:60`, 10 test sites). The vendor's `Perception.flux` now goes through LOS; its thresholds were tuned in open air, which only holds while nothing solid stands between stall and fire |
| `los.PASSING = ("air",)` (vocabulary) | `los.py` | new | `Sim.__init__` maps names to ids via the material table | `table.by_name["air"]` exists; a renamed material would `KeyError` at start, loudly |
| Convective share (gate/constant) | split: `fuel.yaml::fire.radiant_fraction` and `room.py::virtual_origin_m` literal `0.7` | new | `sim._plume_fire` (uses `1 - radiant_fraction`), `room.virtual_origin_m` (divides by `0.7`) | Agree only at `radiant_fraction = 0.3`: W3 |
| `fuel.yaml objects.dumpster`, scene box `dumpster`, `data_center_wall` wood, `wall_north` split into `wall_north_west`/`data_center_wall`/`wall_north` (vocabulary: region names) | `alley.py::scene` | new names | `fuels_from` (name must be a box, material must have a fuel entry: ok), `_strike` (any named solid: the wooden wall can be struck, fine), `_kindle` (fuels only, so the wall cannot be kindled: matches S2-7), client palette (by material id from welcome: wall draws as wood) | Consistent. `grep wall_north` finds no other reader |
| `Observer` new fields → `metrics --json` `replayed` (payload) | `metrics.py` | new | `report()`; private `_rack_was_tripped` filtered by `startswith("_")` | `report` prints "fan on N s" from `fan_ticks`, which counts the fan *running*: W9 |
| `room.Fire` (name) | `room.py` | new | `sim._plume_fire`, tests | A second class named `Fire` in the same package beside `fire.Fire`: W6 |
| `slice_server redact` CLI (operator surface) | `spikes/slice/slice_server/redact.py` | new | the owner at session end; `README.md` line 48 ff. | Copied verbatim as `slice2_server redact` |
| Redacted playtest logs + `SHA256SUMS` + README (persisted) | `spikes/slice/playtest_logs/README.md` | new | O140's check in `docs/plans/next_steps/slice2.md` exit test | Checked below; slice 2's own logs fall outside that check: W2 |
| Gate wiring: `testpaths`, ruff paths, per-file ignores, `SPIKE_HOST`, `MUST_SCAN_SPIKES` (gate) | `pyproject.toml`, `scripts/prepush.sh`, `tests/test_determinism.py` | slice 1 only → both | `_testroots.spike_roots` (so `test_isolation` and the determinism scan pick slice 2 up by `testpaths`), `test_the_gate_lints_and_formats_every_path_it_tests` (holds prepush's ruff lines to `testpaths`) | All consistent. mypy's `files` is `src, tests, scripts`, so neither spike is type-checked by the gate (pre-existing for slice 1; the commits' "mypy clean" was a by-hand run) |

## Findings

### W1 SHOULD-FIX: nothing holds the server's `room` keys to what the client reads

`spikes/slice2/slice2_server/view.py::client_state` produces `room`; `spikes/slice2/godot/scripts/main.gd::_on_state`
indexes seven of its keys. No Python test reads `client_state(sim)["room"]`, and no gate step loads the spike's
GDScript (the commit says so). **Ran:** in an export, renamed `"rack_tripped"` to `"rack_trippd"` in `view.py`;
`pytest spikes/slice2/tests` gave 251 passed. In play, `room["rack_tripped"]` on a missing key is a Godot runtime
error on every state message, so the HUD line (the only place the player sees the room, the fan and the rack until
the window lands) breaks silently in the gate and loudly in the playtest. Slice 1 had the same gap for its keys, but
this branch adds a new block the week-2 AI will grow. **Fix (unverified):** a test that pulls every `room["…"]`
literal out of `main.gd` with a regex and asserts the set equals `client_state(Sim(C))["room"].keys()`; one line of
grep, and it fails on either side's rename.

### W2 SHOULD-FIX: O140's redaction check reads only slice 1's folder, and slice 2's logs go to another

O140 makes "slice 2's exit test reads every committed log and fails on any `say` or line text that is not
placeholder only" the guard, since `SHA256SUMS` would pass an unredacted copy. The brief's exit test globs
`spikes/slice/playtest_logs/*.jsonl` only. `spikes/slice2/README.md` (Playtests) sends slice 2's redacted copies to
`playtest_logs/`, which relative to that README is `spikes/slice2/playtest_logs/`, and the brief says "Slice 2's own
logs follow the same rule". Scenario: a slice 2 session committed with one vendor line unredacted (a `redact` run on
the wrong file, or a hand-copied original) passes the exit test, and the player's words go public. **Fix
(unverified):** make the check a gate test over `spikes/*/playtest_logs/*.jsonl` (it is ten lines and runs in
milliseconds; the gate then holds it on every branch, not once at hand-off), or at least widen the exit test's glob.
The brief is the owner's file, so the gate test is the in-scope fix.

What I checked on the committed logs (all pass): `shasum -c SHA256SUMS` OK for all six; a scan of every string in
every record found only intent types, `npc_line`, vendor states, `llm` and the end digests (no path, host or
address), and every `say` and `line.text` is all `x`; counts match the commit (29 `say`, 74 lines, 103 texts).
Replays: `20261124T211433`, `20261124T231031` and `20261203T163328` at `6e105cc`, and `20261124T102756` at `a147467`,
each MATCH on this Mac (the claim was on the mini; the other two I did not run). `20261124T211433` also MATCHES on
`23f0bd1`'s slice 1. The redactor's coverage of the log's text-bearing records is complete for slice 1's writer:
`server.py` logs `intents` (raw client dicts, `say` blanked), `line` (blanked), `stats`, `client` joined/left (its
`why` comes from socket errors and `WireRefused` details, which echo no payload: JSON decode messages carry
positions, not content), `end`, `crashed`.

### W3 SHOULD-FIX: the convective share is stated twice, and only agrees at today's number

`spikes/slice2/slice2_server/sim.py::_plume_fire` hands the plume `(1 - radiant_fraction) * P` from `fuel.yaml`;
`spikes/slice2/slice2_server/room.py::virtual_origin_m` recovers the total power as `convective_w / 0.7`. Scenario:
week 3 retunes `radiant_fraction` to 0.35 for the stall's band; the plume's virtual origin is then computed from a
total power 7% low, the intake temperature shifts, and every closed-form test still passes because they build
`room.Fire` with the 0.7 assumption baked in. One fact, two owners (B36). **Fix (unverified):** pass the total power
(or the radiant fraction) into `room.Fire` so `virtual_origin_m` takes it from the one owner, `fuel.yaml`.

### W4 NIT: the committed replay fixture never exercises the new state paths

`spikes/slice2/tests/test_slice2_metrics.py::_script` lights the crate, 3.4 m from the intake; at that offset the
plume excess at the intake is about `exp(-(3.4/0.3)^2)`, zero in floating point, the rack does not trip in 20 s and
no ray crosses the wooden wall. So the gate's committed-log replay holds the room node's rack-only drift and nothing
of the plume, the trip or LOS. `test_slice2_sim_room` covers those by live rerun, not through the log path. The plan's
week-1 exit reads "a scripted run lights the dumpster ... and replay MATCHES". **Fix (unverified):** a second
committed fixture (or a longer script) that kindles the dumpster from (3.0, 2.2) facing north, as
`test_slice2_sim_room._run` does.

### W5 NIT: stale claims about the log version

`spikes/slice2/slice2_server/__init__.py` ends its `RULES_VERSION` comment with "...not a new layout, so LOG_VERSION
stays", directly after text saying slice 2 bumped `LOG_VERSION` twice; `spikes/slice2/README.md` line 14 still says
"Session logs carry `slice-log-2`" (they carry `slice2-log-3`), and its title is slice 1's. A reader trusting either
would look for the wrong version when a log is refused.

### W6 NIT: two classes named `Fire` in one package

`room.Fire` (a plume input) beside `fire.Fire` (the fire system). `sim.py` disambiguates by module, but a later
`from slice2_server.room import Fire` next to the fire import shadows silently. `PlumeSource` or similar would do.

### W7 NIT: `room.yaml`'s rack section changed shape at the same version

`8a34f1c` turned `rack:` from a constant into the node's six keys, still `version: slice2-0`. The loader refuses the
old shape loudly (missing keys), and logged copies are covered by the `LOG_VERSION` bump, so nothing misreads; but
"every format is versioned" is held here by key checks, not the version. The spike's one shared `WIRE_VERSION` for
wire and data makes a data-only bump impossible without bumping the wire; that is slice 1's convention, noted, not
asked to change.

### W8 NIT: the client reads `room` unconditionally under an unchanged wire version

`main.gd::_on_state` indexes `message["room"]`; a `29e004f`-era server sends no `room` and says `slice2-0`, so a
mixed pair crashes the HUD instead of being refused at hello. Both halves ship from one tree and the playtest
procedure runs them together, so this is low risk; noted because the `__init__` comment describes new keys as
"additions a reader ignores", which this reader does not.

### W9 NIT: `report` labels running seconds as "fan on"

`metrics.py::report` prints `fan on {fan_ticks * TICK_S} s`, but `Observer.fan_ticks` counts `sim.fan_running()`
(switched on and rack up); the HUD distinguishes "on" from "on, stopped: rack down". Once week 2's AI switches the fan,
a verdict quoting "fan on 400 s" will mean "ran 400 s". "fan ran" fixes it.

Also NIT-level, not numbered: `room.yaml` restates derived values (`room.start_c` 20 is "the outdoor air's", which
is `parse`'s `ambient_c`; `rack.start_c` 40 is `start + heat_w / h_a_w_k`), so a retune of either source leaves a
start transient the comment says isn't there.

## Commit messages as claims

- `712c013`: redaction behaviour and refusals match `redact.py`; I did not re-plant `_blank`.
- `9a9197b`: verified as above (hashes, string scan, counts, four of six replays MATCH).
- `29e004f`: wiring as stated; `ALLOWED_SPAWNS` untouched is right (no spawn added). "mypy clean" in later commits
  cannot come from the gate, which doesn't type-check spikes.
- `dc9f7a4`: "The HUD's GDScript parses under Godot 4.7.2 --check-only": rerun on `23f0bd1`'s export after
  `--import`, exit 0. "The owner ruled copy over extend (2026-12-13)": recorded in the plan's §6 and §10 only, no
  decision record (the brief reserves O133 to O136); Architecture's call whether it needs one.
- `8a34f1c`: both spikes' suites in one session gave 459 passed on the export (the 679 includes the root tests I did
  not run). The measured numbers I did not reproduce.
- `da5d852`: the plan's §6 points at `next_steps/slice2.md` for the wiring, which exists at
  `docs/plans/next_steps/slice2.md` and lists the same four files plus `tests/test_isolation.py`, which the branch
  rightly didn't need to touch (`spike_roots` reads `testpaths`).
