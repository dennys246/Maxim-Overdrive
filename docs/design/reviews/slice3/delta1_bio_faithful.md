# Slice 3 plan: Bio-faithful integration lens, delta round 1 (2026-12-07)

Reviewed: the fold of round 1, `git diff 04ae842..c9aef60` (`docs/plans/slice3.md`, and the author's record
`docs/design/reviews/slice3/fold.md`), against my round-1 report `bio_faithful.md` in this folder. Maxim read at
`origin/main` `1bdae2467` via `git show` only (`src/maxim/decisions/nac.py`, `src/maxim/embodiment/sem.py`,
`src/maxim/runtime/substrate_proposal.py`); no Maxim code was run. Values marked *from memory* need checking against
their source before a fold uses them. Every proposed fix is *unverified* unless it says otherwise.

**Correction of my own round-1 claim, first.** Round 1's "What holds" said "No hypothermia in a shift: right. Out of
immersion, wet cold air cools the core at most about a kelvin an hour." That held for a shift of played minutes. The
owner's ruling of 2026-12-07 makes a shift include rests of hours of world time, and the plan's own example is a rest
under the rain at night (§3.8). Over hours, a wet, inactive body in cold air can become hypothermic, so the claim no
longer holds for the plan as folded. BFD3 below carries it.

The owner's ruling (needs bite through fast-forwarded rests, nothing scaled) is a decision and not reviewed here. Its
application is: water (about 0.8 L over an 8 h rest, thirst at waking) applies it faithfully; the liver (BFD2) and
the cold rest (BFD3) do not.

## Status of round-1 findings

Statuses are set from the tree at `c9aef60`, not from `fold.md`.

| Id | Sev. | Status | Evidence |
|---|---|---|---|
| BF1 | BLOCKER | **fixed** | §3.2: muscle glycogen `M` (about 400 g, 6.8 MJ) pays all of Overdrive, felt as fatigue, empty = the wall; liver `L` pays the resting glucose draw, felt as hunger. 400 g × 17 kJ/g = 6.8 MJ (*verified* arithmetic). The new routing of the refill raises BFD1, and the liver's rate BFD2. |
| BF2 | BLOCKER | **fixed** | §3.5: CO₂ has a harm by Purser's fractional dose; the extinction ramp (0.10–0.15) bounds O₂; CO is named as cut and as the first incapacitant in real fires. How hypoxia's harm is timed is new text, BFD5. |
| BF3 | SHOULD-FIX | **fixed** | §3.9 lists "Overdrive's oxygen demand (about 3.4 L/min at 1.2 kW) with no breathlessness from exertion" as a divergence, the ANALOG option round 1 offered. |
| BF4 | SHOULD-FIX | **fixed** | §3.2: stomach fill relieves hunger at once, before absorption; only carbohydrate absorbs into glycogen. §3.3: drinking relieves thirst at once; water absorbs at a gut rate in data. |
| BF5 | SHOULD-FIX | **fixed** | §3.3: the coolant boils inside the cyberware node and vents as steam, never wetting the skin, marked as fiction in §3.9. The skin and hand nodes evaporate only outside water (§3.4), which is consistent with that fiction. |
| BF6 | SHOULD-FIX | **fixed** | §3.9 names Phase 5's body (`sem_stimuli.md` §3.1) and lists the divergences: held core, fixed conductance (no vasoconstriction), no basal heat, cyberware heat not reaching the skin, coolant in place of sweat, two nodes, no exertional breathlessness; "Step 5b's design reads nothing from this slice." The list's gaps are NIT BFD8. |
| BF7 | SHOULD-FIX | **open** | §3.4 adds "a hand node with a smaller capacity", coupled like the skin node to the held core "through a fixed conductance". A linear node's capacity sets only its time constant, C/(k + h); its steady state, (k·T_core + h·T_air)/(k + h), is set by conductance and loss and does not depend on C (*verified* by the closed form §3.4 itself promises). Hands get cold first because their blood flow collapses in the cold (vasoconstriction, which §3.9 removes) and because their area is large for their mass. With only the capacity changed, the hand settles at the skin node's temperature, so round 1's failure scenario stands: at a faithful 12–16 °C threshold the slowdown fires only when mean skin is that cold too. Closes when the hand has its own (vasoconstricted, small) conductance and its own area-to-capacity ratio, sourced in data. |
| BF8 | SHOULD-FIX | **fixed** | §9: "`oxygen` … would carry CO₂-driven air hunger, while the oxygenation node feeds no drive." Checked: `drive:oxygen` is on the cluster-fear allowlist (Maxim `origin/main` `1bdae2467`, `src/maxim/decisions/nac.py:425`), so fear lands on the felt agent, which is faithful (dyspnoea is aversive and fear-conditionable). |
| BF9 | SHOULD-FIX | **fixed** | S3-4 now scales nothing; §3.5 derives the lag "by lung washout and circulation, about 30 s at rest", not tuned. That the lag is at rest only is NIT BFD6. |

