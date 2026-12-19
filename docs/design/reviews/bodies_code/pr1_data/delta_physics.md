# Delta review: Physics and resolution lens (fold d13fdff against 9ae4edc)

**Counts:** BLOCKER 0, SHOULD-FIX 2, NIT 3. Round-1 statuses in my scope: fixed 11, deferred 6 (one by the owner's
ruling O214 R1), open 1 (SF3, in part).

**What I ran.** I worked in my own copy (`<scratchpad>/review-pr1-delta/phys/tree`).
- `scripts/human_archetype.py` regenerates `content/bodies/human.yaml` byte for byte.
- `tests/test_body_spec.py` and `tests/test_human_archetype.py` pass: 47 passed.
- **Plant.** I replaced `_inside_the_cylinder`'s condition with `False`. Four cases of
  `test_a_point_outside_its_posture_s_cylinder_is_refused` went red. With the file restored, 44 passed.
- I recomputed ANSUR II male medians from the CSV (n = 4,082): `<scratchpad>/review-pr1-delta/phys/scripts/med.py`.
- I recomputed the shipped YAML's geometry: `<scratchpad>/review-pr1-delta/phys/scripts/geom.py`.

**Recomputed and holding:**
- **D34.** The per-subject median of acromial − wrist + 69.7 is 662.7 mm.
- **Reach.** `reach_m` is 1.0877 standing and 0.9627 crouched, which equals 0.6627 + 0.425 and 0.6627 + 0.3.
- **Shoulders.** They sit at (0, ±0.2075, 1.439) standing and (0, ±0.2075, 0.839) crouched.
- **Known gap reach numbers.** The floor point 0.3 m ahead of the feet is 0.915 m from the crouched shoulder, against
  a reach of 0.963 m. That leaves a 48 mm margin, all of it from `CROUCH_LEAN` and `CROUCH_DROP`. The arm alone
  (0.663 m) is out of reach. Standing, the point is 1.484 m away, against 1.088 m.
- **Loader rule.** The standing reach is 0.351 m below the shoulder height (1.439 m), so
  `_first_posture_reaches_below_its_shoulders` holds with margin. Its logic is right: the shortest distance from a
  shoulder to the floor is the shoulder's height.
- **Head.** `head_4` is at 1.755, the stature. The ears are at the tragion (1.624), on the ellipsoid.
- **Buttocks.** They sit at x = −0.123, which is ANSUR `buttockdepth` 246 / 2.
- **Thighs.** The inner thigh points are at y = ±0.0211, so the rings no longer cross.
- **Cylinder.** The largest radial distance of any point is 0.2075 m in both postures, inside 0.25 m.
- **Area.** The skin area still sums to 2.007 m².

## Fold status, round 1 (Physics, and Architecture A6 and A7 where they are the same defect)

| Finding | Status | Evidence from the tree |
|---|---|---|
| B1 / Arch A6, reach from round numbers | **fixed** for the arm; **deferred by ruling** (O214 R1) for the rest | The arm is D34, cited, with percentile and population named. The standing lean (Duncan 1990, a mean, men 20–40) is cited through a secondary source. The crouch lean and drop are `[engineering]`. The Known gap names all three, and its trigger is "a cited squatting or kneeling dataset; Duncan read at the source". O214 R1 allows exactly this. The Known gap is incomplete, though (new S1, S2). |
| SF1, the arm's definition | **fixed** | `GRIP_MM` = D34, grip centre, measured in the standing frame the sites use. The docstring says which point it measures to. |
| SF2 / Arch A7, points outside the cylinder | **fixed** | `archetype.py::_inside_the_cylinder` uses integer µm, with the floor and the top included. The plant above went red. The geometry change that came with it carries a new defect (S2). |
| SF3, unmarked offsets | **open (in part)** | Twelve offsets are now named `[engineering]` constants. Five literals that round 1 listed or that sit beside them are still bare: `HIP_BREADTH / 4` (leg axis, line 118), `FOOT / 4` (line 131), the foot normal `(0.6, 0, 0.8)` (line 132), the `head_5` direction `(0.7071, 0, −0.7071)` (line 98) and the nostrils' normal `(0.5, 0, −0.87)` (line 160). The docstring still says "[engineering] values are marked where they're set". |
| SF4, 84.6 kg area against a 70 kg store | **deferred** | `checklists.md` "Step 5b" ("the archetype's mass beside the core store's 70 kg (Physics SF4, note 1; PR 3)"). Trigger PR 3. Accepted. |
| N1, the buttocks' share | **fixed** | The REGIONS comment names the folded genitalia. |
| N2, head top and ears | **fixed** | The ellipsoid's z semi-axis is now tragion-to-top, so the top is at stature and the ears are at the tragion. |
| N3, buttock depth | **fixed** | `BUTTOCK_DEPTH` is 246. |
| N4, flexed girths | **fixed** | Named `ARM_FLEXED_C` and `FOREARM_FLEXED_C`. |
| N5, the thighs cross | **fixed** | The rings no longer cross, but the fix picked its column for the outcome (new N1). |
| N6, the crouched hands | **fixed** | The `crouched` docstring now says that the hands squash with the legs. |
| N7, N8, epidermis depth and walk speed | **deferred** | Both are marked "to verify" at their constants. bodies.md §11 already makes speed a validation bar. They are not on the "From PR 1's review" checklist line (new N3). |
| N9, speed against step | **fixed** | bodies.md §3.2: "a walking speed, loaded as a step in whole mm per tick". |
| Note 1, tissue capacity | **deferred** | Checklist line, PR 3, with 72 kJ/K marked unverified. |
| Note 2, point-count convergence | **deferred** | Checklist line, "before a region outcome is gated". |

