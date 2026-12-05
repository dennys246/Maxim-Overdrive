# Step 6a, delta round: Wire integrity

**Scope.** The fold's diff only, `git diff 53f351e 9d614ef`, read against my round-1 report
(`round1_wire_integrity.md`), the author's fold notes (`README.md`), the owner's ruling O119 and the charter. Statuses
are read from the tree at `9d614ef`, not from the fold notes. What I ran, all on archive copies of `9d614ef` and of
`origin/main` (d12627c; no `src/`, `scripts/` or fixture change since round 1's ff025a9) outside the worktree, with the
worktree's venv and `PYTHONDONTWRITEBYTECODE=1`: the round-1 reproductions of W1 and W2; a main-vs-fold byte comparison
of `snapshot()`; `scripts/wire_fixtures.py --check` and `scripts/client_fixtures.py --check`; an independent
reimplementation of the tick-1 digest written from §9's text, on macOS arm64 and in the golden image (linux/amd64,
locked numpy 2.5.5); probes of `Simulation.restore` with edited checkpoints; `test_snapshot`, `test_tick_digest`,
`test_checkpoint` and `test_fields` on the archive (77 passed). A wider run that added `test_client_fixtures`,
`test_wire`, `test_fuel_fixtures` and `test_frames` was stopped unfinished on a loaded machine; the two fixture
scripts' `--check` runs stand in for the fixture modules, and `test_wire` and `test_frames` did not run this round. Nothing in the worktree was edited apart from this file.

## Round-1 findings: status at 9d614ef

