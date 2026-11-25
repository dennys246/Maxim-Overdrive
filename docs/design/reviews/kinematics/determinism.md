# Kinematics design review: Determinism and replay

Lens: Determinism and replay. Design: `docs/design/kinematics.md` at b5cf8e0, against the sections and modules the
brief names. Scripts ran on the slice-week4 venv with `PYTHONPATH=src` from this worktree; they are in
`<scratchpad>/kin_det/` (not durable; their numbers are quoted below).

## Summary

The pose itself is sound: integer micrometres, applied in log order at rank 30, inside the tick's one window. What
breaks bit-identity is everything the design derives from the pose in floats, and three things a move does to the
cells that the contract doesn't define:

- §5's two whole-cell bars are false as written: a whole-cell shift changes the cell set (boxes under a float add,
  cylinders on either path), and a remap through energy changes up to 10% of temperatures by an ulp.
- A move repaints from authored primitives, so it rebuilds cells a strike destroyed (verified on today's grid).
- Region ownership of the cells a move takes and leaves is undefined. With today's Topology requests, a named air
  region loses cells permanently on a there-and-back (verified: 400 to 300).
- Footprint, centroid and the moved fire source are moved by float addition. The result depends on record order and
  drifts on a there-and-back, and the exposure then treats the drifted fire as a new value.
- The there-and-back bar compares "the digest", which hashes `topology_version` and source tick stamps, so it can't
  pass by construction.
- The format table doesn't record the golden and header breaks K1 makes after PR 4b's first golden (`sim_core.md`
  §12).

3 BLOCKER, 9 SHOULD-FIX, 4 NIT.

## BLOCKER

### D1. The whole-cell bars are false as specified (§4.1–§4.3, §5 rows 2–3, §2.2)

**Defect.** §5 promises "a shift by whole cells copies temperatures exactly" and "there and back by whole cells is
bit-identical to never moving". The contract that is supposed to deliver both, "painted from its authored primitives
translated by the pose" (§4.1) plus an energy-weighted remap and a proportional residual (§4.2–§4.3), doesn't give
either. Three independent causes:

1. **The cell set isn't translated by a float translation.** `Box.mask` (`scene.py:92-95`) tests cell centres
   `(i+0.5)*dx` against float edges, and an edge authored on a cell centre (any odd tenth on the 0.2 m grid) is a
   knife edge. A 1-D sweep of 1.2 m boxes authored on 0.05 m steps, shifted by 1 to 40 whole cells, with the edges
   computed as `x0 + d_um/1e6`, changed the cell set in **26 of 6,400** shifts at 0.2 m and **56 of 6,400** at 0.1 m
   (0 at 0.05 m). Example: `[1.5, 2.7)` at 0.2 m shifted by 1.6 m (8 cells) goes from 6 cells to 7. With the edges
   computed as `(q(x0) + d_um)/1e6`, `subcell_solids.md` §2.1's "q(origin) + q(local), never q(origin + local)", the
   count was **0 of 19,200** on the same sweep at all three spacings (verified on that sample only, not proved). §2.2
   cites §2.1 but doesn't adopt its rule for the translated geometry.
2. **Cylinders change cell sets on either path.** `Cylinder.mask` (`scene.py:133-141`) squares distances in floats
   against `radius_m**2`. Whole-cell x-shifts of cylinders authored on 0.05 m centres, with the µm path, changed the
   mask in 0 of 600 shifts for r = 0.3, 0.45, 0.5 and 0.7 m at 0.2 m, 77 of 600 for r = 0.6 m at 0.2 m, and 136 to
   268 of 600 for r = 0.3, 0.5, 0.6 and 0.7 m at 0.1 m (`cyl2.py`). §2.1 allows "a single primitive", cylinders
   included.
3. **A remap through energy isn't a copy.** Temperature to energy and back, `(T·ρcV)/ρcV`, changed T by an ulp in
   6,075, 98,995 and 101,894 of 10⁶ cells for three ρcV values (`rt.py`). The residual factor in the order
   `E·tot_old/tot_new` changed 113,374 of 10⁶ even when the two totals are equal; `E·(tot_old/tot_new)` changed none.

**Failure scenario.** The 0.2 m slice door authored at y ∈ [1.5, 2.7) opens by 1.6 m. It gains a cell, the residual
rule rescales every temperature, and the "copies exactly" test is red on arrival. A cylindrical bin dragged by one
cell at 0.1 m changes shape, so the there-and-back digest differs. If the build makes the bars pass by testing only
aligned boxes, the bars pass on fixtures and fail in play.

**Fix (partly verified).** State in the contract that the translated geometry is `q(authored) + pose_um` (verified
on the box sweep above). Either define a whole-cell move as a permutation of cell values, which never passes through
energy, or drop the bit-copy bar for it. Either refuse `movable` on cylinders until B28's overlap voxelizer exists,
or measure the cylinder residual and gate it (unverified).

### D2. A move rebuilds what a strike destroyed (§4.1)

**Defect.** `grid.destroy` turns cells to air but narrows no region mask, and `original_material` keeps the region's
material (`grid.py:429-437`). Verified: after destroying 50 of a door's 100 cells, the door's region still holds 100
cells, 50 of them solid, and `original_material` is still steel in the hole (`destroyed.py`). §4.1 paints the new pose
"from its authored primitives translated by the pose", so every destroyed cell comes back solid. Its integrity is
either remapped from 0 (a solid cell at zero integrity, a state nothing else produces) or reset to full by `paint`
(`grid.py:401`). §4.2 carries temperature and integrity, but neither `material` nor the destroyed state.

**Failure scenario.** A player breaches a sliding door with a strike, then opens and closes it. The hole is gone. The
there-and-back digest differs from never moving, the outcome class (breached or not) flips on a move, and a replay
reproduces the healing faithfully, so no check flags it.

**Fix (unverified).** The contract must name the cell set a shift carries: the region's present cells (material,
`original_material`, integrity, temperature), not its authored primitives. Or it must refuse `shift` on a region with
any destroyed cell.

