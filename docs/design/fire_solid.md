# Fire sub-steps 6.0–6.1: fuel objects, the solid and the cone tests (design, 2026-11-20, revised after review)

**Status:** O215–O220, O264, O265 amend it; reviewer-set statuses in `reviews/fire_solid/fold.md` (O208) and
`amendment.md`.

**Scope** (owner, "B plus C", `reviews/fire_model/fold.md`). The build spec for three pieces:
- **6.0a:** the data formats, their loaders and versions, and the field-registry entries;
- **6.0b:** fuel objects in their own store, contact coupling, insertion and the refusals;
- **6.1:** the 1D solid, verified against FDS and graded against cone data (R0 PMMA, R1 pine).

It follows `fire_model.md` v2 wherever it doesn't say otherwise. Flames, crib physics, radiation between objects,
acts and damage on objects, drawing objects and the NPC surface are out of scope (§7 names owners). A cone test
prescribes the heater and the flame's flux, so R0 and R1 need no flame object.

**Two references, kept apart:**
- **Verification:** our numerics against FDS 6.11.1 (NIST), on MaCFP's PMMA *gasification* inputs (§4.6).
- **Validation:** our physics against MaCFP's NIST gasification data and its multi-lab cone data (PMMA, white pine).

Tags: **V** primary source read, **S** secondhand, **M** memory (verify before it enters `data/`), **D** derived (our
scripts or FDS runs, under `_durable/fire_solid_review/scratch/`).

## 0. Landing order

1. **6.0a: built before step 6c's first golden** (`phase1/fire-data`): data files, loaders, catalogue, and the fuel
   tables reserved in the registry (§5.1).
2. **6.0b runs beside 5b's PR (3) (O264).** **6.1 follows 6.0b.**

## 1. Fuel objects (6.0b)

### 1.1 The store and its tables

The tables live in a new **`FuelStore`**, not `CellStore` (its member limit). A world-level window composes both stores:
one owner, and a rollback across both. Each table is copied on its **first write** in a window, not on entry, so a
`strike` copies no node table (DP FS-S5).

The tables are column-major numpy arrays, registered and sorted by integer key:

| Table | Key | Columns |
|---|---|---|
| `objects` | `object_id` u32 | `recipe_id` u16, `region_id` u16, `kind` u8 (`rod`, `slab`), geometry f64 per kind, `state` u8 (live, burnt out), `removed_kg` f64 |
| `segments` | (`object_id`, `seg`) | centre, normal, area; per part (unignited, ignited): area, `ignited`, node offset |
| `nodes` | (`object_id`, `seg`, part, node) | T f64 (K); per-component density f64 (kg/m³); thickness f64 (m) |
| `contact` | (cell, `object_id`, `seg`) | contact area f64 (m²); sorted COO, looked up by `searchsorted` |

- **The object-id counter** is persisted. At 2³² − 1 the next insertion is refused (`object_ids_exhausted`), never
  wrapped.
- **Geometry per kind** (owner, 2026-11-22): a `rod` is origin (its axis's start), unit axis, length and radius. A
  `slab` is origin, two unit edge axes, length, width and thickness; its segments lie on the face at origin +
  thickness·(length axis × width axis). `bed` (6.2) adds its own columns.
- **Geometry is immutable in 6.0–6.1.** Regression changes node thickness only, and node thickness never feeds
  `contact`.
- **Node densities are the one mass truth.** An inventory is a `bincount` over nodes in key order, never stored.
  `removed_kg` (mass gone as gas) is stored, for `removed_with_mass`.
- **Burnt-out rows stay,** counted against the limits; removal is 6.2's.
- **`contact` is derived** (`derivation_version`, F15). It is rebuilt on an insertion and on a `topology_version`
  change (a destroyed floor cell drops its rows).

### 1.2 Segments and nodes

- **A segment is a strip,** 0.02 m along a rod, or 0.02 m along a slab's length spanning its width, fixed in metres per
  recipe class, from the origin, the last the remainder: ⌈L/ℓ⌉ in whole micrometres (F13), as integers.
- **In 6.1 a segment flips whole at flash.** Its area and node profile move to the ignited part as a copy, so the
  front moves segment by segment. Partial transfer, with an enthalpy merge, is 6.2's (DP FS-S9). A zero-area part
  keeps its profile and is skipped; no flux is ever a mass rate over a vanishing area.
- **Nodes** are sized per recipe and allocated at insertion, so preheating is kept: the first √(α·1 s) (FDS's rule,
  V), α the least k/(ρc) of the recipe's components and loadings at T∞,max + δ, each next the stated stretch times
  the last. `max_nodes_per_part` of them reach the thickest admitted slab's thickness or rod's radius, or the
  catalogue refuses it (`node_count`).
- **Layout:** padded to the largest node count with decoupled identity rows, bit-identical to unpadded (D, DP probe
  f); the padded fraction is a work counter.

### 1.3 Representation, overlap, regions and limits

**Representation is `subcell_solids.md` §2.2's rule:** fuel recipes are objects at every spacing, and other
parts are objects or cells by their thinnest dimension in µm. Wood cells keep today's thermal and damage laws and no
fire law; a burning wall is out of Phase 1, a Known gap (D-S4).

**Overlap and contact are judged on present geometry in µm** (`subcell_solids.md` §4), never on cells:
- A fuel object may not overlap another fuel object, or any solid region's present geometry, by more than 1 mm,
  judged on its geometry, never its box: today's box footprint refusal (`imagination._within_world_rules`) judges cell
  regions only. Containers come with 6.2's bed.
- Overlap with any part is `space_taken`.
- An object partly outside the world is refused.

**Contact** between a segment face and a solid region's present face (`subcell_solids.md` §4.1; before S1, its authored
primitives) needs a separation ≤ 1 mm and an overlap over 1 mm along each face axis, in integer micrometres (F13; D,
DP FS-S2). `holds_fuel` uses the same metric threshold. It has no 6.0–6.1 consumer, so it is built with its first (6.2);
6.1b's `kindle` uses geometry.

