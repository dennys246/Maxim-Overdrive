# Kinematics delta round 1: Physics and resolution, Determinism and replay (2026-11-25)

Reviewed: the staged fold of `docs/design/kinematics.md` (`git diff --cached 4e855b8`), against round 1's `physics.md`
and `determinism.md`, `rulings.md` KR1–KR4, and the code it names (`grid.py`, `window.py`, `heat.py`, `applier.py`,
`imagination.py`, `scene.py`, `geometry.py`). Statuses are read from the tree, not from `fold1.md`. Scripts are in
`<scratchpad>/delta_phys_det/` (not durable; numbers are quoted below), run with the slice-week4 venv's numpy, using
the shipped centre rule (`(i + ½)·dx` against `x ≥ lo`, `x < hi`, as `GridGeometry.mesh` and `Box.mask` do).

## Summary

The root change works. A move of whole 0.2 m steps of a box on the 0.2 m lattice is a permutation, and every
sub-cell defect from round 1 (remap diffusion, the residual rule, the repaint, `Destroy`) is gone. I verified three
things the design relies on: lattice boxes have exact cell counts and extents at every pose and grid; the rotation is
path-independent, so the state is a function of the pose; and rollback restores the region table with the cells.

What's left is at the edges of the lattice. The door is on the lattice, but the things it meets don't have to be.
§3.3 decides "free" on cells by the centre rule, so an obstacle that is off the lattice gets a refusal that depends
on the grid. §2.2's "no gap on any grid" is true only when the frame is on the lattice as well. Two determinism
contract points don't hold as written either: the stage-1 bound is a float product, and a signed `pose_um` has no
encoding under §9.

Counts: 1 BLOCKER, 4 SHOULD-FIX, 5 NIT.

## Calculations

**C1 [calc] Lattice boxes** (`lattice.py`). I tested 18,312 cases: boxes with a min face at 0 to 8 m and a length of
0.4 to 3.0 m, all multiples of 0.2 m, at poses from −1.0 to +1.0 m in steps of 0.2 m, at 0.2, 0.1 and 0.05 m. In
every case the cell count equals L/dx exactly and the first cell starts exactly at the face. There are no exceptions,
because the nearest cell centre is always dx/2 from a lattice face. P2, P10, P11, P12 and D1(1) are moot on this
path.

**C2 [calc] The rotation** (`rotate.py`). I took a 1-D row of labelled cells and ran 3,000 random sequences of moves
of ±1 to ±3 cells on a 4-cell region. Every sequence ended bit-identical to one direct move to the same pose. The
air's arrangement depends on the pose only, which is stronger than §5 bar 2 needs. Labels move non-locally: in
`AAAAAA RRRR BBBBBB`, a move of +4 gives `AAAAAA BBBB RRRR BB`. B's air lands one region-length behind, against A.

**C3 [calc] An off-lattice obstacle at the leading face** (`obstacle.py`). The door's leading face after the move is
on the lattice at 4.2 m. An obstacle starts at 4.2 − o:

| Overlap o | 0.2 m | 0.1 m | 0.05 m |
|---|---|---|---|
| 0.010–0.024 | moves | moves | moves |
| 0.040–0.049 | moves | moves | refused |
| 0.050–0.099 | **moves** | refused | refused |
| ≥ 0.100 | refused | refused | refused |

Below the band, the door moves at every grid and penetrates the obstacle in metres by up to dx/2.

**C4 [calc] A closed door against a jamb at 4.0 + g** (`obstacle.py`). The door sits at [3.0, 4.0) on the lattice.
The air gap in cells:

| g | 0.2 m | 0.1 m | 0.05 m |
|---|---|---|---|
| 0.05 | sealed | sealed | 0.05 |
| 0.09 | sealed | 0.10 | 0.10 |
| 0.11 | **0.20** | 0.10 | 0.10 |
| 0.15 | 0.20 | 0.10 | 0.15 |

**C5 [calc] The stage-1 bound as a float.** In Python, `3*0.2` is 0.6000000000000001, `6*0.2` is 1.2000000000000002
and `7*0.2` is 1.4000000000000001. For k = 1 to 10, the product isn't the nearest double to k × 0.2 at k = 3, 6 and 7.

