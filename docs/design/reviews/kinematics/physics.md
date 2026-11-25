# Kinematics design review: Physics and resolution (round 1, 2026-11-25)

Reviewed: `docs/design/kinematics.md` at b5cf8e0. Lens: `docs/code_review.md`, Physics and resolution. Scripts are
in `<scratchpad>/kin_physics/`, run with PYTHONPATH=src from the regions-design worktree against the shipped
`scene.Box.mask`, `GridGeometry`, `reductions.region_breached` and `region_integrity`.

## Summary

Translation by whole cells is honest: at all three grids, 1,330 in-bounds whole-cell shifts of a cell-aligned
0.4 × 1.0 × 2.2 m door never changed its cell count. In-plane moves keep a door's thickness. Everything off that
path has problems. As written:

- the batch **heals craters and breaches** (it paints the new pose from authored primitives);
- the residual rule **turns a voxel volume error into a temperature error** that depends on the energy reference
  and crosses wood's degradation threshold;
- the sub-cell remap **diffuses numerically, and the amount depends on the grid**, so the 0.1 m answer doesn't track
  the 0.05 m reference;
- `Destroy` leaves `original_material` on the vacated cells, so the design's own round-trip determinism bar fails,
  and the vacated volume reads as destroyed solid.

The one conservation bar holds by construction (the rescale enforces it), so it can't fail. No bar in §5 would catch
any of the defects above.

Counts: 4 BLOCKER, 6 SHOULD-FIX, 3 NIT.

## Calculations

**C1 [calc] Cell counts under shift, centre rule** (`counts.py`, `sweep.py`, `knife.py`, `knife3d.py`). 1-D sweeps
over 9 authored origins (1.0 to 1.4 m in steps of 5 cm) and shifts of 0 to 1 m in steps of 1 mm (9,009 samples per
case):

| Length | 0.2 m | 0.1 m | 0.05 m |
|---|---|---|---|
| 0.4 m | 2 (9008), 3 (1) | 4 (9002), 5 (6), 3 (1) | 8 (8995), 9 (11), 7 (3) |
| 1.2 m | 6 (all) | 12 (9008), 11 (1) | 24 (9005), 23 (3), 25 (1) |
| 2.2 m | 11 (9004), 12 (5) | 22 (8999), 23 (9), 21 (1) | 44 (8992), 45 (14), 43 (3) |
| 0.9 m | 4 (4505), 5 (4504) | 9 (9007), 8 (1), 10 (1) | 18 (9003), 17 (3), 19 (3) |

When a length is a multiple of dx, its count changes only at knife edges, where an edge lands on a cell centre and
float rounding decides (at most 0.16% of samples). One example from the real 3-D mask: a 0.4 m door at x = 1.05 m
shifted 0.1 m is 1,100 cells (5 thick, 0.5 m) at 0.1 m, against 880. When a length isn't a multiple of dx, the count
flips at half of all offsets. A 1.5 × 0.9 × 1.2 m dumpster at 0.2 m covers 168 to 192 cells, 0.83 to 0.95 of its
authored volume. At 0.1 m and 0.05 m it covers exactly its volume.

**C2 [calc] The remap's energy off the new cells** (`remap1d.py`). This is §4.2 as written: each old cell is
translated by d, overlapped with the new cells B (the centre rule at the new pose), and then §4.3's rescale is
applied. With one 0.1 m move at 0.2 m, 4 to 6% of the region's energy lands on cells outside B, and the rescale puts
it back. At grids where the move is whole cells, the figure is 0.

**C3 [calc] Numerical diffusion across grids** (`remap1d.py`). The door is 1.0 m wide along the move axis, wood
(ρc = 1.02 × 10⁶ J/m³K, from `data/materials/core.yaml`), with a Gaussian hot spot (σ = 0.2 m, 400 °C peak over
20 °C) cell-averaged at each grid. The run is 10 moves out and 10 back, with energy relative to 0 °C:

| Step | Peak after the round trip, 0.2 / 0.1 / 0.05 m (start 384.7 / 384.7 / 396.1 °C) |
|---|---|
| 0.1 m | 293.4 / 384.7 / 396.1 |
| 0.05 m | 300.2 / 320.3 / 396.1 |
| 0.3 m | 297.1 / 384.7 / 396.1 |

A single 0.1 m move at 0.2 m takes the peak from 384.7 to 329.8 °C. Total energy is held to within 1e-15. The
profile is not: wherever the move is sub-cell, 18 to 25% of the peak excess is lost, and nothing is lost where the
move is whole cells.

