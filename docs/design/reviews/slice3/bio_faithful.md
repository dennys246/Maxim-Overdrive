# Slice 3 plan: Bio-faithful integration lens (2026-12-07)

Reviewed: `docs/plans/slice3.md` at `7ff3ecc` (`git diff origin/main...HEAD`), weighted to §3.2–§3.7 and §9.
Evidence read: `CLAUDE.md`; `docs/code_review.md` (the lens brief, "Design reviews", "When the reviewers
are agents"); `docs/design/research/states_of_matter/gameplay.md` §0 and §2 and `physics.md` (the combustion row);
`docs/design/sem_stimuli.md` §3.1; `docs/design/npcs_and_sem.md` §4.6; `docs/design/reviews/slice2/bio_faithful.md`;
lessons 5, 24 and 28. Maxim read at `origin/main` `1bdae2467` via `git show` and `git grep` only: `nac.py`, `substrate_proposal.py`, `embodiment/sem.py`, `embodiment/spec.py`,
three body YAMLs and `autonomic_layer.md` about `:1230` (full paths where cited). **Limit:** no Maxim code was run (reads only were allowed);
claims about its behaviour are readings of its code.

**Verdict:** the chain idea (§3.2: Overdrive's energy becomes heat, heat is shed by body water) is faithful and worth
building. Two of the four needs are modelled on the wrong physiology in ways that change what the player is taught:
the energy store is the wrong organ for the draw and the cue, and the air need's harm is pinned on the wrong gas
in a fire-vitiated room.

Counts: **2 BLOCKER, 7 SHOULD-FIX, 3 NIT.** Every suggested fix is *unverified* unless it says otherwise.

## What holds (checked)

- Arithmetic, *verified* in Python: 1.7 MJ / 1.2 kW = 23.6 min (§3.3's "about 24"); 2% of 80 kg at
  0.6 g/s = 44 min (§3.4's "about 45"); 10 kg O₂ at 100 kW / 13.1 MJ kg⁻¹ for 6 min leaves 7.25 kg, about 15.2% O₂
  (§3.6); 100 K of plume excess at c_p ≈ 1 kJ kg⁻¹ K⁻¹ consumes about 7.6 g O₂ per kg of air, about 0.69% CO₂
  (§3.6, intake). Cellulose's 1 mol CO₂ per mol O₂ is the stoichiometry.
- Gut absorption of glucose about 1 g/min (SGLT1-limited; about 1.75 g/min with fructose added, Jeukendrup), so
  about 0.28 kW: right.
- Thirst felt from about 1–2% body-mass loss, performance down from about 2% (ACSM position stand on fluid
  replacement, 2007): right. Dehydration lowers sweat rate at a given core temperature and raises core temperature
  about 0.1–0.2 K per % lost (Montain & Coyle 1992): direction right (BF10 on its shape).
- No hypothermia in a shift: right. Out of immersion, wet cold air cools the core at most about a kelvin an hour.
- Protein's metabolizable energy: Atwater 17 kJ/g against a gross 23.6 kJ/g; the urinary loss (urea) is about
  5.2 kJ/g, about 22% of gross, and fecal loss adds about 8%. "About a quarter to urea" is close enough.
- Low O₂ is unfelt and shown only on an instrument (lessons 5 and 24): faithful as a receptor statement.
- §9's Maxim citations, checked at `1bdae2467`: the cluster-fear allowlist is `frozenset({"drive:health",
  "drive:oxygen"})` (`src/maxim/decisions/nac.py:425`); `_DRIVE_TOOL_AFFINITIES` has `hunger` (`:677`) and
  `thirst` (`:678`) as stated; `_DRIVE_CORRECTIVE_NEEDS` maps `temp` and `thermal` to `cold`
  (`src/maxim/runtime/substrate_proposal.py:61-62`) and its comment says the name carries the mapping (`:53-59`);
  `CouplingSpec` is at `src/maxim/embodiment/sem.py:146`, and `coupled_to` is only parsed
  (`src/maxim/embodiment/spec.py:297-313`), with no reader elsewhere in `src/`. Exp 60's `oxygen` is homeostatic with
  `drift_rate: 0.0`, "world-owned: the bridge writes the game's air truth"
  (`src/maxim/_data/components/bodies/minecraft_player.yaml:126-131`). The plan's reading is accurate.

## Findings

### BF1 BLOCKER: liver glycogen is the wrong store for a 1.2 kW draw, and its felt cue is the wrong one

`docs/plans/slice3.md::§3.3` (and §3.7, §9 energy row).

Three statements in §3.3 are false of a human body:
1. **The liver cannot deliver 1.2 kW.** Liver glycogen keeps blood glucose up for the brain and the rest of the body;
   it reaches working muscle only through the blood. Hepatic glucose output is about 2 mg kg⁻¹ min⁻¹ at rest (about
   0.16 g/min at 80 kg) and rises only a few-fold in hard exercise, to roughly 0.3–0.6 g/min, about 0.1 kW
   (*uncertain magnitude; the order is certain*). Overdrive needs about 4.5 g/min of glucose. A body drawing that from
   the blood empties its circulating glucose (about 4–5 g, about 80 kJ) in about a minute and goes hypoglycaemic.
   Working muscle at that power runs on its own glycogen: about 300–500 g in an untrained adult (about 5–8.5 MJ).
2. **"Hitting the wall" is muscle glycogen; hypoglycaemia is "bonking".** §3.3's empty state (Overdrive won't start,
   walking slows) is the muscle picture; the liver picture is neuroglycopenia: shakiness, sweating, hunger, then
   confusion and collapse.
3. **The resting draw on the liver is glucose, not fat.** The brain alone burns about 5 g of glucose an hour, mostly
   from liver glycogen after a few hours without food; that is why the liver store empties overnight. Omitting the
   resting draw is faithful for muscle glycogen (resting muscle barely touches it) and unfaithful for the liver.

**Failure scenario:** a player empties `E` by Overdriving, sees the hunger glyph (§3.7) and learns "Overdrive makes
me hungry, eat and it comes back". The faithful lesson is "Overdrive exhausts me (heavy limbs, the wall) and
carbohydrate, slowly, restores it". N2 then measures how well the player reads a cue that has the wrong receptor
behind it, and §8 hands Phase 5 (step 5b) that mapping. In Maxim terms the drive changes: a muscle-fuel deficit is
felt as fatigue, which `_DRIVE_TOOL_AFFINITIES` steers to `rest`/`sleep`/`sit`/`lie` (`nac.py:679-680`, `fatigue`
and `stamina`), not to `eat`. That eating restores a fatigued body has to be *learned*, not innate: that is the
faithful picture and a real test for Maxim; §9 should say so.

**Fix (unverified):** make `E` muscle glycogen (about 400 g, about 6.8 MJ, its size and scale in the data file per
S3-4) with its felt cue fatigue or heaviness, not hunger; keep the resting draw out and say why it is faithful now;
cap the refill from `G` at the gut rate as written. If the owner wants a hunger cue in the slice, it comes from the
gut store and meal timing (BF4), not from `E`. Expect N5's scale to grow about fourfold (about 106 min of held
Overdrive at faithful size).

### BF2 BLOCKER: in a fire-vitiated room, CO₂ (and in reality CO) incapacitates long before low O₂ does

`docs/plans/slice3.md::§3.6`.

The plan makes CO₂ a felt cue only and low O₂ the silent harm that collapses the player. In air vitiated by a
cellulose fire, 1 mol CO₂ per mol O₂ and the fan's linear mixing keep O₂ + CO₂ ≈ 20.9% (*verified by reasoning*:
mixing with fresh air preserves the sum). Purser's incapacitation fits (SFPE Handbook, "Assessment of hazards to
occupants from smoke, toxic gases and heat"; *from memory, check the coefficients before folding*):
t(hypoxia) = exp(8.13 − 0.54 (20.9 − %O₂)) min, t(CO₂) = exp(6.1623 − 0.5189 %CO₂) min for CO₂ above 5%. On the
sum line:

| O₂ | CO₂ | hypoxia | CO₂ |
|---|---|---|---|
| 15% (the plan's six-minute room) | 5.9% | 140 min | 22 min |
| 13% | 7.9% | 48 min | 7.9 min |
| 12% | 8.9% | 28 min | 4.7 min |
| 10% | 10.9% | 9.4 min | 1.7 min |

And a flaming fire cannot take the room far down that line: the repo's own combustion row
(`states_of_matter/physics.md`, gas-phase combustion) sets the extinction ramp at 10–15% O₂. So either the
oxygenation node's collapse band is never reached by a faithful fire (the need never bites through O₂), or the model
lets the fire burn the room below its extinction limit (unphysical). Real fire deaths are mostly CO, then heat; the
low-O₂ silent killer is faithful for inert-gas displacement (cryo N₂), which §3.6 cuts.

**Failure scenario:** the player collapses in the rack room; the log and the interview record "low O₂" as the cause
(N2); the player learns that the danger in a smoky room is the invisible O₂ the readout shows, while the felt
breathlessness was only a warning. In the body being modelled, the breathlessness *was* the dose: CO₂ at 7–9% is
itself the incapacitating agent. The slice would teach the receptor lesson (gameplay.md §2) in the one scenario
where it is wrong, and §8 would carry it to Phase 5.

**Fix (unverified):** give CO₂ a harm band as well as a felt band (air hunger from about 3–5%; impairment and then
collapse by an accumulated dose on Purser's CO₂ fit), keep hypoxia as a second accumulated dose that only matters
below the fire's extinction limit, and say in §3.6 that the fire's extinction ramp bounds O₂. Name CO as the
missing silent killer in a known-gap or the verdict, so "low O₂ silent" is not mistaken for the fire lesson. The
cue-before-harm property then holds for one agent (CO₂ felt at 3–5%, harmful from about 7%), which is the cleanest
faithful version.

### BF3 SHOULD-FIX: the chain conserves energy but not oxygen; 1.2 kW of glycogen is a maximal aerobic effort

`docs/plans/slice3.md::§3.2`, `§3.3`, `§3.6`.

Oxidizing carbohydrate yields about 21.1 kJ per litre of O₂, so 1.2 kW needs about 3.4 L/min of O₂ (*verified*
arithmetic), about the VO₂max of an average untrained 80 kg adult. A body doing that breathes hard (exercise
hyperpnoea) and makes about 3.4 L/min of CO₂. §3.2 says Overdrive draws body energy, so it inherits this, but no
section models it: Overdrive makes no breathlessness, and Overdrive in a 15% O₂ room is as strong as in the alley.
**Failure scenario:** the breathing sound and the breathlessness glyph (§3.7) mean "the air is bad" only; a player
Overdriving in clean air feels nothing that a sprinter would, and N2's readability is measured against an
incomplete cue set. **Fix (unverified):** either state the divergence as ANALOG in §3.2 (the cyberware's oxidation is
fiction and draws no breath) or couple Overdrive to an exertion term in the breathing cue and cap its draw by
inspired O₂. The room effect is negligible (about 0.08 g/s of O₂ against a 100 kW fire's 7.6 g/s), so this is about
the cue, not the room books.

### BF4 SHOULD-FIX: felt relief of hunger and thirst comes before absorption; only carbohydrate refills glycogen

`docs/plans/slice3.md::§3.3`, `§3.4`.

- Drinking relieves felt thirst within a minute or two, through oropharyngeal and gastric signals, well before plasma
  osmolality is corrected (pre-absorptive satiation of thirst, established in humans and dogs). Eating relieves felt
  hunger through gastric fill and oral cues long before glycogen moves. §3.3 ties felt hunger to `E` alone, which
  the gut refills at 0.28 kW, so a meal would leave the player hungry for many minutes; §3.4 does not say whether
  drinking lowers `D` at once or through a gut store, and S3-4 makes absorption a rate that must be real.
- An item's metabolizable energy is not all glycogen: fat cannot make net glucose, and protein's gluconeogenesis is
  slow. Moving all of `G` into a glycogen `E` overstates what a fatty item restores.

**Failure scenario:** the player eats at the stall during the quiet minute (§3.8), the hunger glyph stays, and the
player reads the cue as broken or eats again (N4's chore signature, produced by the model, not the player). For a
later Maxim NPC the per-action relief credit (`drive_comfort_progress`, `src/maxim/embodiment/sem.py`, credited per
action in `runtime/tool_dispatch.py` per its docstring) would see almost no change across the `eat` call, so eating
earns little credit; GL2c's satiation (`docs/plans/autonomic_layer.md`, about `:1230`) is the Maxim seam for the
pre-absorptive signal. **Fix (unverified):** felt hunger and thirst read the gut store and recent intake as well as the
deficit; `D` falls through a water gut store at an absorption rate written in data; only the carbohydrate share of an
item's metabolizable energy refills a glycogen `E`.

### BF5 SHOULD-FIX: sweat evaporation chills the skin as much as rain evaporation does

`docs/plans/slice3.md::§3.2`, `§3.5`.

§3.2 boils the coolant (body water, so sweat) "at the skin" into the cyberware's books; §3.5 chills the skin node by
evaporation only from outside water. Latent heat does not know where the water came from. The faithful difference
between rain and sweat is sensible (rain at night-air temperature takes heat by warming, and its flux far exceeds a
sweat rate), and wet clothing. **Failure scenario:** §3.5's trade-off ("the puddle that saves your cyberware
chills you") partly rests on an asymmetry the body lacks; a body sweating hard in cold air never cools its skin. **Fix (unverified):** one skin surface whose evaporation takes heat from the node it
wets, whatever the water's source, with rain's sensible term on top; then decide (§10 question 5) where Overdrive's
heat enters that surface.

### BF6 SHOULD-FIX: the slice's body departs from the one body model without naming it

`docs/plans/slice3.md::§3.5`, `§8`; owner `docs/design/sem_stimuli.md::§3.1`.

`sem_stimuli.md` §3.1 is the one body model (owner-ruled PH2-S2 (c)): a free core, about 80 W basal metabolism,
skin blood flow as the skin–core conductance, sweat as a commanded `sweat_rate`, shivering, 17 skin regions. The plan
uses a held core (implied by "no hypothermia" and a fixed conductance), no basal metabolism, sweat as cyberware
coolant refill and one skin node. A spike may simplify, but this is lesson 28: a world that holds the regulated
variable fixed does the body's homeostasis, and here also drops vasoconstriction, the main cold defence (constricted
skin cools *faster*). **Failure scenario:** §8 asks the verdict what Phase 5's
body "should take from the slice"; a tuning result found on a fixed-conductance, held-core body (how fast cold bites,
N5's scales) is carried into a plant that behaves differently. **Fix (unverified):** list each divergence from §3.1 in §3 as ANALOG,
and tell §8 not to transfer a number that depends on one. §10 question 5: yes, faithfully, exercise heat reaches the skin through the blood. Q4 (no meters) is faithful
(lessons 5, 24) only once the cues are right (BF1, BF2, BF4).

### BF7 SHOULD-FIX: dexterity on a mean skin node is averaging then thresholding

`docs/plans/slice3.md::§3.5`.

Manual dexterity falls when hand and finger skin cools to about 12–16 °C (tactile sensitivity near 8 °C; review by
Heus, Daanen and Havenith 1995, *from memory*). Hands cool far faster than mean skin because of vasoconstriction and
their area-to-volume ratio; when fingers reach 15 °C, mean skin may still be in the high twenties. A threshold on one
mean node is the pattern CLAUDE.md forbids ("Reconstruct, decide at the point"). **Failure scenario:** with the
threshold set at a faithful hand value the slowdown never fires in a shift; set at a value that fires, it is a tuned
number with no physiological meaning, and the verdict reads it as one. **Fix (unverified):** a hand node (or the hand
regions of §3.1's skin) carries the dexterity threshold; the mean node carries felt cold.

### BF8 SHOULD-FIX: §9's air row must say which value reaches `oxygen`

`docs/plans/slice3.md::§9`.

The row maps "Air" to `oxygen` and lists "low O₂ must stay silent" as a gap. `drive:oxygen` is on the cluster-fear
allowlist (`nac.py:425`) and is homeostatic with pain below its comfort band (`minecraft_player.yaml:126-131`), so
whatever the world writes there is felt as pain and booked as situation fear. The natural reading of the table
writes the oxygenation node to it, which is the felt-low-O₂ caricature §3.6 forbids. **Failure scenario:** a later
NPC body wires the oxygenation node to `oxygen`; an NPC in a cryo-N₂ room (Phase 2 gases) feels pain and learns
fear of a hazard no human feels. **Fix (unverified):** the row states that `oxygen`'s felt value is air hunger from
inspired CO₂ (and later exertion and breath-holding, Exp 60's case), and that the
oxygenation node feeds no drive, only the impairment and collapse bands and the readout. P-B (an `air_hunger` drive)
stays the named upstream route; per CLAUDE.md the upstream lane searches again before filing.

### BF9 SHOULD-FIX: the oxygenation lag is a rate, so S3-4 forbids tuning it

`docs/plans/slice3.md::§3.6`, `§1::S3-4`.

S3-4 lets only store *sizes* scale; §3.6 says the lag is "tuned, about a minute". The faithful lag is set by lung
washout (functional residual capacity over alveolar ventilation, about 2.5 L / 4–5 L min⁻¹, about 30 s at rest and
shorter under the hyperventilation that CO₂ drives) plus lung-to-brain circulation (under 10 s) (*uncertain
magnitudes, right order*). **Failure scenario:** the lag is tuned up for readability, and the verdict reports a
time-to-collapse that no body has. **Fix (unverified):** derive the lag from those terms with ventilation rising with
CO₂, write the source beside it in data, and leave it unscaled.

### BF10 NIT: dehydration's effect is graded from about 1%, not a step at 2%

`docs/plans/slice3.md::§3.4`. Montain & Coyle (1992) found core temperature and heart rate rising linearly with the
percentage lost; a step at 2% puts a cliff in the cyberware's trip time that the body does not have. Grade the
evaporation cap's fall with `D`.

### BF11 NIT: §9's warmth and energy rows

`docs/plans/slice3.md::§9`. §3.5's node is skin, and the core does not move in a shift, so the drive is `thermal`
(a skin sub-sensor, as `arms.thermal`), not `core_temperature`; `_DRIVE_CORRECTIVE_NEEDS` maps both substrings to
`cold` (`substrate_proposal.py:61-62`), so nothing breaks, but the row names the wrong receptor. The energy row
should say the world writes the deficit (`hunger` rises as `E` falls); entropic "up" drives get no derived
corrective need (`corrective_need_intensity`, `sem.py:290`) and are read raw, which works only while the value is
in [0, 1].

### BF12 NIT: the stall's food is mostly water to the fire

`docs/plans/slice3.md::§3.1`, `§3.3`. Food is 50–90% water, a latent sink, so the stock slows the stall's fire more
than it feeds it; "metabolizable energy" and "fire fuel" diverge far more than protein's urea share. Physics owns
it.

## Rules for Maxim

World owns exchange, dose and damage and Maxim owns the feeling: §9's design follows this (`world_set_axis`,
`drift_rate: 0`), and BF8 is the one place where it could leak. Search before asks: §9 cites what it searched and rightly
files no ask. No NPC future bar is set. One
pushback candidate, not yet evidence: `CouplingSpec` is parsed and never read, so every coupling a body needs
(dehydration and sweat, fatigue and fuel) lives in the world; right for an exchange; the verdict should record whether
any coupling built is a *feeling* coupling Maxim would need.
