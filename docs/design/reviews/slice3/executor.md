# Slice 3 plan review: Executor

Lens: Executor (for a design: are the document's claims about the existing code, data, other documents and its
numbers true?). Reviewer: one independent reader. Document: `docs/plans/slice3.md` at `7ff3ecc` (`git diff
origin/main...HEAD`, one file). Evidence read: `CLAUDE.md`; `docs/code_review.md`; `docs/plans/slice2.md`;
`docs/plans/next_steps/slice2.md`; `docs/design/reviews/slice2/rulings.md`, `physics.md` (C6, C7, R1–R6) and the
slice 2 lens reports' notes on the baseline; `docs/plans/vertical_slice_verdict.md`; `spikes/slice/data/body.yaml`,
`spikes/slice/slice_server/heat_debt.py`, `spikes/slice/tests/conftest.py`; `docs/roadmap.md`;
`docs/design/research/states_of_matter/gameplay.md` §2; `docs/design/research/signals/maxim_senses.md`;
`docs/design/sem_stimuli.md` §3.1; decision records O6, O116. Maxim read only through `git show` / `git grep` at
`1bdae2467` (which is Maxim `origin/main` today): `src/maxim/decisions/nac.py`,
`src/maxim/runtime/substrate_proposal.py`, `src/maxim/embodiment/sem.py`, `src/maxim/embodiment/spec.py`, the
`infant_humanoid`, `base_humanoid` and `minecraft_player` bodies, `docs/plans/autonomic_layer.md`,
`docs/plans/latent_forward_model.md`.

## Verdict

The citations to Maxim are accurate, and most of the plan's physiology and combustion constants are right. Two
things are wrong. First, the plan's air need assumes a body can stand in the data center's room and that a fire can
burn there. The documents the plan cites say neither can happen: the owner ruled the wall a barrier and not fuel,
and the door is cut until K1 lands. Second, three of the plan's numbers come from the wrong rate, the wrong heat
share or an unstated fan state. Each is off by a factor of 1.4 to 6, and in the plume case the error turns the
conclusion around. The energy books test in §5 also cannot pass as written.

Counts: 1 BLOCKER, 4 SHOULD-FIX, 7 NIT.

## What I checked and found true

Arithmetic, done here:
- **The energy store.** 100 g × 17 kJ/g = 1.7 MJ. At 1,200 W that lasts 1,417 s, or 23.6 min: "about 24 minutes" holds.
- **Gut absorption.** 1 g/min × 17 kJ/g = 283 W: "about 0.28 kW" holds. That is short of 1.2 kW, as the plan says.
- **The water deficit.** 1% of 80 kg is 0.8 L, and 2% is 1.6 L. 1.6 kg ÷ 0.6 g/s = 2,667 s = 44 min. The arithmetic
  holds, but the rate it uses is the wrong one (E2).
- **Huggett's constant** is 13.1 MJ per kg of O₂. Cellulose burns as C₆H₁₀O₅ + 6 O₂ → 6 CO₂ + 5 H₂O, which is one
  mole of CO₂ per mole of O₂.
- **The room's O₂.** The room is 36 m³ (`physics.md` C6: 3 × 4 × 3 m). At 1.2 kg/m³ that is 43 kg of air, and at a
  mass fraction of 0.232 it holds 10.0 kg of O₂ (312 mol out of 1,492 mol of gas). A 100 kW fire burns 100 ÷ 13,100
  = 7.63 g/s of O₂. To reach 15% by volume at constant moles, 88 mol (2.82 kg) must go, which takes 369 s = 6.2 min.
  This holds with the fan off (E3).
- **Protein's loss to urea** is about 22% of its heat of combustion ("about a quarter"). Glycogen is about
  17 kJ/g. Dyspnoea from 3–5% CO₂ matches `gameplay.md` line 100.