### D3. Who owns the cells a move takes and leaves is undefined (§4.1, §4.2)

**Defect.** `Paint` takes cells from every region it covers, air rooms included (`grid.py:266-284`), and nothing
gives cells back. §4.2 says only that vacated cells "become air", not which region they rejoin. Run with today's
requests (`Destroy` the old cells, then `Paint` the shifted ones) on a doorway (named air) holding a door, shifted by
+0.4 m and back: the doorway went from **400 cells to 300 to 300**, and the door from **100 to 100 to 0**
(`regions.py`). The planned `region_id` array is a digested member (`sim_core.md` §9, member 4; §7). The new `Shift`
request kind is meant to replace this, but the design gives it no ownership rule.

**Failure scenario.** Opening and closing a door shrinks the doorway's region every cycle. Zone and opening
reductions read regions (`subcell_solids.md` §6), so a doorway's open area drifts with how often the door was used.
The there-and-back bar fails on member 4 even if every temperature is exact.

**Fix (unverified).** State the ownership rule in the contract. For example: vacated cells return to the region that
owned them before the movable region first took them, recorded at construction. Then add the region table to the
there-and-back bar.

## SHOULD-FIX

### D4. Footprint, centroid and the fire source move by float addition (§4.1, §4.5)

**Defect.** §4.1 moves "footprint and centroid by the same translation", and §4.5 moves `point_m` "by the
translation". Done as float adds, they depend on the path. Ignite then shift gives `c + d`; shift then ignite gives
`_centroid_m` of the moved footprint (`applier.py:84-86`), `((x0+d)+(x1+d))/2`. The two differ in **1,672 of 5,800**
cases (`cent.py`; for example 0.7 against 0.7000000000000001). A there-and-back `(x+d)−d` failed to return x in **65
of 400** cases (for example `(0.1+0.7)−0.7 = 0.09999999999999998`). `SourceExposure.end_tick` compares values by
equality (`exposure.py:86-91`), so a drifted fire becomes a closed segment plus a new live value. The deposit then sums
two shares, `p·(t₁/T)·w + p·(t₂/T)·w'` (`deposit.py:93`), instead of one at fraction 1.0. Temperatures change, not
only the `sources` member's bytes. The overlap cache keys on the float `point_m` (`deposit.py:73`) and misses.

**Failure scenario.** Two actors in one tick: A ignites the dumpster, B drags it. In a replay where the host's
`apply_us` stamps swap their order, the fire sits an ulp apart, so the two runs' digests differ for an outcome that
should be equal. A door with a fire, opened and closed, never digests equal to the unmoved one.

**Fix (unverified).** Derive the footprint, centroid and the fire's point from `q(authored) + pose_um` every time,
never by adding a translation to a stored float. The contract should store the fire's offset from the centroid in µm,
or re-derive it from the region.

### D5. The there-and-back bar compares a digest that can't match (§5 row 3)

**Defect.** The tick digest hashes the tick and `topology_version` (`sim_core.md` §9). `topology_version` bumps once
per changing batch (`grid.py:224`), so two shifts add 2. Member 2 hashes "the tick the value took effect" for each
source, and a moved fire is a new value. Member 3 hashes the closed segments. "The digest before and after" can
therefore never be equal, whatever the physics does.

