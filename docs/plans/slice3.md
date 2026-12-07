# Slice 3 plan: the body under the mission (draft for review, 2026-12-07)

A third thin cut, after slice 2's verdict, to answer one question by playing: **do a body's needs, layered under a
mission, change what the player does for the mission, and does the player learn to read the world to meet them?**
The owner ruled on 2026-12-07 that survival needs sit under the roadmap's missions ("The game's premise and
objective"), not in their place. Slice 3 keeps slice 2's scene and mission (`docs/plans/slice2.md`) and adds only the
body, so the comparison has one variable. Budget: this plan ≤ 2,500 words; the verdict ≤ 1,000.

This draft is reviewed before any code (`docs/code_review.md`, "Design reviews").

## 1. Decisions

| Id | Decision | Who, when |
|---|---|---|
| S3-1 | Survival needs are a layer under the missions, never the objective on their own | owner, 2026-12-07 |
| S3-2 | Slice 3 is slice 2's scene and mission, unchanged, plus the body (§3); it starts when slice 2's verdict merges, as a copy in `spikes/slice3/`, so slice 2's verdict still replays | proposed |
| S3-3 | Four needs: air, energy, water, warmth. Nutrients are cut: a deficiency takes weeks to months, which a shift can't show except as bookkeeping | proposed |
| S3-4 | One clock. Every rate runs in real time on the world's tick; no need runs faster than the world. A store's *size* may be scaled for play, with its faithful size and the scale written beside it in the data file and the log | proposed |
| S3-5 | A session is a **shift**: three fire drills in a row, the body carried from one to the next. Collapse ends the shift | proposed |
| S3-6 | No NPC has needs in slice 3. `slice2.md` §9.3's closed scene with numbers comes first, on its own | proposed |
| S3-7 | Time-box: three weeks from the day slice 2's verdict merges; overruns cut scope (§7), never extend | proposed |

The records are filed with ids the owner assigns (O116: an id outside a step's block is asked for).

## 2. The question, and what would answer it

Pre-registered before anything is built, read in free play only, as in slice 2. Bars that compare with slice 2 are
derived from its three sessions and written here when its verdict merges, before slice 3's first line of code.

- **N1, the needs move the mission.** In at least two of three sessions the log shows an act that served a need at a
  mission stake's cost, or a stake at a need's cost (saving the stall because the food is there; leaving the rack's
  room to breathe), and the player's answer to "what were you trying to save, and why?" names it.
- **N2, the world is read.** A relief act (drink, eat, leave the room, get out of the rain, warm up) is taken while
  its need is in the warning band, before the harm band, at least once in each session; and the player names the
  cause of every collapse in the interview after the session. A collapse the player can't explain is a readability
  failure, whatever the numbers.
- **N3, heat is still spent.** Overdrive seconds per minute in each session at or above slice 2's lowest free-play
  session. The needs add costs to Overdrive, so they could kill the core mechanic; this bar catches that.
- **N4, chores (reported, no bar).** The share of relief acts taken *above* the warning band (topping up, the
  signature of meter-babysitting), and the player's answer to "which need felt like a chore?". No source exists to
  derive a bar from, so this slice sets the baseline.
- **N5, the scale each store needed (reported, no bar).** Each store's scale when tuning ends (S3-4): whether energy
  and water bite within one mission at faithful sizes, or only across a campaign, the question Phase 5 inherits.
- **N6, the budgets hold:** no tick overrun, voice p95 under its timeout, as in slices 1 and 2.

A null on N1 says needs under a mission don't change choices at this scale. A null on N2 says the cues are not
readable. The verdict says which, and what would change it.

## 3. What slice 3 adds

### 3.1 The space and the sources

Slice 2's alley, data center, wall, dumpster, stall and puddle, unchanged. Added:
- **The stall's stock:** a few food and drink items, part of the stall's fuel object (slice 2 R4): a fire that burns
  the stall burns the stock, so the food stake *is* the stall stake.
- **A vending machine,** a component on the AI's motherboard (S2-5): each dispense costs rack heat and raises
  exposure. The AI can feed the player or refuse to.
- **Night and rain:** cold night air in the alley, and rain at the puddle's awning gap. Values in the data file.

### 3.2 The chain: energy, heat, water

The three needs that Overdrive spends form one chain, and that chain is what this slice tests:
1. **Overdrive draws energy.** Slice 1's `overdrive_w` (1.2 kW) is the power the cyberware draws; every joule of it
   ends as heat in slice 1's cyberware node, as now. Energy conservation is the link: no new heat source.
2. **Heat is shed by evaporation.** Slice 1's coolant boils at the skin (`latent_j_kg`).
3. **The coolant is body water.** Slice 1's coolant refill (`coolant_refill_kg_s`) now draws on the body's water, so
   shedding Overdrive's heat by sweating costs hydration. Rain and the puddle refill from outside (slice 1's
   `puddle_refill_kg_s`) cost no body water, but they wet the skin, which chills it (§3.5).