| Finding | Status | Evidence |
|---|---|---|
| W1 (BLOCKER) frame-0 path takes a stepped grid | **fixed** | Rerun of the round-1 scenario (determinism scene, 0.2 m, lit at tick 1, stepped to 20): `Simulation(sim.checkpoint().world(), config=T3)` now raises `ValueError: these cells are not a new world's`. `MaterialGrid.authored` is set only by `empty`; `Checkpoint.world()` builds without it; `adopt` still refuses a second simulation. A hand-built grid passing `authored=True` still gets in (DW4, NIT), but that is a deliberate false statement, not the one-call path the finding named. |
| W2 (SHOULD-FIX) restore checks only digested members | **fixed** for both failure scenarios; residue is DW2 | Rerun: every region's `solid` flipped → refused (`the checkpoint's state does not match its digests`; member 4 now carries `solid`); `sources` replaced with a 1 W fire while `live` keeps 500 kW → refused by `Checkpoint.check` (`sources are not its live source values`). The other undigested columns round 1 listed (`config`, `materials`, `limits`) are neither checked nor recorded as open: DW2. |
| W3 (SHOULD-FIX) two owners of channel names | **fixed** | O119 applied: `FieldSpec.snapshot` is gone from `simcore.core.fields` and from `docs/generated/fields.md`; `simcore.protocol.encoding.CHANNELS` owns the mapping; `test_the_snapshots_channels_...` holds every `CHANNELS` key to a registry cell field and every channel to its field's name or `QUANTIZATIONS`. The `region` gap is recorded in the README's open items with step 7 as its trigger, which I accept. `CHANNELS` and `catalogue.V0` still disagree (`glow`, `region`), now inside one layer: DW5, NIT. |
| W4 (NIT) stale `FIELDS.md` row | **deferred**, trigger accepted | `client/tests/fixtures/snapshots/FIELDS.md` unchanged; README open items name the owner or step 7 (which wires `region`). |
| W5 (NIT) three byte choices left to code | **fixed** | §9 member 1 now "each digested cell field"; member 4 "the footprint's c14n-1 digest text"; the rehash key "a field's `field_version`, the regions' included", which is what `StateDigest.rest` uses (`field_version("regions")`). The fold's edit of member 4 removed other text, though: DW3. |
| W6 (NIT) snapshot key set unpinned | **fixed** | The new test asserts the exact key list and order. Proved it can fail: with `region_id` dropped from `CHANNELS`, `snapshot()`'s keys gain `region_id` (drawn raw by name), so the assertion goes red. |

## New findings in the fold

### DW1: SHOULD-FIX: the carried frame is held to nothing, so a restore can republish a frame that is not this state's

`src/simcore/core/checkpoint.py::Checkpoint.check`, `Checkpoint.frame`; `src/simcore/core/simulation.py::Simulation.restore`.

The fold replaced `frame_sequence`/`frame_tick` (two integers, the first frame rebuilt from the state's own cells) with
the `Frame` object itself, republished as the restored run's first frame (D1). `check` bounds only `frame.tick` to
`0..tick-1`. Nothing ties the frame's cells, shape, spacing, sequence or `time_us` to the checkpoint. Run on the
archive: the determinism scene at 0.2 m, stepped 7 ticks; its checkpoint with `frame` replaced by the frame from a
0.1 m run of the same scene. `restore` accepts it and publishes `sequence 2, tick 5, shape (30, 30, 20), dx 0.1` for a
(15, 15, 10) world at 0.2 m; two quiet steps later that frame is still the latest, and only the next physics tick
publishes a 0.2 m frame. A frame from another run at the same spacing (sequence 1, tick 1) is accepted the same way.
Every observer and the snapshot read the latest frame, so in that window the client and the SEM membrane read cells
that are not the authoritative state, stamped with this run's sequence.

In memory this needs a hand-edited checkpoint, as W2 did. Step 9 serializes this object; a stale or mismatched file is
the normal case there, and the frame is the one part the state digests can't see. The author's note is right that the
frame may legitimately differ from the cells (a `place` between ticks, a publication that raised), so equality is the
wrong check. What does hold in every legal case, and is cheap: `frame.cells.shape == shape`, `frame.cells.dx_m == dx_m`,
`time_us == frame.tick * config.tick_us`, and the frame's sequence no greater than its tick. Beyond that, either the
frame's cells get a digest the checkpoint carries, or §2/§9 say the frame is unverified and step 9's brief carries it.
Fix unverified.

### DW2: SHOULD-FIX: §2 now says a checkpoint whose parts disagree is refused; `config`, `materials` and `limits` disagree silently

`docs/design/sim_core.md` §2 ("refusing one whose parts or digests disagree"); `checkpoint.py::Checkpoint.check`;
README open items.

Round-1 W2 listed `config`, `materials` and `limits` among the columns the digest never sees. The fold covered `solid`
and `sources` and recorded only the law tuple as open (D4, E4). Run: the 7-tick checkpoint with `config` replaced by
`SimConfig(tick_us=50_000)` restores without complaint; its first frame reads `tick 5, time_us 500000` under a config
that puts tick 5 at 250 000 µs, and every later frame's time and every physics step's length follow the new config.
A materials table with a different conductivity would change the physics the same way. §2's sentence now claims more
than the code does. Fix: add the three columns to the open item that already carries the law tuple (owner: 6c's log
header, which hashes `SimConfig`, or step 9's save), or reword §2 to name what the check covers. Text-only.

### DW3: SHOULD-FIX: §9 can no longer be reimplemented from its text; the fold deleted the footprint digest's content

`docs/design/sim_core.md` §9, member 4; `src/simcore/core/tick_digest.py::footprint_digest`.

Round 1's text read "the footprint's c14n-1 digest (bounds and centroid in metres)". The fold's edit to answer W5
replaced it with "the footprint's c14n-1 digest text", dropping what is digested. The bytes depend on the c14n object
`{"bounds_m": [[x, y, z], [x, y, z]], "centroid_m": [x, y, z]}` (key names and nesting), which no design text now
states; §9 is the digest's one owner. I wrote the tick-1 digest from §9 alone and had to take three things from the
code: (1) that object; (2) member 3's row, which the text gives as "key, value and ticks": it is the same row form as
member 2 (key, point as three f64, radius, power) followed by one u64, the count of ticks the value stood; (3) the
member names of 5 and 6 (`records`, `pilots`) and that `pilots` is today a record member of zero rows (torch_pilot §2's
table is its future row form, not its present one). With those three taken from the code, my reimplementation gives
the golden exactly (below). Fix: restore the footprint's object to member 4 and say the other two in a clause each;
the word budget allows it if the cost line is trimmed.

### DW4: NIT: `authored` is a public constructor keyword

`src/simcore/core/grid.py::MaterialGrid.__init__`. Any caller can pass `authored=True` over stepped arrays; run:
the tick-20 checkpoint's cells rebuilt with `authored=True` start at `tick 0` with 28.6 °C, W1's scenario. No shipped
caller does it, and it takes a deliberate false statement, so this is a NIT. Trigger: if a second constructor of
`MaterialGrid` joins (step 9's loader), make `authored` reachable only from `empty`.

### DW5: NIT: the snapshot test's name says "the v0 display set", and `CHANNELS` still disagrees with `catalogue.V0`

`tests/test_snapshot.py::test_the_snapshots_channels_are_the_v0_display_set_in_order_and_name_only_registry_fields`;
`simcore/protocol/encoding.py::CHANNELS` against `simcore/protocol/catalogue.py::V0`. V0's channels are `material`,
`region` (required), `crack`, `temperature_c`; the snapshot draws `glow` (not in V0) and not `region`. Both now sit in
the protocol layer, as O119 rules, and the `region` gap has a step-7 trigger; but the test name asserts a V0
correspondence nobody checks. Rename it, or (step 7) hold `CHANNELS`' output to `V0`. Trigger: step 7.

## Claims checked true

- **The snapshot is byte-identical to origin/main's.** Same keys in the same order (`shape, cell_size_m, time_s,
  material, crack, glow, temperature_c`), same dtypes (`|u1`, `|u1`, `|u1`, `<f2`), same SHA-256 of every array, on two
  runs: the determinism scene lit and struck over 39 ticks at 0.2 and 0.1 m (frames 0 and 39), and a 4× fire with three
  wall strikes of rising energy over 300 ticks at 0.2 m and 120 at 0.1 m (crack maximum 241 and 253, so the crack
  quantization is exercised). Glow stayed 0 in both; `_glow` is untouched by the fold.
- **The wire and client fixtures regenerate unchanged:** `scripts/wire_fixtures.py --check` and
  `scripts/client_fixtures.py --check` exit 0 on the fold's archive.
- **The re-recorded golden matches §9 byte for byte.** My reimplementation (independent of `tick_digest`'s helpers;
  only `digest.digest` for c14n-1, which `digest.py` owns) gives `cf7de9ef…89702`, equal to `GOLDEN_TICK_1` and the
  engine. Member 4's rows are `("crate", 1, 1, "sha256/c14n-1:73e9a0…")`, `("wall", 2, 1, "sha256/c14n-1:44df01…")`:
  `solid` as a u64 0/1, the footprint digest as u64-length-prefixed UTF-8 text.
- **The golden stays machine-independent:** the engine and my reimplementation both give `cf7de9ef…89702` in the golden image (x86_64, Python 3.12.3, numpy
2.5.5) as on macOS arm64. Its new input (`int(solid)`) is a Python bool from
  the scene; the rest is unchanged from round 1's two-platform check.
- **Public shape.** `TickReport` and `WorkCounters` are unchanged by the fold. `SimConfig` and `T3` moved to
  `simcore.core.config` and are re-exported from `simcore.core.simulation` through `__all__`; every caller in `src/`
  and `scripts/` takes them from one of the two, and the SEM membrane's forbidden list gains `simcore.core.config`.
  `Checkpoint` lost `frame_sequence`/`frame_tick` and gained `frame` and `check()`; `take` likewise; its only callers are
  `Simulation.checkpoint` and tests. `Region.ids` lost its default and refuses a writable array; its only constructors
  are `CellStore.regions` and one test. None of these crosses the wire or a file today.
- **Members are hashed from the state taken:** `Simulation.checkpoint` builds a fresh `StateDigest` over the state at
  rest, and `take` keeps every member it is given; the checkpoint's members are therefore members 1–4 only, as §9 says.
