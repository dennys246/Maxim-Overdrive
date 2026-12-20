# Mass ledger, round 1: Architecture

Commit reviewed: `dfc76eea` (`git diff origin/main...dfc76eea`, three commits: `9f3bce62`, `d457173a`, `dfc76eea`),
branch `phase1/mass-ledger`. Date: 2026-12-19. Reader: Architecture lens (`docs/code_review.md`).

Environment: an export of the commit's tree at `<scratchpad>/review/architecture`; `simcore` imported from the export
(`<scratchpad>/review/architecture/src/simcore/__init__.py`), run with the worktree's venv.

## Summary

2 BLOCKER, 2 SHOULD-FIX, 6 NIT. The code's shape is sound: the pool is a frozen value on the one window owner, rolled
back with it, written only by Topology inside `destroy` under a declared writer, digested and checkpointed. The
problems are in the contract text: the branch's own edits leave the energy ledger's equation without the pool and
the air fill, and two design documents now disagree on where a destroyed solid's heat goes. The digest scheme tag is
known-stale on this commit (the author says so) and §9 files the new members under the wrong scheme.

## BLOCKER

### A-B1. `docs/design/tile_and_client.md` §5.4 and `docs/design/subcell_solids.md` §7.2: the destroyed solid's heat has two destinations, and the ledger equation has neither the pool nor the air fill

- `world_model.md` §2 (the owner, O249, O251): destroyed solid mass goes to the debris pool, "holding kg and J
  (ρc·T·V above 0 °C) per material", and the air filling the cell is booked apart as `air_fill`.
- `subcell_solids.md` §7.2 as edited: "Its remaining mass goes to the debris pool (`world_model.md` §2), **its heat to
  `removed_with_mass`**." That contradicts §2 and O251 ("the pool books each material's full ρc·T·V").
- `tile_and_client.md` §5.4 as edited: "`removed_with_mass` books a burned-away or destroyed cell's sensible heat; a
  destroyed solid's goes to the debris pool". Only solid cells are ever destroyed (`MaterialGrid.destroy` skips air,
  `debris.booked` refuses it), so "a destroyed cell's" in `removed_with_mass` now names nothing.
- §5.4's equation, which `fire_solid.md` §5.4 reuses ("Ledger, in tile §5.4's equation"), is unchanged: storage
  Δ(cells) + Δ(skins) + Δ(bodies), outputs ending in `removed_with_mass`. It has no Δ(debris pool) term and no
  `air_fill` term.
- The closure identity the code and tests use, "the cells' heat + the pool's − the air fill's = what the world
  started with + its inputs", is stated only in `src/simcore/core/debris.py`'s module docstring. No design states it.

O226 (author's reading) said the step would build `removed_with_mass` for cells "rather than a second heat
contract". The branch built a second heat line (the pool's J), which O251 rules and is fine, but didn't carry it
into the equation that owns the energy balance, and left `subcell_solids` §7.2 pointing at the old line.

**Failure scenario.** The Phase 1 exit ledger, or 6.0b's fire_solid ledger, is written from §5.4's equation. A strike
or a burn-through destroys cells: the cells' Δ drops by the destroyed solid's ρc·T·V and nothing in the equation
receives it. On O250's measured run (500 kW, 180 s) that is 30.94 MJ at 0.2 m; even if a builder guessed the pool
into "storage", the `air_fill` J (36.6 kJ at 0.2 m, 96.9 kJ at 0.1 m) has no term, against world_model §4's
tolerance of about 1e-12 of a tile's ~1e11 J, about 0.1 J per substep. The exit ledger fails on the first
destruction, or a builder "fixes" it with a term invented in the test. Meanwhile a step 7.2 (subcell objects) builder
following `subcell_solids` sends an object's heat to `removed_with_mass` and its mass to the pool, so the pool's J is
not a material's full heat, the thing O251 ruled out so that Phase 2's rubble can re-materialise it.

**Proposed fix** (*unverified*): §5.4's equation gains Δ(debris pool) in storage and `air_fill` (its J) on the input
side, citing world_model §2 rather than restating it; `removed_with_mass` is reworded to what still uses it (fuel mass
leaving as gas, `fire_solid.md` §1.4's `removed_kg`); `subcell_solids` §7.2 says "its mass and heat go to the debris
pool (world_model §2)". The closure identity gets one owner (world_model §2 or §5.4), and `debris.py` cites it. All
within the word budget (each of these documents is at or below its main count today; see "Checked").

### A-B2. `src/simcore/core/tick_digest.py::SCHEME`: the member set changed and the tag didn't (author-acknowledged)

`SCHEME` is still `"sha256/raw-1"`, but `StateDigest` now emits two more members (`debris_pool`, `air_fill`). On this
commit the tag `sha256/raw-1` names two different byte layouts: main's and this branch's. That breaks "Every format is
versioned … a format change that breaks one needs a migration or a version bump". The commit message says so ("Not
handed over … the digest goldens wait on 5b", three named red tests), and O251 rules the fix (merge after 5b, take the
scheme after `raw-2`, re-record the golden on CI's Linux image). Recorded as a BLOCKER so the fold table carries it
until the merge lands; it is not a new discovery.

**Failure scenario.** Anyone running this commit's tests or replays against a log recorded on main under `raw-1` gets
`content_mismatch` from the registry digest, not a scheme refusal; the tag gives no signal that the member set moved.
The branch can't hand off in this state; it says it won't.

**Fix:** O251's, as ruled. Not re-verified here.

## SHOULD-FIX

### A-S1. `docs/design/sim_core.md` §9: the debris members are listed under `sha256/raw-2 (5b)`

§9's first line names the scheme `sha256/raw-2` (5b). The branch adds "`debris_pool` by material id (id, kg, J) and
`air_fill` (kg, J)" to member 4 under that line. O251 rules that this step "takes the digest scheme after 5b's
`raw-2`" (the commit message: `raw-3`). So §9 now says `raw-2` contains members that 5b's `raw-2` (`phase1/bodies-state`,
`tick_digest.py` `SCHEME = "sha256/raw-2"`, no debris members) will not emit.

**Failure scenario.** 5b's code merges first (O251's order). Its `raw-2` matches its design branch, but main's §9 now
says `raw-2` includes the debris members: main's design and main's code disagree from the moment both are on main
and until this branch merges; a reviewer of 5b's merge, or a save v0 author reading §9, builds `raw-2` with members it
doesn't have. Under "one owner per contract" the owner section is wrong, not just stale.