So eating and drinking pay for the heat you made, and where you cool off sets what it costs you.

### 3.3 Energy

- **One store, `E`,** the body's fast fuel: liver glycogen, about 100 g at about 17 kJ/g, so about 1.7 MJ at faithful
  size. Overdrive draws from it at `overdrive_w`; the resting draw (fat, in a real body) is left out. About 24
  minutes of *held* Overdrive empties it, and slice 1's free play held it about 0.2 s a minute, so `E` almost
  certainly needs a scale to matter in a shift (S3-4, N5).
- **Eating** puts an item's metabolizable energy into a gut store `G`, which moves into `E` no faster than the gut
  absorbs (about 1 g of carbohydrate a minute, about 0.28 kW), unscaled. That is short of Overdrive's 1.2 kW, so a
  meal restores you between drills, not during Overdrive.
- **Felt hunger** below a band of `E`. **At empty,** Overdrive will not start and walking slows ("hitting the wall").
  No death from hunger in a shift: that would be unfaithful.
- An item's metabolizable energy and its heat of combustion differ (protein loses about a quarter to urea); both are
  in the data file, one for the body, one for the fire.

### 3.4 Water

- **A deficit, `D`,** in litres, raised by coolant refill from the body (§3.2), lowered by drinking. Thirst is felt
  from about 1% of body mass (about 0.8 L for 80 kg); performance falls from about 2%, which takes about 45 minutes
  at slice 1's evaporation cap (0.6 g/s), so `D` may need a scale too.
- **Past 2%,** the evaporation cap falls (sweat rate drops as you dehydrate), so the cyberware trips sooner: thirst
  feeds the heat loop, not a death timer.
- **Drinking:** the stall's drinks and the vending machine. The puddle is not drinkable: dirty water's real cost is a
  delayed malaise, which needs a nausea drive with delayed credit, and drinking it free would teach the wrong lesson.

### 3.5 Warmth

- **A skin node per body:** cooled by the night air and, when wet, by evaporation from a water film; warmed by fires'
  radiation (slice 1's law, slice 2 R2's line of sight) and by the core through a fixed conductance. Wet skin cools
  in minutes, so this need runs at faithful values, unscaled.
- **Felt cold** below a band; below a dexterity threshold (cold hands are clumsy), `strike` and `use` slow. No
  hypothermia: the core falls far too slowly in one shift, and faking it would break S3-4.
- The trade-off this makes: the puddle that saves your cyberware chills you, and the fire that warms you heats it.

### 3.6 Air

- **The data center's room zone** (slice 2 R1, `docs/design/reviews/slice2/physics.md`) gains O₂ and CO₂ fractions,
  well mixed. A fire in the room (the wall burned through, slice 2 R3, or one the player kindles) consumes O₂ at
  Huggett's constant, 13.1 MJ per kg of O₂, making about one mole of CO₂ per mole of O₂ (cellulose). The fan exchanges
  room air with intake air; without a door (K1) nothing else does. The room holds about 10 kg of O₂, so a 100 kW fire
  inside takes it to about 15% in about six minutes.
- **Intake air** carries the plume's products, from the plume's excess temperature at the intake (slice 2's C7)
  through the same constant: heat and products are diluted by the same entrained air. At 100 K of excess that is
  only about 0.7% CO₂, so through the intake the threat is heat and smoke, not air.
- **Breathing:** the body reads the air of the zone it is in, or the open alley's.
  - **Air hunger** is felt from inspired CO₂ (dyspnoea from about 3–5%), the faithful warning: in a fire, CO₂ rises as
    O₂ falls.
  - **Low O₂ is not felt.** An oxygenation node lags the inspired O₂ by a time constant (tuned, about a minute);
    below one band, speed and reaction slow; below another, the player collapses and the shift ends. Low O₂ shows
    only on the cyberware's O₂ readout, never as a felt cue (`docs/design/research/states_of_matter/gameplay.md` §2).
- **Cut:** CO and inert-gas hazards (the silent killers). They wait for Phase 2's gases.

### 3.7 What the player sees

Two displays, kept apart, each shown by shape and text as well as colour (CLAUDE.md, client standards):
- **The cyberware's instrument panel:** its temperature, its fuel supply `E`, its coolant, the O₂ readout. Installed
  hardware reports numbers; that is the fiction.
- **Felt cues, at their bands only:** hunger, thirst, cold, breathlessness, each a distinctly shaped glyph and a word,
  plus a breathing sound. No meter for what the body only feels: that is faithful, and N2 tests it.

### 3.8 The shift

Three drills in a row, each relighting slice 2's fire at a scripted object and time from the data file, with a quiet
minute between them to eat, drink and warm up. The body and the world's damage carry over. A collapse ends the shift,
logged with its cause.

### 3.9 Telemetry

Slice 2's log, plus every store, band crossing, relief act (with its band) and store scale. A session counts only if
its replay MATCHES.

## 4. Schedule

| Week | Builds | Exit |
|---|---|---|
| 1 | the stores (§3.3–§3.6), their closed-form tests, the chain (§3.2) | a scripted shift with Overdrive empties `E`, raises `D` and trips sooner when dehydrated; replay MATCHES |
| 2 | sources (§3.1), the panel and felt cues (§3.7), the shift (§3.8), collapse | the owner plays one shift end to end |
| 3 | tuning (scales first) and three playtests | the verdict note |

## 5. Tests the lane keeps

Slice 2's (`slice2.md` §5), plus one closed form per store, so each knob means what it says: room O₂ and CO₂ (an
exponential approach under a constant fire with the fan on, a linear fall with it off); intake products against hand
values from Huggett's constant; energy's books (drawn from `E` equals heat into the cyberware node; the gut's
transfer piecewise linear at its cap); water's books (body water drawn equals coolant refilled from the body; outside
water never changes `D`); the skin node and the oxygenation lag (exponential approaches); a shift's log replays
bit-identically.