**Regions.** In 6.0–6.1 each fuel object names a new region (a scene's `region:` must not exist yet; a spec's `name`, as
today), its row `solid` on both routes, its footprint the object's box in µm. Mixed regions come with
`subcell_solids.md` S1 (its §4.3).

**World limits** (`data/world/limits.yaml`; structure's in `subcell_solids.md` §3.1) are checked before allocation by
scene build and `judge`:

| Limit | Value | Basis |
|---|---|---|
| Nodes, padded | 4.8×10⁵ | a 25 ms solid budget per 0.5 s step at 47–52 ns per Arrhenius node (D, DP FS-S6, load 2.2–2.6) |
| Segments | 2×10⁴ | nodes ÷ (12 nodes × 2 parts) |
| Fuel surface | 200 m² | 2×10⁴ strips of 0.02 × 0.5 m |
| Objects | 2,000 | `[engineering]` |
| Contact rows | per object, what it would need at 0.05 m | its geometry |

- **The contact bound is one number at every tier,** so a limit can't refuse at one spacing what it admits at another
  (Wire S10).
- **The values are provisional** until 6.1 measures the solid under B5. `imagination.Budget` keeps per-spec limits.

### 1.4 Insertion and `imagine` within the tick

**An accepted object lands at the end of its batch** (O216), as an imagined object's cells do: a Topology request
(`sim_core.md` §5.1: one record's apply, or construction), inside the tick's one window.
- **Every check** (overlap, limits, contact bound, region id) runs against the tables plus the batch's earlier
  accepted requests. A second same-tick `imagine` is its own batch, judged against the first's rows.
- **The id is minted at acceptance** from the counter, which is in the window's rollback. A refusal consumes no id.
- **Rows append in id order.** Ids only grow, so the tables stay sorted. Nothing is held between batches.
- **Scene build** inserts inside its construction window: a refusal on the third `fuel:` entry leaves the tables
  unchanged.

## 2. Occupancy, regions and the consumers

**Acts and readings stay on cells until `subcell_solids.md` S3** (its §2.3). An act (but 6.1b's `kindle`,
`torch_pilot.md` §3) or a reading on an **object-only region**, one with no cells and an object row in any state, is
refused, `object_only_region` (O215): an act at stage 2, a reading as `Frame`'s one exception type. `region_parts` gives
it nothing; 6.0b builds all three. `Frame.object_only` (on `Observation`) names them, derived from `objects.region_id`
at publication, undigested, not a perceivable; a gone region has no rows and stays `region_gone`. `temperature_*` and
the rest of `frames.QUANTITIES` keep their cell-only meaning, pinned by a test. An object quantity, when needed, gets a
new name (F1) as a lab instrument under `tests/`, never in `QUANTITIES` or on an NPC builder (`boundaries.md` §4.4).

Each consumer that asks "is something here", read at 396ae10:

| Consumer | Today | 6.0–6.1 |
|---|---|---|
| `grid.Region.solid` | set once: at `paint` (`solid=mid != AIR_ID`), or `True` when imagined | unchanged |
| `applier._check_region` | refuses unknown, `not solid` ("is air"), `not cells.any()` ("is gone") | an object-only region: `object_only_region` (O215); S3 widens it (`subcell_solids.md` §4.3) |
| `applier._on_region` | strike-point ownership from footprints and others' `solid`; refuses nothing | 6.0b states how a fuel box takes part (W2-1) |
| `Deposit` | `frac * grid.solid`, falling back to air (Known gap) | unchanged; guarded (§3.1) |
| `bridge.region_parts`, `StructureModulator` | `frame.is_solid`; an instrument per `QUANTITIES` entry; `strike`, `ignite`, `extinguish` | no instruments or modulators for an object-only region; affordances pinned |
| `frames.Frame.reading` | cell reductions; `region_integrity` is 0.0 with no solid cells | refuses an object-only region (`object_only_region`), never 0.0 |
| `Frame.is_solid`, `Observation.is_solid`, `CellFrame.solid` | cells | unchanged |
| `damage.strike.loss`, `reductions.region_integrity`, `reductions.region_breached`, `damage.thermal` | `grid.solid` | unchanged; objects take no damage (6.2) |
| `topology.Destroy` | solid cells become air | its batch bumps `topology_version`, rebuilding `contact` |
| `scene._check_no_solid_overlaps`, `imagination._within_world_rules`, `_voxelize` | boxes, footprints, cells | plus §1.3's metric rules |
| `encoding.snapshot` | `* frame.solid` masks | unchanged; no objects on the wire (§5.6) |
| The digest (today's helper hashes `region.solid`) | cells, regions, sources, clock | plus `FuelStore`, a named break (O219) |
| `kindle`'s target | none | 6.1b, `torch_pilot.md` §3 |

## 3. Coupling between objects and the grid

### 3.1 The ambient rule, for Phase 1

**Every exposed object surface loses h_c(T_s − T∞) + εσ(T_s⁴ − T∞⁴) to the ambient reservoir:** tile 6a (§1.2,
§5.2) on object surfaces, booked as tile §5.4's `open_air_loss`. Nothing an object loses enters an air cell.
- **Why:** Phase 1 air has no advection, so heat put into it pools by an amount set by dx (as `Deposit`'s refusal).
  For a cone sample the rule is literally true.
- **It is permanent for Phase 1,** a Known gap rather than a `TEMPORARY` marker, recorded in `docs/known_gaps/`
  in 6.0b's commit with its costs:
  - hot gas never preheats fuel: an object at 200 °C inside 200 °C cells still loses about 4.5 kW/m² (Physics §4);
  - a fire-heated wall radiates nothing to an object;
  - an object boxed in by solid cells still loses to the outside.
- **The plume** leaves the open-topped alley (tile §1.2); preheating by hot gas would be 6.2's law.
- **The guard:** a test sums each law's power into `material == AIR_ID` cells and requires zero, except
  `Deposit`'s fallback, whose Known gap has its strict red gate
  (`tests/test_cross_tier.py::test_a_fire_that_has_burned_its_fuel_stops_heating`). Sending an object's loss to its
  cells turns it red.

### 3.2 Contact conduction through a skin sized in metres

A segment touching a solid cell (a slab on the floor) exchanges heat with that face's **skin**, not the cell mean.
- **Why:** the cell mean's resistance (dx/2)/k gives 17·ΔT W/m² at 0.2 m and 68·ΔT at 0.05 m against the
  closed form's 44·ΔT at 600 s, for `core.yaml`'s concrete (Physics S9).
- **The skin** is world_model §3's: a 1D profile into the face, held in world_model §8's face table, at least 3√(α·t_h)
  deep, α the face's diffusivity and t_h = 1,500 s (§4.6's longest run): 104 mm for that concrete (O217). It is
  the overlapped cells' sub-cell profile: each cell's field is the volume integral of the skin and its part below, and
  every other writer of those cells' energy (heat's lateral conduction, deposits, damage) updates the profile, not the
  mean alone. 6.0b builds skins on contact faces only. Skins and 6a on every structural face are the 6.2 rung's, in
  Phase 2 (A-S2, D-S3).
- **The scheme:** one implicit solve per **contact cluster**, the connected set of objects and skins joined by `contact`
  rows, assembled in key order, so each side gains exactly what the other loses (O218). Frozen-side Robin solves don't
  conserve, and a handed flux overshoots a thin first node (D, DP FS-S12). Fuel contact writes no exchange field (§5.4's
  `contact_to_cells` books it). A cluster isn't tridiagonal; its solver and cost at the limits are measured at 6.0b
  (§6's counters).
- **Frequency:** the solid and contact run once per 0.5 s physics step, as a law in 5a's list before heat. §6 checks
  it on the floor scene, where something couples.

**dx enters 6.0–6.1 only** through contact rows, the skin's far boundary and the straddle test; the cone tests are
grid-free unit tests (Executor S11).

## 4. The solid (6.1)

### 4.1 Conduction and absorption

- **Conduction:** 1D in depth per part, backward Euler in delta form, one linearisation of εσT⁴ at the front, and a
  hand-written Thomas solve with no BLAS. It is strictly diagonally dominant, so needs no conditioning bound
  (Wire N-N1). k(T) and c(T) are RAMPs where a set has them; the PMMA sets here have
  constant k and c, and only their Kaowool backing has RAMPs (V).
- **In-depth absorption is implemented.** MaCFP's black PMMA sets absorb in depth (`ABSORPTION_COEFFICIENT` 2,620
  m⁻¹ NIST-StMU-FSRI, 3,421 Aalto; V). Surface absorption would put FDS's peak error (−6.2%, +42 s;
  Executor B2) into q''_fl. We implement FDS's in-depth model as its Technical Reference
  Guide defines it (two-flux, M; read V before coding). It adds one source term per node, and κ → ∞ recovers surface
  absorption, which pine's opaque sets use.
- **Back face:** per dataset. The gasification inputs' Kaowool and aluminium are that apparatus's backing. Cone
  backings differ by lab: 25.4 mm Kaowool (NIST), 13 mm Superwool (DBI), vermiculite and a frame (UQ) (V).

### 4.2 Kinetics: published Arrhenius with a cited floor

- **One rate law,** FDS's n-step Arrhenius, r = A·(ρ_s/ρ_s0)^n·ρ_s0·e^(−E/RT). The threshold law (a) is dropped:
  published kinetics (§4.5) give it no source for T_p and L_g.
- **The validity floor** (O197): T_valid ≥ T∞,max + δ, the chemistry file's cited ambient cap and margin (O179 R1;
  6.0b refuses a warmer scene); below it a reaction does not proceed, and §4.6's runs measure its distance from FDS.
  `validity_floor.md` owns the floor.
