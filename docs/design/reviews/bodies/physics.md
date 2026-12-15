# Round 1, Physics and resolution lens: `docs/design/bodies.md` (step 5b)

Reader: one independent agent, Physics and resolution lens (`docs/code_review.md`). Read: the draft as the index tree
`e87537639327b9aa76667bcf4e1d69b44b520fe1` against main `91120b1` (`bodies.md` and the in-place edits to
`tile_and_client.md`, `sem_stimuli.md`, `fire_model.md`, `checklists.md`, `roadmap.md`), the brief
(`docs/plans/next_steps/5b_bodies_design.md`), `world_model.md` §1.1, `subcell_solids.md` §2, `sem_stimuli.md`
§2.2–§3.1, `tile_and_client.md` §2.1–§2.3 and §6, and O171 read-only from `phase3/affordance-lifecycle`. Only the
arithmetic shown was run (Python). No proposed fix is verified.

Counts: 2 BLOCKER, 10 SHOULD-FIX, 5 NIT.

## BLOCKER

### P-B1. The core node's only closed form is a steady state, which no error in capacity, time step or cadence can move

`bodies.md::§11 Bars, by kind` (Verification) and `checklists.md::Step 5b` ("The core node": "closed form: the
two-node steady state (core and skin) for a fixed ambient").

**Defect.** The core node is new transient physics: a 245 kJ/K store driven by a metabolic source and coupled to the
skin. The brief's input 5 asks the design to settle "body radiation's closed forms and the core node"; the design
restates the checklist's steady-state bar and adds nothing. A steady state of C_c·dT_c/dt = M − K(T_c − T_s),
C_s·dT_s/dt = K(T_c − T_s) − G(T_s − T_a) is T_s = T_a + M/G, T_c = T_s + M/K: neither capacity nor the time step
appears in it. CLAUDE.md requires a closed-form test "through `simcore.verify` with space and time refined apart";
the design names no time-refinement path for a body law (the tick is fixed at 0.1 s, T3) and no transient closed
form, though the linear two-node system has one (a sum of two exponentials for a fixed ambient and fixed effectors).

**Failure scenarios.** (a) The need law runs at cadence N but integrates with dt = one tick instead of N ticks: the
core warms N× too slowly, reaches the same steady state, and the bar passes. (b) A data typo sets the heat store to
24.5 kJ/K: the core moves 10× too fast beside the fire (`tile_and_client.md` §2.1's 9.3 kW gives 2.3 K/min at 245 kJ/K,
23 K/min at 24.5), and the bar passes. Both are a test that cannot fail on the defect it exists for (CLAUDE.md, "A
test that cannot fail is a BLOCKER").

**Cost of the steady state itself.** With G ≈ (h + h_r)·A: h_r = εσ(T_b⁴ − T_a⁴)/(T_b − T_a) = 0.95·5.67e-8·
(310.15⁴ − 288.15⁴)/22 = 5.78 W/m²K, so G ≈ (10 + 5.78)·1.9 = 30.0 W/K, and τ ≥ 245,000/30.0 = 8,170 s (2.3 h; the
series perfusion conductance only lengthens it). Reaching steady state to 1% takes about 4.6τ ≈ 37,600 s =
376,000 ticks, about 6 minutes at §8.3's "about 1 ms per tick". So the bar is either a slow test or one that starts
at the analytic steady state and checks only that nothing moves.

Fix direction (unverified): a transient closed form of the discrete two-node (or core-plus-columns) system, its bar
derived from the integrator's error at the step, with the law's step refined apart from the 0.1 s tick through
`simcore.verify`.

### P-B2. The need interface can't express the first need's own coupling, so the `bodies` ledger can't close

`bodies.md::§8.2 The interface a need plugs into` with `§8.1` ("Warmth is the first need: its store is
`sem_stimuli.md` §3.1's core node") and `§2` (need laws run "after contact and tissue").

**Defect.** §8.2 lets a need law read "its own stores, perceivable cell fields at its sites through the
`FieldReader`, effector fields" and write "its own stores, and declared exchange fields to cells". The core node's
one coupling in the body is perfusion with the skin columns (`sem_stimuli.md` §3.1: "perfusion (skin–core)", booked on
the `bodies` ledger). Skin tissue temperatures are `body_points` fields owned by tissue, not the need's stores, not
cell fields, not effectors: warmth's law may not read them. Tissue, in turn, is not warmth's law and may not write the
core store ("its writes: its own stores"). So either a second writer of a need store appears (against §8.2 and
`sim_core.md` §5.1's one writer), or perfusion is computed twice: tissue at tick t with the held T_core, warmth after
it with the skin already advanced. The two fluxes differ by K_p·ΔT_skin per tick, so the antisymmetric ledger the
checklist's plant relies on ("drop the source, and the `bodies` ledger's residual goes red") carries a residual with
nothing planted. The interface is the contract 5b freezes "added, never edited", and its first entry doesn't fit it.

**Failure scenario.** 5b's code session builds warmth through the registry as written; perfusion has no declared
read, so the author either hard-codes a tissue read in `needs/warmth` (an undeclared read, `test_a_law_reads_and_writes_
only_what_it_declares` red) or lets tissue write the core (an ownership-scan failure), and the interface is edited in
5b's code branch, unreviewed.

## SHOULD-FIX

### P-S1. "A value outside its bounds fails loudly" turns states the physics can reach into server crashes

`bodies.md::§8.2` (stores: "physical bounds (a value outside them fails loudly, never clamps)"), `§8.2` (`linear` law).

**Defect.** Bounds are written as invariants, but nothing in 5b stops a store leaving any finite band. A body beside
the flaming crate absorbs 9.3 kW (`tile_and_client.md` §2.1): 9,300/245,000·60 = 2.28 K/min on the lumped store, so
37 → 45 °C in about 3.5 minutes; 5b has no damage law and no death to end it. A `linear` store with a sink and no
source (any nutrient in 5b, which has no eating) reaches its bound in finite time by construction.

**Failure scenario.** An author gives warmth's store the bounds [30, 45] °C; a player stands at the crate for four
minutes; the world raises and the session ends. The design must say what a bound is (a format check on data, or a
state the physics may reach and a law must own), and the test-only need of §8.4 must run past its bound.

### P-S2. A posture may declare a different skin point set, and tissue's carried columns have nowhere to go

`bodies.md::§3.2 Postures` ("Each posture declares ... every site set's points in body-local metres").

**Defect.** Tissue keeps a column per skin point across ticks (`sem_stimuli.md` §2.3, "carried state is declared and
saved"). The design lets each posture declare its points with no rule that the `skin` set keeps its identity (same
points, count, depths and areas, only position and normal moving). A crouch with 50 points instead of 58 drops 8
columns' heat on the change, and a crouch with 60 invents two with no history.

**Failure scenario.** Crouch beside the fire after a minute at 2.3 K/min: the dropped columns' stored heat leaves the
`bodies` ledger as a residual, and the `tissue_temperature` rows for those points vanish under a binding that names
them (`sem_stimuli.md` §3.2 validates bindings only at `join`).

### P-S3. The walk grid is one grid for every posture

`bodies.md::§2` ("The walk grid is rebuilt only when topology changes it") with `§3.2` and `tile_and_client.md::§2.3`
("a node free iff the blocked predicate is false at its centre").

**Defect.** The blocked predicate now reads the posture's height (the tile edit), but the walk grid is built once.
Its freedom depends on height, so a grid built at standing height marks crouch-only passages blocked, and one built
at the lowest posture routes a standing body under overhangs its steps can't pass.

**Failure scenario.** An overhang with 1.4 m clearance and a crouch height of 1.2 m: a crouched player's `move_to`
past it is refused `unreachable` though every step would pass the predicate; or, with the other choice, a standing
`move_to` plans under it and ends `path_state = blocked` on the first leg. The design must say whose height the grid
is built at and what a posture change does to a live path.

### P-S4. Posture outcomes are thresholds on quantized cells, and the cross-tier test names no observable

`bodies.md::§3.2` ("Every posture's sites get a cross-tier test with an outcome margin"), `§11`, `checklists.md::
Step 5b` (§3.2 item).

**Defect.** Site positions are in body-local metres and don't depend on the grid, so a cross-tier test "of the
sites" passes trivially unless it names what the sites read. The grid-dependent outcomes a posture brings are binary:
`space_taken` on a posture change (the cylinder against truth cells), and per-point occlusion of a crouched body behind
a low wall (`sem_stimuli.md` §2.3). A surface whose height is not a cell face of every grid moves by up to a cell:
a wall top authored at 0.75 m has faces at 0.6/0.8 m on the 0.2 m grid and 0.75 m on the 0.05 m grid, so its drawn
and occluding top differs by at least 50 mm between them, and a crouch height or head site within that band of it
flips outcome class with the grid. No margin is derived (CLAUDE.md: "derived from its source's error ... written
before the measurement").

**Failure scenario.** The build writes the test as "sites at 0.2/0.1/0.05 m agree", it passes, and a crouch behind
the alley's 0.75 m bin shields the eyes at 0.05 m and not at 0.1 m, unseen. The design should name the observables
(flux per point behind cover, `space_taken` near a ceiling) and their band.

### P-S5. A dropped item rests on a cell top, and "outcome class" for a height is undefined

`bodies.md::§5.2` (`drop`: "lowered to the top of the first solid truth cell below it ... an outcome class across
grids, not bit-identical"), `§11`.

**Defect.** The rest height is decided on the cell, not on the reconstructed surface (`world_model.md` §3), so its
error is up to one cell and doesn't vanish where the surface misses a face: the 0.75 m top above rests at 0.8 m (or
0.6 m) at 0.2 m, at 0.7 or 0.8 m at 0.1 m, and at 0.75 m at 0.05 m. `world_model.md` §1.1 makes the cross-grid test a
convergence test (0.1 m within a gated tolerance of 0.05 m); "outcome class" for a continuous height has no definition
and no derived tolerance, so the checklist test can be written to pass anything. Once S1's structure objects exist
(`subcell_solids.md` §2.2: a part thinner than 0.4 m is an object, not cells), a dropped item falls through a 4 cm
shelf to the floor, because the rule reads truth cells only.

**Failure scenario.** The test asserts "same cell column in all three grids" and passes while the item floats 50 mm
above the 0.05 m surface at 0.1 m, the truth grid.

### P-S6. A resting item never re-rests when its support goes

`bodies.md::§5.1` ("Items are not cells ... ANALOG, a Known gap") and `§5.2`.

**Defect.** Rest height is computed once, at `drop`. Supports change in 5b's world: a fuel-bed cell stops counting as
solid when its fuel fraction reaches zero (`tile_and_client.md` §2.3), `imagine` and `set_material` edit cells, and K1
slides regions through items (§9). The Known gap lists "occupies no cell, blocks no body, conducts and burns nothing"
but not "unsupported".

**Failure scenario.** The player drops the extinguisher on the crate's 0.6 m top; the crate burns out; the
extinguisher hangs at 0.6 m in the air for the rest of the session, and `grab` still finds it there. The gap needs its
own line and number, or a re-rest rule on topology change.

### P-S7. "Air fits" omits where the exchange is deposited, and a cell-sized deposit makes rebreathing grid-dependent

`bodies.md::§8.3` (Air: "writing a declared exchange field to the cells ... It fits") and `§8.2` (writes).

**Defect.** The interface says a need writes "declared exchange fields to cells" but gives no deposit rule (a volume
in metres, by overlap, `CLAUDE.md`), nor the scale at which the law reads the air back at `nostrils` and `mouth`. A
point exchange lands in whatever cell holds the site, so its concentration scales with 1/dx³.

**Arithmetic.** One exhaled breath carries about 20 mL of CO₂ (0.5 L at 4%, *from memory, to verify*). In the cell
holding the nostrils: 20e-6/0.008 m³ = 0.25% per breath at 0.2 m; 20e-6/1.25e-4 m³ = 16% per breath at 0.05 m, a factor
of 64. Until transport mixes it, the air law reads its own exhalation back at the same site: a body suffocates itself
on the fine grid and not the coarse one. Since §8.2 is frozen as the interface needs are "added to, never edited", the
deposit volume and the read scale belong in it now, or §8.3 should say air doesn't fit yet.

### P-S8. A need law at a long cadence samples fast inputs instead of integrating them

`bodies.md::§8.2` ("a law ... with a cadence in ticks"; reads "effector fields"), `§8.3` ("a law at a long cadence").

**Defect.** Nothing says a law with cadence N integrates its inputs over the N ticks; read as written, it reads
effector fields held at its own tick, a zero-order hold that `sem_stimuli.md` §2.2 accepts for sensors but which is an
integration error for a store.

**Arithmetic.** A nutrient draw at a one-hour cadence reading `metabolic_rate` while the stand-in controller shivers
for half that hour at 300 W over an 80 W basal: true energy = 0.5·(80 + 300)·3,600 = 684 kJ; sampled = 288 kJ or
1,080 kJ by phase, an error of ±58%, and which one depends on the cadence's phase.

### P-S9. Couplings between needs are multiplicative modulators, so energy can't be conserved between stores

`bodies.md::§8.2` (modulator inputs "default 1"; a coupling names "the stores it reads and the modulator input it
writes").

**Defect.** The first real coupling is a transfer, not a gain: shivering's extra metabolic heat into the core node is
chemical energy drawn from a nutrient store. A coupling reads stores, not effectors, and writes a dimensionless
modulator on another law's rate; it can't move a quantity from one store to another, so no ledger links the watts
warmth gains to the grams a nutrient loses.

**Arithmetic.** 200 W of shivering for an hour is 720 kJ, about 720/17 = 42 g of carbohydrate (17 kJ/g, *from memory,
to verify*). A modulator tuned at basal can only match that if it equals `metabolic_rate`/80 W, a read §8.2 doesn't
allow. The "checked against nutrients" claim (§8.3) checks stores and cadence but not this transfer.

### P-S10. Gaze is called a unit vector but canonicalised like `dir`, so one direction has two values

`bodies.md::§3.3` ("a unit vector in world axes ... set by the `gaze` intent kind and otherwise equal to `facing` ...
Stage 1 canonicalises it as tile §2.3 does `dir`").

**Defect.** `dir`'s canonical form has max(|d_i|) = 1000 (`tile_and_client.md` §2.3), not unit length; `facing` is
"unit vector × 1000". So a gaze intent along the diagonal is (1000, 1000, 0) and the default gaze from that facing is
(707, 707, 0): the same direction, two states, two digests. The `eyes` sites turn with gaze, so the site positions
(and any later sight row) differ by the rounding of whichever normalisation the rotation applies, and the yaw and pitch
the range check compares (a trigonometric threshold) are computed from a vector whose length varies by 41% with
direction (√2·1000 vs 1000).

**Failure scenario.** A replay test compares an actor that sent `gaze` along its facing with one that didn't; their
tick digests differ with no physical difference.

### P-S11. The core node keeps the whole body's heat capacity while the skin columns add their own

`bodies.md::§8.1` and `§11` (Validation: "heat store"), inherited from `sem_stimuli.md::§3.1` ("The tile's 245 kJ/K
store is the core node ... skin columns are its surface layer").

**Defect.** 245 kJ/K is 70 kg × 3,500 J/kg·K, the whole body. The skin columns carry their own capacity on top. For a
column 2 mm deep over 1.9 m²: 1.9·0.002·1,000 kg/m³ = 3.8 kg, +13.3 kJ/K (5.4%); 10 mm deep: 19 kg, +66.5 kJ/K (27%).
The surplus slows every transient in proportion, which only the transient closed form of P-B1 could see. §11's validation
should name the total, core plus columns.

## NIT

### P-N1. A property test is listed as a Verification bar

`bodies.md::§11`: "every per-tick step passes the blocked predicate (a property test)" is an invariant, not a
verification of equations against a closed form, oracle or grid (CLAUDE.md's three kinds). It belongs with the
property tests, not under Verification.

### P-N2. Splitting order is the registry's alphabetical order

`bodies.md::§2` ("in registry order") and `§8` ("sorted by name"). With couplings, need laws are split in name order,
so renaming a need changes a coupled pair's splitting error and the trajectory. The design should require a
splitting check (`simcore.verify`) for each coupled pair.

### P-N3. A point on a cell face decides `not_on_surface` by the half-open convention

`bodies.md::§5.2` (`drop`: "the point not inside solid"). With half-open cells, a cursor point on a wall's west face
x = 2.0 m (wall in [2.0, 2.4)) is inside solid and refused, while the same aim at its east face x = 2.4 m is accepted.
The 3b checklist item asks for "a stated side for a point on a cell face" for spawns; `drop` and `grab` need the same.

### P-N4. Each need law's own bars aren't required by the interface

`bodies.md::§8.2`. A need file names a law; nothing requires each law to ship its closed form, nor a cross-grid test
when it reads cells (air will). §11 lists only warmth's. One sentence in §8.2 would carry the rule to every added need.

### P-N5. Warmth's store unit is unstated

`bodies.md::§8.1` calls the store "the core node's heat" (joules) while its row is `core_temperature` (celsius) and
the needs table sends "value at the store's declared scale". Which one the store is, and its reference if joules,
decide the bounds of P-S1 and the wire scale.

## What holds

- Row sizes hold: actors 4+1+12+4+6+1+1+1+2+4+2 = 38 B (unchanged after the swap), items 25 B, needs 10 B.
- §8.3's week at 1 ms per tick: 604,800 s / 0.1 s · 1 ms = 6,048 s = 100.8 minutes, as stated.
- No new deposit into cells in 5b (convection is against a fixed reservoir, PH2-S1); P-S7 is about future writes.