For scale [memory: first-order upwind's added variance f(1−f)dx² per move], one move with f = ½ at 0.2 m adds
σ² ≈ 0.01 m². Wood's diffusivity is α = k/ρc = 1.47 × 10⁻⁷ m²/s [calc, from the table], so that much spreading
takes 0.01 / (2α) ≈ 34,000 s, about 9 h of real conduction, per move. The single-move measurement (excess kept 0.849)
doesn't match the continuous-upwind estimate (0.894), because the old cells are snapped (§4.3). The scheme is
therefore not clean upwind, and its error is unstated.

**C4 [calc] §4.3's spread on a count change** (`residual.py`). The dumpster from C1 at 0.2 m, shifted +1 cm along
x: 7 to 8 cells along x. The authored edge at 2.5 m sits on a centre.

| Case | Result per cell along x |
|---|---|
| uniform 20 °C, reference 0 °C | 19, 20 × 5, 20, **1** |
| uniform 20 °C, reference 0 K | 5.3, 20 × 6, **−258.5** |
| uniform 240 °C, 8 to 7 cells, reference 0 °C | **274.3** everywhere |
| uniform 240 °C, 8 to 7 cells, reference 0 K | **313.3** everywhere |

The new leading cell overlaps the translated old cells by 1/20, and the proportional spread keeps it near the
reference temperature. Shrinking back multiplies every excess by 8/7, which pushes a 240 °C dumpster past wood's
`degrade_above_c` of 250.

**C5 [calc] A breached door moved by §4.1–4.2** (`breach.py`). The door is 0.4 × 1.0 × 2.2 m, with a hole one cell
wide in y through its thickness, and the integrity remap uses the overlap mean along y:

| Grid | Shift | Breached before → after | `region_integrity` | Lowest solid-cell integrity after |
|---|---|---|---|---|
| 0.2 | 0.1 | True → **False** | 0.80 → 0.70 | 0.50 |
| 0.2 | 0.2 | True → **False** | 0.80 → 0.80 | **0.00** |
| 0.1 | 0.05 | True → **False** | 0.90 → 0.85 | 0.50 |
| 0.05 | any | True → **False** | 0.95 → 0.95 | **0.00** |

**C6 [calc] A door's gap across grids** (`gap.py`). A doorway (y 3.0 to 4.0 m) is carved in a 0.4 m wall, and a
0.4 m sliding door in the wall's plane is opened by s:

| s (m) | 0.2 m grid | 0.1 m grid | 0.05 m grid |
|---|---|---|---|
| 0.05 | sealed | sealed | 0.05 |
| 0.09 | **sealed** | 0.10 | 0.10 |
| 0.11 | **0.20** | 0.10 | 0.10 |
| 0.15 | 0.20 | 0.10 | 0.15 |
| 0.30 | 0.20 | 0.30 | 0.30 |

**C7 [calc] Overlap energy across a material interface.** Take a new wood cell that overlaps half an old steel cell
at 400 °C (ρc 3.85 × 10⁶) and half an old wood cell at 20 °C. Relative to 20 °C it gets
0.5 × 3.85e6 × 380 J/m³, so T = 20 + 0.5 × 3.85 × 380 / 1.02 = **737 °C**. That is hotter than either source cell.

**C8 [code] Exposure and deposit across a shift.** `exposure.end_tick` closes a replaced source value as a segment
that keeps its old `point_m`. `Deposit.power` weights every share by the `material` version current at the physics
step (`deposit.py`, `power`: `version = self._grid.field_version("material")`). T3 is tick 0.1 s with
`physics_every` 5 (`simulation.py`; `tile_and_client.md` §6.1).

## Findings

**P1, BLOCKER, §4.1 and §4.2: a move heals craters and breaches.**
*Defect:* the new cells "are painted from its authored primitives translated by the pose". `Paint` writes the
material at full integrity. The integrity remap then averages a hole's 0 into its neighbours, or copies it as 0 onto
a solid cell. Destroyed cells are part of the region (`region_breached` counts `orig & material == AIR`), and the
remap doesn't carry them.
*Failure scenario (C5):* a door is breached by a strike and then opened by 0.1 m. It stops being breached at every
grid, and its cells now hold solids at integrity 0.5 or 0.0. A solid at 0.0 blocks until the next strike anywhere in
the world: `damage.loads` destroys `solid & integrity <= 0` across the whole grid. `region_integrity` also falls from
0.80 to 0.70 at 0.2 m, because integrity is not rescaled at the edges the way energy is. The same move gives
different integrity at different grids.
*Fix (unverified):* `subcell_solids.md` §4.1 already defines present geometry as `region_geometry` minus craters, in
µm. Carrying craters as geometry that translates with the pose would answer §10 Q1. Neither the mean nor the minimum
of a damage state is honest, because both average then threshold (`world_model.md` §3).

**P2, BLOCKER, §4.3: "spread proportionally" is an averaging that changes the outcome class.**
*Defect:* scaling the remapped energy depends on an energy reference the design doesn't name, 0 °C or 0 K. Whichever
it is, the rule moves temperature by a factor of N/N′ when the cell count changes. That is a grid artefact (the
voxel volume error), passed into an intensive quantity that thresholds read. A new cell with almost no overlap stays
near the reference.
*Failure scenario (C4):* a 240 °C dumpster at 0.2 m shifts 1 cm (8 to 7 cells) and becomes 274 or 313 °C, above
wood's 250 °C degradation limit. It starts degrading at 0.2 m and not at 0.1 m or 0.05 m, where the count doesn't
change. A 1 cm push the other way leaves a cell at 1 °C or −258 °C. §10 Q2's argument for spreading (refusing would
differ across grids) holds, but spreading differs across grids too: its outcome flips at the threshold.
*Bar source (unverified):* the residual is exactly computable. The ledger's `voxel_aliasing` entry would be
ρc · ΔN · dx³ · (T − ref) at an unchanged temperature profile. The centre rule's volume error is bounded by one cell
layer per axis, ΔV/V ≤ Σᵢ dx/Lᵢ, measured at 0.83 to 0.95 for the dumpster at 0.2 m (C1). `subcell_solids.md` §2.4's
"Mass is the authored volume's, never the counted cells'" already points the same way.