- **The frozen-T update is exact for any n:** ρ_new = ρ·exp(log1p(x)/(1−n)), x = −(1−n)kΔt·ρ^(n−1), ρ·e^(−kΔt) at n = 1;
  exactly 0 at ρ = 0 or x ≤ −1, past the depletion time ρ^(1−n)/((1−n)k). The heat sink comes from the mass consumed.
- **Residue:** char at yield χ, or the set's inert fraction (NIST-StMU-FSRI's `PMMA3`, 0.01; V). Char oxidation is
  off, so windows end before it matters.

### 4.3 Regression and the time step

- **Regression:** a non-charring node's thickness scales with Σ(ρ_i/ρ_i,virgin). Below 1% of its initial thickness, the
  surface node's mass and enthalpy move, as exact sums, into the next node, which becomes the surface. Without it a
  fixed mesh pulses (Physics S8); the FDS runs go to burnout, so they exercise it.
- **The step:** once per 0.5 s physics step (T3), independent of dx and heat's substeps. Our scheme is first order (D,
  Physics §0), so §6 runs dt, dt/2 and dt/4. If 0.5 s misses, the pre-registered fallback is a fixed substep count in
  seconds, reported to the owner; the tolerance is never widened.

### 4.4 Ignition, the flame's flux and extinction, in a cone

