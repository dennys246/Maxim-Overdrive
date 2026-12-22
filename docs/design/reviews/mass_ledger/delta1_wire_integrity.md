# Mass ledger, delta 1: Wire integrity

**Diff reviewed:** `dfc76eea..455f0b3a` (the fold), branch `phase1/mass-ledger`. **Date:** 2026-12-19. **Reader:**
Wire integrity (`docs/code_review.md`, delta procedure). **Export:** `<scratchpad>/delta1/wire` (git archive of
`455f0b3a`, no `.git`); probes in `<scratchpad>/delta1/wire_probe/`, run with `PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=src:.` on the mass-ledger worktree's interpreter.

**Suite run:** `test_debris`, `test_tick_digest`, `test_laws`, `test_destroyed_mass`, `test_checkpoint`,
`test_ownership`, `test_determinism`, `test_replay`, `test_fields` (`-n 8`): 407 passed, 1 skipped, 2 failed, the two
expected goldens (`test_the_digest_of_one_tick_is_its_golden_bytes`; `test_the_committed_golden_replays_…`,
`content_mismatch: registry`). Not checked: the fold table's word counts (no `origin/main` in the export) and the fold
commit's message (not in the export).

## The table (contracts the fold touches)

| Contract (owner) | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after |
|---|---|---|---|
| `MaterialGrid.__init__` `debris` keyword | optional, `None` = empty pool → **required**, passed through `debris.checked` | `Checkpoint.world`, `MaterialGrid.empty` (now `nothing_destroyed`), `tests/test_tick_digest.py` (1), `tests/test_ownership.py` (2) | grep of `src/`, `scripts/`, `tests/`: those four are every caller, all pass one. A pool of the wrong table's row count is refused at construction (was: a broadcast error at the first destroy). |
| `DebrisPool`, `AirFill` value invariants (`debris.py`) | any tuple/float → each value an exact `float`, finite, **≥ 0** | `booked` (each destruction), `checked`, `Checkpoint.world`, `tick_digest._debris_pool`/`_air_fill` | ints and non-finite values refused (W7's hash split closed). **Negative J refused, which a valid cold scene produces: F1.** |
| `MaterialGrid.debris` read gate (sim_core §5) | narrowed reader needs `debris_pool` → needs `debris_pool` and `air_fill` | no law reads it; tests | `test_laws` rows `debris` and `test_reading_the_debris_takes_both_its_fields` pass. |
| sim_core §9 member 4 (owner of the digest bytes) | "under `raw-2` (5b)" → "after `raw-2` (O251)"; "in order" restored | step 9, replay tools | No longer claims `raw-2` holds the members. Code still `raw-1` (W1, deferred). |
| Closure identity (`tile_and_client.md` §5.4, now named its owner) | inputs `sources + combustion` → `+ air_fill`; storage `+ Δ(debris pool)`; `removed_with_mass` reworded | 6.0b, the tile exit's budget, `debris.py` docstring, `subcell_solids.md` §7.2, `tests/test_destroyed_mass.py` docstring | Signs check out (destroy: Δcells = H_air − H_solid, Δpool = H_solid, air_fill = H_air). The `removed_with_mass` sentence conflicts with the code: F2. |
| Known gaps (one new, two edited) and B30 | — | `docs/known_gaps.md` (generated; diff consistent with records) | Re-measured below; three small number errors (F3–F5). |
| `tests/test_determinism.py::digest` | — → hashes `repr(g.debris)` | both determinism tests | reads at rest, ungated; fine. |

## Re-measured numbers

| Claim (file) | Claimed | Measured on `455f0b3a` |
|---|---|---|
| Air-fill gap, 500 kW fire alone 180 s: pool J, fill J, fill kg, cells, hottest destroyed | 0.2 m: 30.97 MJ, 36.6 kJ, 0.067 kg, 7, 542 °C; 0.1 m: 81.94, 96.9, 0.163, 136, 660; 0.05 m: 88.74, 104.9, 0.160, 1,064, 1,065 | 30.972, 36.62, 0.0672, 7, 542.4; 81.939, 96.88, 0.1632, 136, 659.6; 88.737, 104.92, 0.1596, 1,064, 1,064.6. All match. |
| "about 0.12%" | — | 0.118% at all three spacings. Match. |
| `test_destroyed_mass.py` "19x the cells, 2.43x the mass, 2.65x the heat" | — | 136/7 = 19.4, 81.94/30.97 = 2.65. Match (mass not re-run). |
| Imagined crate gap: 129.60 kg, 4.40 MJ at 0.2 and 0.1 m | — | 129.6 kg, 4.4012 MJ at both. Match. The "1.9%" doesn't hold as worded: F4. |
| `REL` comment: one cold 0.05 m cell's air fill dropped is 1.9e-11 | 1.9e-11 | 3.015 J / 1.568e8 J = **1.9e-8**: F3. |
| Air-fill gap: hot air holds 0.43–0.27 kg/m³ at 542–1,065 °C | 0.27 | 1.204·293.15/1338.2 = **0.264**: F5. |

## Fold status of my lens's findings (and those shared with it)

| Finding | Author's status | Reviewer's status | Why (read from the tree) |
|---|---|---|---|
| W1 (with A-B2, D1): `SCHEME` still `raw-1` with two new members | deferred (author's) | **deferred** (reviewer). Reason: O251 orders the scheme after 5b's `raw-2`. Trigger: 5b's code merged into this branch. | This is a pre-merge prerequisite, not a deferral past merge: the branch is not hand-off-ready and no prepush PASS is possible until it folds. The roadmap row's "Open:" names it. Two of the three red goldens reproduce here. |
| W2 (with A-S1, D2): §9 lists the members under `raw-2` | fixed (author's) | **fixed** | §9 member 4 reads "after `raw-2` (O251)", which is what O251 rules. The scheme that adds them is still unnamed, which is right until the merge sets it. |
| W3 (with A-B1): three answers for a destroyed solid's heat; §5.4 missing pool and air-fill terms | fixed (author's) | **open** (narrowed) | Fixed: §5.4 gains `+ air_fill` and `Δ(debris pool)` with correct signs; `subcell_solids.md` §7.2 now sends heat to the pool; world_model §2 no longer restates the identity. Still open: §5.4's `removed_with_mass` sentence and `test_destroyed_mass.py`'s docstring (F2). |
| W4: sim_core §2 table, Ledger row | rejected (author's) | **rejected, accepted** | The Cell state row names the `MaterialGrid`, which holds the pool; `world_v2.md` §2.6 still stands where live text cites it (its status line, O212). |
| W5: "in order" dropped from §9 | fixed (author's) | **fixed** | "per member in order" is back. |
| W6 (with Executor SF, A-N1): read gate checks `debris_pool` only | fixed (author's) | **fixed** | `MaterialGrid.debris` requires both; both new tests pass. |
| W7 (with A-N4, Determinism N1): pool unvalidated, defaults to empty | fixed (author's) | **fixed**, but the fix's sign rule is a new BLOCKER (F1) | Required keyword; `checked` refuses a wrong-table pool; int/NaN/inf/ragged refused; `test_a_pool_that_cant_be_one_is_refused` passes. |
| W8: `air_fill` unit `-` | rejected (author's) | **rejection not accepted; NIT, author's call** | The stated reason is false of the tree: `fields.UNITS["-"]` is "no unit: a keyed table, whose rows carry their own". `air_fill` is not a keyed table, so the registry still says something untrue of it. As a NIT it may stay; the fold row's reason should not claim `-` means "a row that carries its own units". |
| W9 (with A-N6): stale or mismatched text | fixed (author's) | **fixed** | `checkpoint.py` docstring names the pool; `tick_digest` docstrings cite "§9 member 4's `debris_pool`/`air_fill`"; world_model §2 writes (kg, J). |

## New findings

### F1 BLOCKER: `src/simcore/core/debris.py::_amount` (via `DebrisPool.__post_init__`, `AirFill.__post_init__`)

The fold refuses a negative J ("never negative, as nothing is drawn out"). That claim is false: the pool's and the air
fill's J are ρc·T·V **above 0 °C** (world_model §2, `heat.heat_energy_j`'s reference), so a cell below 0 °C books a
negative J. The scene format allows that: `scene.py` reads `ambient_c` as `Real(lo=-273.15, lo_open=True, …)`.

**Failure scenario (verified, `wire_probe/cold.py`):** the determinism scene with `ambient_c=-10.0` and one `WHOLE`
strike on the crate. `Simulation.step` raises `ValueError: a debris pool is one finite, non-negative float of kg and
of J per material id` from inside `MaterialGrid.destroy`. The same scene at 20 °C books 4.41 MJ. On the shipped path,
`host/log_step.py::step_tick` turns that into `TickRaised`, which the recorder logs and raises again, so a valid scene
plus one valid client intent ends the session. Before the fold this booked −2.2 MJ and carried on. No shipped scene
is below 0 °C today (every `data/` scene takes the 20 °C default), but the format accepts one, and every test of the
pool, the Hypothesis property included, uses the 20 °C scene, so nothing would catch this.

**Fix (verified):** keep the non-negative rule for kg, and require J only to be a finite `float`. Applied in my export,
the −10 °C strike books −2,203,200 J and `tests/test_debris.py` passes 11/11 (its `negative` case tests kg). Restored
after. A test with a cold scene would be the red-first reproduction.

### F2 SHOULD-FIX: `docs/design/tile_and_client.md` §5.4 (`removed_with_mass` bullet), `tests/test_destroyed_mass.py` module docstring

§5.4 now reads: "`removed_with_mass` books a burned-away cell's heat; a destroyed solid's is Δ(debris pool)". On this
tree, the only way a solid cell becomes air is `MaterialGrid.destroy` (`topology.py` applies Paint, NameRegion and
Destroy; destroy is the one that empties a cell), and `destroy` always books the cell's heat to the pool. That includes
the fire case the step adds: `test_destruction_by_fire_keeps_its_heat_on_the_books` is a crate burned away by
`damage.thermal`, booked to the pool. `fire_solid.md` §5's `removed_kg` ("mass gone as gas … for `removed_with_mass`")
defines the line as gas leaving, not a cell's heat. **Failure scenario:** 6.0b builds fuel burn-out from §5.4 as
written. A burned-away fuel cell's heat goes to `removed_with_mass`, and when the cell is turned to air through
`destroy` the same heat also goes to Δ(debris pool). §5.4 counts it twice and the tile exit's balance is off by that
heat. Nothing in the tree says which cells count as "burned away" and which as "destroyed". Separately,
`tests/test_destroyed_mass.py`'s module docstring still cites "`tile_and_client.md` §5.4's `removed_with_mass`" as
where the destroyed heat goes, which §5.4 now contradicts. Round 1's W3 proposal was to keep `removed_with_mass` for
mass leaving as gas. **Fix (unverified):** say in §5.4 what `removed_with_mass` books in terms `destroy` can't also
book (gas leaving, per `fire_solid.md` §5), and repoint the test docstring at Δ(debris pool).

### F3 NIT: `tests/test_destroyed_mass.py` (comment above `REL`)

"one cold 0.05 m cell's air fill dropped is 1.9e-11". Measured (`wire_probe/cell.py`): one 0.05 m air cell at 20 °C
holds 1206 × 20 × 1.25e-4 = 3.015 J, and the scene's booked heat is 1.568e8 J, which gives **1.9e-8**. The comment is
off by 1000×. The gate is stronger than stated, but the margin argument cites a number nothing produces.
**Scenario:** someone derives B30's replacement bar from this comment and believes one cell sits about 19× above the
bar, when it sits about 19,000× above. **Fix (unverified):** state the measured ratio and its denominator.

### F4 NIT: `docs/known_gaps/an-imagined-object-enters-the-books-on-no-input-line.md`

The gap says "a 0.6 m wood crate imagined at ambient adds 129.60 kg and 4.40 MJ above 0 °C (1.9% of the world's
heat)". The 1.9% is Physics P1's denominator, the world after a 500 kW fire for 150 s (2.3e8 J). The gap drops that
context. Imagined into the fresh scene at ambient, the same 4.40 MJ is **2.8%** of 1.568e8 J (`wire_probe/imag.py`).
**Fix (unverified):** name the scenario the percentage is of.

### F5 NIT: `docs/known_gaps/a-destroyed-cell-fills-with-air-at-the-solid-s-temperature.md`

"air at 542–1,065 °C holds 0.43–0.27 kg/m³". At 1,064.6 °C (measured), the table's 1.2 kg/m³ at 20 °C scales to
**0.26** kg/m³ (ideal gas: 1.204 × 293.15/1337.7 = 0.264). The 0.43 end is right.

## What I checked and found consistent

- Every `MaterialGrid(...)` call in `src/`, `scripts/` and `tests/` passes `debris` (four sites). The only `src/`
  constructor besides `empty` is `Checkpoint.world`.
- `DebrisPool`/`AirFill` built by `booked` hold exact Python floats (`float(...)`), so the new `type(v) is float` rule
  never refuses the shipped path's values at or above 0 °C.
- O251's text ("takes the digest scheme after 5b's `raw-2`") matches §9's new wording. O249 reserves a fragment size
  and aerosol fraction, as world_model §2 now says.
- `world_v2.md` §2.6 still stands where cited (O212 status line).
- The new known gap's file, slug, gate and closes-at match its generated row. Its cited gate file and review report
  exist.
- `tests/test_tick_digest.py::test_every_digested_registry_field_is_a_member_and_every_saved_one_a_checkpoints` and
  the determinism digest's pool term pass. I didn't redo the authors' deletion proofs.

| Severity | New |
|---|---|
| BLOCKER | 1 (F1) |
| SHOULD-FIX | 1 (F2) |
| NIT | 3 (F3–F5) |