**Proposed fix** (*unverified*): §9's scheme line names the scheme that adds the debris members (`raw-3`, the mass
ledger, O251) apart from 5b's `raw-2`, or member 4's debris clause says "from the scheme after `raw-2` (O251)". Also
the code's docstrings call them "§9 member 4b" and "4c" (`tick_digest.py::_debris_pool`, `::_air_fill`); §9 doesn't
number them (see A-N6).

### A-S2. `docs/design/decisions/world_model/O249-…md` rules a reservation no design carries

O249: "**Reserved, not built:** a fragment size in metres and a declared aerosol fraction (a material property, to be
sourced)." World_model §7 ("Laid now, so that Phase 2 adds behaviour without changing a format") already lists
"Fragment size is a length in metres from the start", but no design document, registry field or material schema
mentions an aerosol fraction (`grep -rn aerosol docs/design/*.md src/` finds nothing outside the record and the
physics review). World_model §2's new text names neither.

**Failure scenario.** Phase 2's zones step (which O249 says splits the pool) reads world_model §2 and §7 for what was
reserved. It finds no aerosol fraction, adds the material property without a format version step being planned, or
sends all debris to the pool and none to the gas, and the ruling lives only in a decision record, which the records
rule says holds rulings, not contracts.

**Proposed fix** (*unverified*): world_model §7's reserved list names the aerosol fraction (a material property,
to be sourced, O249) beside fragment size; one clause, net zero words if §2's or §7's text is trimmed.

## NIT

### A-N1. `src/simcore/core/grid.py::MaterialGrid.debris`: one accessor for two registry fields, gated on one name

The property returns `(DebrisPool, AirFill)` but calls `require_read("debris_pool")` only. A writer narrowed with
`reads={"air_fill"}` is refused the air fill (`UndeclaredRead`, `writers.py::Gate.require_read`); one with
`reads={"debris_pool"}` reads `air_fill` undeclared. No law reads either today (grep: only `tick_digest`,
`checkpoint` and tests), so it bites the first law that does. The registry declares them as two fields; the gate
should see two.

### A-N2. `src/simcore/core/debris.py::booked`: a second owner of "a cell's heat" and of per-id lookups

`booked` computes J as `bincount(ids, weights=T) * rho_cp * V`, restating `heat.py::heat_energy_j`'s ρc·(T − ref)·V
per cell, and builds its own per-id density array and row count (`_rows`, the `range(n)` comprehension) where
`MaterialTable` says it owns "per-id property lookup arrays … so a new per-id property is declared once" (its fills
differ too: unused ids get `rho_cp` 1.0 and density 0.0). When world_model §4's "temperature plus phase-change
progress" lands (step 9), `heat_energy_j` gains the latent part and `booked` does not; the closure property in
`tests/test_destroyed_mass.py` would catch it, so this is a clarity NIT, not a hole.

### A-N3. `src/simcore/core/grid.py`: 498 of 500 module lines (481 on main)

The size lint passes (`lint_sizes.check_sizes` over `src/` and `scripts/`: no problems). O226 records that 6.0b's plan
changes `grid.py`; that edit will hit the module limit and must split along a responsibility. Flagged so the split is
planned, not forced at the line count.

### A-N4. `src/simcore/core/grid.py::MaterialGrid.__init__`: `debris` defaults to an empty pool

