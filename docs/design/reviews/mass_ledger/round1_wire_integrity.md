# Mass ledger, round 1: Wire integrity

**Commit reviewed:** `dfc76eea` (`git diff origin/main...dfc76eea`, three commits: `9f3bce62`, `d457173a`,
`dfc76eea`), branch `phase1/mass-ledger`. **Date:** 2026-12-19. **Reader:** Wire integrity (`docs/code_review.md`).

**Setup.** Export at `<scratchpad>/review/wire`; `simcore.__file__` resolved to the export's `src/simcore/__init__.py`.
Full suite in the export (`pytest -n 8 tests`): 7510 passed, 11 failed, 39 skipped, 8 xfailed. Eight of the eleven
fail only because the export has no `.git` (`git ls-files` exit 128: `test_validation` x2, `test_lint_ids`,
`test_lint_standards::…marker_exemption`, `test_records::…runs_alone`, `test_tooling_config` x3). The other three are
the ones the commit names, for the reasons it gives (checked below). No prepush was run; none is claimed.

## The table

| Contract (owner) | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after |
|---|---|---|---|
| `MaterialGrid.__init__` call (`grid.py`; sim_core §2) | callers pass `channels`, `regions`, `topology_version` → plus optional `debris: Debris \| None` (None = empty pool) | `Checkpoint.world` (passes `debris=`), `MaterialGrid.empty`, `tests/test_tick_digest.py::test_a_regions_solidity_is_in_its_member`, `tests/test_ownership.py` (two sites) | Unchanged for every caller that omits it (default empty pool). The checkpoint now hands its pool over. No validation of a passed pool (W7). |
| `CellStore.__init__` call (`grid.py`) | new **required** keyword `debris` | only `MaterialGrid.__init__` (grep of src/scripts/tests: no other caller) | gets a non-None pool always. |
| `CellStore._Saved` (window rollback) | 4-tuple → 5-tuple with `Debris` | `_open_window`, `_roll_back` only | rollback restores pool by reference; `tests/test_debris.py::test_a_rolled_back_tick_books_nothing` holds it. |
| `CellStore.field_version` key | `regions` keyed `(rollbacks, topology_version)` → `_TABLES` (`regions`, `debris_pool`, `air_fill`) the same | `StateDigest.rest` (tick_digest) | debris members rehash whenever the topology version moves (any paint, name or destroy), not only on a destruction: extra digest bytes on imagine ticks, deterministic. Every pool change happens in a Topology batch with `_edited` set, so no change is missed. |
| `MaterialGrid.debris` property (new; read gate sim_core §5) | — → `(DebrisPool, AirFill)`, `require_read("debris_pool")` when open or narrowed | `checkpoint.take`, `tick_digest._debris_pool`/`_air_fill`, tests | at rest: both values. In a narrowed block: gated on `debris_pool` only (W6). |
| `MaterialGrid.destroy` (Topology's, sim_core §5.1) | requires writers of `material`, `integrity` → plus `debris_pool`, `air_fill`; books before turning cells to air | `topology.apply` (only caller); `tests/test_laws.py` (a law calling destroy is refused) | Topology's token claims both new fields through the registry, so the requirement holds on the shipped path (the suite's destroy cases pass). Return value unchanged. |
| Field registry `FIELDS` + `docs/generated/fields.md` (sim_core §6; artifact byte-compared by `tests/test_fields.py`) | two rows added: `debris_pool`, `air_fill`, container `pool`, saved and digested, writers topology, loader | `cell_fields()` (unchanged: not `cells`), `writers.py` claims, `physics.py` law-writes check, `stimuli/lanes.py::_TOPOLOGY_FIELDS`, `lanes.check_rows` known reads, `Simulation.identity` registry digest, `render()` | Topology's claims grow by two; laws' declared writes unchanged. Lanes: a law with requests now counts as producer of the two new names; no shipped row reads them, so every lane key is unchanged; a row may now declare a read of either. Artifact regenerated and matches. Unit and dtype columns: W8. |
| Intent log header `registry` digest (boundaries §6.3; sim_core §14) | `fc6bdef0…` → `92979535…` | `host/replay.py` (refuses a differing registry), `tests/test_intent_log.py` header golden, `tests/fixtures/replay/v1/alley.log`, `tests/fixtures/formats/v1/intent_log_header.json` | Every v1 log recorded on main is now refused `content_mismatch: registry`. Verified: `test_the_committed_golden_replays_…` raises exactly that; the header golden differs only in the registry digest. v0 golden: still read and migrated (passes). |
| Per-tick digest members (sim_core §9, the owner) | members `… regions` → `… regions, debris_pool, air_fill`; `SCHEME` stays `sha256/raw-1` | `combine`, `Simulation._state_members` and the checkpoint's member check, `tests/test_tick_digest.py` one-tick golden, replay | Every tick digest moves (the members exist from tick 0). Golden bytes red as claimed. Scheme tag not bumped (W1); doc names the wrong scheme (W2). |
| `Checkpoint` payload (sim_core §9's "A checkpoint" bullet; `checkpoint.py`) | new required field `debris` | `Checkpoint.world`, `Simulation.restore` (member recomputation), `tests/test_debris.py`, `tests/test_checkpoint.py` | restore gets the pool; a checkpoint whose pool disagrees with its members is refused (`does not match its digests`). `Checkpoint.check` doesn't look at the pool (W7). Module docstring stale (W9). |
| Persisted state | none on disk (save is step 9) | step 9's loader (future) | nothing today. Step 9 inherits an unvalidated in-memory shape (W7). |
| Snapshot / wire / Godot client | unchanged: `encoding` draws `cell_fields()` only | `client/` | nothing changes for the client: no channel, header or catalogue entry moves. |
| Import contracts (`pyproject.toml`), core name list (`tests/_imports.py`) | `simcore.core.debris` added to the forbidden lists; `numpy.bincount` allowed | import-linter, `test_input_allowlist` | passing. |
| Claims: world_model §2 (owner of the pool), §7, §10 row 8b; subcell_solids §7.2; tile_and_client §5.4; sim_core §9 | "fines" → "debris pool" | 6.0b, Phase 2 zones, the tile exit budget | §2 and the code agree; subcell_solids §7.2 and tile_and_client §5.4 disagree with them on the heat (W3). |
| Claims: known gaps (two deleted, two added), roadmap "Mass ledger" row, O236/O249/O250/O251 | — | `docs/known_gaps.md` (generated), roadmap | Deleted slugs are cited only in history (reviews, O226) and a test docstring that says they closed. Roadmap's "0.1 and 0.05 m" property holds under the tier variable, which the gate sets. |
| Claims: commit message of `dfc76eea` | "three tests fail on purpose" | — | True: exactly those three fail, for the stated reasons. "Guards proven by deletion": I reran one (below). |

**Deletion I ran** (restored after): removing the two `held.refresh` lines for `debris_pool` and `air_fill` from
`StateDigest.rest` turns `tests/test_debris.py::test_a_checkpoint_carries_the_pool_and_one_that_lost_it_is_refused`
red, and `test_replay`'s golden stays red (registry). Notably `test_tick_digest.py`'s one-tick golden goes **green**
with them removed: the golden still holds main's bytes. So, while the goldens wait on 5b, the members are guarded by
one test only.

## Findings

### W1 BLOCKER (for hand-off; acknowledged in the commit) — `src/simcore/core/tick_digest.py::SCHEME`, `StateDigest.rest`

The member list changed and the scheme tag didn't: this tree writes `tick_digest: "sha256/raw-1"` into a log header
while hashing two members that main's `raw-1` doesn't have. **Failure scenario:** a log recorded on this tree and one
recorded on main both say `raw-1`; their per-tick digests differ for an identical run. Today the header's registry
digest refuses the cross-read first (verified: `content_mismatch: registry`), so nothing silently misreads, but
CLAUDE.md ("Every format is versioned") requires the version itself to move, and three goldens are red. The commit
says so and defers to 5b (O251: take the scheme after 5b's `raw-2`, re-record the golden on CI's Linux image). Status
for the fold table: it stands until that merge; this tree must not be handed over as is. No fix proposed beyond O251.

### W2 SHOULD-FIX — `docs/design/sim_core.md` §9, member 4

The new members are written into §9 under the heading "Scheme `sha256/raw-2` (5b)". O251 rules they join the scheme
*after* 5b's `raw-2`; the code is still `raw-1`. **Failure scenario:** 5b merges first with `raw-2` and no debris
members (as O251 orders); §9, the one owner of the digest bytes, now says `raw-2` has `debris_pool` and `air_fill`.
Step 9's save reader or a replay tool written from §9 expects two members a genuine `raw-2` log never has, and refuses
or mis-hashes it. **Fix (unverified):** state in §9 which scheme version adds the two members, set at the merge
against 5b, in the same commit as the `SCHEME` bump.

### W3 SHOULD-FIX — `docs/design/subcell_solids.md` §7.2 "Destruction", `docs/design/tile_and_client.md` §5.4

Where a destroyed solid's heat goes is now stated three ways:
- world_model §2 (the owner, and the code): the pool holds each material's ρc·T·V; `air_fill` is booked apart, and
  the books close as cells + pool − air_fill.
- tile_and_client §5.4: `removed_with_mass` books "a burned-away or destroyed cell's sensible heat; a destroyed solid's
  goes to the debris pool", and the §5.4 energy budget's outputs still list `removed_with_mass` but no Δ(debris pool)
  and no `air_fill` term.
- subcell_solids §7.2: the remaining mass goes to the pool, "its heat to `removed_with_mass`".

**Failure scenario:** 6.0b builds object destruction from subcell_solids §7.2 and books a removed object's heat to
`removed_with_mass` while `MaterialGrid.destroy` already books the same cells' heat to the pool: counted twice. Or the
tile exit's budget (§5.4) is coded as written: with destruction in the scene it misses Δpool − air_fill, by the
30.9 MJ (0.2 m) and 81.8 MJ (0.1 m) O250 measured, and fails at its tolerance. Two restatements of world_model §2's
contract, one of them contradicting it (one owner per contract, B36). **Fix (unverified):** subcell_solids §7.2 and
tile_and_client §5.4 link to world_model §2 for the destroyed solid's mass and heat and keep `removed_with_mass` for
fuel mass leaving as gas; the §5.4 budget names the pool's change and `air_fill`, or links to where the book
identity is owned.

### W4 NIT — `docs/design/sim_core.md` §2 (the parts table)

The "Cell state" row (`World`: the grid, sources, regions, `topology_version`) doesn't name the debris pool, which the
grid now holds, rolls back with the window and checkpoints; the "Ledger" row still reads "reserved, `world_v2.md`
§2.6", a superseded document (O212) whose §2.6 is the ledger this step starts. **Scenario:** step 9 lists what a save
holds from §2's table and leaves the pool out; only §9's "members 1–4" line implies it. **Fix (unverified):** add the
pool to the Cell state row; repoint or retire the Ledger row's citation.

### W5 NIT — `docs/design/sim_core.md` §9, first bullet

The trim for the word budget changed "then, per member in order, its name" to "then, per member, its name". Member
order is part of the tick digest's bytes; the numbered list below still implies it, and `tick_digest.py`'s docstring
still says "in order", so the owner is now the weaker of two statements. **Fix (unverified):** keep "in order" and cut
elsewhere.

### W6 NIT — `src/simcore/core/grid.py::MaterialGrid.debris`

The property gates a narrowed reader on `debris_pool` only and returns `air_fill` with it. **Scenario:** a later law
declares `reads=("debris_pool",)`, reads `grid.debris[1]`; `UndeclaredRead` (sim_core §5) never fires and
`test_a_law_reads_and_writes_only_what_it_declares` can't see the read. **Fix (unverified):** require both names, or
expose the two as separate reads.

### W7 NIT — `src/simcore/core/grid.py::CellStore.__init__` / `MaterialGrid.__init__`, `checkpoint.py::Checkpoint.check`

A passed `debris` isn't checked against the material table or for its types. Verified in the export: a pool of one
row on the determinism materials makes the first `destroy` raise `ValueError: operands could not be broadcast` inside
the window (loud, rolled back, but at the first destruction, not at restore). Ints are accepted where floats are
meant: `AirFill(1, 0)` equals `AirFill(1.0, 0.0)` but `record_member` writes u64 for one and f64 for the other, so
equal values can hash differently. Nothing on the shipped path builds such a pool today; step 9's loader will.
**Fix (unverified):** refuse at construction a pool whose row count isn't the table's or whose values aren't finite
floats.

### W8 NIT — `src/simcore/core/fields.py::FIELDS` (`air_fill`), `docs/generated/fields.md`

`air_fill` is declared with units `-`, which `UNITS` defines as "a keyed table, whose rows carry their own"; it is not
a keyed table, and its units sit in the dtype column ("kg and J"). The container word `pool` is one sim_core §6 lists,
but world_model §2's other pool is the per-zone liquid film; the registry now uses one container word for two kinds.
**Fix (unverified):** a dtype and unit that say what the row holds, or a unit word for "a record whose columns carry
their own".

### W9 NIT — stale or mismatched text

- `src/simcore/core/checkpoint.py` module docstring lists what a checkpoint holds and omits the pool.
- `src/simcore/core/tick_digest.py::_debris_pool`/`_air_fill` cite "§9 member 4b" and "4c"; §9 has no such labels.
- world_model §2 writes `air_fill` "(J, kg)"; §9 and the code order it (kg, J).

## What I checked and found consistent

- The Godot client reads nothing the diff changes (snapshot channels come from `cell_fields()` only).
- Lane keys in committed headers (`fixtures/formats/v1`'s `probe` lane: producer `heat`) are unchanged.
- `MaterialGrid.empty` and every test-side `MaterialGrid(...)` call still construct (default pool).
- The three red tests are the commit's three, failing for its stated reasons (registry digest; one-tick bytes).

| Severity | Count |
|---|---|
| BLOCKER | 1 (W1, acknowledged; waits on 5b per O251) |
| SHOULD-FIX | 2 (W2, W3) |
| NIT | 6 (W4–W9) |
