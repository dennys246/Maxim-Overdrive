---
version: 1
id: imagined-fuel-has-no-present-geometry-to-be-judged-against
slug: imagined-fuel-has-no-present-geometry-to-be-judged-against
title: Imagined fuel has no present geometry to be judged against
date: '2026-12-24'
kind: physics
gate: tests/test_scene_fuel.py::test_a_stick_laid_in_a_doorway_carved_by_air_is_admitted
closes_at: '`subcell_solids.md` S1, which stores each region''s `region_geometry` (§3.1) and answers the questions below; the first committed scene that lays fuel in a carve trips `tests/test_scene_fuel.py::test_no_committed_scene_lays_fuel_in_a_carve_of_a_named_solid` first (owner, (A), 2026-12-24)'
---
**Imagined fuel has no present geometry to be judged against** (O280). `fire_solid.md` §1.3 refuses a fuel object
overlapping any solid region's present geometry by more than 1 mm, and `subcell_solids.md` §4.1 defines present geometry
as a region's `region_geometry` minus its craters. No region stores it: a region keeps its footprint box, and the grid's
cells. A scene's `fuel:` entries are judged at scene read against the scene's authored solid primitives, exactly in
integer µm against what was authored (`scene_fuel.check_entries`); a runtime insertion has no shapes to judge against,
so step 6.0b inserts no imagined fuel. Building `region_geometry` (O280's reversed option (ii)) met four questions §3.1
leaves open, now S1's; a fifth came from the carve fix's estimate:
1. **Columns.** §3.1 keys the table by (`region_id`, `primitive`) "in µm" and states no columns, while the tick digest
   (`sim_core.md` §9) freezes whatever columns a member carries.
2. **Air carves.** A scene's air primitive may carve a named solid (a doorway in a wall;
   `scene._check_no_solid_overlaps` allows it), but a region's own primitives don't record the carve, so present
   geometry would hold the doorway as solid and refuse fuel placed in it. **Scene fuel ships with this half of the gap**
   (6.0b PR (2)): it is judged against solid primitives as authored, carves ignored, so a stick laid across a 0.2 m
   doorway carved in a named wall is refused `space_taken` (the gate). On 2026-12-24 no committed scene carves at all:
   no file under `content/`, `data/` or `tests/fixtures/` has an air primitive; only test-built scenes do.
3. **Unnamed solids.** Region 0's primitives have no region row, so a table keyed by region records no shape for an
   unnamed wall, and a runtime insertion could overlap it.
4. **Writers.** "Written at insertion" needs Topology's `Paint` to carry its primitive in µm (it carries a mask) and
   imagination's cell parts to write rows too (§4.3).
5. **Seams.** An exact carve test that shrinks each solid primitive by half the tolerance on its own opens a false gap
   where two solids abut, so present geometry must be shrunk whole (the coordinator's point on 6.0b's box-subtraction
   estimate, which the owner chose not to build).
