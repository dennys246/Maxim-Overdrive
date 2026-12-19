# Review: Physics and resolution lens

**Diff read:** `pr1.diff` (phase1/bodies-data against dc460e1), plus the frozen `tree/`. I read `content/bodies/human.yaml`,
`scripts/human_archetype.py`, `src/simcore/core/body/spec.py`, `src/simcore/core/items.py`, `content/items/*.yaml`,
`tests/test_human_archetype.py`, `tests/test_body_spec.py`, and the contracts: bodies.md §3, §5.1, §8, §11;
sem_stimuli.md §3.1; tile §2.1 and §2.3; O194; O201; `research/sem_stimuli/3_world_side.md` §1.1 and §2.

**Count:** BLOCKER 1, SHOULD-FIX 4, NIT 9, plus 3 notes on what these numbers will break later.

## What I verified, and it holds

- **ANSUR II medians.** I downloaded `ANSUR_II_MALE_Public.csv` from Penn State OpenLab (n = 4,082) and recomputed every
  median the generator states. All of them match exactly: stature 1755, acromial 1439, cervicale 1517, crotch 845, knee
  (mid-patella) 487, biacromial 415, shoulder–elbow 363, wrist height 847, hand 193, foot 271, lateral malleolus 73, chest
  depth 253, waist depth 234, hip breadth 344, head breadth 154, head length 200, tragion–top 131, neck 395, biceps
  (flexed) 357, forearm (flexed) 310, thigh 624, calf 392, interpupillary 640 (tenths of a mm, so 64.0 mm), mass 846
  (tenths of a kg, so 84.6 kg). The per-subject median of (span − biacromial)/2 is 698.25 mm, as stated. Script:
  `<scratchpad>/phys-scripts/med.py`.
- **DuBois.** The formula is right: 0.007184·W^0.425·H^0.725 with H in cm. At the medians it gives 2.0072 m². The median of
  the per-subject values is 2.0061 m², close enough.
- **Lund and Browder shares.** These are the standard adult column, and they sum to 100. The one exception is buttocks,
  covered in N1.
- **Per-point areas.** Each is the region's area divided by its point count, and the 58 sum to the DuBois total.
- **Region and point counts.** 17 regions and 58 points: 5 single regions plus 6 paired; 18 + 20 + 20 points.
- **Unit conversions.**
  - `_um` rounds half to even, so the error is at most 0.5 µm.
  - `step_mm`: 1.4 m/s × 100,000 µs ÷ 1000 gives 140 mm, and 0.7 m/s gives 70 mm. Both are below the 250 mm radius.
  - Milliradians: −870, 790, ±1570.
  - Item radii: 25 mm and 70 mm.
- **Tests.** `tests/test_human_archetype.py` and `tests/test_body_spec.py` pass in my copy (28 passed).

## BLOCKER

**B1. `scripts/human_archetype.py::STAND_LEAN, CROUCH_LEAN, CROUCH_DROP`: round numbers set reach and the crouched
shoulders, against O194 R2.**

O194 R2, an owner ruling, says: "`reach_m` (arm plus lean) and the shoulder sites' positions are archetype data per
posture, taken from a cited anthropometric source with its percentile and population named, never a round number."
Three round numbers break that:
- **Lean.** The lean is 0.2 m standing and 0.3 m crouched, both tagged `[engineering]`.
- **Crouched shoulders.** The crouched shoulder height is acromial height minus `CROUCH_DROP` = 0.6 m, also
  `[engineering]`. So the crouched shoulder site, which R1 measures reach from, is a round number too.

**These round numbers carry the outcome O194 R4 rules on.**
- `test_a_floor_point_beside_the_feet_is_out_of_reach_standing_and_in_reach_crouched` asserts that a floor point 0.3 m
  ahead is in reach when crouched.
- From the crouched shoulder (0, 0.2075, 0.839), that point is 0.915 m away. The crouch reach is 0.698 + 0.3 = 0.998 m,
  so the point is in reach.
- Without the lean, the arm alone is 0.698 m, and the point is out of reach. With the corrected arm length of SF1
  (0.786 m), it is still out of reach.