`CellStore.__init__` takes `debris` as a required keyword (good), but `MaterialGrid` defaults it to `None` → empty.
Today only `MaterialGrid.empty` (correctly empty) and `Checkpoint.world` (passes it) construct one. A later restore
path (step 9's save loader) that forgets it gets an empty pool silently; the checkpoint's digest comparison would
catch it only where digests are compared. "Push invariants into types" suggests `empty` pass the empty pool and the
constructor require it.

### A-N5. Records and rows cite the wrong ruling or a non-vocabulary status

- `docs/roadmap.md`, "Mass ledger" row: "the air that fills a destroyed cell to its air fill (O249)". The air fill
  line is O251's ruling; O249 doesn't mention it.
- `docs/design/reviews/destroy_mass/delta1_fold.md`, Wire D1: status `ruled (author's, O236)`. O25's statuses are
  `fixed`, `deferred`, `rejected`, `open`; one precedent (`ruled (author's status, after the owner's ruling)`) exists
  in the reviews, so this follows practice, but the vocabulary doesn't have it.

### A-N6. `src/simcore/core/tick_digest.py::_debris_pool`, `::_air_fill`: docstrings cite "§9 member 4b/4c"

§9 lists them inside member 4 without the letters. Cite "§9 member 4" or give §9 the letters (with A-S1's edit).

## Checked, no finding

- **Word budgets** (`wc -w`, origin/main → this commit): world_model 3663 → 3661, sim_core 3755 → 3754,
  subcell_solids 5993 → 5992, tile_and_client 5223 → 5223. The commit message's numbers are right. The cuts made to
  hold them (sim_core §9: "in order", "numpy", "a tick rehashes only what it wrote"; tile §5.4: "Minutes, not
  hours.", the tolerance sentence now cites world_model §4) remove no contract: §9's "Members, in order" heading and
  "rehashed only when its key moves" still state both, and world_model §4 owns the tolerance.
- **Import contracts:** `lint-imports` in the export, 13 kept, 0 broken. `simcore.core.debris` is added to the
  skip-layer and membrane-reads-frames forbidden lists; it imports only `materials`. `numpy.bincount` added to the
  core's name list.
- **Sizes:** `lint_sizes.check_sizes` clean; `destroy` grows by three code lines; `booked` is short and single-job.
- **Records and contracts lints:** `lint_records.check_records` (base none) and `lint_contracts.check_contracts` on
  the export: no problems. Decision index regenerated.
- **Writers and the field registry (sim_core §5.1, §6):** `debris_pool` and `air_fill` declare writers
  `(TOPOLOGY, LOADER)`; container `pool` is in §6's vocabulary. `destroy` requires the writer for both
  (`_require_edit`), so a non-Topology writer is refused. Construction is correctly not a writer (it destroys
  nothing). Topology's narrowed block has `reads=None`, so `destroy` reading `temperature` is not an undeclared read.
- **Rollback and cache keys:** `_Saved` carries the frozen pair, restored by reference; `field_version` keys both on
  `(rollbacks, topology_version)`, and the pool changes only in a batch that changes cells, which bumps the
  topology version (§5.1). Digest member order (`refresh` after `regions`) matches §9's member 4 order.
- **Tests in the export:** `test_debris`, `test_destroyed_mass`, `test_fields`, `test_ownership`, `test_laws`,
  `test_checkpoint`, `test_tooling_config`: 266 passed, 1 skipped, 3 failed, all three in `test_tooling_config` from
  `git ls-files` with no repository in the export (environmental, not the branch).
- **Known gaps:** the two deleted slugs are cited only by `tests/test_destroyed_mass.py`'s docstring ("closed by it")
  and the roadmap row; no dangling citation. The two new gaps state numbers and closing steps; their numbers agree
  with O250 and O251 (36.6 kJ / 30.97 MJ ≈ 0.12%).
- **"fines" left in live text:** none in world_model, sim_core, subcell_solids or tile_and_client. `fire_model.md`
  lines on burnt-out residue going to fines "through a transfer, never through `MaterialGrid.destroy`" are a
  different path and outside O249's scope; `world_v2.md` is superseded (O212). `fire_solid.md` §5.4 keeps
  `removed_with_mass` for `removed_kg` (gas), consistent with the commit message, but see A-B1 for the equation.
- **Decision records against their quotes:** O236 ("let's run alongside") rules the order only and says so. O250's
  numbers check (30.94/90.0 = 34%, 81.84/90.0 = 91%, ratio 2.6×). O249's elements (pool in no gas, mass and enthalpy,
  fragment size, aerosol fraction, rubble re-materialises) trace to Physics B4's fix in
  `reviews/world_model/physics.md`; its "world-level in Phase 1" departs from B4's "per-zone" and is attributed to
  option (A) of the step's brief, which is not in the tree, so I could not check the option's wording against the
  record. O251 quotes two rulings and rules what they were asked. No record claims more than its quote, as far as
  the tree shows.
- **Layer and owner:** the pool sits on the window owner (`CellStore`), as the region table does, because its
  rollback and its writer gate are the window's; `World` (sim_core §2's "Cell state" row, "the `MaterialGrid`, …")
  covers it through the grid. Not a band-aid: the destination is ruled (O249) and Phase 2's zones replace it per the
  known gap.