**P3, BLOCKER, §4.2 and §5: the sub-cell remap's numerical diffusion depends on the grid, and nothing gates it.**
*Defect:* overlap-weighted remapping is a first-order advection step. Each sub-cell move smears the profile along
the move axis, by an amount set by dx and by the move's fraction of a cell. A move that is whole cells at a finer
grid copies exactly there. The coarse grid therefore loses the profile while the reference keeps it.
*Failure scenario (C3):* twenty 0.05 m moves take a 400 °C spot's peak excess down by 22% at 0.2 m and 18% at 0.1 m,
and by 0 at 0.05 m. The verification rule (`world_model.md` §1.1: 0.1 m within a gated tolerance of 0.05 m) fails,
and §5 has no bar that would see it. Near a threshold the class flips: a spot at about 270 °C (cell average) stops
degrading wood after the round trip at 0.2 m (excess × 0.75, about 207 °C) and keeps degrading at 0.05 m. One move
at 0.2 m spreads heat as much as about 9 h of conduction in wood.
*Missing bar:* a cross-grid bar on the profile after N moves (peak, and onset of `degrade_above`), against the
0.05 m reference. Its tolerance comes from the scheme's stated error per move, written before measuring. If it
misses, it is a strict red gate plus a Known gap, under CLAUDE.md's verification rule.

**P4, BLOCKER, §4.1 and §5: vacating with `Destroy` books the move as destruction and breaks the round-trip bar.**
*Defect:* `MaterialGrid.destroy` writes `material` and `integrity` only, so every vacated cell keeps
`original_material` = the door's material. `original_material` is saved and digested (`fields.py`).
*Failure scenarios:*
(a) The determinism bar "shift there and back by whole cells is bit-identical to never moving" fails. After the
return, the far cells still carry the door's `original_material`.
(b) Every reading of "solid originally, air now" counts the vacated volume as destroyed. That includes
`world_model.md` §7's destroyed solid mass, which goes to fines, and the crater test's destroyed volume. Opening a
door would book its swept-out volume as destroyed solid mass.
*Fix (unverified):* the shift request vacates to pristine air (`original_material` = air), not `Destroy`.

**P5, SHOULD-FIX, §5: the energy-conservation bar can't fail.**
*Defect:* §4.3's rescale sets the total equal to the old total by construction, so the bar tests only the rescale's
arithmetic. Removing the remap entirely (putting all the energy into one cell) would still pass. Per CLAUDE.md, a
bar has to be proven by deleting what it guards. This one guards the rescale, not the remap's correctness (P2, P3).

