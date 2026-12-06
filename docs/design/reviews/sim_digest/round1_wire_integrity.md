# Step 6a, round 1: Wire integrity

**Scope.** `git diff origin/main...bbe21d3` (origin/main ff025a9), read against the brief, `rules.md`, the author's
flags, `sim_core.md` §2, §6, §7, §9 and §10, and every producer and consumer outside the hunks of the contracts the
diff touches: `protocol/encoding.py::snapshot` and its callers, `CellFrame` and `Region` and their readers
(`frames.Frame`, `reductions`, `applier`, `scripts/client_fixtures.py`), the wire catalogue (`protocol/catalogue.py`),
the committed wire and snapshot fixtures, `TickReport` and `WorkCounters`, and the registry's artifact. What I ran:
the eight modules nearest the wire, read-only in the worktree (`test_client_fixtures`, `test_snapshot`, `test_fields`,
`test_wire`, `test_fuel_fixtures`, `test_tick_digest`, `test_checkpoint`, `test_frames`: 427 passed, 1 skipped); a
main-vs-branch byte comparison of `snapshot()` over a 39-tick lit-and-struck run at 0.2 and 0.1 m, plus the alley's
region cells (archives of both commits in a temporary directory); the tick-1 golden on linux/amd64 (Docker, the
golden image's Python 3.12.3 with the locked numpy 2.5.5, scipy 1.18.1, idna 3.20) and on macOS arm64; and probes of
`Simulation.restore` and `Simulation(world)` on the branch's archive. Nothing in the worktree was edited apart from
this file.

## Contract table

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after |
|---|---|---|---|
| `snapshot()` dict (keys, order, dtypes, values) | literal dict → each registry cell field's `snapshot` channels, in registry order, through `QUANTIZATIONS` | `tests/test_snapshot.py`, `tests/test_tick_digest.py` only; no caller in `src/` or `scripts/` before or after | Byte-identical: same keys in the same order (`shape, cell_size_m, time_s, material, crack, glow, temperature_c`), same dtypes, same array hashes at frame 0 and frame 39 (crack non-zero), both spacings. Verified. |
| `CellFrame` public surface | four typed array fields → one `fields` mapping (every registry cell field, `region_id` included) with four properties | `Frame.reading`, `reductions` (via `CellState`), `encoding.snapshot`, SEM bridge through `Frame`; tests via `dataclasses.replace` | Same arrays through the same attribute names; the positional constructor changed, and its only callers (`CellFrame.of`, tests' `replace`) moved with it. |
| `Region` | `cells` mask field → `RegionEntry(id, footprint, solid)` + `ids` array, `cells` computed `ids == id` (cached per instance); `==` now ignores cells | `applier`, `reductions`, `frames`, `scripts/client_fixtures.py::region_cells`/`fire_channels` | Same cells on every scene I ran (determinism scene both spacings, alley: identical counts and `region_cells` hash). Client snapshot fixtures regenerate unchanged (`test_client_fixtures` green). |
| Field registry (`FieldSpec`, `FIELDS`, `WRITERS`) | + `default`, `snapshot` columns, `LOADER` writer, `region_id` field | `grid.empty` (default), `encoding.snapshot` (snapshot), `tick_digest` (digested), `writers` gate, `render()` | `docs/generated/fields.md` equals `render()` byte for byte (checked directly and by `test_fields`). |
| `TickReport`, `WorkCounters` | + `digest: bytes` (32), + `digest_bytes_hashed` appended last | `Simulation.step` the only constructor; tests | New fields only; no positional constructor outside `work.py`/`simulation.py`. |
| §9 byte form | new (`tick_digest.py`) | tests; 6c's log and replay reader later | Matches the text line by line (claims below), two wording gaps (W5). |
| Checkpoint / `Simulation.restore` | new | tests only | Brief-justified capability (O113: step 9 serializes it). |
| Wire catalogue V0, `client/tests/fixtures/wire/`, `client/tests/fixtures/snapshots/` | untouched | Godot decoders, `test_wire` | Unchanged and green; but see W3 and W4 on the vocabulary the registry now names. |

## Findings

### W1: BLOCKER: the frame-0 band-aid's defect still reproduces, but its marker and roadmap bullet are gone and the checklist says done

`src/simcore/core/simulation.py::Simulation.__init__`; claims in `docs/plans/checklists.md` ("Step 5a", PR 4a
deferrals), `docs/roadmap.md` (Phase 1 bullet removed, 6a row), `docs/design/sim_core.md` §2.

The removed `TEMPORARY(phase1/sim-clock)` marker named the defect "any built grid is taken at tick 0 and published as
frame 0, so a grid rebuilt from a stepped state's arrays shows as the authored world". The branch adds `restore` as the
right path, but `Simulation(world)` still takes any `World`; only its docstring now says "the authored world". And the
branch adds a public one-call way to build exactly that world: `Checkpoint.world()`.

Failure scenario, run on the branch's archive: the determinism scene at 0.2 m, crate lit at tick 1, stepped to tick 20,
then `Simulation(sim.checkpoint().world(), config=T3)`. It is accepted and publishes `sequence 0, tick 0` with a maximum
temperature of 28.599931200158743 °C and the live fire in `sources`: the checklist's own measured case ("a lit crate's
grid from tick 20, 28.6 °C, published at tick 0"), which the same checklist line now records as "Done". An observer or
client handed that frame reads a stepped world stamped as construction, and its digests count from tick 0. The defect
moved from marked to unmarked, which breaks the band-aid rule (every open band-aid shows in the roadmap) and the
honesty rule on "done".

Proposed fix (unverified): make the authored path refuse a non-authored grid, e.g. a flag set by `constructing` and
consumed by `Simulation.__init__`, or `__init__` private behind `from_scene` with `restore` the only other entry; plus a
test that `Simulation(checkpoint.world())` refuses. If the author keeps `Simulation(world)` open, the marker and the
roadmap bullet come back and the checklist line is reworded.

### W2: SHOULD-FIX: `restore` verifies only the digested members, but the checkpoint carries state the digest never sees

`src/simcore/core/checkpoint.py::Checkpoint`, `src/simcore/core/simulation.py::Simulation._adopt`,
`src/simcore/core/tick_digest.py::_regions`; claim in `sim_core.md` §2 ("refuses a state its member digests don't
match").

The checkpoint holds, beside members 1 to 4, the region table's `solid` flag, `sources` (a second copy of what
`live` holds), `materials`, `limits` and `config`. Member 4 hashes a region's name, id and footprint digest, not
`solid`; member 2 hashes `exposure.live()`, not `world.sources`. So a checkpoint edited in those columns restores
silently. Run on the archive, after 7 ticks of the lit determinism scene:

- every region's `solid` flipped: `restore` accepts; the next strike on the crate is accepted live and refused
  `not_solid` in the restored run. The state members never differ, so only that tick's records member shows it;
- `sources` replaced with a 1 W fire while `live` keeps the 500 kW one: `restore` accepts; the next tick's
  `end_tick` sees the mismatch and closes the live value, and the runs diverge.

In memory this needs a hand-built checkpoint. Step 9 serializes this object to a file, where a stale or edited file is
the normal case; it inherits a load check that covers part of the state. Either the digest covers what restores (`solid`
in member 4; one copy of the sources, or a check that they agree), or §2 says which columns the check doesn't cover and
step 9's brief carries them. Unverified fix.

### W3: SHOULD-FIX: the registry's `snapshot` column is a second statement of the channel vocabulary, and it contradicts the wire catalogue

`src/simcore/core/fields.py::FIELDS` (`snapshot=`), `src/simcore/protocol/encoding.py::QUANTIZATIONS`;
owner `src/simcore/protocol/catalogue.py::V0` (and `client_rendering.md` §4.2).

The wire's catalogue V0 has `material`, `region` (u16 id, required), `crack` and `temperature_c`. The registry now
names snapshot channels too: `material`, `crack`, `glow`, `temperature_c`, and `region_id` with none. So the core
states channel names that the protocol layer owns (B36: one owner per contract), and the two disagree: `glow` is not a
V0 channel, and `region`, the one required channel whose source this branch just created (`region_id`), is not drawn.
`encoding.py`'s own header says presentation is the protocol layer's alone (boundaries §8.3); the registry now carries
presentation names into `simcore.core`. The `glow`/`region` divergence predates the branch, but the branch makes the
registry the declared source of the snapshot (§6) without reconciling it with the catalogue, so the first step that
wires `snapshot()` to the transport finds two owners. A channel name a field declares that `QUANTIZATIONS` lacks is a
`KeyError` at the first `snapshot()` call, held by no registry-wide test. Fix (unverified): one owner. Either the
registry names catalogue channel names and a test holds every `FieldSpec.snapshot` entry to `catalogue.V0` (or to
`QUANTIZATIONS` plus the identity rule), or the column comes out and `encoding` keeps the mapping. Whichever the author
picks, the `region` gap is recorded where step 7 reads it.

### W4: NIT: a stale claim in the client fixtures' field list

`client/tests/fixtures/snapshots/FIELDS.md` (`region` row): "the engine has no region ids yet". After this branch the
engine has them (`region_id`, naming order from 1), and the fixture's ids (`scripts/client_fixtures.py::alley`:
`enumerate` over all primitives, unnamed ones included) follow a different numbering. Harmless on the wire today (the
header maps id to name and the client resolves by name, `cell_snapshot.gd::region_id`), but the row now misleads
step 7. `client/` is outside the brief's file list, so this goes to the owner or a backlog note rather than a fold.

### W5: NIT: §9's text leaves three byte-level choices to the code

`docs/design/sim_core.md` §9 against `src/simcore/core/tick_digest.py`:

1. Member 1 says "each digested registry field, in registry order"; `regions` is a digested registry field too, but
   the code (rightly) hashes only cell fields there and the table as member 4. Say "each digested cell field".
2. Member 4's "footprint's c14n-1 digest" is hashed as its text, `sha256/c14n-1:<hex>` with a u64 length, not as 32
   raw bytes. An independent reader (6c's replay reader) following the text could pick either.
3. The rehash key for regions is "the topology version" in the text and `field_version("regions")` in the code. They
   give the same digest, but a different `digest_bytes_hashed` on a tick that moves one and not the other (a destroy
   moves `topology_version` without changing the table), and §10's counter is compared across runs.

### W6: NIT: the snapshot's key set is no longer pinned by any test

`tests/test_snapshot.py::test_snapshot_shapes_dtypes_and_metadata` checks four keys' dtypes; nothing asserts the exact
key list and order. Before the branch the keys were literal in `snapshot()`; now a `snapshot=` added to any field in
`simcore.core.fields` (say `region_id`) changes the snapshot silently. One `assert list(snapshot(frame)) == [...]`
holds it. Low stakes while `snapshot()` has no shipped caller.

## Claims checked true

- `snapshot()` is byte-identical to main's: keys, order, dtypes and array bytes at frame 0 and after 39 ticks with fire
  and a strike, at 0.2 and 0.1 m. Verified by running both commits.
- `docs/generated/fields.md` equals `fields.render()` byte for byte.
- Region cells equal main's on the determinism scene and the alley; the client snapshot fixtures and wire fixtures
  regenerate unchanged (`test_client_fixtures`, `test_wire`, `test_fuel_fixtures` green).
- §9's byte form matches the code line by line: scheme tag; tick and `topology_version` as u64 LE; per member its name,
  `dtype.str` (`|u1`, `<f4`, `<f8`, `<u2`, `rec`), ndim, shape and 32-byte digest; arrays as C-order little-endian
  bytes (the test feeds a big-endian Fortran view); record rows with exact `int` (u64), `float` (f64 LE) and `str`
  (u64 length + UTF-8), refusing bools and numpy scalars; members in order 1 to 6; sources sorted by key with the tick
  each took effect; closed segments sorted by key, stable in tick order; regions sorted by name; records by batch
  index with refusal numbers from 1 in enum order and 0 for none, effect count and per-effect cells, volume, energy;
  pilots an empty record member. Member insertion order is the same at construction and on restore.
- The tick-1 golden (`d28af877…bf206`) is platform-independent: identical on linux/amd64 (the golden image's Python,
  the locked numpy) and macOS arm64. Its inputs are construction's and the record's only (box masks by elementwise
  comparison, ambient fill, pure-Python footprint arithmetic); the tick-5 physics digest also matched on both, though
  only one machine's determinism is promised.
- A restore's first frame equals the live run's latest frame: same sequence and tick (2, 5 in the probe), same
  `time_us` formula, `snapshot()` equal array for array.
- Capability without a shipped caller: `Checkpoint`, `Simulation.checkpoint` and `restore` have only test callers, as
  the brief scopes them (O113; step 9 is the caller). The registry's `default` column has one shipped reader
  (`MaterialGrid.empty`), where `temperature`'s 20 is overridden by the scene's `ambient_c` by name; `LOADER` is
  declared but no code holds its token (restore installs arrays through the grid's constructor and writes nothing), as
  the brief asks ("a declared writer in the registry"). The `snapshot` column's reader, `snapshot()`, itself has no
  shipped caller, as before this branch.
- No format version needed to move: no wire, save or data format changed bytes; the digest is new and carries its
  scheme tag (`sha256/raw-1`).