Repo citations:
- **Exist and say what the plan says:** S2-5 (`slice2.md` §1); `slice2.md` §9.3's closed scene; the roadmap's
  "The game's premise and objective" (`roadmap.md:8`); O116 (an id outside a step's block is asked of the owner);
  `next_steps/slice2.md` "Scope", which lists the gate wiring and `_no_real_pacing`
  (`spikes/slice/tests/conftest.py:20`).
- **Also accurate:** `gameplay.md` §2 (low O₂ is silent, CO₂ air hunger is felt, P-B); `maxim_senses.md` (the Exp 60
  pattern, `world_set_axis`, `drift_rate: 0`); `sem_stimuli.md` §3.1 (the plant); OD-C12 and R-2 (`roadmap.md:351`);
  physics.md R1, R2 and R4 (adopted by rulings R3) and C7.
- **Slice 1's data:** `overdrive_w` 1,200, `latent_j_kg` 2.26e6, `coolant_refill_kg_s` 1e-4, `puddle_refill_kg_s`
  0.01 and `evap_max_kg_s` 6e-4 are as the plan names them (`body.yaml`).

Maxim at `1bdae2467`, every §9 citation:
- Maxim `origin/main` `1bdae2467`, `src/maxim/decisions/nac.py:425`: the fear allowlist is
  `{"drive:health", "drive:oxygen"}`.
- `nac.py:678`: `thirst` → `drink`, `water`.
- `substrate_proposal.py:53-59`: the "drive-NAME substring map" comment.
- `substrate_proposal.py:61-62`: `temp` and `thermal` → `cold`.
- `substrate_proposal.py:114`: raw drive values go into `drives`.
- `embodiment/sem.py` `corrective_need_intensity`: a homeostatic drive yields a need only below its set point, so
  heat yields none, as the plan says.
- `coupled_to` is parsed at `embodiment/spec.py:297-313` and read nowhere else in `src/`.
- `infant_humanoid.yaml`: `hunger` and `thirst` are entropic with direction up.
- `autonomic_layer.md:1230` has the cradle's hunger and thirst satiation.
- `latent_forward_model.md:1906-1913` has the keyword confound.

## Findings

### E1 BLOCKER: `docs/plans/slice3.md::§3.6` (with §2 N1, §7's floor): no body can breathe the room's air, and no fire can burn in the room

The plan has the room's O₂ fall when "a fire in the room (the wall burned through, slice 2 R3, or one the player
kindles)" burns. The body "reads the air of the zone it is in", and N1's example is "leaving the rack's room to
breathe". Neither source of a room fire exists in the documents the plan cites:
- **The wall can't burn through.** `rulings.md` R3 adopts physics R1, R2, R4 and R5 only. It says: "The wall is a
  barrier, not fuel. Burn-through and smoke wait." Physics R3 (burn-through) was not adopted.
- **The player can't get in.** `next_steps/slice2.md` cuts the door until K1, which lands after 5b. The room's air
  then "loses heat through the fan alone", so it has no opening. Without an opening the player can't enter to kindle
  a fire or to breathe. The plan itself says "without a door (K1) nothing else does".

**Failure scenario.** Week 1 builds room O₂ and CO₂ with their closed forms, and the tests pass. Then week 2 finds
the room unreachable and fireless in play. The only route left is intake products, which §3.6 says are too weak to
matter. Air is in the cut list's floor, and N1's own example can't occur, so the verdict reports a null on air that
the scene could never have produced.

**Fix (unverified).** Before code, decide where a body can meet bad air in slice 2's scene as folded: a doorway (a
vent the room node must then model), waiting for K1, or an air hazard in the alley. Make the floor and N1's example
match that decision.

### E2 SHOULD-FIX: `docs/plans/slice3.md::§3.4`: the water deficit grows six times slower than the plan says

"Performance falls from about 2%, which takes about 45 minutes at slice 1's evaporation cap (0.6 g/s)." The cap is
not the sustained rate. In `heat_debt.py:74-75` the body refills coolant at `coolant_refill_kg_s` = 0.1 g/s, and
coolant is clamped at 30 g. Under §3.2, body water drawn is the refill, so the deficit can rise no faster than
0.1 g/s. Boiling at 0.6 g/s drains the 30 g buffer at a net 0.5 g/s, which empties it in 60 s. After that,
evaporation is held to the refill rate.

