# Slice 2 build, round 1: Determinism and replay

Reader: Determinism and replay lens (`docs/code_review.md`). Branch `phase1/slice2` at `23f0bd1`, base `origin/main`
`f6b2e62`. Scope as briefed: `slice_server redact` and the redacted logs (712c013, 9a9197b), 29e004f's wiring outside
`spikes/slice2`, the build since the copy (`git diff 29e004f 23f0bd1 -- spikes/slice2`), the plan fold, and the
commit messages. Experiments ran in exports of the named commits under the session scratchpad, with the worktree's
interpreter, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`.

Counts: BLOCKER 0, SHOULD-FIX 1, NIT 2.

## Findings

### D1 SHOULD-FIX: the committed replay golden is blind to everything slice 2 added but the rack's constant heat

Location: `spikes/slice2/tests/test_slice2_metrics.py::_script` (and `FIXTURE`,
`tests/fixtures/session_slice2-log-3.jsonl`).

The fixture's script is slice 1's: walk to the crate, light it, strike in Overdrive, the vendor douses. Replayed at
`23f0bd1` through `session_metrics`, it reports `intake_max_c 20.0`, `room_max_c 20.29`, `rack_max_c 40.007`,
`rack_trips 0`, `spreads 0`. The crate's plume reaches the intake 3.3 m away at exactly zero excess, the dumpster is
never lit, the rack never trips, and no ray in the run is blocked. Planted faults, each in its own export, replayed
on the committed fixture:

- `los.clear` returning `True` unconditionally (radiation through every wall): `replay` prints **MATCH**.
- `room.intake_c` returning `outdoor_c` (no plume ever reaches the fan): `replay` prints **MATCH**.

Both plants do go red in the unit tests (`test_slice2_los.py`, `test_slice2_room.py`), so the physics is guarded.
What is not guarded is the thing the fixture's own comment promises: "A change to the engine that moves the slice's
replay turns this red in the gate." Any bit-level change in the plume, the room-through-fan path, the rack's trip or
the LOS walk (a reordered sum, a different crossing tie-break, a `**` changed to `math.pow`) leaves the golden
green. `test_the_week_1_run_replays_bit_for_bit` (`test_slice2_sim_room.py`) only reruns in process: it catches
nondeterminism, not drift, and it never goes through the log, the parser or `replay`.

It also leaves the plan's week 1 exit unmet as written (`docs/plans/slice2.md`, the week table, row 1: "a scripted run
lights the dumpster, the fan draws the plume's heat into the room, and replay MATCHES"). No committed log lights the
dumpster, so no replay of such a run is checked anywhere.

Failure scenario: a later change alters Heskestad's half-width arithmetic in its last bits. Every slice 2 playtest log
recorded before it with a dumpster fire then replays as MISMATCH, while the gate stayed green when the change landed,
so the mismatch reads as nondeterminism in the playtest verdict instead of as the change that caused it.

Proposed fix (cost measured, fix unverified): extend `_script` so the vendor spends her one charge on the crate as now,
then the player walks to the dumpster (the sim-room tests stand at `(3.0, 2.2)`, yaw π/2) and lights it, and the
fixture runs long enough for the plume to reach the intake (the sim-room tests use 1,200 ticks: intake 223 C, room
49 C). Ideally the run also trips the rack (the commit measures a trip at 436 s, about 4,400 ticks) and includes one
blocked ray. Cost: a 1,200-tick lit-dumpster run took 0.77 s CPU here, against 0.13 s for today's 200-tick fixture.
Note that no shipped scenario I ran produces a blocked ray: a 2-minute undoused dumpster fire with the body south of
it made 5,998 `los.clear` calls, all `True`. A blocked ray in the golden needs a scripted position with a solid
between a fire and the body or a fuel. Then assert the replayed counts in `test_the_committed_session_log_still_replays`
(intake above outdoor, room above its unlit value, and the rack trip if it's reached), so a future rebuild can't
quietly drop the reach. After it lands, rerun the two plants above and confirm each prints MISMATCH.

### D2 NIT: `LOG_VERSION`'s comment still says the version stays put

Location: `spikes/slice2/slice2_server/__init__.py` (the comment above `RULES_VERSION`).

The comment ends "A new key in the header and the client records are additions a reader ignores, not a new layout,
so LOG_VERSION stays." That was true of slice 1's rules bumps. In slice 2, each rules bump (2 and 3) came with a
`LOG_VERSION` bump (to `slice2-log-2` and `slice2-log-3`), because each changed the logged data's layout. A reader of
the comment would conclude that a rules change never needs a layout bump. In fact every slice 2 rules change so far
also refused all older logs by layout, before `metrics._mismatch_reason`'s "recorded under other rules" wording
could ever be reached. Failure scenario: the next author changes `room.yaml`'s keys, reads "LOG_VERSION stays", bumps
only `RULES_VERSION`, and the old fixture is then refused as "can't be replayed: ValueError: rack: missing [...]"
instead of by its version. Fix (unverified): limit the sentence to slice 1's two rules, or say that a change to a
logged data file's keys bumps `LOG_VERSION` too.

### D3 NIT: `room.yaml`'s own version names two incompatible layouts

Location: `spikes/slice2/data/room.yaml` (`version: slice2-0`), read by `config.py::_top` and `parse_room`.

`session_slice2-log-2.jsonl` carries a `room.yaml` whose `rack` section is `{heat_w}`. In `-log-3.jsonl` it is six
keys. Both say `version: slice2-0`. A `room.yaml` of the old layout is refused by `_section`'s key check, not by
its version, which is what CLAUDE.md asks of a format ("readers refuse versions they don't know"). In practice the log
layout bump covers every logged copy, and no old `room.yaml` exists outside this branch, so the effect is only the
wording of the refusal. The data files' version is `WIRE_VERSION` (inherited from slice 1), so a per-file bump would
also bump the wire. Fix (unverified): record, in `__init__.py` or in `room.yaml`'s header, that the data files'
layouts are versioned through `LOG_VERSION` while the slice is unshipped. Or give the data files a version separate
from the wire's.

## Checked, no finding

- **The digest's completeness** (`sim.py::Sim.digest`). It covers every piece of state a later tick reads: `room_c`,
  `fan_on`, `astuple(self.rack)` (`core_c`, `tripped_s`, the whole of `Rack`), plus slice 1's fields. `los.clear` reads
  `region_id`, which the digest omits. That is sound in this slice: `grid.py::destroy` changes only `material` and
  `integrity`, and nothing in the slice paints or names a region after construction, so `region_id` is a
  construction constant. If slice 2 ever adds a paint or a region edit, `region_id` must join the digest. The
  existing tests (`test_the_room_and_the_fan_are_in_the_digest`, `test_the_rack_is_in_the_digest`) move the digest
  for a 1e-9 change in each field.
- **Iteration order.** `fire.fuels` comes from `fuels_from`, which iterates `sorted(fractions.items())`, so the fuel
  order (and so the float sums in `flux_at`, `_flux_on`, `intake_c` and the digest's packing) does not depend on the
  YAML's key order. That matters because the live server logs `config.raw()` in file order, while `_build_fixture`
  writes `sort_keys=True`. Line of sight's `passing` and `own` are frozensets of ints, used only for membership.
  `config._section` uses sets only for comparison, and its errors are sorted.
- **Hash seed.** Every set in `slice2_server` is used only for membership. The committed fixture replayed under
  `PYTHONHASHSEED=0`, `3` and `4` at `23f0bd1`, and all three printed MATCH. No cross-process hash-seed test covers
  either slice's sim (`test_runs_in_processes_with_different_hash_seeds_agree` runs the engine only). That gap is
  inherited and not raised here, since nothing in the new code iterates a hashed collection.
- **Float paths in `los.py`.** `cells_on_segment` uses only `floor`, `+`, `-`, `/` and `min` with ties going to the
  lowest axis (the first minimum `min` meets), so on one machine it is deterministic. The step count is fixed by the
  end cells, not by a float compare against 1, which removes the 1.0000000000000002 case the commit names. An axis
  with `d == 0` has `left == 0`, so its `inf` never enters `min`.
- **Clocks.** `room.py`, `rack.py` and `los.py` read no clock. The scan's wiring for the new package works: I planted
  `import time; time.monotonic()` in `los.py` and `hash("a")` in `rack.py`, and
  `test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism` went red naming all three lines.
  `SPIKE_HOST` exempts only the copied `server.py`, `__main__.py` and `voice.py`, which the build did not change.
  `MUST_SCAN_SPIKES` names `slice2_server/sim.py`, and `spike_roots()` picks up `spikes/slice2` from `testpaths`.
- **State outside intents.** `fan_on` is set only at construction (and by tests). No server, view or metrics code
  writes sim state. `view.client_state` and `Observer.after` call `flux_at` and `intake_c`, which are pure reads.
- **Log versions and old fixtures.** `_check_meta` refuses by version before it parses the data, so
  `test_an_older_committed_log_is_refused_by_its_version` refuses `slice-log-2`, `slice2-log-1` and `slice2-log-2`
  by name. `RULES_VERSION` and `LOG_VERSION` are written to every log's meta.
- **Redaction (712c013) and the redacted logs (9a9197b).** `Say` returns `None` in `Sim._take`, and the placeholder
  keeps each text's length, so a redacted `say` still parses. I checked the commit's claims against the tree: all six
  files pass `SHA256SUMS`. Each replays MATCH at the commit its README names: `20261124T102756` at `a147467`, and
  `211214`, `211433`, `212542`, `231031` and `20261203T163328` at `6e105cc`. As a control, `102756` at `6e105cc` prints
  MISMATCH, as the README implies. I could not check the claim that the original and the redacted copy give equal
  `metrics` output, because the originals are off the repository.
- **The commit messages' determinism claims.** "The room's tick-by-tick value equals room.step chained on the sim's
  own intake, exactly" is held by `test_the_room_in_the_sim_is_the_rack_and_room_closed_forms_chained_over_the_ticks`,
  with an `==` on floats. 29e004f's "slice 1's last fixture is kept in the copy as the older layout this server
  refuses" holds (see above). 8a34f1c says the committed log was rebuilt with `_build_fixture`. It was, but see D1
  for what that log reaches.