- **Pilot:** the cone's spark, present by definition (shipped: `torch_pilot.md` §5). It adds no
  energy, so it has no ledger line (Physics N3).
- **Flash:** a segment's unignited part attaches a flame when its per-m² mass flux reaches m''_flash.
- **While flaming,** the part gets a prescribed flame flux q''_fl from the solid law (TP2), as a gauge would read it,
  absorbed in depth with the heater's κ (O220), and its convective loss is off: the flame sits on that surface (Physics
  S4). Re-radiation stays.
- **Extinction:** when the flaming part's mass flux falls below m''_ext.
- **Hysteresis:** the loader refuses m''_ext ≥ m''_flash. That is a pre-registered model choice (a flame, once attached,
  holds below the flux that lit it; M). Pine's data agree: flash ≥ 1.5–1.8 g/m²s (24 kW/m² ÷ ΔH_c,eff), flame-out
  0.8–1.3 (below).
- **No toggling.** After flash, q''_fl raises m'', so a new flame starts above m''_ext, and a reflash must climb the
  whole band. R0 and R1 count flashes per part and require at most one.
- **The exposing test** (§6): class and t_ig agree at dt and dt/2; it is proven by setting m''_ext above m''_flash.

**m''_ext comes from pine's own data,** not V7 1's 2.7–8.3 g/m²s CLT step-down band. At 25 kW/m², MaCFP-4's flames
persist to about 1 g/m²s (D, Executor S1):

| 25 kW/m², parallel | FSRI R1 | FSRI R2 | FSRI R3 | IMT R1 | IMT R2 |
|---|---|---|---|---|---|
| Recorded flame-out (s) | 2,280 | 2,132 | 2,050 | 2,301 | 2,178 |
| m'' there (g/m²s) | 0.93 | 1.17 | 0.78 | 1.33 | 1.17 |

- **25 kW/m² is graded, so these come second.** m''_ext is first measured the same way from the fit fluxes' recorded
  flame-outs (30, 60 kW/m²). The 25 kW/m² values check that it is one property of the species.
- **If the fit-flux tests record no flame-out,** the 25 kW/m² median (1.17) is used, and the result names that leak.
- **PMMA's window ends at its peak** (§4.5), so nothing sees m''_ext. It is held out of the fit and unset; the runs
  assert m'' never falls after flash inside the window.

### 4.5 Fitting, held out

**Fixed, not fitted:** kinetics, ΔH_r, k, c, ε and κ, from one MaCFP set calibrated without cone data.
- **PMMA:** NIST-StMU (TGA, DSC, MCC and literature; V, `MaCFP_PMMA_NIST-StMU.json`).
- **Pine:** one of `Wood/Material_Properties/`'s 12 sets (V), named before the fit. A cone-calibrated set
  disqualifies itself. If none qualifies, pine's kinetics join the free list; then the count rule must still hold, or
  R1 goes to the owner.

