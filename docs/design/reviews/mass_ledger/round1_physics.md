# Mass ledger, round 1: Physics and resolution

Commit reviewed: `dfc76eea` (`git diff origin/main...dfc76eea`, three commits, messages included), branch
`phase1/mass-ledger`. Date: 2026-12-19. Reader: Physics and resolution lens (`docs/code_review.md`).

Everything below was run in my own export of `dfc76eea` (`<scratchpad>/review/physics`), with `simcore` confirmed to
import from it, under `PYTHONDONTWRITEBYTECODE=1`. Probes live in the export's `probe/` and are not in the tree.

**Counts:** BLOCKER 0, SHOULD-FIX 1, NIT 5.

## Findings

### SHOULD-FIX P1. `simcore/core/imagination.py::requests` (via `MaterialGrid.paint`): the ledger's "books close exactly" claim fails on the shipped imagine path, and no gap or gate says so

`debris.py`'s module docstring states the invariant "the cells' heat + the pool's - the air fill's = what the world
started with + its inputs", and `tests/test_destroyed_mass.py`'s docstring says the world's booked totals "agree".
Destruction is now the only path that removes solid, but it is not the only path that changes the books: an `imagine`
paints solid into air cells (`_occupies` refuses only solid overlap), and the new solid takes the air cell's
temperature. Its mass and its heat (ρc_solid·T·V, less the air's ρc_air·T·V it replaces) enter on no booked input.
This is the mirror image of `air_fill`, which the diff does book: heat that appears from no source when a cell's
material changes under a fixed temperature.

Measured (probe `probe/imagine_books.py`): the determinism scene, a 500 kW fire for 150 s, then `tests/test_imagination.py`'s
0.6 m wood `CRATE` imagined at (2.2, 1.2, 0): `_booked_kg` rises by 129.60 kg and `_booked_j` by 4.40 MJ (1.9% of
the world's 2.3e8 J) at both 0.2 and 0.1 m, with no line that books either. Next to the fire, an imagined object
painted into hot air would start at that air's temperature, hundreds of degrees, with heat from no source.

Failure scenario: Phase 2 or 6.0b relies on "the ledger is exact" (world_model §2's wording) and adds an
imagine to a conservation run. The books break by the object's whole mass, and nothing in the tree says that is
expected. Neither the property nor any gate includes an imagine, and no known gap records it.

Proposed fix (*unverified*): either book imagine as an input (a `created` line: kg and ρc·T·V per material at
the moment of painting, with the air it displaced, mirroring `air_fill`), or narrow the docstrings to "destruction
keeps the books" and record a Known gap with the numbers above. Which one is a design decision. Either way, extend
the property's action set with an imagine so the claim covers what the world can do.

### NIT P2. `tests/test_destroyed_mass.py` (module comment above `REL`): "closes these books to 1.6e-16 (measured at 0.2, 0.1 and 0.05 m)" is understated

Measured (probes `probe/residuals.py`, `probe/fire_numbers.py`): relative J residuals were −1.6e-16 at 0.2 m and
−1.6e-16 / −3.2e-16 at 0.1 m (whole / partial strike after a 60 s fire), +4.8e-16 / −3.2e-16 at 0.05 m, and
−2.4e-16, 0, +4.8e-16 for the 180 s fire at 0.2, 0.1, 0.05 m (the commit's 2.4e-16 and 0 reproduce). Mass residuals were
exactly 0 everywhere. Fix: "to at most 4.8e-16".

### NIT P3. `tests/test_destroyed_mass.py::REL`: a round bar applied to new quantities, neither derived nor listed in B30

`REL = 1e-12` is world_model §4's energy bar ("1e-12 of the tile's total energy, per substep"). The diff applies it to
cumulative totals over 360 physics steps and to mass (the comment admits the brief "may set a bar of its own"). CLAUDE.md
says a bar written from now on is derived from its source's error. B30 lists older round-number bars, and this one
isn't on that list. It does have teeth, which I checked. The smallest defect a wrong booking can make is one cold
0.05 m cell's air fill dropped: 1206 × 20 × 1.25e-4 = 3.0e-3 J against a total of 1.57e8 J, which is 1.9e-11, above
the bar. For mass, one 0.05 m wood cell is about 8.6e-6 of 8,769.6 kg. The floating-point bound for pairwise
summation over the 144,000 cells of the 0.05 m grid is about log2(N)·ε ≈ 3.8e-15. So this is a process gap, not a
weak gate. Fix (*unverified*): derive the bar from that rounding bound (any value between about 4e-15 and 1.9e-11
separates exact bookings from the smallest defect), or add it to B30's list.

### NIT P4. Known gaps `the-debris-pool-never-cools` and `a-destroyed-cell-fills-with-air-at-the-solid-s-temperature`: the reference grid's numbers are missing, and they are the largest

Both gaps quote only 0.2 and 0.1 m ("542–660 °C", "36.6 kJ … 96.9 kJ"). Reproduced on `dfc76eea` (`probe/fire_numbers.py`,
500 kW for 180 s):

| dx | cells | T max / mean (°C) | pool kg | pool J | fill kg | fill J |
|---|---|---|---|---|---|---|
| 0.2 | 7 | 542.4 / 542.2 | 33.600 | 3.0972e7 | 0.0672 | 3.6620e4 |
| 0.1 | 136 | 659.6 / 590.7 | 81.600 | 8.1939e7 | 0.1632 | 9.6881e4 |
| 0.05 | 1064 | 1064.6 / 654.1 | 79.800 | 8.8737e7 | 0.1596 | 1.0492e5 |

Every 0.2 and 0.1 m number in both gaps, in O250 and in O251 reproduces: 30.94 and 81.84 MJ lost before the ledger
(pool J − fill J = 3.0935e7 and 8.1842e7), 34% and 91% of 90.0 MJ, 0.12% for the fill, ρc_air = 1206. "As hot as"
is the maximum at both spacings, which is consistent. At the 0.05 m reference grid the hottest destroyed cell is
1065 °C, so "542–660 °C" understates the range the pool can hold. Fix: add the 0.05 m row to each gap.

### NIT P5. `a-destroyed-cell-fills-with-air-at-the-solid-s-temperature` and `debris.py::AirFill`: the fill's kg is a nominal mass at the table's air density, not the mass of air at that temperature

`booked` charges `air.density_kg_m3` (about 1.2 kg/m³, a room-temperature value) for every filled cell. At 542–1065 °C,
ideal-gas air is about 0.43–0.27 kg/m³, so "0.067 kg of air appear" overstates the physical mass about 2.8–4.4×. The J line
is consistent with the grid's own model (the grid conducts air at the same constant ρc), so the books stay right, but
the gap reports the kg as a physical measurement. Fix: say it is at the material table's constant density.

### NIT P6. `tests/test_destroyed_mass.py::test_destruction_by_fire_keeps_its_heat_on_the_books` (comment): "destroy different cells (2.6x)" names no quantity

Between 0.2 and 0.1 m the destroyed cells differ 19× in count (7 against 136), 2.43× in mass (33.6 against 81.6 kg)
and 2.65× in the heat lost before the ledger. The deleted gap said "2.4×" for mass, and O250 says "2.6×" for heat.
Fix: "2.6× in heat (2.4× in mass)".

## Checked, no finding

- **Accounting algebra.** For any reference temperature r, destruction changes the grid by (ρc_air − ρc_s)(T−r)V,
  the pool by +ρc_s(T−r)V and the fill by +ρc_air(T−r)V. The books therefore close identically, and the 0 °C reference
  only has to match `heat.heat_energy_j`'s, which it does. The pool keeps the material's full ρc·T·V (O251) and the
  cell keeps air at T: exactly what the gap describes. A cell is uniform in ρc, so booking is linear in its
  temperature, and booking from the cell mean is exact. No threshold or non-linear law is applied to a mean here.
- **What destroy reads.** It reads the hit cells' ids and temperatures before `_set_cells`, in C order (boolean
  indexing), sums them with `np.bincount` (sequential) and adds them to the pool's tuple in id order. That is
  deterministic. `test_determinism.py` passed in my run (335 passed across checkpoint, fields, laws, ownership and
  determinism). `rho_cp` and the density row have the same length (`max(id)+1`). Material is u8 already.
- **Guards.** I mutated `booked` to book against a 20 °C reference (temperatures − 20, pool and fill alike). Eight
  tests went red: all four strike-heat cases, both fire-heat cases, the property at 0.2 m and the hand booking in
  `test_debris.py`. The mass cases correctly stayed green. I restored the file and diffed it clean. A
  mean-over-the-batch mutation is caught by `test_debris`'s hand case (wood at 100 and 200 °C, concrete at 50 °C, in
  one call).
- **Reach of the property** (`probe/reach_plugin.py`, which patches `MaterialGrid.destroy` and the two laws'
  `Destroy`, never the test function). With 12 derandomized examples per spacing:

  | dx | examples that destroy | both materials | fire calls (examples) | strike calls (wood / concrete) |
  |---|---|---|---|---|
  | 0.2 | 10 | 6 | 7 (7) | 12 (6 / 9 cells) |
  | 0.1 | 10 | 6 | 17 (5) | 12 |
  | 0.05 | 11 | 3 | 74 (7) | 9 (7 / 5) |

  The commit's 0.2 m counts reproduce exactly. Every spacing reaches thermal and strike destruction, on both wood and
  concrete. Concrete is never destroyed by heat (expected, since it degrades at a higher temperature). The fixed
  cases cover 0.2 and 0.1 m only, and 0.05 m comes through the property under the tier variable.
- **Strike isolation.** The strike-heat test refuses a tick whose temperatures moved, so the bar measures only the
  booking. The fire case's `supplied = P·steps·dt` closes to 2.4e-16, 0 and 4.8e-16, so the source deposits all its
  power, the heat law's cached conductances follow each destruction, and the box loses nothing.
- **Cross-grid.** The ledger is bookkeeping, not a new law, and the exact closure at each spacing is its closed form.
  The pool's contents differ across grids exactly as the destroyed cells do: the whole strike books 129.6 kg at all
  three spacings; the partial strike 33.6, 33.6 and 32.4 kg; the fire 33.6, 81.6 and 79.8 kg. Those differences
  belong to the existing gaps (`fires-diverge-…`, the strike crater gap), and O250 records that.
- **Rollback and checkpoint.** The pool and the fill are restored by reference with `_Saved`. `field_version` for the
  tables keys on `topology_version`, which a destroy always bumps, because material changes whenever n > 0. The
  checkpoint carries both, and the digest refuses a checkpoint that lost either.
- **Timings.** Measured with `--durations`: the property took 1.6, 2.3 and 16.0 s at 0.2, 0.1 and 0.05 m, and the
  fire cases took 0.25–0.49 s. That is consistent with the commit's 1.1, 1.3 and 15 s and 0.38 and 1.05 s, allowing
  for machine noise.
- **Known WIP failures.** `test_tick_digest.py::test_the_digest_of_one_tick_is_its_golden_bytes` fails as the commit
  declares. The scheme number belongs to the Wire lens.
- **Docs.** world_model §2 and §7, subcell_solids §7.2 and tile_and_client §5.4 now name the debris pool and no longer
  say fines, and §10's row 8b drops "fines". tile_and_client §5.3 loses the phrase "Minutes, not hours." to the word
  budget; no number changes.