**Failure scenario.** The test is red on arrival, then gets rewritten to compare an unnamed subset that may drop the
region table (D3) or `original_material` (D2).

**Fix (unverified).** The bar should name what it compares: each registry field's member digest, the region table,
the sources' values (without the effect tick) and `pose_um`. It should state that `topology_version`, ticks and
exposure segments are excluded, and why.

### D6. Quantization and the ceilings are not stated in integers (§2.1, §3.1, §7)

**Defect.** `by_m` becomes `by_um` at stage 1 by a rule the design doesn't name. `whole_micrometres`
(`geometry.py:18-28`) refuses values ≤ 0 and anything not within 1 nm of a whole µm, so it can't quantize a signed
translation, and §2.1's named poses hit the same problem. The `shift_max_m` length check is described on floats.
Stage 2 reruns `action.check(limits)` on the typed action (`applier.py:74`). If the typed `Shift` carries `by_um` but
the ceiling is a float norm (a libm or BLAS `norm`), live and replay take the same path only by accident. Separately,
`travel_m` and `max_step_m` are metres compared against an integer pose. Scene coordinates are not held to whole µm
(`scene.py:46`, `_COORD3` is a plain `Vector`), so the "exact in µm" swept check (§3.3) must quantize footprints.
Its touching-versus-overlap decision can then disagree with `_check_no_solid_overlaps`'s strict float `<`
(`scene.py:161-162`).

**Failure scenario.** A `by_m` at the ceiling passes a float norm at stage 1, quantizes 0.4 µm long, and is refused
at stage 2. A dumpster authored flush against a wall passes scene build and has its first shift refused as overlap,
or the reverse.

**Fix (unverified).** Name one signed quantizer for every pose, travel bound, step bound and translation:
`subcell_solids.md` §2.1's `rint(v·10⁶)` with its domain bound. Compare `Σ by_um² ≤ shift_max_um²` in integers at
both stages, and decide the swept check and the build check with one integer rule.

### D7. A shift refused or failing mid-batch rolls back the whole tick (§3.1, §4.1, §4.5)

**Defect.** "A refusal changes nothing" holds today because every refusal is decided before any write. The applier
catches `ActionRefused` only around `check` and `_check_region` (`applier.py:73-77`), and a window rolls back whole
(`window.py:53-57`): there is no per-record rollback. A shift does more work in Topology (destroy, paint, remap,
residual, source edit). Any `Refused` raised there, such as `NAME_TAKEN` from re-painting a named region
(`grid.py:393-394`), a world-bounds miss or the D12 division, escapes `apply`, and `Simulation.step` then discards
the whole tick, every other actor's records with it (`simulation.py:162-170`). If the build instead catches it to
return a refused `Outcome`, the cells stay half-moved while the source is unmoved. Also, `Shift.edits_cells` must be
True, or the tick opens `holding()` with no cell window and Topology raises `WindowClosed` (`world.py:80-85`,
`intents.py:49`).

**Failure scenario.** One malformed shift raises, and the host loses every intent in that tick.

**Fix (unverified).** The contract should say that every refusal reason (§3.1's four, bounds, residual
preconditions) is decided before the first write, and that the `Shift` batch cannot refuse: a failure inside it is a
programming error. State the source edit's place in the batch.

### D8. K1's format changes break PR 4b's goldens, and §7 doesn't record it (§6.1, §7)

**Defect.** §6.1 lands K1 after PR 4b "so the log carries `shift` from its first golden". But PR 4b commits the first
replay golden (`sim_core.md` §12), so K1 changes it. The header digests `actions.yaml`, the scene format version and
the vocabulary version (`boundaries.md` §6.3), and a content mismatch is refused loudly. Adding `shift_max_m` changes
the action-limits digest, and the file sits at `version: 0` (`data/world/actions.yaml:5`). A digest member for
`pose_um` changes every tick digest if it is always present, even when empty, which is how `subcell_solids.md` §11.4
treats new members. If it is present only for scenes with a movable region, the member list depends on the scene,
and the design must say which. "Older scenes read unchanged" is ambiguous: if the migrated scene value gains empty
`movable` fields, its c14n-1 digest changes too.

**Failure scenario.** After K1, every 4b golden is refused for an `actions.yaml` mismatch and regenerated unrecorded.

**Fix (unverified).** Add a §12-style break list to §7: the actions file version bump, the scene version, the
vocabulary version, the digest member's placement and when it is present, and the goldens K1 regenerates in a commit
that says so.

### D9. "One rounding of a fixed-order sum" names no summation (§4.3, §5 row 1)

