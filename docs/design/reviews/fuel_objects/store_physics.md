# Physics and resolution, round 1: 6.0b PR (2), the fuel store (c3b4b4f0)

## What I checked

Read in my copy: `CLAUDE.md`; `docs/design/fire_solid.md` §1.1–§1.4, §3.1, §4.1, §5.2–§5.4; `subcell_solids.md`
§2.2 (the part-thickness values), §3.1, §4.1–§4.3; the 6.0b plan; both new known gaps; the diff of `scene.py`,
`inputs.py` and `fuel_catalogue.py`; all of `fuel_geometry.py`, `overlap.py`, `fuel_rows.py`, `fuel.py`,
`scene_fuel.py`; the catalogue's `first_node_m`, `node_reach_m`, `_nodes_reach`, `_within_limits`, `deepest_m`; the
test modules `test_overlap.py`, `test_fuel_objects.py`, `test_scene_fuel.py`.

Ran (`<venv>` python, `PYTHONPATH=src`, from my copy; scripts kept in `<scratchpad>`, outside the tree):
- `pytest tests/test_overlap.py tests/test_fuel_objects.py tests/test_scene_fuel.py`: 111 passed, 2 xfailed.
- **An independent overlap oracle** at a tolerance above zero: the intersection's inner distance
  (max over points of min(depth in a, depth in b)) on a ¼ µm lattice, against `overlaps(a, b, tol_um=t)` for t ∈ {2, 4,
  6}, every pair of kinds, random small solids, near-ties (within 0.3 µm) skipped: **400 cases, 0 mismatches.** The
  shipped brute-force tests check only t = 0 and t = 2 one way; this checks the tolerance semantics.
- **Grid independence:** one scene with two rods built at dx 0.2, 0.1 and 0.05 m: the objects, segments and nodes
  tables are bit-identical (`np.array_equal`, every column). Node `t_k` is 293.15 K at `ambient_c` 20.
- **Node profiles over every admitted depth, µm by µm:** stick fixture radius 2–20 mm (18,001 depths), board
  thickness 5–50 mm (45,001 depths), with each recipe's own first node (0.320 mm, 0.236 mm).
- **Thin-solid containment end to end** (P1): a catalogue admitting a 0.4 mm rod, a scene with two coincident rods
  buried in a concrete wall.
- **Both red gates** refuse for the named reason: the doorway stick `space_taken`, the leaning stick `bad_axis`.
- `grep` for air primitives and for scene files under `content data tests/fixtures client`: no air primitive; the
  scene files are `alley_box.yaml` and the four `formats/v*/scene.yaml`, all reached by the tripwire's walk.
- `diff -r` of `src` and `tests` against `<scratchpad>/review_store/tree`: clean.

## Findings

### P1 SHOULD-FIX: a fuel object thinner than the tolerance overlaps nothing, so it can lie inside a wall or another object

Location: `src/simcore/core/fuel_catalogue.py::_within_limits` (no part minimum for rods, or for any slab dimension
but thickness), with `src/simcore/core/overlap.py::overlaps`.

`overlaps` shrinks each solid by tol/2 and returns False when either is empty. A rod with radius ≤ 0.5 mm, or a rod or
slab ≤ 1 mm long or wide, is empty after shrinking, so it overlaps nothing, even wholly inside something.
`test_a_solid_thinner_than_the_tolerance_overlaps_nothing` asserts that behaviour. The module docstring says
"Containment is overlap", which is false for these solids. `subcell_solids.md` §4.2 says "an overlap beyond the
tolerance, **or containment**, is `space_taken`". §2.2 says where the precondition comes from: `min_part_thickness_um` =
3,000, "above twice `contact_tolerance_um` … so no part can lie inside another within the tolerance". The catalogue
enforces only `min_slab_thickness_m` (above 2 mm, for torch_pilot reasons). It enforces nothing for a rod's radius or
length, or for a slab's length or width.

Scenario, run: `a_stick.yaml` with `radius_m: [0.0004, 0.02]` loads into a `FuelCatalogue`. A v3 scene with two
coincident rods, radius 0.4 mm and 0.5 m long, inside the concrete wall `[0,1]×[0.4,0.6]×[0.2,1]` reads and builds. The
store holds 2 objects, both buried in concrete, one inside the other. `overlaps(Cylinder(0,(1e4,9e4),(5e4,5e4),500),
wall, tol_um=1000)` is False; at radius 600 µm it is True.