**Free:** PMMA q''_fl and m''_flash; pine q''_fl, m''_flash, k_c and char ε.
- **m''_flash** ranges from 24 kW/m² ÷ ΔH_c,eff (lower, flaming wouldn't register) to 2.5 g/m²s (M).
- **q''_fl is one fitted constant per material, flagged as fitted in every result.** Its 15–30 kW/m² range is L1 §6's
  recommendation; its only verified data are McKinnon's *cardboard*, 17.2 kW/m² at 20 and 29.9 at 60 (V via L1
  §2.3). It rises with the heater, so a constant may fail across fluxes, which PMMA's reverse fit tests.

| Material | Fitted on | Graded on (held out) | Graded features |
|---|---|---|---|
| Black PMMA, MaCFP-2 | 25 kW/m² | 50, 65; then the reverse (fit 65, grade 25). Both must pass | t_ig, peak m'', its time, mass lost at the data's peak time |
| White pine, MaCFP-4, parallel | 30, 60 (Aalto, FZJ) | 25, 50, 75 (FSRI) | t_ig, first-peak m'', plateau m'' |

- **More features than parameters:** PMMA 4 at its fit flux against 2, pine 6 against 4. A fit that breaks this
  doesn't run.
- **t_ig is MaCFP's: the first time Q'' reaches 24 kW/m²** (V: `Scripts/MaCFP-4/Cone_analysis.py`,
  `df[df['HRR (kW/m2)'] >= 24].index[0]`). The model's Q'' is m''·ΔH_c,eff over the flaming area per sample area,
  with ΔH_c,eff from the fit fluxes only. The time to sustained flaming is a second, ungraded number.
- **Windows:** pine from 0 until the data's MLR first falls below 2.7 g/m²s (1,727–2,050 s at 25; D), after which
  char oxidation carries the HRR; pine is graded on MLR. PMMA from 0 to the data's peak time.
- **Sustain is gated with a margin:** min m'' over the window ≥ 1.1·m''_ext.
- **Back-face features** (PMMA's rise, pine's second peak) are graded per lab with its backing, or reported
  ungraded; never against an envelope mixing backings (Physics S6).
- **The fitter is pre-registered:** objective, bounds and several seeds, with the held-out spread reported. It never
  sees a graded flux, and nothing graded sets a bound but §4.4's named fallback. A fit at a range's edge is a
  flagged pass that goes to the owner.
- **The heater removed** has no MaCFP-4 data: a prediction, not graded.
- **Lab and flux are confounded:** held-out pine fluxes are FSRI's alone; PMMA at 50 kW/m² has two labs (DBI_Lund,
  ULSTER; V). Results are per lab.
- **First, flame-free:** the solid is validated against MaCFP's NIST gasification data (`PMMA/Validation_Data`, 25
  and 50 kW/m²; V), so its errors can't hide in q''_fl.

### 4.6 FDS verification, in the configuration we implement

- **The cases:** MaCFP's NIST-StMU-FSRI inputs are anaerobic gasification (`SOLID_PHASE_ONLY=T`, h = 13 W/m²K,
  constant flux) at 25 and 50 kW/m²; no input has a flame, and none is at 65 (V, Executor B1). We run them as
  shipped, with in-depth absorption on both sides. 65 kW/m² isn't verified; the flame path is §6's superposition row.
- **Same layout:** the inputs set `STRETCH_FACTOR=1`, and so does our solver here (D, Executor S9).
- **At 25 kW/m², `T_END` = 1,500 s:** the shipped 800 s ends before the peak, at about 890 s (D).
- **Tolerance from FDS's own spread,** about twice it, set before our solver runs. Each pair is the inputs' cells
  against `CELL_SIZE_FACTOR=0.5` (D, `scratch/fold/`):

| Feature | Spread at 25 | Spread at 50 | Tolerance |
|---|---|---|---|
| Peak m'' | 10.03 → 9.92 g/m²s (1.1%) | 31.99 → 31.71 (0.9%) | 2.5% |
| Time to m'' ≥ 1, ≥ 2.7 g/m²s | 1.5 s, 1.5 s | 0.5 s, 1.0 s | 3 s |
| Time to half the peak | 352.5 → 354.0 s | 126.0 → 126.0 s | 3 s |
| Surface T at 300 s | 348.0 → 351.1 °C | 398.2 → 404.1 °C | 12 K |
| Mass lost at 300 s | 1.2% | 1.3% | 2.5% |
| Peak time | not graded: within 1% of peak over 797–984 s | 346.0 → 349.5 s | 8 s |

- **dt:** FDS runs at the inputs' 0.01 s, ours at a converged step; the shipped 0.5 s meets the same tolerance
  against that run.

## 5. Formats

### 5.1 Data files and loaders (6.0a)

Built in 6.0a (O125). Loaders are in `adapters/loaders.py`; each format starts at `version: 0`.