**C6 [code] Stability and caches.** `heat.stable_dt` is a function of `material` alone: per cell,
`ρc·dx² / Σ(face kf)`. A permutation can change a cell's face sum (a door cell that was next to air is now next to a
wall), so the bound can move. It is cached per `material`'s version (`HeatState.faces`; `sim_core.md` §7), which the
move bumps, and the move applies in the record's batch, before the tick's physics step is planned (§8). The explicit
step is linear in T, so a hot face next to cold air doesn't affect stability. The shipped bound (240, 60 and 15 s,
`sim_core.md` §8) is far above the physics step, so n stays 1. This holds.

**C7 [code] Rollback.** `CellStore._open_window` saves `(channels, regions, versions, topology_version)` and
`_roll_back` restores all four (`grid.py`). A `pose_um` inside `Region` therefore rolls back with the cells, as §2.3
claims. One condition: the window table's `_meta` currently carries `(footprint, solid)` only, so the build must put
the pose in the `Region` value, not in a side table. A build-checklist point.

## Round 1 status (read from the tree)

| Finding | Status | Where, and why |
|---|---|---|
| P1 heals craters | fixed | §4.1: every per-cell value moves verbatim; §5 bar 4 |
| P2 residual rule | fixed | §2.1–§2.2: lattice boxes keep their count (C1); no residual |
| P3 remap diffusion | fixed | no sub-cell move; §5 bar 1 is a bit-copy against `numpy.roll` |
| P4 `Destroy` books destruction | fixed | §4.1: no `Destroy`; `original_material` moves with its cell |
| P5 conservation bar can't fail | fixed | bar removed; bar 1 fails on any remap (but see N1) |
| P6 displaced air undefined | fixed | §4.1's rotation defines it, and counts can't differ; the known-gap number is wrong (S4) |
| P7 maximum principle across materials | fixed | §2.2: one box; nothing is split by volume |
| P8 gap band gate | **open** | §2.2's "no gap on any grid" needs the frame on the lattice too, and nothing requires it (S1, C4) |
| P9 fire moved between physics ticks | fixed | §4.2: `ignite` leaves at 5b (`tile_and_client.md` §3.2), and `pilot_live` refuses |
| P10 thin axis re-voxelized | fixed | §2.2: ≥ 0.4 m on every axis, on the lattice (C1) |
| P11, P12, P13 | fixed | moot: no count change, no voxelization in a move, no residual |
| D1 whole-cell bars false | fixed | box only (no cylinder), lattice, permutation (C1, C2) |
| D2 heals | fixed | as P1 |
| D3 ownership | fixed | labels move with cells; §5 bar 3. The labels move non-locally (N4) |
| D4 float footprint and source | fixed | §2.3: derived from integers; sources don't move |
| D5 digest can't match | fixed | §5's note names what bar 2 compares and why the header is excluded |
| D6 quantization in integers | **open** | §3.1's bound is a float product (S2, C5); the lattice check names no signed quantizer (`whole_micrometres` refuses ≤ 0, and `travel_m` min ≤ 0) |
| D7 mid-batch refusal | fixed | §3.2: every refusal before the first write; the batch can't refuse; bar 7 |
| D8 golden breaks | partly fixed | §6 lists breaks, but "a v1 log still reads" contradicts the action-limits bump (S3) |
| D9 summation | fixed | moot: no conservation sum |
| D10 same-tick imagine, travel per tick | fixed | §3.2 `busy` (one per region per tick); §3.3 reads cells after each record's batch (`sim_core.md` §5.1) |
| D11 missing pose defaults | fixed | §6: required; but "disagrees with the saved cells" is unnamed (N3) |
| D12 energy reference | fixed | moot |
| N1 (round 1) sub-cell cancel | fixed | moot |
| N2 zero translation | fixed | §3.1: `steps` zero refused; `to` at the current pose is no motion |
| N3 float32 integrity | fixed | moot |
| N4 member placement | **open** | §6 puts `pose_um` in the region member, but §9 encodes integers as u64 and the pose is signed (S2b) |

## New findings

### B1. BLOCKER, §3.3: "free" is decided by the centre rule, so whether a move is refused depends on the grid