## New findings

### SHOULD-FIX

**S1. `scripts/human_archetype.py::STAND_LEAN` and the Known gap: a maximal forward lean is applied in every
direction. That puts the standing envelope 0.39 m above a cited overhead grip, and the gap doesn't say so.**

**Is Duncan's functional reach the right kind of quantity for `reach_m`?** For forward reach at shoulder height, yes.
FR is "the difference between arm's length and maximal forward reach" with the feet fixed, measured at the
3rd metacarpal head with the arm at 90°. Its baseline is close to D34's grip, and a maximum at the edge of balance is
the right kind of number for the boundary of a can-or-can't predicate. The Known gap already says it is maximal, not
comfortable.

**Applied as a sphere, it is wrong in other directions.** O194 R1 and R4 rule that the envelope is one radius around
the acromion, so FR's 425 mm horizontal lean also applies upwards, backwards and sideways.

**The numbers, recomputed:**
- The standing envelope's top is 1.439 + 1.0877 = **2.527 m**.
- ANSUR II gives `overheadfingertipreachsitting` 1,426 mm above the seat. Acromion above the seat is about
  sittingheight − (stature − acromialheight) = 918 − 316 = 602 mm.
- So fingertip reach above the acromion is about **824 mm**. Less the hand beyond the grip (193 − 69.7), grip reach is
  about **701 mm**.
- The standing overhead grip is then about **2.14 m**, and the fingertip about **2.26 m**. This derivation is mine,
  INFERRED: it assumes the head-and-neck offset above the acromion is the same sitting as standing.

**The envelope overshoots that by about 0.39 m.** O194's own *why* names the overhead excess, against "roughly
2.1–2.3 m", as the reason for the ruling.

**The fold made it worse.** Round 1's 0.698 + 0.2 reached 2.337 m. The fold's cited lean adds 0.19 m. D34 also
contributes: it is measured straight down from the acromion, which sits about 40–50 mm above the glenohumeral pivot,
so a sphere about the acromion overstates upward reach by roughly twice that (unverified estimate). There is also no
backward lean at all in reality, yet the envelope reaches 1.088 m behind the shoulder.

**Failure scenario.** A standing agent grabs a torch from a 2.4 m shelf top. The world allows it, and the agent learns
it as fact (lesson 75, cited by O194). That is the exact error O194 was ruled to remove, now 0.4 m instead of 1 m.

**Why it is not a BLOCKER.** O214 R1 and O194 R4 are owner rulings, and this is a validation miss, which ships as a
Known gap with its numbers.

**What it needs.** The Known gap `the-human-archetypes-lean-and-crouch-are-not-from-cited-data` should state the
overhead (2.53 against about 2.14 m) and the backward excess, and the owner should hear it. No single radius can be
right both forward (about 1.09 m) and overhead (about 0.70 m). Whether to keep one radius is R4's question, which the
owner ruled without these numbers.

**Fix, unverified (I ran only the arithmetic):** add the numbers to the gap. The choice of model is the owner's.