The arithmetic at the real ceiling, with the cyberware boiling without a break:
- 0.8 L (thirst) ÷ 0.1 g/s = 8,000 s = 2.2 h
- 1.6 L (2%) ÷ 0.1 g/s = 16,000 s = 4.4 h

Play doesn't boil without a break: Overdrive trips after about 2.8 min held (`body.yaml`), and free play held it
0–13 s a minute. So 4.4 h is a lower bound.

**Failure scenario.** §3.4's coupling ("past 2%, the evaporation cap falls") never fires at a faithful size in a
three-drill shift. Week 1's exit test ("trips sooner when dehydrated") passes only with a large scale, and N5 starts
from a figure six times too low.

**Fix (verified by the arithmetic above against `heat_debt.py:74-81`).** State the rate as
`coolant_refill_kg_s` (2.2 h to thirst, 4.4 h to 2%). Or, if sweating should be faster, say that the refill rate
changes, since that is a slice 1 tunable.

### E3 SHOULD-FIX: `docs/plans/slice3.md::§3.6`: the six-minute estimate assumes the fan is off, and slice 2's own numbers say heat kills first

The same paragraph says the fan exchanges room air, then gives "about 15% in about six minutes", which holds only
with the fan off. With slice 2's fan on (0.5 m³/s, `physics.md` C6), the fan moves 0.6 kg/s of air, or 20.7 mol/s.
O₂ use is 0.238 mol/s. At steady state the CO₂ fraction is 0.238 ÷ 20.7 = 1.15%, and O₂ settles near 19.7%: never
near 15%.

Heat on C6's own constants (C_air 4.3×10⁴ J/K, UA 100 W/K):
- **Fan on:** the room settles at 100 kW ÷ 700 W/K ≈ +140 K.
- **Fan off:** τ = 430 s, and after 360 s the room is 1,000 K × (1 − e^(−0.84)) ≈ +570 K.

Slice 3 gives the body no heat harm, only the cyberware's trip and the skin's warmth.

