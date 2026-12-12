# Slice 3 plan review, delta round 1: Executor

Lens: Executor (are the document's claims about existing code, data, documents and its numbers true?). One
independent reader. Diff under review: `git diff 04ae842..c9aef60` (`docs/plans/slice3.md`,
`docs/design/reviews/slice3/fold.md`). Round-1 report: `executor.md` in this folder.

Evidence read: `CLAUDE.md`; `docs/code_review.md`; the fold record; `spikes/slice/data/body.yaml`, `fuel.yaml`;
`spikes/slice/slice_server/heat_debt.py` (`step`, `_evaporated_kg_s`, `add_heat`); `docs/plans/slice2.md` §3;
`docs/plans/next_steps/slice2.md`; `docs/design/reviews/slice2/physics.md` C6, C7, R1;
`docs/design/research/states_of_matter/physics.md:29, 165`; `docs/design/sem_stimuli.md` §3.1;
`docs/design/kinematics.md` §1.3, §7.1; `docs/plans/vertical_slice_verdict.md`;
`docs/design/reviews/slice_week4/playtests.md:23-25, 112, 156`. Maxim read only through `git show` / `git grep` at
`1bdae2467` and at today's fetched `origin/main` (`dfe276222`). One throwaway script re-ran slice 1's cyberware node
in the scratchpad (not committed): trip time against the refill rate and the evaporation cap.

## Status of my round-1 findings

| Id | Sev. | Status | Evidence from the tree |
|---|---|---|---|
| E1 | BLOCKER | fixed | §1 S3-2 starts after K1 (`kinematics.md` §7.1), so the room is reachable; §3.5 drops burn-through and says "kindled there". What is left (nothing in the room to kindle) is a defect in the folded text: DE1 below |
| E2 | SHOULD-FIX | fixed | §3.3 names `coolant_refill_kg_s`, 1e-4 kg/s × 3,600 = 0.36 L/h, as `D`'s Overdrive source; rests carry the rest. The evaporation cap is no longer the coupling, and my rerun confirms the replacement (below) |
| E3 | SHOULD-FIX | fixed | §3.5 states the fan-on steady state; §3.4 adds burning pain and heat harm, and the skin node exchanges with the air. The 19.7% figure is unanchored in the folded text: DE2 |
| E4 | SHOULD-FIX | open | The 1/0.7 total-heat factor is folded and correct. The other half is not: 390 K is C7's *centreline* excess at Q_c = 350 kW, 2 m above the virtual origin. C7 itself says 1 m off the axis gets under 0.1% of it and "the intake's position decides everything". §3.5 calls 390 K "C7's own intake excess", which C7 never computes. My round-1 fix asked for the excess at the intake's placed position. Trigger to close it: §3.5 states where the intake sits relative to a fire, and the excess C7 gives there |
| E5 | SHOULD-FIX | fixed | §3.2 "drawn from `M` = Overdrive heat + strike energy + strike heat; fire radiation into the node is outside", and §5 "strikes are paid". It matches `heat_debt.py:68` (radiation into the node) and `body.yaml` (`overdrive_energy_j` 120,000, `overdrive_heat_j` 6,000) |

NITs (the author's call): E6 taken (§3.3, "inside the cyberware node"). E7 taken (§3.1, "rain stays slice 1's").
E8 taken: §2's 13.1 and 0.0–0.15 match the verdict's table. E9 taken (citation key). E10 taken: `nac.py:677-678`
and `spec.py:297-313` are right at `1bdae2467`. E11: now 2,490 words. E12 taken (the "wall" is now `M`'s).

## The fold's new numbers, checked

**Muscle glycogen, 400 g, 6.8 MJ.** 400 × 17 kJ/g = 6.8 MJ. A size near 400 g is the usual textbook figure for an
adult. Holds. At `overdrive_w` alone, 6.8 MJ ÷ 1,200 W = 5,667 s = 94 min of held Overdrive. That figure feeds DE3.

**Liver glycogen, 100 g, 1.7 MJ, resting draw 45 W, 2 mg/kg/min, "about half a day".**
2 mg/kg/min × 80 kg (`body.yaml` `mass_kg`) = 160 mg/min = 9.6 g/h. At 17 kJ/g that is 163 kJ/h = 45.3 W.
1.7 MJ ÷ 45.3 W = 37,500 s = 10.4 h. The arithmetic holds. What it is a rate *of* does not: DE4.

**Gut, 1 g/min, 0.28 kW.** 17,000 J ÷ 60 s = 283 W. Holds (unchanged from round 1).

**Resting water loss, 0.1 L/h.** Insensible loss of about 0.7–0.9 L/day plus urine of about 1.5 L/day is
2.2–2.4 L/day, or 0.09–0.10 L/h (textbook ranges, from memory). Holds. An 8 h rest gives 0.8 L, which is the 1%
thirst point exactly.

**Coolant refill, 0.36 L/h, "within the range of real sweat rates".** 1e-4 kg/s × 3,600 s = 0.36 kg/h. Real sweat
rates span roughly 0.3 to over 2 L/h in exertion (from memory). 0.36 L/h is at the low end but inside the range.
Holds.

**The coupling, "trip time monotonic in `D`", "lowering the cap is not monotonic".** I re-ran `heat_debt.step` with
`body.yaml`'s constants: Overdrive held, 20 °C still air, 0.1 s ticks, time to 85 °C.
- Refill 1.0, 0.8, 0.6, 0.4, 0.2, 0 (×1e-4 kg/s): 167.7, 159.4, 152.0, 145.2, 139.1, 133.6 s. That is monotonic.
- Cap 6, 5, 4, 3, 2, 1, 0.5, 0 (×1e-4 kg/s): 167.7, 167.7, 170.1, 176.0, 121.9, 89.0, 79.0, 71.2 s. That is not
  monotonic.

Both claims hold. The 167.7 s base also matches `body.yaml`'s "about 2.8 minutes". Note the coupling's whole range:
full dehydration shortens the trip by at most 34 s (20%).

**Fan-on O₂ about 19.7%.** For a 100 kW fire (my round-1 case): 100 ÷ 13,100 = 7.63 g/s of O₂ = 0.238 mol/s. The
fan moves 0.5 m³/s × 1.2 kg/m³ = 0.6 kg/s = 20.7 mol/s. 0.238 ÷ 20.7 = 1.15%, so O₂ is 20.9 − 1.15 = 19.75%. That
holds for 100 kW, but the plan never says 100 kW: DE2.

**Intake CO₂ about 3.9% at about 390 K.** Total heat per kg of plume gas is 390 kJ ÷ 0.7 = 557 kJ. 557 ÷ 13,100 =
42.5 g of O₂ = 1.33 mol per kg, and 1.33 ÷ 34.5 mol per kg = 3.85%. That is O₂ *consumed*. Times §3.5's own
0.95 mol CO₂ per mol O₂, it gives 3.66% CO₂. With c_p for gas near 700 K (about 1.07 kJ/kg·K) it gives 3.9%. So
"about 3.9%" holds only with a hot-gas c_p the plan doesn't state; about 3.7% is the plain figure. It is still above
the 3% onset either way (NIT DN1). The position problem is E4.

**0.95 mol CO₂ per mol O₂ for wood.** Dry wood is about C 50%, H 6%, O 44% by mass. Per 100 g that is 4.17 mol of C,
6 mol of H and 2.75 mol of O. O₂ needed = 4.17 + 6/4 − 2.75/2 = 4.29 mol. CO₂ = 4.17 mol, so the ratio is 0.97. With
complete combustion, "about 0.95" holds.

**The extinction ramp's source.** `states_of_matter/physics.md:165`: f(X_O2) = clip((X − X_lo)/(X_hi − X_lo), 0, 1)
with X_lo = 0.10 and X_hi = 0.15. That matches §3.5. The source marks the limits "conflicting" (a CFAST default of
10% against falloff below 15%) and says to "cite both" in data. §3.5 doesn't carry that (NIT DN2).

**About 1 ms per tick, about 36 s per world hour.** `playtests.md:23-25`, slice 1's `Sim.step` thread CPU: p95
0.36–0.45 ms with zero to two fires, max 0.79 ms. The tick is 100 ms (verdict §4), so an hour is 36,000 ticks,
and 36,000 × 1 ms = 36 s. Holds as a rounded upper bound. The session-level "max 6.5 ms" includes encoding and the
socket, which a rest needn't do. An 8 h rest is about 4.8 min of wall time.

**Lung washout, about 30 s.** FRC of about 2.4–3 L over alveolar ventilation of about 4.2–5 L/min gives τ ≈ 29–43 s.
Adding a lung-to-brain circulation time of about 6–8 s puts the sum nearer 35–50 s (physiology textbook ranges, from
memory). "About 30 s" is the low end of the washout alone, not washout plus circulation as §3.5 says (NIT DN3).

**Overdrive's O₂ demand, about 3.4 L/min at 1.2 kW.** 1,200 W × 60 s = 72 kJ/min. Carbohydrate gives about
21.1 kJ per L of O₂, and 72 ÷ 21.1 = 3.41 L/min. Holds, if `overdrive_w` is read as metabolic power.

**Maxim citations, at `1bdae2467`.**
- `nac.py:425`: `DEFAULT_CLUSTER_FEAR_FAILURE_MODES = frozenset({"drive:health", "drive:oxygen"})`. Correct.
- `nac.py:677-679`: `hunger` → eat, …, food; `thirst` → drink, water, consume; `fatigue` → rest, sleep, sit, lie.
  Correct.
- `embodiment/spec.py:297-313`: `coupled_to` is parsed into `CouplingSpec`. `git grep coupled_to` in `src/` finds
  only that and the field at `sem.py:244` ("1.0 interface, deferred"), so "never read" holds. Correct.
- The `thermal` → warm/fire affinity backs "a cold need, heat none", together with round 1's
  `corrective_need_intensity`.

Maxim `origin/main` has since moved to `dfe276222`. That commit changes `spec.py` (+6 lines) but not `nac.py`, and
the cited lines still hold there. §9 says "At Maxim `origin/main` `1bdae2467`", which is true only as a pinned
commit (NIT DN4).

**Word count.** `len(text.split())` gives 2,490 (it was 2,498 at `04ae842`), and `wc -w` agrees. Under 2,500, with
10 words left.

**Other fold claims that hold.** §2's slice 1 baseline matches the verdict. §3.9's divergences match
`sem_stimuli.md` §3.1: a free core, about 80 W basal, skin blood flow as the conductance, sweat, and a skin of 17
regions and 58 points. The dexterity threshold of about 12–16 °C hand skin is the usual cited range. "CO incapacitates
first" is the usual finding for real fires.

## New findings

### DE1 SHOULD-FIX: `docs/plans/slice3.md::§3.5` (with §1 "What changes from slice 2"): there is nothing in the room to kindle

§3.5's air need rests on "a fire in the room, kindled there". Slice 2's room holds a rack, a fan, a sprinkler head, a
door and a camera (`slice2.md` §3.1). Its only fuel objects are the dumpster and the wall (§3.2), and both are
outside the room. Slice 1's `kindle` lights only a fuel object listed in data (`fuel.yaml` `objects`). §1's list of
"what changes from slice 2", which §1 says is stated because N3 is confounded by it, names no fuel in the room. The
0.95 mol figure is "for wood", but no wood is in the room.

**Failure scenario.** Week 1 builds the room's O₂ and CO₂ closed forms, and they pass. In week 2 the player enters
through the K1 door and presses F. `kindle` finds no fuel object in reach, and the room's air never changes. Air sits
on §7's floor, yet it is exposed only through the intake. That path is first on the cut list, and its 3.9% rests on
a centreline the intake may not sit on (E4). N0 then scores air *untested* for a reason the scene guaranteed.

**Fix (unverified).** Name the room's fuel object (what it is, its mass and burnable share) in §3.1 and in §1's list.
Or say the room fire comes from elsewhere.

### DE2 SHOULD-FIX: `docs/plans/slice3.md::§3.5`: "With the fan on, O₂ settles near 19.7%" holds only for an unstated 100 kW fire, and slice 1's fuel burns at about 350 kW

The 19.7% is my round-1 example for 100 kW. The plan gives no fire power. Slice 1's fuel grows to "~350 kW in
about 90 s" (`fuel.yaml` `growth_s` comment), and a crate measured 401 kW at its peak (`playtests.md:23`). At 350 kW:
- **Fan on.** O₂ use is 350 ÷ 13,100 = 26.7 g/s = 0.835 mol/s. Over the fan's 20.7 mol/s that is 4.0%, so O₂
  settles near 16.9% and CO₂ near 3.8%. The room heats by 350 kW ÷ 700 W/K ≈ +500 K (C6's UA plus ṁc_p).
- **Fan off.** Reaching 15% takes 2.82 kg ÷ 26.7 g/s = 106 s. By then the room is 3,500 K × (1 − e^(−106/430))
  ≈ +760 K.

**Failure scenario.** The builder writes §5's "room O₂ fan on" closed-form test to the plan's 19.7%, with a 100 kW
source, while the shipped fuel burns at 350 kW. The test passes and play differs. The cue the plan promises ("the AI
cutting the fan … is the hazard") doesn't show either. At slice 1's fire scale, the room is lethal by heat with the
fan on *or* off, long before O₂ matters. So the oxygen readout and its alarm are a decoration in exactly the scenario
§3.5 builds them for.

**Fix (verified arithmetic only).** State the room fire's power with the 19.7%, or quote the figure at the room
fuel's own power (DE1). Say which harm arrives first at that power.

### DE3 SHOULD-FIX: `docs/plans/slice3.md::§3.2`: fatigue can't reach its band in a shift, and rests refill `M` instead of draining it

The fold answers "no need bites in ordinary play" (G1) with rests (owner ruling 1). That works for hunger (`L`
drains at 45 W), thirst (0.1 L/h) and cold. It doesn't work for fatigue. `M` pays only Overdrive and strikes, and
§3.2 has it refill from `L` "mostly during rests". The heaviest slice 1 session (session 2: 7.8 min, 13.1 s/min, 7
Overdrive strikes, `playtests.md:112`) would draw:
- held Overdrive: 102 s × 1.2 kW = 123 kJ
- strikes: 7 × 126 kJ = 882 kJ
- total: about 1.0 MJ, or 15% of `M`

Three such drills draw 44% of `M` at most, with partial refills in between. Emptying `M` takes 94 min of held
Overdrive. Overdrive trips after 168 s held (rerun above) and stays tripped for 10 s. Note also that strike energy,
120 kJ each, is the gamey world value, not a punch. It is 88% of the draw, so fatigue depends on how often the
player strikes, not on how much they run.

**Failure scenario.** N0 scores fatigue *untested* in every session by construction. Week 1's exit "a scripted
shift: Overdrive empties `M`" can pass only with a script that holds Overdrive in the puddle (where the node never
trips) for an hour and a half of world time. The test is green, and it says nothing about the played shift.

**Fix (unverified).** State fatigue's warning band as a fraction of `M` and compute whether a shift reaches it. Or
say plainly that fatigue is expected to stay untested in slice 3, and drop it from the week-1 exit.

### DE4 SHOULD-FIX: `docs/plans/slice3.md::§3.2`: the resting draw on `L` uses the whole of hepatic glucose output, of which glycogen supplies only part

About 2 mg/kg/min is the liver's total glucose output after an overnight fast. Much of it is gluconeogenesis from
lactate, glycerol and amino acids. In the NMR studies of fasting (Rothman et al., *Science* 1991, from memory,
unverified here), net glycogenolysis supplies roughly a third of output. Liver glycogen lasts on the order of a day,
not half of one. §3.2 draws the whole 45 W from `L`. That makes it last 10.4 h, and an 8 h rest drains about 77% of
it. At a third of the rate, `L` lasts about 30 h, and an 8 h rest drains about 25%.

**Failure scenario.** S3-4 promises "every rate its faithful value". At the plan's rate, hunger bites after one rest,
and N5's "did waking hungry feel earned?" is asked of a body that empties its liver about three times faster than a
real one. Week 3 freezes that rate, and the verdict credits "faithful" needs.

**Fix (unverified).** Draw only the glycogenolytic share from `L`, with its source in the data file. Or state the
whole-output draw as a divergence in §3.9.

### NITs

- **DN1** `§3.5`: "about 3.9% CO₂" is the O₂ consumed at c_p = 1.0. CO₂ at the plan's 0.95 is 3.7%, unless a
  hot-gas c_p is stated.
- **DN2** `§3.5`: the ramp's limits are marked "conflicting, cite both" in their source. The plan's "in data,
  sourced" covers only the CO₂ yield.
- **DN3** `§3.5`: "about 30 s" is the washout alone. Washout plus circulation is nearer 35–50 s (from memory).
- **DN4** `§9`: "Maxim `origin/main` `1bdae2467`". `origin/main` is now `dfe276222`. Say "at Maxim `1bdae2467`".
- **DN5** `§3.5`: "with the AI's fan off and the door shut". `kinematics.md` §1.3 leaves the AI locking the door
  undecided, and K1 lets any actor in reach shift it. The AI can't keep the door shut, so the fan-off fall depends on
  the player shutting it.

## Counts

Round 1 (E1–E5): 4 fixed, 1 open (E4), 0 deferred, 0 rejected. New: 0 BLOCKER, 4 SHOULD-FIX (DE1–DE4), 5 NIT
(DN1–DN5).