The fold's physiology I checked and found right: resting glucose about 45 W (2 mg kg⁻¹ min⁻¹ × 80 kg = 9.6 g/h,
about 42 W at 15.6 kJ/g, *verified* arithmetic) as total hepatic output; gut carbohydrate about 1 g/min; satiety from
gastric fill (distension and nutrient sensing act long before absorption); fat as no store in a shift; resting water
loss about 0.1 L/h (insensible about 0.8 L/day plus urine about 1.5 L/day, *from memory*, gives 0.09 L/h); 0.36 L/h
within real sweat rates (about 0.3 to over 2 L/h); dehydration lowering sweat rate (direction right; Montain & Coyle
1992); thirst graded from about 1% of body mass; hand dexterity falling at 12–16 °C finger skin (Heus, Daanen and
Havenith 1995, *from memory*); CO₂ air hunger from about 3% and Purser's CO₂ dose applying above about 5%; lung
washout about 30 s at rest (FRC about 2.5 L over alveolar ventilation about 4–5 L/min); CO named as cut. On §9: `fatigue`
→ `rest`, `sleep`, `sit`, `lie` is at `nac.py:679`, matched on the drive's own name (`nac.py:2389`), so an "up"
drive written in [0, 1] reaches it without a derived corrective need; `hunger` and `thirst` at `:677-678`; the
`thermal` → `cold` substring at `src/maxim/runtime/substrate_proposal.py:62`. The §9 citations are accurate.

## New findings

### BFD1 SHOULD-FIX: muscle glycogen refills from dietary carbohydrate, not from the liver; an unfed rest restores Overdrive

`docs/plans/slice3.md::§3.2` ("carbohydrate absorbs … into `L`, and `M` refills from `L` slowly, mostly during rests").

After a carbohydrate meal, most absorbed glucose is taken up by muscle (insulin-driven), with the liver taking about a
third (*from memory*, the order is well established); muscle glycogen resynthesis is driven by blood glucose from the
gut and is fastest in the first hours after exercise. The liver does not export its glycogen to refill muscle: in the
fasted state, hepatic output is matched to the brain's and tissues' draw, and muscle glycogen recovers little without
carbohydrate intake (a modest share from lactate and gluconeogenesis, *from memory*). The plan routes all absorbed
carbohydrate into `L` and then moves `L` into `M` during rests, so a rest with no food moves liver glycogen into
muscle.

**Failure scenario:** the player Overdrives `M` low in drill 1, skips the stall, rests; `M` climbs during the rest at
the liver's expense and the player wakes able to Overdrive again, hungrier. The lesson learned is "rest restores
Overdrive"; the faithful one is "carbohydrate restores it, slowly, and rest alone does not". In Maxim terms this also
deletes the test round 1 named: `fatigue` steers innately to `rest`/`sleep` (`nac.py:679`), and that *eating* relieves
a glycogen-fatigued body was the regularity an NPC would have to learn. With `L` → `M` during rests, the innate rest
affinity is simply right, and the slice can no longer show whether the regularity is learnable. §3.8's "rest without
drinking and you wake thirsty" has no faithful counterpart for energy as written.

**Fix (unverified):** absorbed carbohydrate is split between `M` and `L` at a sourced ratio and rate, with `M`'s uptake
at its resynthesis rate (about 5–10% of its store per hour fed, *from memory*); the unfed transfer from `L` to `M` is
zero or a small sourced term; §9 then says `fatigue`'s relief by eating is learned. Check that `M` still matters on
the plan's own numbers (BFD9).

### BFD2 SHOULD-FIX: the liver is drained at total hepatic glucose output; its glycogen supplies only part of it

`docs/plans/slice3.md::§3.2` ("pays the resting glucose draw, about 45 W … so it lasts about half a day unfed").

45 W (about 9.6 g/h) is the liver's total glucose output at rest. After a meal has cleared, only part of that comes from
glycogen: magnetic-resonance measurement put net hepatic glycogenolysis at about 4.3 µmol kg⁻¹ min⁻¹ through an
overnight fast, about a third of glucose output, the rest from gluconeogenesis, and falling as the store empties
(Rothman et al. 1991, *from memory*; check before folding). At 80 kg that is about 3.7 g/h (*verified* arithmetic from
the remembered rate), so 100 g lasts about a day, not 10.4 h; after an overnight fast the liver is about half full,
not empty.