*Defect.* §3.3 says "the check is on cells, and cells either are free or aren't". For geometry that's off the
lattice, that's a threshold on each cell's voxelized occupancy: a decision at the cell, not at the point
(`world_model.md` §3). The door is on the lattice. Its obstacles aren't required to be:
- scene build checks travel only against *named* solid regions' footprints (§2.2's `space_taken`), so an unnamed
  solid can overlap the travel;
- `imagine` checks only the door's *present* footprint (`imagination._within_world_rules`, which §10 revises to
  present geometry), so an imagined crate can be placed in the door's travel.

*Failure scenario (C3).* An NPC imagines a crate in the pocket whose face sits 0.07 m inside the door's open pose.
The player slides the door open. At 0.2 m the shift applies; at 0.1 m and 0.05 m it is refused with `space_taken`.
The outcome class differs across grids, which is what the resolution rule forbids. At 0.2 m the door's present
footprint now overlaps the crate's by 0.07 m in metres. `applier._on_region` relies on solids not overlapping ("Solids
can't overlap"), so a strike at that point belongs to two regions. Below the band (o < 0.025 m), every grid applies
the move and leaves an overlap in metres. §5 bars 5 and 6 are red on arrival for any band placement. Bar 6's
"Hypothesis over placements" will find it if it places in metres, and bars 5 and 6 can both pass only on fixtures
that keep obstacles on the lattice.

*Why this is contract.* Bars 5 and 6 and the refusal codes depend on what "free" means.

*Fixes (unverified, none run):* a metres check for everything the sweep can meet (unnamed solids at build,
`imagine` against the whole travel); or obstacles near a travel held to the lattice.

### S1. SHOULD-FIX, §2.2: "a door shut flush against its frame leaves no gap on any grid" needs the frame on the lattice too (P8 is still open)

*Defect.* Only the movable box must be on the lattice. The wall boxes around the opening and the pocket (§2.2's last
paragraph) aren't required to be, and their faces are voxelized by the centre rule (B28).

*Failure scenario (C4).* A jamb authored at 4.05 m, 0.05 m short of a closed door's face at 4.0 m, is sealed at
0.2 m and 0.1 m and has a 0.05 m slot at 0.05 m. A jamb at 4.11 m leaves a 0.20 m slot at 0.2 m against 0.10 m at the
finer grids. Opened, the same jamb gives an opening width that depends on the grid. That opening is what heat crosses
in slice 2 (§9), and what gas, zones and vision will cross later. Bar 5 compares refusals and footprints, not the
opening, so it can't see this. Round 1's requirement (name the observable, measure the band, gate it, clear named
poses by a margin) still applies, unless the frame is held to the lattice.

### S2. SHOULD-FIX, §3.1 and §6: two integer claims that don't hold as written

(a) *§3.1:* "`|steps| × 0.2 m ≤ shift_max_m` … All arithmetic is on integers." As written, that's a float product
against a float limit. With `shift_max_m = 0.6`, `steps = 3` gives 0.6000000000000001 > 0.6 and is refused at stage 1
(C5). k = 6 and k = 7 fail the same way. `max_step_m` against "the distance left" (`to`) and the multiple-of-0.2 m
checks in §2.2 have the same problem if they're done in metres. The result is deterministic, but it's a wrong answer
at the authored bound, and live and replay agree on it only because both are wrong. *Failure scenario:* a door
authored with `max_step_m: 0.6`, `shift_max_m: 0.6` refuses its own maximum step.

(b) *§6, tick digest:* "each movable region's entry in the region member carries `pose_um`". `sim_core.md` §9
encodes integers as u64 little-endian. `pose_um` is signed (§2.2: min ≤ 0 ≤ max), so a door opened toward −y has no
encoding under the owner's rule. *Failure scenario:* two builds pick two's complement and a zigzag encoding, and
their goldens disagree on the first negative pose.

Separately, the lattice check "each bound a multiple of `STEP_UM` in µm" names no quantizer. The repository's one
quantizer, `geometry.whole_micrometres`, refuses ≤ 0, so it can't convert a box at the world origin or a negative
`travel_m` min. Round 1's D6 fix (one named signed quantizer) is still open.

### S3. SHOULD-FIX, §3.4 against §6: "a v1 log still reads" contradicts the action-limits bump