Trigger today: none on the shipped path. `data/` ships no recipe, and the fixtures' smallest rod radius is 2 mm, so this
is latent until a recipe admits a sub-millimetre dimension (a toothpick, a wood shaving, kindling straws). Two things
make it more than a NIT. The overlap rule is correct only under a precondition that nothing checks. And the shipped
test pins the wrong behaviour as intended.

Fix (unverified): the catalogue refuses any admitted range whose lower bound gives a part at or under the minimum
thickness: rod diameter, rod length, slab length, width and thickness against §2.2's 3 mm, or at least against the
tolerance. Then `test_a_solid_thinner_…` stays as a statement about `overlaps` alone, and a catalogue test pins the
precondition. Correct the docstring's "Containment is overlap" either way.

### P2 SHOULD-FIX: a rod node's volume is undefined, and thickness × segment area counts a rod's volume twice

Location: `src/simcore/core/fuel_rows.py::build_rows` (the rod's `area` and node `thickness`), and its contract
`fire_solid.md` §1.1–§1.2.

A rod segment stores `area` = 2πr·ℓ, its outer surface. Its nodes store planar `thickness`, which sums to r (the depth
is the radius). §1.1 makes node densities "the one mass truth", and its inventory "a `bincount` over nodes". Neither
§1.1 nor §4.1 ("1D in depth per part") says how a node's volume is formed, and nothing anywhere says *cylindrical* or
*radial* (grep: none). If the inventory, or 6.1's conduction, takes volume = thickness × part area, a rod holds
Σ ρ·Δx·2πrℓ = 2πr²ℓρ, twice its true πr²ℓρ. Every rod's mass and heat capacity are then doubled. Shell volumes
π((r−a)² − (r−b)²)ℓ are right. The rows carry enough to compute them (radius, node order, thicknesses), so the stored
state is fine. The defect is a missing contract.

Trigger: plan item 7's Hypothesis mass conservation and §5.4's Δ(inventory) are 6.0b's own (a later PR of this step),
and 6.1's conduction follows. Fix (unverified): one sentence in §1.2 (a rod's node volumes are cylindrical shells, a
slab's thickness × area, and conduction in a rod is radial). This is design text, so it goes to the owner. The 6.0b PR
that lands the inventory then tests a rod's inventory against ρπr²ℓ.

### P3 NIT: the last node can be a sliver thousands of times thinner than the one before it

Location: `src/simcore/core/fuel_geometry.py::node_thicknesses_m`.

The last node is "the remainder", with no lower bound. Measured over every admitted µm depth:
- Stick fixture: at radius 15.776 mm the last node is 0.87 µm behind a 5.47 mm node (ratio 1.6×10⁻⁴). 140 of 18,001
  depths have a last node under 1% of the previous one.
- Board fixture: at 40.304 mm the last node is 64 nm behind a 13.6 mm node (ratio 4.7×10⁻⁶). 354 of 45,001 depths are
  under 1%.

§4.1's backward Euler stays stable and diagonally dominant, so nothing goes wrong numerically. But the node sits at the
back face or the axis, where the profile is least resolved, and it carries no heat capacity. I believe FDS rescales its
stretched cells to sum to the layer instead of leaving a remainder (not verified: the FDS reference install is in the
real repository, which I may not read). If so, §4.6's "FDS verification, in the configuration we implement" compares
against a different mesh. Node thickness is stored state, so this is cheapest to settle before 6.1 records anything.
Fix (unverified): fold a remainder under 1/stretch of the previous node into it (the count only drops, so the
catalogue's reach rule still holds), or rescale; state which in §1.2.

### P4 NIT: a rod's end faces are on no segment

Location: `src/simcore/core/fuel_rows.py::_segments`.

A rod's strips carry only the side, 2πr·ℓ. The two end discs (2πr²) belong to no segment, so they will exchange no
heat and never ignite. The slab's one-sided face is the contract's (§1.1). The rod's lost ends are not stated anywhere
(grep: none). At the fixture's admitted corner (length 0.05 m, radius 0.02 m) the ends are 2.51×10⁻³ m² against
6.28×10⁻³ m² of side: 40% of the side is missing, and 29% of the total. It belongs as a sentence in §1.2, or as a known
gap with that number, before 6.1 fits ignition times on short, thick sticks.

### P5 NIT: the 1 mm tolerance is two constants

Location: `src/simcore/core/fuel.py::OVERLAP_TOLERANCE_UM` and `src/simcore/core/scene_fuel.py::OVERLAP_TOLERANCE_UM`,
both 1000.

Fuel against fuel and fuel against primitives must use one tolerance, and `subcell_solids.md` §2.2 names it
`contact_tolerance_um` (a `limits.yaml` value at S1). Two literals can drift apart with no test failing. Fix: one
constant, imported by both (unverified).

### P6 NIT: the ambient cap isn't checked on a catalogue-backed build without fuel entries

Location: `src/simcore/core/scene.py::Scene._fuel_requests`.

The commit message says the cap is refused "on every catalogue-backed scene build". `_fuel_requests` returns `[]`
before `scene_fuel.requests` (which calls `check_ambient`) when the scene has no fuel. So `scene.build(..., catalogue=c,
fuel=d)` at `ambient_c` above T∞,max succeeds when `fuel:` is empty. The physics is harmless, because no fuel means no
reaction. `inputs.build`, the shipped path, checks the cap regardless. Fix the claim, or call `check_ambient` before
the early return.

## Not findings

- **Overlap maths.** Shrinking both solids by h and asking for a shared interior point is "the intersection holds an
  open ball of radius h", because erosion distributes over intersection and convex shapes erode face by face. It is
  well defined and symmetric. Box–box gives §4.2's per-axis rule. Box–cylinder (disc to closed rectangle, strict) and
  parallel cylinders are exact. For crossed cylinders, ga and gb are the infima over the open spans, the strict
  inequalities keep existence exact, and `_within_sum` is |d| < √a2 + √b2 rearranged correctly (the lhs < 0 branch,
  then squared). The independent oracle agreed in 400 of 400 cases at tolerance 2–6 µm.
- **Integers.** Every solid comes from Python `round()` (`coordinate_um`, `whole_micrometres`, `scene._um`). The
  store's read-back converts numpy values with `float()` first. So the squares (up to about 10³⁶ at the 1000 m bound)
  are arbitrary-precision ints, with no int64 overflow. The 1 nm allowance in `coordinate_um` and `whole_micrometres`
  sits far above float noise at 10⁹ µm (an ulp is about 10⁻⁷ µm).
- **µm consistency.** The box, the solid, the strips and the segment centres all come from the same whole µm. Segment
  centres are computed in half-µm, so they are exact. A rod's `solid_of` centre and radius are exact divisions
  (lo + hi = 2·origin). The extent check is in µm. Scene primitives round to the nearest µm (at most 0.5 µm against a
  1 mm tolerance).
- **Slab face normal:** the signed cross product is correct for all 24 axis pairs, matching the test table.
- **Strips:** ⌈L/ℓ⌉ by integer `divmod`, with the remainder last, as §1.2 says. The catalogue's segment bound uses
  the same ceiling.
- **Node count against the catalogue:** the build loop and `node_reach_m` add up the same float sequence (the next
  reach is `reach + node`, exactly), so an admitted depth never needs more than `max_nodes_per_part`. At an exact tie
  both sides agree.
- **Initial state:** nodes start at the scene's `ambient_c + ZERO_C_K` (293.15 K run), the grid's own ambient. Density
  is per unit volume (kg/m³): skeleton fraction × bulk density, plus the loadings at their written value or variant
  default. Both parts hold the full profile, and the ignited part has zero area, as §1.2 says.
- **No threshold on a cell mean:** every judgement is on authored geometry in µm. None reads a cell.
- **A closed-form or cross-grid test:** none is due, because no law is added. The store is grid-free by construction
  (`build_rows` takes no dx), and I measured identical tables at three spacings. A cheap pin of that (a scene built at
  0.2, 0.1 and 0.05 m gives bit-identical tables) would guard it when contact (PR (6)) brings dx in. I'm suggesting
  it, not requiring it.
- **The gaps' numbers.** "No file under `content/`, `data/` or `tests/fixtures/` has an air primitive": verified. Both
  strict red gates raise `Refused` for the reason they name. The axis gap's "400 to 600 more lines" is an estimate and
  can't be checked. The gap says so.
- **Forward note, not a finding:** fuel is judged against authored faces, but at 0.2 m the painted solid can reach up
  to dx/2 past an off-lattice face. A stick accepted 1 mm off an authored wall can therefore sit in a solid cell at
  0.2 m and in an air cell at 0.05 m. Nothing reads that in this PR. §3.2's contact (PR (6)) must read authored
  geometry, as §1.3 says, and never the cell under the segment.
