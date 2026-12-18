## Executor: fold status of round 1 at a1b591d (read from the tree, not from fold.md)

I read the round-1 report (`executor.md`) row by row and checked each against the tree at a1b591d: `fire_solid.md`
as it stands, and the original text at `cf75791` for what each finding named. Beside it I read `subcell_solids.md`
§4.3 and S0, `tile_and_client.md` §3.2, `torch_pilot.md` §9.4, `client_objects.md` §3.3, `validity_floor.md` §2,
`boundaries.md` §6.3, and the plans `6_0b_fuel_objects.md`, `6_1_solid.md`, `6_1b_torch_pilot.md` and `9_save_v0.md`,
with `checklists.md` (Step 9, S3) and `foundations_plan.md` row 6. In the code I read `applier.py` (`_check_region`,
`_strike`, `_ignite`), `deposit.py`, `frames.py`, `reductions.py`, `damage/`, `grid.py`, `imagination.py`
(`requests`), `scene.py` (`SCENE`), `schema.py`, `chemistry.py`, `bridge.py` and `docs/generated/fields.md`. I checked
`O208` (CS-S6, a660b28; the text read as a draft, unchanged) read-only. I recomputed §4.6's spread table from
`_durable/fire_solid_review/scratch/fold/features.txt`, and I ran §4.2's exact frozen-T update in plain Python
(scratch only) near and at n = 1. No row depends on chemistry code: the solid's rate law isn't built on main or on
#175. `origin/phase1/validity-floor` was at 295ae7a when I read it (291f337 is its parent merge), and it carries
chemistry v2. I ran no FDS. I didn't use the fold's "Where answered" column as evidence.

**Counts:** 17 fixed, 2 open (EX-B4 and EX-B5, both BLOCKERs), 0 deferred, 0 rejected. Four new findings below.
On a re-check the coordinator asked for, I moved EX-B4 from `fixed` to `open`: my first pass said it was fixed while
my own finding 1 showed the row doesn't pin the gradient's axis. I also added `strike` to EX-B5's evidence; the
Architecture reader raised it, and I checked it in the code.

### Status table