*Defect.* The header records the action limits' version and content digest (`boundaries.md` §6.3), and replay refuses
a content mismatch loudly. K1 bumps `actions.yaml` and adds three keys (§6), so a v1 log's header names a limits file
the shipped tree no longer has. §6's "What K1 breaks" says the goldens are regenerated, which is honest. §3.4's
promise that a v1 log "still reads" is then true only for a reader that keeps the old limits file. The design
doesn't say whether that file is kept, migrated or refused, so an implementer can't know which. The scene-format
bump is also in the header (its version) and isn't on §6's break list.
*Failure scenario:* a bug-report log recorded before K1 is refused at replay with an action-limits mismatch, when the
design promised it reads.

### S4. SHOULD-FIX, §4.2: the known-gap number describes a different motion, and leaves out the jump distance

*Defect.* §4.2 says "a 0.2 m step of a 1.0 × 2.2 m door moves 0.44 m³ of air". 0.44 m³ is 1.0 × 2.2 × 0.2: a door
moving face-first, along its thickness. The slice's door slides along its width (§9, into a pocket), so the
cross-section normal to the motion is 0.4 × 2.2 m and a step displaces **0.176 m³**. The rotation also moves that air
by the **region's length along the axis** (1.0 m for the sliding door; C2), not by the step. At air's
ρc ≈ 1.21 × 10³ J/m³K, that's 212 J/K per step, about 64 kJ moved 1.0 m in one tick for 300 K of excess. Energy is conserved and the effect is small, but the K1 gap row is written from this text.
*Failure scenario:* the K1 gap row records 0.44 m³ for a door whose real figure is 0.176 m³ and a 1.0 m jump, and
the first measurement looks like a 2.5× discrepancy.

### N1. NIT, §5 bar 1: compares only the swept box

"Every cell field in the swept box equal … to `numpy.roll` of the box". The bar doesn't also say that every cell
outside the box is unchanged. A build that writes one cell past the box (off by one) is seen at the box's edge only
if the reference box is computed independently of the shipped accessor. State both: the cells outside the box are
untouched, and the reference box is derived from `pose_um` without calling the present-footprint accessor.

### N2. NIT, §3.3: "no contact tolerance" against "standing on the region's top face"

Bodies are checked in metres. "Standing on" a face is a contact decision and needs a tolerance, or an exact-equality
rule in µm. As written, the two sentences conflict. §11 Q3 asks the related question.

### N3. NIT, §6, save: "disagrees with the saved cells" is unnamed

C2 shows the region's mask is exactly the box at its pose, and the air labels in the swept box are a function of the
pose. Name the comparison: each movable region's mask equals the lattice box at `pose_um`. Otherwise the loader may
compare something weaker, such as the solid cells only, which a breached door fails.

### N4. NIT, §4.1 and §8: "a room's mean is over the same volume" is true by count, not by place

The air a door displaces keeps its labels, and it lands one region-length behind (C2). When the swept box spans two
air regions (a barn door whose closed pose straddles a named doorway and a room, say), one region's cells end up
inside the other's authored footprint. A doorway region that the door painted over at construction never gets cells
back, so a reading over "the doorway" reads nothing whether the door is open or closed. Say that air regions'
masks follow the permutation, not their footprints, and that a reading over an opening has to come from metres
(`subcell_solids.md` §6).

### N5. NIT, §4.3: "A move changes `material`'s version"

That isn't true for a fully destroyed door, which is all air and permutes air into air. It doesn't matter for
correctness, because the conductances are a function of `material` alone (C6). But stating it as a law invites a
test that is red on that case. Say "when the move changes `material`".

## What was checked and holds

- C1, C2, C6 and C7 above.
- **The thin-feature rule:** 0.4 m is 2, 4 and 8 cells, never a knife edge on the lattice; B28's remains for static
  neighbours (S1). The move thresholds nothing; the one remaining cell decision is §3.3's (B1).
- **Same-tick order:** a strike resolves right after its own stage 2 (`applier._strike`, "damage resolves it right
  after this stage 2"). So a strike and a shift on one door resolve in log order, as §3.4 says, provided §10's strike
  point is read from the present footprint (`applier._centroid_m` reads the authored one today). `busy` makes a
  second shift that tick deterministic by key order.
- **Bars 2, 3, 4 and 7** can each fail as stated: a float footprint, a lost label, a heal, and a refusal raised inside
  the batch.