**Failure scenario:** an 8 h rest drains 77 g at the plan's rate, before any transfer to `M` (BFD1), so every rest
after drill 1 ends with `L` near empty and the hunger cue near its harm side, whatever the player ate before the
first drill. The need bites on every waking because the rate is about 2.6 times the faithful one, which is a scaled
rate in effect, against S3-4's "every rate its faithful value"; N5 then asks whether "waking hungry felt earned" of a
hunger the model manufactured. Hunger's receptor is also only loosely the liver's glycogen (gastric emptiness,
ghrelin and meal timing dominate, with a hepatic contribution, *from memory*); reading hunger off `L` is defensible
only if the drain is faithful, since the stomach then carries the quick part (BF4).

**Fix (unverified):** draw `L` at net glycogenolysis (sourced, falling with the store), with gluconeogenesis paying the
rest of the 45 W from outside the stores like fat; restate "about half a day" from the sourced rate.

### BFD3 SHOULD-FIX: an hours-long rest in the rain with a held core and no basal heat is not "you wake cold"

`docs/plans/slice3.md::§3.8` ("Rest under the rain and you wake cold"), with §3.4 and §3.9 (held core, no basal heat).

The held core and missing basal heat were tolerable over played minutes (my round-1 claim, corrected above). Over a
rest of hours, they decide the outcome. A soaked, still body at night loses heat by conduction through wet clothing
and by evaporation well above its about 80 W basal production; shivering raises production several-fold, burning
mostly carbohydrate, and the core still falls when loss outruns it. A rough order: a net loss of 100–200 W over 6 h is
2–4 MJ against a body heat capacity of about 280 kJ/K (80 kg × 3.5 kJ kg⁻¹ K⁻¹), several kelvin before shivering
offsets it (*unverified*, the night air and rain flux are in data, not in the plan). The faithful result is a
hypothermic, shivering, clumsy body with depleted glycogen, which is harm, not a cue.

**Failure scenario:** the player rests under the rain; the skin node settles at its exponential steady state against
a 37 °C core and the player wakes with the cold glyph only. The lesson is "rain costs a cold cue"; the faithful one is
"a night in the rain can kill you". Shivering's draw on `M` and `L` is absent, so the one coupling between cold and
energy that a rest would show is gone. §3.9 lists the divergence but not that it falsifies the
plan's headline example of a rest.

**Fix (unverified):** for rests, either give the core a balance (basal heat, shivering drawn from the glycogen stores,
the skin's loss) with a hypothermia band and collapse, or bound what a rest may expose the body to and say in §3.8 and
§3.9 that the held core is valid only within that bound. Either way, compute the core's fall for the data's night air
and rain flux before the week-1 exit.

### BFD4 SHOULD-FIX: heat harm is thresholded on a mean skin node; burns are local and driven by incident flux

`docs/plans/slice3.md::§3.4` ("skin above a pain band is felt as burning; past a harm band it causes collapse").

Thermal pain starts when skin at the exposed surface passes about 43–44 °C, which radiant flux of about 10 kW/m²
produces in seconds on the side facing a fire, while mean body skin barely moves (*from memory*). Incapacitation by
radiant heat in Purser's model is a fractional dose on incident flux, with a tolerance limit of about 2.5 kW/m²
(SFPE Handbook, *from memory*; constants to check at build, as the plan already says for CO₂), and in a room with a
fire, convected heat (hot gas on skin and airway) adds its own dose. A whole-body skin node with a fixed
conductance to a held core averages the facing side with the shaded side and then thresholds the average: the pattern
CLAUDE.md forbids ("Reconstruct, decide at the point"). The node's capacity also lags the pain by the whole skin's
heating time.

**Failure scenario:** the player warms at the stall fire (a relief act in §2) and steps in close; the faithful body
feels burning pain in seconds and steps back (the warning that bounds warming), while the model's mean node rises
slowly and the burning cue arrives late or never, or, if its band is set low enough to fire, fires as a tuned number
with no physiological meaning. Warning before harm is lost for heat, and the room fire's convected heat harm does not
exist.

**Fix (unverified):** burning reads the incident flux on the exposed side (radiation already gives it, line of sight
and each area counted once), with Purser's radiant-heat dose for incapacitation and a convected-heat dose for room
gas; the mean skin node keeps felt cold.

### BFD5 SHOULD-FIX: hypoxic collapse timed by a 30 s lag and a band, where the body's time is a dose of minutes to tens of minutes

`docs/plans/slice3.md::§3.5` ("an oxygenation node lags inspired O₂ … about 30 s at rest, and below its bands slows
the player and then collapses them").

The 30 s lung washout is how fast arterial oxygenation follows inspired O₂; it is not how fast hypoxia incapacitates.
Purser's hypoxia fit gives about 28 min to incapacitation at 12% O₂ and about 9 min at 10% (exp(8.13 − 0.54 (20.9 −
%O₂)) min, *from memory*, numbers *verified* in Python from that form); altitude's time of useful consciousness tells
the same story (tens of minutes near 10% equivalent, *from memory*). A band on the lagged node collapses the player
within about a minute of crossing it.