| File | Format | Loader | Holds |
|---|---|---|---|
| `data/materials/core.yaml` | v0, unchanged | `load_materials` | today's fields, u8 ids stable; no provenance |
| `data/materials/chemistry.yaml` | v2 (`validity_floor.md` §4) | `load_chemistry` | components by name (u16 ids) with composition, thermal properties and RAMPs; species; Arrhenius reactions (heat per kg reactant, positive endothermic); transitions; the ambient cap and margin (§4.2); retired ids by name, recipes' too. Shipped empty until cited |
| recipe files, one per recipe | v0 | `load_recipes` | name, u16 `id`, representation, component fractions, void fraction, bulk density, loadings, per admitted kind its geometry ranges, segment class, node rule, `variants:` |
| `data/world/limits.yaml` | v0 | `load_world_limits` | §1.3's limits and the 2 mm slab floor |

- **Provenance:** densities, kinetics, floors, heats, yields, void and bulk density each need a closed record
  (`primary`, `secondhand`, `derived`, `engineering`); a remembered value can't enter, and neither can an uncited
  composition.
- **Closure** (fire_model §9.1): each component and species is a formula (CIAAW 2024 weights), mass fractions, or
  `solved`, fixed by the move (a reaction, or a transition at yield 1) that knows it best, error carried down chains;
  each element closes within 3×10⁻¹², a solve coarser than 5×10⁻⁶ refused. Heats close as enthalpies at each move's
  temperature (a reaction's `heat_reference_k`, a transition's `t_k`), Σy·h_p(T) − h_r(T) = ΔH, h(T) carrying ∫c dT
  (Kirchhoff; species carry c; O190), each move within 0.05 K times the least c any component has at T∞,max + δ, an
  m-move cycle within m times that; with a cycle, κ·10⁻¹²·‖b‖₂ (heats less ∫c dT) within it too. A cited cycle needs one
  `derived` heat. No heats of formation.