**Failure scenario.** With the fan running, a room fire never yields an air cue. With the fan off, a player stands in
air hundreds of kelvin hot and is warned only by the O₂ readout and CO₂. The test in §5 ("a linear fall with it
off") checks the numbers, but a playtester learns a false lesson: that a burning room is an oxygen problem rather
than a heat one.

**Fix (unverified).** Say the six minutes is fan-off, and give the fan-on floor. Then decide how the body meets air
temperature before using the room fire as the air scenario.

### E4 SHOULD-FIX: `docs/plans/slice3.md::§3.6` (second item) and `§5`: the plume's CO₂ is understated, and the 100 K example isn't the number slice 2 computed

"At 100 K of excess that is only about 0.7% CO₂." The arithmetic, with c_p ≈ 1.0 kJ/kg·K:
- 100 kJ per kg of gas ÷ 13,100 kJ per kg of O₂ = 7.6 g of O₂ = 0.238 mol
- 0.238 mol ÷ 34.5 mol of air per kg = 0.69%

That counts only the heat the plume carries. C7, which the plan cites, uses the convective power Q_c = 0.7 Q. Huggett
counts all the heat released, so the products per kelvin are 1/0.7 times higher, about 1.0% at 100 K.

And 100 K is not slice 2's number. C7 computes about 390 K on the axis 2 m above the virtual origin at 350 kW:
- 390 K × 1.0 ÷ 13,100 = 29.8 g of O₂ per kg = 2.7%
- 2.7% ÷ 0.7 = 3.9%

That sits inside the 3–5% dyspnoea band the plan cites. With the fan's 72 s exchange time (36 m³ ÷ 0.5 m³/s), the
room tends toward the intake's air.

"Through the intake the threat is heat and smoke, not air" is therefore not shown. And smoke is ruled out of slice 2
("Burn-through and smoke wait", `rulings.md` R3).

**Failure scenario.** §5's test "intake products against hand values from Huggett's constant" is written to the
0.7% figure and locks in the missing 1/0.7. Then the cut list drops the intake's products as unimportant, which
removes the only air path the scene can reach (E1).

**Fix (verified by the arithmetic above; the 0.7 share is `physics.md` C5/C7's).** Divide by the convective share,
and quote the intake excess C7 actually gives at the intake's placed position.

### E5 SHOULD-FIX: `docs/plans/slice3.md::§5` (with §3.3): the energy books test can't pass as written

"Drawn from `E` equals heat into the cyberware node." The node also takes fire radiation
(`heat_debt.py:70`: `radiant_w_m2 * radiant_area_m2`). It also takes each Overdrive strike's
`overdrive_heat_j` = 6 kJ as a burst through `add_heat` (`body.yaml` strike, `heat_debt.py:89`). §3.3 has Overdrive
draw from `E` only "at `overdrive_w`".

**Failure scenario.** Either the test fails whenever a fire is near, or the builder narrows it without saying so.
Separately, each Overdrive strike creates 6 kJ of heat that `E` never pays for. That breaks §3.2's "energy
conservation is the link" for the one Overdrive act that does damage.

**Fix (unverified).** Make the books "drawn from `E` equals Overdrive's power plus strike heat", and say whether
strikes draw from `E`.

### E6 NIT: `docs/plans/slice3.md::§3.2`: "Slice 1's coolant boils at the skin"

In slice 1 the coolant boils in the cyberware's lumped node (`heat_debt.py:9-11, 79-81`). There is no skin. The new
skin node (§3.5) gets none of that cooling, which open question 5 half-raises. Say "in the cyberware node".

### E7 NIT: `docs/plans/slice3.md::§3.1`: rain at the awning gap is not new

Slice 1's puddle is already "rain under the awning gap" (`heat_debt.py:10-11`). "Added: … rain at the puddle's
awning gap" overstates what is new. What is new is the rain wetting the skin.

### E8 NIT: `docs/plans/slice3.md::§3.3`: "slice 1's free play held it about 0.2 s a minute"

Session 2, free play on the current rule, ran 13.1 s/min (`vertical_slice_verdict.md:35`). The slice 2 Executor,
Architecture, Client and Game design reports all flagged this same misquote. At 13.1 s/min, `E` empties in
1,417 ÷ 13.1 ≈ 108 min of play. The conclusion that `E` needs a scale still holds for a shift, but the baseline
should be quoted as the verdict gives it.

### E9 NIT: `docs/plans/slice3.md::§3.1, §3.5, §3.6`: "slice 2 R1/R2/R3/R4" are ambiguous

`rulings.md` also numbers R1–R9, and its R2 (the `src/` change) and R4 (pain) differ from physics.md's R2 (line of
sight) and R4 (the stall). Write "physics.md R4". This ambiguity is how E1's "R3" slipped through: physics R3 was
proposed, and rulings R3 rejected its burn-through.

### E10 NIT: `docs/plans/slice3.md::§9`: two Maxim line citations point one line off their target

- `nac.py:676` is the opening of `_DRIVE_TOOL_AFFINITIES`; `hunger` is on line 677.
- "Parsed (`embodiment/sem.py:146`)" cites the class definition; the parsing is `embodiment/spec.py:297-313`.

The claims themselves hold.

### E11 NIT: `docs/plans/slice3.md` (whole): 2,498 words against a 2,500 budget

Measured by `wc -w`. Any fold that adds text, including the fixes above, must cut the same amount.

### E12 NIT: `docs/plans/slice3.md::§3.3`: "a meal restores you between drills", and "hitting the wall"

At the unscaled gut rate, the quiet minute between drills (§3.8) moves 17 kJ into `E`. That is about 14 s of
Overdrive, and 1% of `E` at its faithful size. The claim holds only after `E` is scaled down, so say so.

"Hitting the wall" usually names muscle-glycogen depletion. An empty liver store gives low blood sugar (the
"bonk"). Either word works for play, but the faithful label goes with the store.