**Failure scenario:** if the collapse band sits where impairment begins (about 12–15% O₂), a room near the fire's
extinction range collapses the player in about a minute, against a faithful 28 min or more, and the verdict records
low O₂ as the silent killer the fold just stopped it being; if the band sits low enough to be faithful as a step,
the fire's ramp (power is zero at 10% O₂) never reaches it and the node is dead code. CO₂'s harm is a dose (BF2's fix);
hypoxia's should be the same kind, since both are Purser fractional doses on the same breath.

**Fix (unverified):** keep the lag for the readout and the oxygenation value, and decide impairment and collapse by an
accumulated hypoxia dose on Purser's form (or the summed fractional dose with CO₂'s), constants checked at build.

### BFD6 NIT: the lags hold ventilation at rest, and air hunger has none

`docs/plans/slice3.md::§3.5`. Washout shortens as ventilation rises: CO₂ at about 4% roughly doubles it (*from memory*),
and an Overdriving body moving 3.4 L/min of O₂ breathes several times its resting volume, so "about 30 s at rest" is
the slowest case, and the plan does not say the lag follows ventilation. Felt air hunger reads inspired CO₂ directly,
though arterial CO₂ follows inspired CO₂ by the same washout and the central chemoreceptors add their own delay;
reading the inspired gas makes air hunger a nose, not an interoceptive cue.

### BFD7 NIT: CO is named in §3.5 but not among §3.9's divergences

`docs/plans/slice3.md::§3.5`, `§3.9`, `§8`. The verdict reads "what Phase 5 should not take" from §3.9, which omits
the cut CO; a verdict written from §3.9 alone would not carry that, in this slice, breathlessness warns before every
harm, whereas in a real fire CO kills without one.

### BFD8 NIT: §8 and §3.9 disagree about what Phase 5 takes

`docs/plans/slice3.md::§8`, `§3.9`. §3.9 says "Step 5b's design reads nothing from this slice"; §8 asks the verdict for
"what Phase 5's body should take from the slice". One of them should give way, or §8 should say it takes questions,
not numbers. §3.9's list also omits shivering and the absent core balance over rests (BFD3).

### BFD9 NIT: by the plan's own numbers the wall is probably never felt

`docs/plans/slice3.md::§3.2`, `§2::N0`. At 6.8 MJ, 1.2 kW of held Overdrive empties `M` in about 94 min; at slice 1's
highest free-play rate, 13.1 s per minute, about 15.7 kJ per minute, it takes about 7 h of played minutes (*verified*
arithmetic). Rests do not drain `M`. Unless strikes (120 kJ each, about 57 to empty `M`) are frequent, fatigue will
score *untested* under N0. That is the faithful consequence of the right store, not a reason to shrink it; the verdict
should expect it.

## Rules for Maxim

The world owns exchange, dose and damage, and Maxim the feeling: §9 keeps that, now including the air row (BF8 fixed).
The oxygenation node feeding no drive is faithful: no human receptor reports low O₂. BFD1 matters for Maxim as well as
for the player: as written, the slice makes Maxim's innate `fatigue` → `rest` affinity correct by construction, and
cannot show whether eating's relief of fatigue is learnable. No upstream ask is raised here; §9 still routes asks
through the verdict and the upstream lane, which searches before filing.

## Counts

Round-1 statuses: 8 fixed (BF1–BF6, BF8, BF9), 1 open (BF7), 0 deferred, 0 rejected.
New: **0 BLOCKER, 5 SHOULD-FIX (BFD1–BFD5), 4 NIT (BFD6–BFD9).** One correction of my own round-1 claim (hypothermia
over a shift), stated first and carried by BFD3.