## 6. Reuse

A copy of slice 2's spike into `spikes/slice3/`, wired into the gate by name as slice 2's brief lists
(`docs/plans/next_steps/slice2.md`, "Scope"), its `_no_real_pacing` guard included.

## 7. Cut list

In order, when time runs short: warmth (§3.5); the vending machine (the stall alone feeds); the intake's products
(§3.6, second item); the shift's third drill. The floor is the chain (§3.2), the energy and water stores, air in the
room, and one source.

## 8. The verdict

`docs/plans/slice3_verdict.md`, ≤ 1,000 words, the owner's words quoted: N1 to N6 with their numbers; which need the
player read first, from what cue; which felt like a chore; what Phase 5's body (step 5b's plant,
`docs/design/sem_stimuli.md` §3.1) should take from the slice, and what it should not.

## 9. What a Maxim NPC would feel, and the asks it may raise

No Maxim agent runs in slice 3 (S2-3, O6). The stores are shaped so a Maxim NPC could later feel the same body: the
world owns each store, and Maxim feels it through `world_set_axis` on a drive with `drift_rate: 0` (the Exp 60
pattern, `docs/design/research/signals/maxim_senses.md`). Read at Maxim `origin/main` `1bdae2467`:

| Need | Maxim drive it maps to | What already works | Gap |
|---|---|---|---|
| Air | `oxygen` (homeostatic) | on the situation-fear allowlist (`decisions/nac.py:425`); Exp 60 | low O₂ must stay silent (gameplay.md §2); felt air hunger from CO₂ has no drive of its own (P-B) |
| Energy | `hunger` (entropic, rising) | the raw value steers toward `eat`/`food` tools (`nac.py:676`, `runtime/substrate_proposal.py:114`) | the drive's name carries the mapping (Maxim's own comment, `substrate_proposal.py:53-59`) |
| Water | `thirst` (entropic, rising) | the raw value steers toward `drink`/`water` tools (`nac.py:678`) | as for energy |
| Warmth | `core_temperature`, `thermal` | the cold side yields a `cold` need (`substrate_proposal.py:61-62`) | heat yields none (R-2, OD-C12) |
| Coupling (dehydration slows sweating; exertion drains energy) | `CouplingSpec` | parsed (`embodiment/sem.py:146`) | never read, so the world must own every coupling, as §3.2 does |

Searched Maxim's `docs/plans/` and `DECISIONS.md` for thirst, hunger and corrective needs: the cradle's satiation
items (`autonomic_layer.md:1230`) and the tool-name keyword confound (`latent_forward_model.md:1906-1913`). Nothing
here is an ask yet. Any the verdict finds go to the upstream lane, which searches again before filing.

## 10. Open questions for the review

1. Build after slice 2's verdict (S3-2), or fold the body into slice 2 and lose the one-variable comparison?
2. Is the shift (S3-5) the right unit, or should needs persist across sessions, as a campaign's would?
3. Collapse ends the shift: the right fail state where NPCs remember, or a ripperdoc revival at a cost?
4. Felt cues without meters (§3.7): too hard for a first fresh player (R7)?
5. Should the cyberware's heat warm the skin (§3.5)? Faithful, but it changes slice 1's tuned ladder.
6. Are N1 to N3 measurable as written, and is N3's bar honest from slice 2's three sessions?