**P6, SHOULD-FIX, §4.2: the displaced air's rule is mis-specified, and undefined when the counts differ.**
*Defect:* "by the same overlap weights" maps a vacated cell to the cells at its position plus d. For any move
shorter than the region's length, those are the region's own new cells, not the displaced air. When
|B \ A| ≠ |A \ B| (C4: 7 to 8 cells has one displaced cell and none vacated; 8 to 7 has one vacated cell and no
displaced air), there is no conservative map, and a vacated cell has no source.
*Failure scenario:* displaced air's energy disappears, or a vacated cell gets an undefined temperature. In any
correct map the energy jumps by the region's length L, not by d. That is energy-conservative but non-local. The
size is small (air's ρc is about 1.2 × 10³ against wood's 1.0 × 10⁶), but it has to be defined, and its residual
booked.

**P7, SHOULD-FIX, §2.1 and §4.2: across materials, overlap energy breaks the maximum principle.**
*Defect:* §2.1 allows "a union of axis-aligned boxes" without requiring one material. Splitting energy by volume
into a cell of another ρc gives temperatures outside the range of the source cells.
*Failure scenario (C7):* a cart with a steel frame at 400 °C next to wood moves sub-cell, and a wood cell reaches
737 °C. That is far above wood's 250 °C degradation limit, and above any neighbour.

**P8, SHOULD-FIX, §5: "a door's outcome class agrees across grids" needs a band gate, and the bar as written can't
fail.**
*Defect:* whether a body is blocked is judged in metres (§3.3), so it agrees at every grid trivially. Through cells,
the door-and-doorway gap has a band of width dx_coarse/2 (C6). Opened by 0.09 m, the door is sealed at 0.2 m and has
a 0.10 m gap at the finer grids. Opened by 0.11 m, the gap is 0.20 m at 0.2 m, 1.8 times the true opening. That is
the opening that heat, and later gas and zones, see.
*Required (world_model §3):* name the observable (cells-through-gap or projected area), measure the band, gate it,
and make named poses clear it by a margin.

**P9, SHOULD-FIX, §4.5 and `sim_core.md` §3: a fire moved between physics ticks deposits part of the step at the old
point, onto the geometry after the move.**
*Defect (C8):* the replaced source value is a closed segment with its old `point_m`. At the physics step it is
weighted against the current `material`, where the dumpster has already gone.
*Failure scenario:* with T3's 5-tick interval, a shift on the interval's fifth tick leaves 4/5 of the step's energy at
the old point: up to 40 kJ per move for a 100 kW fire. It lands on the wall behind, or on air through the deposit's
air fallback. Separately, conduction for the whole interval runs at the new pose. There is no double counting, but
energy is attributed to the wrong place in time and space, and the design doesn't record it. §4.5's "the caches
miss and rebuild" is true, and is not the question.

**P10, SHOULD-FIX, §2.1: travel along a thin axis re-voxelizes a 0.4 m feature off the thin-feature rule.**
*Defect:* `travel_m` may include the thin axis (a dumpster pulled off a wall moves along its depth).
*Failure scenario (C1):* a 0.4 m part at a knife-edge offset is 3 cells at 0.1 m (0.3 m, below the 0.4 m rule) or 5
cells (0.5 m). Under `subcell_solids.md` §2.4's tie rule, which is to replace the centre rule, a 0.1 m offset at
0.2 m gives 3 cells (0.6 m), every time. Strike breach is a cell count through the thinnest axis
(`region_breached`), so the same strike breaches the door at one pose and not at another. In-plane moves are safe:
the thickness stayed the same in every sweep.

**P11, NIT, §4.3: the worked example is wrong.**
"The same 1.2 m box translated by 0.1 m on a 0.2 m grid can cover a different number of cells": under the centre
rule it is 6 cells in all 9,009 samples (C1). Counts change with offset for lengths that aren't multiples of dx
(0.9 m: 4 or 5) and at knife edges. The residual's measurement plan should name those cases.

**P12, NIT, §2.2: integer poses, float voxelization.**
Poses are whole µm, but `Box.mask` compares floats of lo + pose against floats of (i + ½)dx. A knife edge is then
decided by rounding and by the order of the additions (C1, about 0.1% of samples). B28's integer overlap is what
makes the "integers everywhere" claim true for a shift.

**P13, NIT, §5: the residual's Known-gap row should state its bound before measuring.**
That is ΔN ≤ one layer per axis (P2) and, under §2.4's future rule, 0.4 to 0.6 m for a 0.4 m part, so the K1
measurement is a check against a derived number, not a first sighting.

Counts: BLOCKER 4 (P1 to P4), SHOULD-FIX 6 (P5 to P10), NIT 3 (P11 to P13).
