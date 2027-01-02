# Wire integrity, round on 0820a521 + c9228ffe: the fuel store digested (raw-4)

Reader: Wire integrity (W), independent. Copy: `R/wire/` (export of 7700091a). Interpreter: `<venv>/bin/python`
with `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1` (`simcore.__file__` and `maxim_overdrive.__file__` confirmed
inside `R/wire/src`). Scratch: `R/wire-scratch/`.

**Run status.** The pytest job I queued through box_quiet before the owner paused `--kind check` ran once the box
released it (it was not withdrawn or re-queued): `tests/test_intent_log.py`, `test_replay.py`, `test_formats.py`,
`test_tick_digest.py`, `test_checkpoint.py`, `test_inputs.py`, `test_fuel_objects.py`, `test_fields.py` at `-n 4`:
**4657 passed in 29.80 s**, none failed or skipped. The test-dependent claims below are verified by that run.

## Findings

### Wr1 SHOULD-FIX: no committed golden pins a non-empty member 10

`tests/test_tick_digest.py::GOLDEN_TICK_1` and `tests/fixtures/replay/v2/alley.log`

Both goldens that this commit re-recorded hash an empty fuel store. `GOLDEN_TICK_1`'s `_sim` builds with `no_fuel()`.
The alley's documents (`tests/_log.py::documents`) pass `recipes=()`, so the scene places no fuel, and member 10
there is 22 zero-row arrays plus `fuel_store` = `(1, 0.0, 0)`. A grep of `tests/*.py` finds exactly one committed
64-hex digest, `GOLDEN_TICK_1`. The fuelled digest paths are
`test_determinism.py::fuel_digest` (six sticks) and
`test_tick_digest.py::test_a_world_with_fuel_moves_member_10...`. Both compare runs with each other or with an
empty store. Neither compares against a committed value.

Failure scenario: a later change to how a fuelled world's rows are built changes the bytes member 10 hashes for every
world with fuel. Examples: the node order within a part in `fuel_rows`, the order in which `area_m2` accumulates,
`node_offset`'s base, or `region_id` assignment. Two runs of one tree still agree, so the hash-seed test stays green.
The empty-store goldens don't move. No golden goes red, and the break goes unnamed, against sim_core §12 ("a step's
PR names each break") and CLAUDE.md's "committed golden fixtures" for wire formats. From PR (4), `imagine` puts fuel
on the shipped path, so logs carry such digests. A replay would then fail on an unannounced break.