- **`FuelCatalogue`** (`core/fuel_catalogue.py`), all or nothing, gate row, refuses each with a test:
  `dangling_reference`; `name_in_two_namespaces` (materials, components, species, recipes; Wire N-S6);
  `duplicate_id`; `variant_bounds` (min > max, default outside, two variants on one loading, a written loading off its
  default; recipe-level); `range_exceeds_limits` (each kind's largest object, slabs ≤ 2 mm); `joint_loading` at every
  corner (loadings past the void, bulk density within a derived tolerance); retention caps (a skeleton that can
  become liquid; loadings as their least dense liquid); `node_count` (§1.2).
- **Recipes load in sorted file name order,** ids from the files. Game recipes arrive with step 8's `content/`; engine
  tests use synthetic fixtures under `tests/fixtures/fire/`.
- **The shipped-data test** keys readers by file; an unowned file stays an error.
- **The log header** records these files as boundaries §6.3 says (Wire S7).

### 5.2 Scene and spec (6.0b)

- **Scene:** `SCENE` is v1 since step 3b part (b), without `bed:`, which tile §1.3 dropped with the acceptance.
- **`fuel:` entries** enter the scene version after the one on `main` when 6.0b lands: a recipe by name, an admitted
  `kind` (`rod` with a finite non-zero axis, or `slab`), metric geometry, a new region. Scenes are repo-only, so the
  older version gets a bump and a refusal test, not a migration (`schema.py`).
- **Spec v1:** `name`, recipe, admitted kind, geometry in range and closed variant keys; out of range is refused, never
  clamped; checked against `Budget` and the remaining limits with the batch's earlier requests counted. One tagged
  format with structural parts; today's unversioned form is v0, migrated (`subcell_solids.md` §11.2).
- **The caller** is step 5's `imagine` intent, reached in Phase 1 only through logged intents and tests (T16): a thin
  caller (A-S6, D-S11).

### 5.3 Refusal codes

In `generated/refusals.md`'s enum, each tested at its gate:
- **Spec and scene:** `unknown_recipe`, `kind_not_admitted`, `bad_axis`, `unknown_variant`, `variant_out_of_range`,
  `joint_loading`, and the existing `out_of_range`, `space_taken`, `outside_extent`, `name_taken`, `over_budget`; shared
  with `subcell_solids.md` §11.3.
- **Limits:** `world_limit_objects`, `_segments`, `_nodes`, `_area`, `_contact`; `object_ids_exhausted`,
  `region_ids_exhausted`.
- **Loaders:** 3b's `bad_version` per file, and §5.1's catalogue codes.
- **Acts and readings:** `object_only_region` (§2, O215).

### 5.4 Digest and ledger

- **Digested:** every `FuelStore` table but `contact` (derived), with the counter and the skins' nodes (§3.2). The
  members change every tick's digest, empty or not: a break 6.0b names (O219).
- **Reductions** over objects or nodes are `bincount` or fixed-order sums over the full table in key order, never
  `np.sum` over a gathered subset (DP-S2: 56 of 200 mismatches).
- **Ledger,** in tile §5.4's equation:
  - storage: Δ(nodes) sensible, Δ(inventory) at reference enthalpies; contact skins are in Δ(cells) (O217);
  - input: `incident_absorbed`, supplied by the cone harness and the torch, its test ledger naming the heater and
    the prescribed flame;
  - output: `open_air_loss`, `contact_to_cells`, `pyrolysate_out` (gas products at their temperature),
    `removed_with_mass`.

  `combustion`, `plume_convective` and `flame_radiative` stay 6.2's.

### 5.5 Save requirements, handed to step 9's save v0

6.0–6.1 builds no save. Step 9 takes:
- a version, a loader (decoding in loaders, construction in the core), a gate row, a round trip and a golden;
- every `FuelStore` table but `contact`, plus the counter, the skins' nodes (§3.2) and pilots (`torch_pilot.md` §2);
  `contact` rebuilt on load, never read;
- name maps for `recipe_id` and `region_id`, remapped by name;
- offsets monotone, in bounds and matching the segments' parts; per-part node counts equal to the recipe's node rule
  for the saved geometry; thicknesses positive and summing; part areas summing; the counter above the largest id;
- **conservation, never "sums to the recipe's mass":** the initial mass, recomputed from geometry, recipe and
  variants, equals Σ(node mass) + `removed_kg` within 10⁻⁹ relative `[engineering]`, which 6.1 measures and
  tightens;
- a changed node rule: the saved layout is the truth; refuse or migrate, never re-derive silently.

Until then, §6 tests that **the digest after a rebuild from the tables equals the running digest.**

### 5.6 The fuel view, for the client

Step 7, after 6.0b, builds it with the encoder.
- **It holds** each object's geometry and `state`, and per segment in f64, by `bincount` (§5.4): the
  radiance-equivalent surface temperature (Σ a_p T_p⁴ / Σ a_p)^¼ over parts with area; the ignited share of the area;
  Σ_p a_p·h_p ÷ (area × initial thickness); residue mass ÷ remaining solid mass, else 0.
- **Site, cadence:** a read-only `FuelFrame` on the published `Frame`, computed on the encoder's request and cached on
  `fuel_version`, bumped on change.
- **Leak rule:** presentation only: not on `Observation`, not a perceivable field, unread by `adapters.sem`.
- **Wire form:** `client_objects.md` §3.

## 6. Tests

| Test | What it proves | How it fails |
|---|---|---|
| Thick and thin t_ig closed forms (losses off); the erfc profile at 60 s | conduction, node sizing | a wrong ρc or node rule |
| Inert slab, κ finite, then κ → ∞ against surface absorption | in-depth absorption | a misplaced source |
| Delta-form equilibrium, 200 steps at T∞ below every T_valid | no drift | the full form drifted 200 of 200 (DP-S1) |
| Rates exactly zero below T_valid; n = 0 and 0.5 nodes deplete to exactly 0 and stay there two steps on; n = 1 and 1 ± 10⁻¹² | floor, positivity, order 1 | the naive form's 155 kg/m³ or NaN; a division by zero |
| dt, dt/2, dt/4 on t_ig and peak m'' | the shipped step | error past §4.6's tolerance |
| Nodes halved, on R0's and R1's classes and times, within a bar derived before the run | node independence, regression | a node-scale threshold, pulsing |
| FDS verification (§4.6) | numerics against a reference | outside tolerance |
| NIST gasification validation | the solid without q''_fl | yes |
| **Flash at 0.5 s and 0.25 s steps:** same class, t_ig within max(0.5 s, 3%), ≤ 1 flash per part | no step-period toggling | proven with m''_ext > m''_flash |
| R0 and R1 held-out grading | physics against data | yes |
| **Non-uniform heater:** a 0.3 m slab under a 25 → 50 kW/m² heater along the strips' length, averaged exactly per segment; segments halved; times to 25, 50, 75% ignited area within a bar from segment quantisation | segment independence with a moving front | indexing, area transfer; centre sampling only on the profile 6.1 picks for it |
| **Flame path:** inert, losses off, constant k and c, the flux stepped by q''_fl at t_flash, against the Beer–Lambert closed form superposed and shifted | q''_fl's site | a surface deposit (convection: 6.1's energy check) |
| Straddle: a slab across a cell boundary at dx/3 and 2dx/3, at 0.2, 0.1, 0.05 m, on concrete | contact area equal to 10⁻¹² relative; floor heat at 600 s within 5% of 0.05 m | cell-centred rows, slivers, a cell-mean law |
| Contact closed form, slab at fixed T on a concrete block, each dx | k·ΔT/√(παt) at 600 and 1,500 s, and the cells' means under it against the erfc profile's cell averages, within bars from the scheme's error | a cell-mean law, a short skin, a skin outside its cells (NF-D1) |
| **Coupling frequency:** a slab on the floor heated through contact, per 0.5 s step against fixed 0.05 s substeps | slab and floor-face T at 600 s within 1 K; floor gain = slab loss and > 10% of the slab's heat | deleting coupling fails the second clause |
| No law heats air cells | the ambient rule | an object's loss sent to cells |
| No fuel → every pre-6.0b member's digest unchanged | identity; O219's break is the new members' alone | a fuel-free run moved |
| **Rebuild digest = running digest,** every step of a 0.1 m floor scene with a mid-run `imagine` and a burnout | the tables are the whole state | a missing column or counter |
| Hypothesis: Σ node mass + `removed_kg` = initial; incremental `contact` = full rebuild | one mass truth; derived rows | yes |
| Two same-tick `imagine`s, overlapping or jointly over a limit; a scene failing at its third entry | batch checks; all or nothing | yes |
| Every §5.3 code at its gate | the trust boundary | yes |
| `QUANTITIES` and affordances exactly today's; each act and reading on an object-only region refused | the instrument pin; O215 | proven by adding a quantity |
| Work counters at the world limits: node-steps (real, padded), `exp` calls, contact rows, skin nodes, cluster sizes, topology events, bytes copied per window; B5 `process_time` second | cost | any increase |
| Offset and subset (D1-S9), CI matrix, 1 and N threads | position independence | `exp` tails on x86-64 |