| Id | Status | Evidence |
|---|---|---|
| EX-B1 | fixed | Intro (l. 13) and §4.6 (l. 303–305) now call the inputs anaerobic gasification (`SOLID_PHASE_ONLY=T`, h = 13, 25 and 50 kW/m² only) and say 65 kW/m² and the flame path aren't verified. §4.5's 65 kW/m² is validation against cone data, which exist. `6_1_solid.md` item 5 says "gasification inputs". No document under `docs/plans/` or `fire_model.md` still says "cone inputs" or FDS at 65. |
| EX-B2 | fixed | §4.1 (l. 200–204): in-depth absorption is implemented (κ 2,620 and 3,421 m⁻¹), with κ → ∞ recovering surface absorption. §4.6 runs "in-depth absorption on both sides". §6 adds a test that can fail (inert slab, κ finite then κ → ∞; it fails on "a misplaced source"). `6_1_solid.md` item 1 carries it. Caveat: the two-flux form is tagged M ("read V before coding"); the plan names FDS's Technical Reference Guide as the source. |
| EX-B3 | fixed | §3.2 "Frequency" moves the check to the floor scene. §6's coupling-frequency row runs a slab on the floor, per 0.5 s step against 0.05 s substeps: within 1 K, and floor gain = slab loss and > 10 % of the slab's heat. With coupling deleted both gains are 0, so the second clause fails: the test can fail. `6_1_solid.md` item 7 carries it, and its 1 K bar is listed to be derived or put on B30. |
| EX-B4 | **open** | The cone-only halving test is gone: §1.2 now says the front moves segment by segment. §6 (l. 436) adds a non-uniform heater: "a 0.3 m slab under a linear 25 → 50 kW/m² heater", segments halved, times to 25, 50 and 75 % ignited area within max(1 s, 5 %). `6_1_solid.md` item 7 carries it. The row doesn't say along which axis the gradient runs. Strips run along the length and span the full width (§1.2, l. 65), so a gradient across the width gives every strip the same flux. Under that reading, a test built to the letter of the row can't fail on indexing or area transfer, which is the original defect. It can fail only if the gradient runs along the length, and the text doesn't pin that. Its "centre sampling" failure can't fail under either reading (New finding 1). Unverified closure: state the axis (along the length) and drop centre sampling or use a non-linear profile. |
| EX-B5 | **open** | The table lists `Deposit` (§2, l. 141), and `ignite` leaves the vocabulary at 5b (`tile_and_client.md` §3.2), before 6.0b starts (its plan's start condition). The fold's named fix, `fuel_only_region`, never ships (`subcell_solids.md` S0, l. 485). What stands: `_check_region` will accept an object-only region with a live object (§2, l. 139). `imagination.requests` names imagined regions `solid=True` (l. 276), so the "is air" refusal doesn't fire either. 5b's interim `kindle` picks as its target "the named solid cell region whose authored box surface lies within 50 mm" (tile §3.2), and no text says whether an object-only region with an authored box qualifies. §2's "reaches only a region's cell parts, with no new code" doesn't hold for a sphere deposit: `Deposit` weights by `grid.solid` of every region and falls back to air (`deposit.py` l. 117–118). §3.1's guard exempts that fallback. Failure scenario below the table. |
| EX-S1 | fixed | §4.4 (l. 248–260) drops V7 1's 2.7–8.3 band. m''_ext is measured from the fit fluxes' recorded flame-outs, with 25 kW/m² as a cross-check (my table, reproduced) and a named fallback (1.17, its leak named). §4.5's pine window ends where the data's MLR first falls below 2.7, before char oxidation dominates. |
| EX-S2 | fixed | §4.5 (l. 295): "The heater removed has no MaCFP-4 data: a prediction, not graded". The grading table no longer lists it. |
| EX-S3 | fixed | §4.5 (l. 283–286): t_ig is MaCFP's first crossing of Q'' ≥ 24 kW/m², citing `Cone_analysis.py`'s exact expression. Sustained flaming is a second, ungraded number, and the model's Q'' is defined. |
| EX-S4 | fixed | §1.1 (l. 56–57): node densities are the one mass truth; an inventory is a `bincount`, never stored; `removed_kg` is stored. §5.5 (l. 404–406) replaces "sums to the recipe's mass" with conservation: initial = Σ node mass + `removed_kg`. §6 has a Hypothesis test of it. The handoff to step 9 has a gap: New finding 3. |
| EX-S5 | fixed | Each facility now exists, or the text defers to the step that owns it. Log header: by logical name, version and digest, no path (`boundaries.md` §6.3 l. 446; §5.1 l. 356). Scene: `SCENE` is version 1 (`scene.py` l. 274–276), and §5.2 bumps it without a migration, which is the repo-only rule `schema.py` l. 436 states. `region_id` is u16 (`grid.py` l. 40). Fuel tables are reserved in `generated/fields.md` (l. 14–18). Snapshot tables go to step 7 (`client_objects.md` §3). The save goes to step 9 (§5.5). `core.yaml` stays v0. |
| EX-S6 | fixed | `client_objects.md` §3.3 l. 144 (the wire owner §5.6 links to): `surface_temperature_c` is f16, clipped to [−273, 6000]. §5.6 computes it in f64. |
| EX-S7 | fixed | I checked the §2 table against the code at a1b591d. `_check_region`'s two refusals (applier l. 119–125), `_on_region` refusing nothing, `Region.solid` set at paint or `True` when imagined, `Frame.reading` and `region_integrity` returning 0.0 with no solid cells (reductions l. 13–17), `damage.strike.loss`, `damage.thermal`, `region_breached`, `Frame.is_solid`, `CellFrame.solid`, `bridge.region_parts`, `StructureModulator` and the digest's `region.solid` (`tick_digest.py` l. 200) are all true and present. Integrity 0.0 is answered: refused, never 0.0. Nit: the header says "read at 396ae10", but the symbols moved since (`Deposit`, `reductions`, `damage/`). It is accurate for a1b591d. |
| EX-S8 | fixed | Each tolerance the finding named is now a number: straddle within 5 % of 0.05 m, contact within 3 % of 39·ΔT, coupling frequency within 1 K, the non-uniform heater within max(1 s, 5 %). These are round bars. `6_0b` item 2 and `6_1` item 7 have them derived before measurement or put on B30. The fold's "each tolerance stated" overstates: one row added in the fold has none (New finding 2). |
| EX-S9 | fixed | §4.6 uses the same layout (`STRETCH_FACTOR=1`), runs 25 kW/m² to `T_END` 1,500 s, and sets the tolerance at about twice FDS's own cell-halving spread, written before our solver runs (`6_1_solid.md` "Exit test" orders the commits). I recomputed every spread cell from `scratch/fold/features.txt` and all match: peak 1.1 %/0.9 %, mass lost 1.15 %/1.34 %, surface T 3.1/5.9 K, peak time 3.5 s; each tolerance is about 2× or more. Peak time is ungraded at 25 kW/m², which the 797–984 s plateau justifies. |
| EX-N1 | fixed | §4.1 l. 198–199: constant k and c for these PMMA sets; RAMPs only on the Kaowool backing. |
| EX-N2 | fixed | §4.2 l. 218: residue is "the set's inert fraction (NIST-StMU-FSRI's `PMMA3`, 0.01; V)". |
| EX-N3 | fixed | §4.2 l. 210: r = A·(ρ_s/ρ_s0)^n·ρ_s0·e^(−E/RT), FDS's normalised form. It is contract text only; the law is 6.1's, on main and on #175 alike. The exact update in the same section has a defect: New finding 4. |
| EX-N4 | fixed | §4.5 l. 272–274: the 15–30 kW/m² range is L1 §6's recommendation, and the only verified data are McKinnon's cardboard (17.2 at 20, 29.9 at 60). |
| EX-N5 | fixed | §4.5 l. 296–297: lab and flux are confounded, and results are per lab. `foundations_plan.md` row 6 now reads "fits within cited ranges, graded held out"; "never fitted" is gone from `docs/plans/`. |

**EX-B5 failure scenario (open BLOCKER).** It applies after 6.0b and before 6.1b, while 5b's sphere `kindle` is the
interim deposit:
- An NPC or a logged intent sends `kindle` with its point within 50 mm of an imagined fuel slab's authored box. The
  slab is an object-only region with `solid=True`, not gone because its object is live.
- If 5b's target rule admits regions without cells, the slab's region is chosen and the act is applied, so the
  receipt reports success on the fuel.
- The sphere's power lands in nearby solid cells (the floor), or in air where the sphere touches no solid, through
  `Deposit`'s fallback, which §3.1's guard exempts. The fuel gets nothing directly.
- That is the round-1 scenario (success with no effect, heat set by dx), moved from `ignite` to `kindle`.

If "solid cell region" excludes regions with no cells, the target is the floor or a refusal, and the `kindle` path
would be closed. No text pins that reading, and neither the 6.0b plan nor 5b's code plan has a test for it.

**The same defect through `strike`, which needs no unpinned reading** (raised by the Architecture reader; I checked
it in the code at a1b591d). `strike` names its region and survives 5b ("`strike` keeps v0's record", `bodies.md`
§6.1). It runs from 6.0b on, not only until 6.1b:
- A strike names a fuel plank's region, with `point_m` given or `None`, in which case `_strike` uses the footprint's
  centroid (applier l. 147).
- After §2 widens `_check_region` (l. 139), the region passes: it is `solid=True`, and it isn't gone because its
  object is live.
- `_on_region` (applier l. 127–143) passes, because the point is inside the region's own footprint.
- `damage/strike.py::loss` (l. 35–46) puts energy into, and takes integrity from, every `grid.solid` cell in the
  Gaussian, whatever region owns it.
- So the floor under the plank is cratered. The plank, which takes no damage until 6.2 (§2, l. 145), is untouched,
  and the act's receipt reports success on the plank.

§2's claim that "an act … reaches only a region's cell parts, with no new code" is false for `strike` as built: its
loss isn't limited to the named region's cells. (Striking an ordinary crate also cracks the floor nearby, but there
the named region takes its share; here it takes none.) Proposed closure (unverified): refuse acts other than 6.1b's
`kindle` on an object-only region until S3, which `fire_solid.md` §2 or `subcell_solids.md` §2.3 states, with a test
per act.

### New findings

1. **SHOULD-FIX, `fire_solid.md::§6` non-uniform heater row (part of why EX-B4 is open): a linear heater can't expose centre sampling.** The row
   lists "centre sampling" under "How it fails". For a linear profile q(x) = a + bx, the exact strip mean
   (1/ℓ)∫q dx equals q at the strip's centre, so a centre-sampling bug gives the same deposit on every strip. The
   test stays green with exact averaging deleted. The row also doesn't say which axis the gradient runs along. Along
   the width, every strip (which spans the width, §1.2) is identical again, and EX-B4's original defect returns.
   *Scenario:* the builder replaces the exact strip average with centre sampling, and the test passes. I verified this
   analytically; it is a one-line identity. `torch_pilot.md` §9.4's disc control covers centre sampling for the
   torch, not for this heater. Proposed fix (unverified): drop "centre sampling" from the row or use a non-linear
   profile, and state that the gradient runs along the length.
2. **SHOULD-FIX, `fire_solid.md::§6` "Nodes halved" row: no tolerance.** "Nodes halved, on R0's and R1's classes and
   times" gives no number for the times. This is EX-S8's defect again, in a row the fold added, and `6_1_solid.md`
   item 7's list of bars to derive (1 K, > 10 %, max(0.5 s, 3 %), max(1 s, 5 %)) doesn't include it. *Scenario:* any
   t_ig shift under node halving passes, so a node-scale threshold or the regression pulsing §4.3 describes (about
   40 s per node) isn't caught.
3. **NIT, `fire_solid.md::§5.5` → `9_save_v0.md`: the save requirements have no reader.** §5.5 hands step 9 a validator
   (conservation, not "sums to the recipe's mass"; offsets, node counts, the counter). Step 9's plan reads "every
   member `sim_core.md` §9 lists" and its checklist section names no fuel item, so the conservation rule that answers
   EX-S4 reaches step 9 only if its builder opens `fire_solid.md`. *Scenario:* step 9 writes the obvious validator,
   inventory equals recipe mass, and refuses every mid-burn save.
4. **SHOULD-FIX, `fire_solid.md::§4.2` "exact for any n": the formula is singular at n = 1 and loses precision next to
   it.** ρ_new = max(0, ρ^(1−n) − (1−n)kΔt)^(1/(1−n)) divides by zero at n = 1. That is the order both PMMA sets use
   (EX-N3), and chemistry allows n in [0, 10] (`chemistry.py` l. 66–67). I ran it in Python with ρ = 1 and kΔt =
   0.01 against e^(−kΔt):
   - n = 1 raises `ZeroDivisionError`;
   - |1 − n| = 10⁻¹² is off by 7.8×10⁻⁶ relative;
   - |1 − n| = 10⁻¹⁴ is off by 1.1×10⁻³ relative.

   §6 tests only n = 0.5 (depletion), and `validity_floor.md` §5 tests n = 0.5 and 1.5. *Scenario:* the PMMA
   verification runs at n = 1 and crashes, or a fitted n of 1 ± 10⁻¹⁴ returns a 0.1 %-wrong density every step.
   Proposed fix (unverified in code; the numbers above are verified): take the n = 1 limit ρ·e^(−kΔt) and a stable
   form near it, and add n = 1 and n = 1 ± ε to §6's test.