Suggested fix (unverified): a second golden in `test_tick_digest.py`, tick 1 of
`Simulation.from_documents(fuelled_documents(SIX_STICKS), dx_m=0.2, ...)`, or member 10's member digests for that
world. The author may instead defer it with a trigger (PR (4) or fire_solid §6's "rebuild digest = running digest").
Either way the reason should be recorded.

### Wr2 NIT: `test_replay.py`'s module docstring doesn't list `alley-raw3.log`

`tests/test_replay.py` (module docstring, lines 3–5)

The docstring is the inventory of the replay fixtures: `v0/` and `v1/` as migration fixtures, and in `v2/`,
"`alley-raw2.log` (5b) and `alley-3a.log` (5b PR (3a)) are kept as refusal fixtures". The new kept fixture,
`alley-raw3.log`, has a test (`test_the_last_raw_3_golden_reads_but_its_world_is_refused`) but isn't in the
inventory. Failure scenario: the next re-record reads the docstring to find out which `v2/` logs must stay byte for
byte. It finds `alley-raw3.log` unlisted and treats it as stale. Fix: add it to the sentence (unverified; it is text
only).

### Wr3 NIT: a dead `assert after is not None` remains

`tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store`

`Checkpoint.fuel` is now `FuelSnapshot` with no default, and the commit removed the four sibling
`assert ... is not None` lines in this file. The one after `Simulation.restore(...).checkpoint().fuel` is left. It
can't fail, so it reads as a guard that isn't one. Fix: delete it (unverified).

0 BLOCKER, 1 SHOULD-FIX, 2 NIT

## Checked and found sound

- **The alley golden against its raw-3 predecessor, line by line** (`R/wire-scratch/cmp.py`, which parses each line,
  walks the header tree and compares bodies byte for byte; it ran before the pause). Both files are 106 lines with a
  trailing newline. The header key order is identical. Exactly two header values differ:
  - `/registry` (`a82928bf…` → `1a30f575…`)
  - `/tick_digest` (`sha256/raw-3` → `sha256/raw-4`)

  Of the 105 body lines, 74 differ, all `kind: tick_digest`. In each, the `digest` value is the only difference: a
  re-serialisation with the old digest substituted is byte-identical to the old line. The 31 record lines (join,
  agent_ready, move_to, strike, imagine, kindle, douse, regulate, posture, drop, grab, gaze, move, leave,
  agent_failed) are byte-identical. **The commit's claim holds.**
- **`alley-raw3.log` is the old `alley.log` byte for byte.** `git hash-object --no-filters` of the export's
  `alley-raw3.log` gives `b1c43d21…`, which is the old blob of `alley.log` in the diff's `index b1c43d21..f6def3f0`
  line.
- **The header fixture.** I compared `tests/fixtures/formats/v2/intent_log_header.json`'s old line (from the diff)
  with its new one: only `registry` and `tick_digest` move, with the same keys in the same order. The new line is
  `cmp`-equal to the file in the copy. `schemas.txt` isn't in the diff, so it is unchanged, as claimed.
- **The registry digest's move is named and explained.** The registry changed: `fuel_pending` is gone, and three
  tables went from reserved to (topology, loader). `docs/generated/fields.md`'s diff matches `fields.py`'s new rows.
  The only remaining `fuel_pending` mentions outside the review records are the two test texts that describe its
  retirement.
- **Reading the schemes.** `log_header.SCHEMES` reads raw-1 to raw-3 plus `TICK_SCHEME` (raw-4).
  `test_intent_log.py:450` still refuses `sha256/raw-5` with `bad_version`. The raw-3 golden test expects exactly
  "registry, tick_digest", and 3a's golden now also names `tick_digest`, correctly, since it is raw-3. raw-2's test
  already named it. These tests pass (the run above).
- **Member 10's form against sim_core §9 and fire_solid §5.4.** On the game's empty store (run before the pause),
  `fuel_members` gives 23 members:
  - 7 `fuel_objects.*`, 8 `fuel_segments.*` and 7 `fuel_nodes.*` arrays in declared column order, with little-endian
    dtype strings (`|u1` for bytes);
  - then `fuel_store` (`rec`, shape (1,)).

  `next_object_id` and `area_m2` are exact `int` and `float`, so `_value` encodes them as i64 and f64. `contact` is
  excluded, as F15 requires. The 23 members match the commit's "adds 23 members". Member order across the whole
  digest is stable: body members 6–9 are a fixed tuple (`body/digest_rows.members`), so fuel always follows them, as
  `test_member_10_is_every_fuel_column_in_table_order_then_the_store_record_last` asserts.
- **Checkpoint round trip.** `take` sets `fuel=world.fuel`. `Checkpoint.world` rebuilds through
  `FuelStore.restored`, which keeps tables, limits, components and version. `_adopt` recomputes member 10 on a fresh
  `StateDigest` and compares it with `checkpoint.members`. That is why forged columns, counter, surface or version are
  refused with or without documents (`test_a_restore_refuses_a_fuel_store_its_digests_do_not_hold`, 7×2 cases; the
  unforged checkpoint restores in the same test).

  Component names and world limits are not in member 10. Without documents they are adopted unchecked. With
  documents, `_fuel_fits` checks them, and the header's chemistry digest covers them for replay. The commit doesn't
  claim otherwise, and the earlier store_own rounds settled this. I raise no finding.

  Restore refuses a non-`FuelSnapshot` with `TypeError` after `check_documents`: with documents, `_fuel_fits` refuses
  it first as `content_mismatch`. Both pass (the run above).
- **Callers on the shipped path.**
  - `FuelDraft.append`'s token check: its one caller is `topology._insert_fuel`, which passes `_TOPOLOGY`.
  - `StateDigest._fuel`: reached from `update`, through `Simulation._adopt` and the tick's digest, and from `rest`,
    through `checkpoint` and rollback. All four call sites pass `world.fuel`.
  - `from_scene(catalogue=)` and the required `World(fuel=)`: every `World(` call in `src/` (`checkpoint.py`,
    `world_of_inputs.py`) and in the two slice spikes and `specgen/burn.py` passes a store.
  - README's example passes `catalogue=data.fuel_catalogue()`.
- **Documents.** sim_core §9 states member 10, its key ("6–10 their version") and the checkpoint's coverage. §12's
  rewrite drops the 6c history but keeps both rules: name each break, and change goldens only on a recorded change.
  CLAUDE.md's layout line now says raw-4.

All plants restored: I planted nothing, so there was nothing to restore. The fixture script and its inputs are in
`R/wire-scratch/`. The pytest run above is the only check job I queued.