**S2. `scripts/human_archetype.py::_limbs` and the Known gap's "Width" bullet: the arm moved 47 mm into the chest, and
the gap reports it as 4.5 mm.**

**The gap misreports the size of the move.** It says "a hanging arm is 4.5 mm narrower each side than the cited
deltoid". The arm's outer face is at 207.5 mm (half the biacromial breadth). Half the cited bideltoid breadth is
254.5 mm. So the arm is **47 mm** narrower each side. 4.5 mm is the difference between the cylinder (250) and the
deltoid (254.5), a different quantity.

**The move puts the arm's inner points inside the trunk.** Recomputed from the YAML against ANSUR II medians:

| Inner point | y in the YAML | Trunk half-breadth (ANSUR) | Inside the trunk by |
|---|---|---|---|
| `upper_arm_*_3` | 0.0939 | chest 289 / 2 = 0.1445 | **51 mm** |
| `forearm_*_3` | 0.1088 | waist 325 / 2 = 0.1625 | **54 mm** |
| `hand_*_1` | 0.1432 | hip 344 / 2 = 0.172 | **29 mm** |

Each of these points has a normal facing the midline.

**The cited data were consistent before the move.** At the deltoid's half-breadth, the arm's inner face falls at about
254.5 − 2 × 56.8 = 141 mm, which is the chest wall at 144.5 mm. The `[engineering]` move traded a point 14 mm outside
the cylinder for points about 50 mm inside the torso.

**Failure scenario.**
- PR 3 validates skin temperature or irradiance at the inner arm against data.
- Step 8 measures the drawn arm against these sites (bodies.md §3.2, ANALOG).
- Both start from a number the Known gap understates tenfold.

The CLAUDE.md rule is that a Known gap carries its numbers. This one carries the wrong one.

**Fix, unverified:** correct the bullet to 47 mm, and add the trunk overlap. Alternatively, keep the cited arm at the
deltoid and record the cylinder (radius 0.25 against 0.2545) as the gap instead. That is a tile §2.1 question, already
named. The choice is the owner's.

### NIT

**N1. `scripts/human_archetype.py::_limbs`, thigh ring: the girth was chosen for the outcome, not for the landmark.**
`lowerthighcircumference` (408 mm) is measured just above the knee, but the ring sits at mid-thigh. The comment gives
the reason as "so the two thighs' rings don't cross". The radius, 64.9 mm, probably understates mid-thigh by about
17 mm: the mean of the furrow and lower girths gives about 82 mm, INFERRED. With that radius and the axes at ±86 mm, the
inner points would sit at y = ±4 mm and still not cross.

**Failure scenario:** a later reader takes the ring as a cited mid-thigh.

**Fix, unverified:** place the ring at the lower thigh's height, or name the girth `[engineering]` at mid-thigh.

**N2. Known gap, "Standing lean".** It does not say that the 425 mm is a **mean** from a different cohort (Duncan's
volunteers) applied to an ANSUR median. Both the generator and the test call it cited, but O194 R2 asks for "its
percentile and population named". The generator's comment names the mean. The gap should too, because the gap is what
a reader of `known_gaps.md` sees.

**N3. `docs/plans/checklists.md` "From PR 1's review" line.** Physics N7 (epidermis 0.1 mm against Torvi's reported
80 µm) and N8 (1.4 m/s, from memory) are deferred, according to the fold table, "for PR 3's validation". Their only
trigger is the in-code "to verify" text. Unlike SF4 and notes 1 and 2, they are not on the checklist line. PR 3's
author reads the checklist.

## Notes: what these numbers will break later

- **The crouch's floor band is narrow.** The floor disc a crouched body reaches has a horizontal radius of
  0.472 m under each shoulder. Straight ahead, an item's centre is grabbable from the cylinder wall (0.25 m) out to
  about 0.42 m from the feet's centre: a band about 170 mm deep. The crouched step is 70 mm, so a path planner can land
  in it. But PR 2's grab tests should put an item at the band's far edge, at about 0.42 m, as well as at 0.3 m. The
  48 mm margin at 0.3 m is all `[engineering]`.
- **Width.** `forearmforearmbreadth` (579 mm) also exceeds the 500 mm cylinder. If tile §2.1's radius is revisited,
  that column is a second data point beside the bideltoid's 509 mm.
- **Grid independence.** Still nothing here reads a cell. Reach and the cylinder check are exact integer geometry, so
  the fold adds no resolution dependence.
