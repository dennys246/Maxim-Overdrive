# Determinism and replay, round on 0820a521 + c9228ffe: the fuel store digested (raw-4)

Reader: Determinism and replay lens (D). Copy: `<scratchpad>/review_raw4/determinism` (export of 7700091a), scratch in
`<scratchpad>/review_raw4/determinism-scratch`. Interpreter: `<venv>/bin/python`, `PYTHONPATH=src:.`,
`PYTHONDONTWRITEBYTECODE=1`; `simcore.__file__` confirmed inside the copy.

**Run status.** One pytest job (`tests/test_determinism.py -k "hash_seeds and fuel"`) was queued through box_quiet
before the coordinator's pause; it was still queued when this report was written, so its result is not here. After the
pause arrived, no new job was queued. Before the pause, I ran direct Python probes (no pytest, mypy or lint) with the
interpreter: the restore-continuation probe and the hash-seed plants below. No pytest module was run, so every claim
that rests on a pytest run is marked "unverified (box paused)".

## Findings

### Dr1 SHOULD-FIX: the hash-seed test's named plant does not prove that the test covers member 10

`tests/test_determinism.py::fuel_digest` (docstring) and commit 0820a521 ("Proofs by deletion", third bullet).

The docstring and the commit both prove the fuel case with Do1's plant: the fuel requests are ordered through a set of
their regions in `scene_fuel.requests`. That plant also reorders `grid.name_object` calls, so region ids, the cells and
the `regions` member move as well. Because of that, it turns the test red even when member 10 does not exist:

- Plant A (Do1's: `scene_fuel.requests` returns `[by[k] for k in set(by)]`): 5 seeds (0, 1, 3, 4, 7) gave 5
  different `seeded('fuel', 0.2)` strings. Red.
- Plant A with `StateDigest._fuel` returning 0 (member 10 dropped): still 5 different strings. Red without member 10.

So the stated proof does not show what the commit claims for it ("the hash-seed test now covers the fuel path through
member 10"). The coverage itself is real. A plant that moves only the fuel store's bytes shows it:

- Plant B (`fuel_rows.component_order` returns `tuple(set(chemistry.components))`, which permutes the nodes' density
  columns): 3 distinct strings across 5 seeds. Red.
- Plant B with member 10 dropped: 1 string across 5 seeds. Green. Member 10 alone carries the catch.

Failure scenario: a later change narrows member 10, for example by keying it on something stale or dropping a table.
Re-running the documented Do1 plant would stay red and certify the guard, even though the guard no longer sees fuel
bytes. Fix: name Plant B (or another fuel-only plant) as the proof in the docstring and the commit message, and keep
Do1 as a cell-path catch if that is wanted. Verified: I ran the two plants above, with and without member 10, through
`<scratchpad>/review_raw4/determinism-scratch/seeds.sh` (direct runs, not pytest). The same check through pytest is
unverified (box paused).

### Dr2 NIT: no shipped-path test of member 10's per-tick reuse or of restore continuation with a non-empty store; the replay golden's store is empty

- `tests/test_tick_digest.py::test_a_world_with_fuel_moves_member_10_and_a_tick_that_leaves_the_store_rehashes_none_of_it`:
  the name says "a tick", but the test calls `StateDigest.rest` directly and never calls `Simulation.step`.
- `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` restores a fuelled checkpoint. It
  compares only `tables is taken.tables`, never the tick digests of the live run against those of the restored run.
- `tests/fixtures/replay/v2/alley.log` is built from `tests/_log.py::documents`, whose `recipes=()` places no fuel. The
  replay golden therefore exercises member 10 only as an empty store at version 0.

Failure scenario: `Simulation.step` or `_adopt` is changed to pass member 10 a key that moves every tick (a
snapshot's identity, say), or a restore seeds it at a different version. The digests would still agree, so no test
fails, but every tick would rehash member 10 (§10's counter would grow), and nothing would show it. Once
`imagine` writes fuel (PR (4)), the version key is what makes a restored run hash what the live run hashes, and no
test exercises that path with a non-empty store.

I measured that it holds today. `determinism-scratch/probe_restore.py` steps six sticks, and separately one stick,
for 3 ticks, checkpoints, restores with documents, then steps both runs 7 more ticks. All 7 tick digests and all 7
`digest_bytes_hashed` values are equal. The per-tick bytes equal those of a fuel-free twin (3298 / 233698 / 3298), so
member 10 is not rehashed on any tick. Proposed fix (unverified): add these two assertions to a test on the shipped
path.

### Dr3 NIT: the store's `limits` and `components` sit outside member 10, so a restore without documents adopts forged ones

`src/simcore/core/tick_digest.py::fuel_members`, `src/simcore/core/simulation.py::Simulation.restore`.

`FuelSnapshot.limits` (the world limits) and `.components` (the names of the density columns) are not hashed. The
density column's width is covered, through the member's shape. With documents, `world_of_inputs._fuel_fits` checks
both; without documents, nothing does. This matches how `Checkpoint.limits` (ActionLimits) is treated, and the comment
in `checkpoint.py` states it, so this is not a defect today. Failure scenario once PR (4)'s `imagine` inserts fuel: a
checkpoint restored without documents with `max_objects` lowered, or with two component names swapped, refuses an
insert the live run accepted, or misreads a density column. The tick digests agree until that tick and diverge after
it. Trigger: PR (4) (inserts at run time) or step 9's loader. Unverified (box paused).

0 BLOCKER, 1 SHOULD-FIX, 2 NIT

## Checked and sound

- **Byte order of member 10 is fully determined.** Every column has an explicit dtype in `fuel_rows` (`<u4`, `<u2`,
  `<f8`, `<i8`, `u1`). `array_member` forces the `<` byte order and C order. `u1` gives `|u1`. 2-D columns (geometry,
  density, part_area and others) carry their shape in `combine`. Columns follow `empty_columns(spec)`'s order: `appended`
  iterates the old table's keys, so `append`'s `| {"region_id": ...}` cannot reorder them. The table order is the fixed
  tuple `FUEL_TABLES`. The `fuel_store` record is `(int counter, float(area_m2), int version)`, encoded as `<q`/`<Q` and
  `<d` with exact-type checks (a numpy scalar raises loudly). `area_m2` accumulates in insertion order. This was read in
  the code; `test_the_store_record_holds_...` pins the record (unverified (box paused)).
- **Member order is stable.** `MemberDigests` keeps insertion order: cells, records, bodies (a fixed name set from
  `needs.fields`, `body/digest_rows.members`), then the 23 fuel members, all seeded in `_adopt`. A fresh seed on restore
  or checkpoint produces the same order. A dropped or extra column changes the `Member` tuple, so the restore is refused.
- **The version key cannot go stale today.** `FuelStore.commit` is the only code that replaces `_tables`, and it bumps
  `_version` whenever the tables change. `FuelStore.restored` keeps the snapshot's version. The only caller of `commit`
  is `world_of_inputs.constructed`, which runs before the world exists. No tick writes fuel (searched `src` for
  `.commit(`, `.draft()`, `fuel=`). A `World` holds one store for its whole life. A rolled-back tick changes no fuel;
  `rest()` reuses member 10 (same version, 0 bytes). `World`'s docstring names the one hole that remains (a caller that
  keeps the store can commit later, review Ad1). That commit would bump the version, and `checkpoint`'s live-against-fresh
  check would catch it.
- **`StateDigest.rest` reuses member 10 only when the version is unchanged.** `MemberDigests.refresh` compares
  `held[0] == key`. Probe: the per-tick bytes in a fuelled world equal those of a fuel-free world.
- **The restore's re-seed and comparison are complete for the fuel store.** `_adopt` seeds a new `StateDigest` with
  `fuel=world.fuel` and compares the full `Member`s (name, dtype, shape, digest) of every state member. That covers
  every column, the counter, the surface and the version. The forge matrix in
  `tests/test_inputs.py::test_a_restore_refuses_a_fuel_store_its_digests_do_not_hold` covers these with and without
  documents (unverified (box paused)). `limits` and `components` are not covered (Dr3).
- **The hash-seed test covers the fuel path**, as Dr1's Plant B shows. Unplanted, it gives one digest string across
  seeds 0, 1, 3, 4 and 7. Addendum: the pytest job queued before the pause finished after the hand-off.
  `pytest -q tests/test_determinism.py -k "hash_seeds and fuel"` reported 1 passed, on the unplanted tree.
- **alley.log (static check).** `diff alley-raw3.log alley.log` gives 150 changed lines: the header plus 74 tick lines.
  With every `"digest"` value masked, only the header line differs, and in it only `registry` and `tick_digest`. This
  matches the commit's claim. Replay of alley.log through `tests/test_replay.py` was not run: unverified (box paused).
- **Live against restored continuation with fuel.** Bit-identical digests and bytes over 7 ticks, for 1 and 6 sticks
  (probe above).

All plants restored: `scene_fuel.py`, `tick_digest.py` and `fuel_rows.py` were each compared with `cmp` against
their pre-plant copies (identical), and `grep -rn PLANT src` finds nothing.