So the ruled behaviour, "a point on the floor needs `crouch`", holds only because of `CROUCH_LEAN` and `CROUCH_DROP`.
The PR's own docstring for the lean cites "O194 R2: reach is arm plus lean" while tagging the lean `[engineering]`.
That is the round number R2 forbids, presented under the ruling's name. Agents will learn this envelope as fact
(lesson 75, cited in O194's *why*).

**Failure scenario:** a crouched body grabs a torch 0.3 m in front of its feet. It succeeds only because of an
uncited 0.3 m.

**Fix, unverified:** two options.
- Cite the lean and the crouch shoulder height. Candidate sources: a seated or kneeling reach-envelope dataset, or
  ANSUR's `thumbtipreach` and `overheadfingertipreachsitting` for the grip and overhead envelopes.
- Or take it to the owner as an amendment to R2. The PR must not ship it silently under R2's name.

## SHOULD-FIX

**SF1. `scripts/human_archetype.py::ARM_MM`: the arm is about 87 mm shorter than the archetype's own hanging arm, and it
is measured to the fingertip, not to the grip.**

The docstring says ARM_MM runs "shoulder to fingertip". Measured in the same file, the archetype's arm hangs further
than that:
- Acromial height − wrist height + hand length = 1439 − 847 + 193 = 785 mm. The per-subject median from the CSV is
  786 mm.
- The segment sum, acromion–radiale + radiale–stylion + hand, has a median of 796 mm.

So the archetype's own fingertip, posed from these heights, lies 785 mm from its shoulder site. That is outside the
"arm" of 698 mm and inside reach only because of the lean. Span with the arms abducted measures a different geometry,
because the shoulder girdle moves, so subtracting the relaxed biacromial breadth does not give acromion-to-fingertip.
The derivation doesn't hold for the frame it's used in.

Separately, `grab` tests an item's centre (bodies.md §5.2), which a hand holds at the grip, not at the fingertip.
Acromion to mid-hand has a median of 699 mm, and ANSUR's `thumbtipreach` is 811 mm from the wall. Either is closer to
what a grip reaches.

**Failure scenario:** step 8 draws an arm from these segment lengths. It visibly reaches about 9 cm further, or
shorter, than the server's envelope says, and the ANALOG gap's number is wrong from the start.

**Fix, unverified:** choose one definition (fingertip or grip), derive it from columns measured in the standing frame
the sites use, and say which in the docstring.

**SF2. `src/simcore/core/body/spec.py::_pose` and `_posture`: no check that a posed point lies inside its posture's
collision cylinder. The shipped human has four skin points outside it.**

- `upper_arm_{left,right}_1` sit at 0.2643 m from the axis, and `forearm_{left,right}_1` at 0.2568 m. The radius is
  0.25 m, so they are 14.3 mm and 6.8 mm outside, in both postures (`<scratchpad>/phys-scripts/geom.py`).
- The cited body doesn't fit the cylinder at all. ANSUR's bideltoid breadth is 509 mm, which is wider than the 500 mm
  diameter (tile §2.1's radius is tagged "shoulder width from memory").
- `Vector(3, MAX_BODY_M)` is symmetric, so a point with z < 0, below the feet and inside the floor, also loads.

**Failure scenario:** a body walks flush against a wall. The blocked predicate, which is disc–square, allows a disc that
touches the wall face. Its outer upper-arm skin point is then 14 mm inside the solid cell at every grid. Any reduction
or contact law sited at that point then reads the wall's interior as the air around the skin. In Phase 2 that is the
point's ambient, and it is wrong at every spacing.

**Fix, unverified:** make the loader refuse a point outside the radius, or outside [0, height]. Then either widen the
radius to the cited bideltoid breadth, which is a tile §2.1 change, or pull the arm axis in.

**SF3. `scripts/human_archetype.py::_trunk, _limbs, other_sets`: unmarked round offsets, despite the docstring's claim
that "[engineering] values are marked where they're set".**

These literals have no source and no mark:
- neck −0.06
- trunk rows at acromial − 0.15 and crotch + 0.2
- ±0.08 trunk and buttock y
- buttocks crotch + 0.05
- `body` crotch + 0.15
- eye +0.01, ear −0.02, nostril −0.05, mouth −0.075 and −0.005
- hand half-thickness 0.015
- `FOOT/4`, `HIP_BREADTH/4`, and the head_5 direction

Most of these don't change an outcome today. Only the shoulders feed reach, and those are cited. But the file states
that every number is cited or marked, and a reader will trust it.

**Failure scenario:** PR 3's irradiance or a sight row is tuned against an eye or face position that is an unmarked
guess.

**Fix, unverified:** tag each `[engineering]`, or derive it. Eye height, for one, can come from ANSUR's eye height
sitting, adjusted to the standing frame.

**SF4. `scripts/human_archetype.py::MASS_KG, AREA_M2`: the skin area comes from an 84.6 kg body, but the heat store it
will pair with is tile §2.1's 70 kg.**

- AREA_M2 is DuBois at 84.6 kg: 2.007 m².
- sem_stimuli §3.1 defines the core as "the tile's 245 kJ/K store, less its skin columns'". That store is 70 kg ×
  3,500 J/kg·K.
- DuBois at 70 kg and 175 cm is 1.848 m², the research doc's 1.85.

So the area-to-capacity ratio mixes two bodies. It carries 8.6% more surface per joule than either consistent pairing
would. If the capacity were scaled to 84.6 kg instead, it would be 296 kJ/K, 21% more. This feeds the PR-3 core
transient and §11's validation of "heat store as the body's total capacity".

**Failure scenario:** PR 3 validates the cooling rate against cited data and misses by the mismatch, which is not a
physics error.

**Fix, unverified:** record the mass in the archetype, or in the PR-3 parameters, from the same ANSUR median, and
derive the store from it. Trigger: PR 3.

## NIT

- **N1. `REGIONS` "buttocks", 6.0.** Lund and Browder give each buttock 2.5% and the genitalia 1%. 6.0 is the two
  folded together, as the research table says ("buttocks (+ genitalia)"). The generator presents it as Lund and
  Browder's share without saying so.
- **N2. `_head`.** The head is an ellipsoid on `rx` (half the head length, 0.1 m), so the top point `head_4` sits at
  1.724 m, 31 mm below the cited stature of 1.755. `cz` is the tragion height, yet the ears sit 10 mm below it, at
  `eye_z − 0.02`. Both contradict "at the measured heights".
- **N3. `_trunk` buttocks.** These use `WAIST_DEPTH`/2 (117 mm). ANSUR has `buttockdepth`, median 246, giving 123 mm.
- **N4. `ARM_C, FOREARM_C`.** These are flexed circumferences, ANSUR's only arm girths. They overstate the relaxed limb
  radius, which feeds SF2. Name them as flexed.
- **N5. `_limbs` thighs.** The maximum, gluteal-furrow circumference (624 mm, r 0.099 m) is placed at mid-thigh on
  axes ±0.086 m apart. Each inner-thigh point (y = ∓0.0133) crosses the midline and lies 27 mm inside the opposite
  thigh's cylinder (0.073 m from its axis, against r 0.099), with its normal pointing into that leg.
  `lowerthighcircumference` (408 mm) gives a mid-thigh value nearer reality.
- **N6. `crouched`.** It classifies points by standing height, not by segment. The hands (z 0.75 < crotch 0.845) get
  the legs' squash while the forearm drops rigidly. Forearm-to-hand height goes from 211 mm to 144 mm, so the crouched
  hand is 67 mm above where a rigid arm puts it. It is ANALOG, but the docstring's "below, the legs fold" doesn't
  describe what happens to the hands.
- **N7. `DEPTHS_M` epidermis 0.1 mm.** Torvi and Dale (1994) is widely reproduced with an 80 µm epidermis. I couldn't
  open the paper to confirm, so treat this as unverified. Torvi's own sensitivity study finds epidermis thickness
  strongly affects second-degree burn timing. The docstring already defers verification to PR 3; keep that marker
  until it's checked.
- **N8. `STAND_SPEED`.** 1.4 m/s is "from memory, to verify", and bodies.md §11 makes it a validation bar against cited
  data at build. 1.4 m/s is plausible: Bohannon (1997), *Age and Ageing*, gives about 1.39 m/s comfortable speed for men
  in their 20s. That is from my memory, unverified. Cite it before PR 3 closes the bar.
- **N9. `spec.py::_posture`.** bodies.md §3.2 says a posture declares "its walking step in mm per tick". The data
  declares `speed_m_s`, and the loader derives the step from the tick, so the authored number's meaning changes if the
  tick does. Behaviour today is correct, at 140 mm and 70 mm. Either the contract or the format should say which one is
  authoritative.

## Notes: what these numbers will break later (resolution and verification rules)

1. **The one-node column is much heavier than bodies.md §11 assumes.**
   - Over 0–12.1 mm across 2.007 m², with Torvi and Dale's ρc (my recollection of the table, unverified), the skin node
     is about 71.8 kJ/K. That is 29% of the 245 kJ/K store.
   - bodies.md §11's illustrative body assumes skin 13.3 kJ/K.
   - O201 R2 accepted the slower surface as a Known gap. This is its number to record, and the two-exponential
     transient's time constants change accordingly.
   - Any pain or burn decision taken on this 12.1 mm column mean would break the resolution rule ("averaging then
     thresholding"). The research doc's Henriques integral must run at the basal layer, per point, which only the
     three-layer split gives. Tissue damage is out of 5b's scope (O201 R1); the warning is for whoever wires a receptor
     to it early.
2. **The point count was never converged.** The research doc (§2) says to "fix the count by convergence" with a limb
   edge-on to a flame, and its author "didn't run it". The 58 points ship as data now. The per-point area weights, and
   the binary burned fraction once damage lands, depend on that count. The convergence test should run before a region
   outcome is gated.
3. **Grid independence is fine here.** Site positions are in metres and convert to integer µm. No site, area or depth
   depends on dx, and nothing in this PR reads a cell. Reach (O194) is a pure geometric predicate with no grid
   dependence. Posture outcomes that do depend on the grid (blocked heights) belong to PR 2's cross-tier tests.

**Items: nothing physics-wrong.** The torch's 500 kW, 0.3 m sphere is the documented band-aid at the ceiling in
`actions.yaml`. `KINDLE.radius_m`'s floor of 0.2 m is looser than the ceiling's 0.3 m, which the intersection rule
covers. The extinguisher is about 6 kg full, with 2,000 g in 200 g acts and a 70 mm radius. All of that is marked
`[engineering]` and plausible for a 2 kg CO2 unit.