## 7. Owners

This review's findings are in `reviews/fire_solid/fold.md`. Every delta-round-1 id (`reviews/fire_model/`):

| Owner | Findings |
|---|---|
| This design | P2-B1, D-B1, NB1 (§3.1); NS1, P2-B2 (§4.4); N-B1, N-B2 (§1.3, §1.4); NS2, WT-B1, N-S1 (§2); N-S4, D-S1 (§0, §5.1); N-S5, N-S6, N-N4, D-S11 (§5.1, §5.2); N-S3, D-N1 (§5.6); N-S7, D1-S4 (§1.1, §5.5); N-N1 (§4.1); P2-S3, D1-S9, NS6, NN6 (§6); P2-S2 (§3.2); NN4 (§4.5); D-S4 (§1.3); D-S6 (§1.1, below); D-N5 (§0); P2-N1 (§4.4, the cone's spark) |
| The 6.2 design | D1-B1, D1-B2, D1-S1, D1-S3, D1-S5–S8, D1-N1–N3, D-S10, P2-S1, P2-S4, P2-S5, P2-S7, P2-N2, P2-N3, NB2, NS3–NS5, NS7, NN1–NN3, N-N3, D-S8, D-S9 (with the owner), A-S4 (round 1); D1-S2 (6.1 runs awake); P2-S6 (also §3.1's Known gap); D-S3 (every structural face) |
| `kindle`'s pilot, [`torch_pilot.md`](torch_pilot.md) | A-S2, NS8, D-S5 (red gates, `TEMPORARY` ceilings); N-S2, N-N2, NN5; D-S2 (§9) |
| fire_model's next revision, before the 6.2 design | D-N2, D-N3 (`douse` lands with 6.2's acts), D-N4, NN7 |
| The client design pass, before step 8 (`client_objects.md`) | D-B2 |
| A note to the step 5 plan, before vocabulary v1 | D-S7, WT-S5 |

**The NPC fire note** owns Bio delta-1 S2, S7, N3, NB1, NB2, NS1–NS5 and NN1–NN4. **Trigger:** ruled before S3
(`subcell_solids.md` §9) and before any MP-* draft enters `docs/maxim_upstream/`. None of its items shapes an act in
vocabulary v1 (checked item by item, on the owner's "check the fire note first", 2026-12-18). The note decides the SEM
read path for segment temperature; fire_model §2.2's "SEM … read" is corrected in fire_model's next revision.

**Placement** (boundaries §2.2's layers; today's modules):

| Code | Layer | Module |
|---|---|---|
| Recipe, component, reaction and limit types; `FuelCatalogue` | 1 | `core/chemistry.py`, recipes and `FuelCatalogue` in `core/fuel_catalogue.py`; `WorldLimits` in `core/limits.py` |
| Rod and slab geometry; metric overlap and contact tests | 2 | `core/fuel_geometry.py` |
| `FuelStore`, tables, window | 3 | `core/fuel.py` |
| The solid: conduction, absorption, kinetics, regression, flash, q''_fl, extinction | 4 | `core/solid.py` |
| Contact rows, skins, exchange | 4 | `core/coupling.py` |
| Scene `fuel:`; spec v1 | 5a | `core/scene.py`, `core/imagination.py` |
| Insertion, the composed window | 6 | `core/applier.py`, `core/world.py` |
| The fuel view, `FuelFrame` | 6 | `core/frames.py` |
| Loaders | 7a | `adapters/loaders.py` |
| The cone harness (heater, spark) and its test ledger | — | `tests/fire/` |

The core keeps its banned imports: no IO, no clock.

## 8. What 6.0–6.1 doesn't show

Whether fire spreads or sustains in a crib: 6.2's question, from what R0 and R1 measure. A lone slab flaming out
without the heater is expected.