**Defect.** numpy's `sum` is pairwise and blocked by layout. After a whole-cell roll, the same values summed over the
full array differed by 3.6×10⁻¹² (`rt.py`). A gathered C-order subset happened to agree. `fire_solid.md` §5.4 forbids
`np.sum` over a gathered subset (DP-S2: 56 of 200 mismatches). The old cells and the new cells are two different
gathers, so "one rounding" is neither true nor a derivable bar unless the method is named.

**Failure scenario.** The conservation bar is set from a guessed tolerance, or flips red when a refactor changes the
reduction's extent.

**Fix (unverified).** Name the reduction, for example `math.fsum` over the region's cells in C order (correctly
rounded, so exactly one rounding), and derive the bar from it.

### D10. Same-tick conflicts with `imagine`, and the per-tick travel bound (§3.2, §3.3)

**Defect.** `fire_solid.md` §1.4 checks an `imagine` against the tables plus `pending`, in log order. §3.3's swept
check names "present geometry" only. Both are rank 30. A shift after an accepted `imagine` in the same tick doesn't
see `pending`, and an `imagine` after a shift needs the moved geometry. Separately, §3.3 and §2.1 say `max_step_m`
"bounds how far a region moves in one tick". It bounds one act, and a tick may carry many shift records for one
region.

**Failure scenario.** An NPC imagines a crate into a doorway while a player slides the door shut, both in one tick.
Both are accepted and the door overlaps the crate. Two clients each send ten shifts on a dumpster in one tick, and it
travels 10 × `max_step_m`.

**Fix (unverified).** State that the swept check reads `pending`, and that an `imagine` reads poses as of its key.
Either state the bound per act or cap a region's shifts per tick.

### D11. "A save without it is at the authored pose" (§7)

**Defect.** For a movable region, a missing `pose_um` defaults silently while the saved cells show it moved. The
footprint, centroid, swept check and next destroy then work from the wrong pose. That is the quiet-fallback pattern
the standards call a swallow. Also, `subcell_solids.md` §11.4's save reader refuses "a `pose` other than identity
before D32", and §6.2 doesn't list amending it for K2.

**Failure scenario.** A save cut by an older writer, or hand-edited, loads an open door whose pose says closed. The
next shift destroys the closed-pose cells (air) and paints a second door.

**Fix (unverified).** Refuse a movable region without `pose_um`, and gate the default on the save version. Add the
§11.4 amendment to §6.2.

### D12. The residual rule depends on the energy reference (§4.3)

**Defect.** Temperatures are °C, and the engine's energy reference is 0 °C (`heat.heat_energy_j`, `heat.py:147`).
Ambient may be anywhere above −273.15 °C (`scene.py:280`). "Spread in proportion to remapped energy" scales by
`E_old/E_new`, which is 0/0 for a region at 0 °C and inverts sign below it. It also gives a different temperature
field for another reference, so the contract isn't a function of the state alone.

**Failure scenario.** A cold-storage scene at 0 °C: the first shift whose cell count changes writes NaN into
`temperature`, or raises inside the batch (D7).

**Fix (unverified).** The contract must name the reference, or spread the residual by heat capacity at a common
temperature rather than by energy share.

## NIT

- **N1 (§2.2).** "Two moves that should cancel do cancel exactly" is true of the pose only. A sub-cell there-and-back
  remaps temperature and integrity twice and smears both. Say so, since §5 rightly limits the bar to whole cells.
- **N2 (§3.1).** A zero translation is not refused. It bumps `topology_version` and the field versions, and under
  D1(3) it changes temperature bits. Refuse it or define it as a no-op.
- **N3 (§4.2).** `integrity` is float32 (`grid.py:120`). The remap's dtype and accumulation order aren't stated, and a
  float64 mean cast to float32 differs from a float32 accumulation.
- **N4 (§7).** "Each movable region's `pose_um`, in sorted key order" doesn't place it in §9's member order. It
  doesn't extend §9's "rehashed only on a tick whose window wrote it" to the pose. And it doesn't say whether member
  4's "footprint's scene digest" stays the authored footprint once footprints move.

## What was checked and holds

- **Ordering:** rank 30 orders by the one key (`intents.py:208-210`; `simulation.py:216-221`); §3.2's tie order is right.
- **Caches:** deposit weights key on `material`'s version (`deposit.py:87,105`), which a shift's paint or destroy moves
  (`grid.py:446-448`); a moved source misses on its new `point_m`; rolled-back keys never recur (`grid.py:192-198`).
- **Rollback:** a window that raises commits no source (`world.py:79-86`).
- **Log params:** `by_um` rather than `by_m` (§7) is right, once D6 names the quantizer.
