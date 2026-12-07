# Slice 3 plan: the body under the mission (draft for review, folded round 1, 2026-12-07)

A third thin cut, to answer one question by playing: **do a body's needs, layered under a mission, change what the
player does for the mission, and does the player learn to read the world to meet them?** The owner ruled on
2026-12-07 that survival needs sit under the roadmap's missions ("The game's premise and objective"), not in their
place. Slice 3 is slice 2's scene and fire drill (`docs/plans/slice2.md`) plus a body, its sources and rests.
Budget: plan ≤ 2,500 words, verdict ≤ 1,000. Reviews and fold: `docs/design/reviews/slice3/`.

Citations: "ruling R*n*" is the owner's (`reviews/slice2/rulings.md`, O117); "physics R*n*" and "C*n*" are
`reviews/slice2/physics.md`'s.

## 1. Decisions

| Id | Decision | Who, when |
|---|---|---|
| S3-1 | Survival needs are a layer under the missions, never the objective on their own | owner, 2026-12-07 |
| S3-2 | Starts when both slice 2's verdict and K1 (`docs/design/kinematics.md` §7.1) have merged, so the player can enter the room | owner (K1), 2026-12-07; the rest proposed |
| S3-3 | Four needs: air, energy, water, warmth. Nutrients are cut: deficiency takes weeks | proposed |
| S3-4 | One clock, nothing scaled. Every store has its faithful size and every rate its faithful value. Needs bite across **fast-forwarded rests** (§3.8): hours pass on the world's clock, stepped faster than real time with no input | owner, 2026-12-07 |
| S3-5 | A session is a **shift**: three drills, each followed by a rest, the body and the world carried through. Collapse ends the shift | proposed |
| S3-6 | No NPC has needs; the roadmap's Phase 5 economy of needs gets its own closed scene first | proposed |
| S3-7 | Time-box: four weeks from the start (§4); overruns cut scope (§7), never extend. The owner sets it | proposed |

The third planning session (O118) briefs slice 3, and the owner assigns the records' ids (O116).

**What changes from slice 2**, stated because N3 is confounded by it: the body, rests, night air, the stall's stock,
the vending machine (a new AI act) and three drills relit at different objects.

## 2. The question, and what would answer it

Pre-registered, read in free play by replaying the log, on the revision each session was played on. Per need, the log gives each **band crossing**, and
these predicates:
- a **relief act**: `eat`, `drink`, resting under shelter, moving into a fire's radiation while cold, or leaving the
  room while an air band is active;
- a **stake act**: an act on the stall, the rack, the fan or the fire;
- a **trade**: a relief act whose stake is lost within the drill, or a stake act taken while a need is at harm.

The predictions:
- **N0, exposure.** Each need crosses its warning band in at least two sessions. A need that doesn't is scored
  *untested* in N1 and N2, never null.
- **N1, the needs move the mission.** A trade in at least two of three sessions, and the player's answer to "what were
  you trying to save, and why?" names it.
- **N2, the world is read.** For each exposed need, a relief act begins inside its warning band in at least two
  sessions; and the player names the cause of every collapse in the interview. The collapse screen never names it.
- **N3, heat is still spent.** Overdrive seconds per *played* minute (rests excluded) not below slice 2's lowest
  free-play session. Three sessions give a range, not an error; this is the weakest defensible comparison, and the
  verdict reports slice 2's range beside it.
- **N4, chores (reported, no bar):** the share of relief acts begun above the warning band, and "which need felt like
  a chore?". No source exists yet to derive a bar.
- **N5, rests (reported, no bar):** "did waking thirsty, hungry or cold feel earned?", and where the player chose to
  rest.
- **N6, the budgets hold:** no tick overrun, voice p95 under its timeout, a rest's wall time as measured in week 1.

Slice 1's free-play Overdrive fell from 13.1 s per minute (session 2) to 0.0–0.15 (sessions 3, 4).

## 3. What slice 3 adds

### 3.1 Sources

- **The stall's stock:** food and drink items inside the stall's fuel object (physics R4), each with mass, water,
  metabolizable energy and carbohydrate in data; burning them adds their water to the fire's books. They burn with the
  stall.
- **A vending machine** in the data center, reachable once K1 opens the door: a component on the AI's motherboard
  (S2-5) with the act `dispense`. The AI reads only the player's logged request record (words mapped to the closed set
  at its tick, ruling R1), the stock and the rack's heat, never the player's body. The act is decided inside the
  simulation step, and each dispense charges its rack heat when the tree decides.
- **Night:** the alley's air cells start cold; rain stays slice 1's, at the puddle.

Items are used at their source with `eat` and `drink`; nothing is carried.

### 3.2 Energy

Faithful values, sourced in the data file:
- **Muscle glycogen `M`,** about 400 g, about 6.8 MJ, pays for Overdrive. Everything Overdrive spends comes from it:
  `overdrive_w`, and each Overdrive strike's 120 kJ delivered and 6 kJ of heat. Felt: **fatigue**. At empty, Overdrive
  won't start and walking slows (the "wall"), each refusal sent with its reason.
- **Liver glycogen `L`,** about 100 g, about 1.7 MJ, pays the resting glucose draw, about 45 W (about 2 mg per kg per
  minute), so it lasts about half a day unfed and drains noticeably over a rest. Felt: **hunger**, which the stomach's
  fill relieves at once, before absorption.
- **Gut:** eating fills a stomach with a capacity; carbohydrate absorbs at about 1 g per minute (about 0.28 kW) into
  `L`, and `M` refills from `L` slowly, mostly during rests. Fat pays the rest of the resting metabolism and is not a
  store.
- **Books:** drawn from `M` = Overdrive heat + strike energy + strike heat; fire radiation into the node is outside.

### 3.3 Water

- **A deficit `D`,** in litres, raised by the resting loss (breath, skin and urine, about 0.1 L per hour at rest) and by
  the coolant refill the body actually supplies (`coolant_refill_kg_s`, 0.36 L per hour, within the range of real sweat
  rates). Rain and the puddle refill the coolant from outside and never change `D`.
- **Thirst** is graded from about 1% of body mass (about 0.8 L); drinking relieves it at once, and water absorbs at a
  gut rate in data.
- **Dehydration lowers the coolant refill rate** (sweat rate falls), so the coolant buffer runs dry sooner and the
  cyberware trips sooner. The evaporation cap is not the coupling: lowering it is not monotonic in the trip time.
- The coolant boils inside the cyberware node and vents as steam, the visible cost of body water. It never wets the
  skin; that is the fiction, and it is marked as a divergence (§3.9).
- The puddle is not drinkable: dirty water's real cost is a delayed malaise, which needs a drive with delayed credit.

### 3.4 Warmth

- **A skin node** for felt cold, and **a hand node** with a smaller capacity for dexterity. Each loses heat to the air,
  and by evaporating a water film where rain or the puddle wets it. Each gains heat from fires' radiation (slice 1's
  law, physics R2's line of sight, each area counted once) and from a held core through a fixed conductance.
  Radiation and evaporation are linearised about the operating point, so each node has an exponential closed form.
- **Felt cold** from the skin node's band. **Dexterity:** below the hand node's threshold (about 12–16 °C), `strike`
  and `use` slow, decided with a margin band and sent with their reason.
- **Heat harm:** skin above a pain band is felt as burning; past a harm band it causes collapse.

### 3.5 Air

Once K1 lets the player in:
- **The room zone** (physics R1) carries O₂ and CO₂ as mass fractions at constant pressure, well mixed, exchanged
  through the fan and the open door. The closed forms are tested at a constant room temperature.
- **A fire in the room**, kindled there, consumes O₂ at 13.1 MJ per kg (Huggett), making CO₂ at about 0.95 mol per mol
  for wood (in data, sourced), with the extinction ramp of `docs/design/research/states_of_matter/physics.md`: power ×
  clip((X − 0.10)/(0.15 − 0.10), 0, 1). With the fan on, O₂ settles near 19.7%; with the AI's fan off and the door
  shut, it falls. The AI cutting the fan to spare the rack is the hazard.
- **Intake air** carries the plume's products from total heat release: at C7's own intake excess, about 390 K, that is
  about 3.9% CO₂, inside the band where air hunger is felt. A fan drawing from a fire fills the room with it.
- **Breathing:** air hunger is felt from inspired CO₂ (from about 3%). **Harm** comes from CO₂ by a fractional dose
  (Purser's form, constants checked against the SFPE Handbook at build), and from heat (§3.4). Low O₂ is never felt:
  an oxygenation node lags inspired O₂ by lung washout and circulation, about 30 s at rest, and below its bands slows
  the player and then collapses them. It shows only on the cyberware's O₂ readout, with an instrument alarm.
- **CO is cut,** and named: in real fires it incapacitates first. Smoke stays out (ruling R3).

### 3.6 What the player sees

The server decides every band; the wire carries each felt need's band (none, warning or harm) and each instrument's
value, and the client derives nothing.
- **The cyberware's panel:** its temperature, coolant and inspired-O₂ readout, with the alarm. No energy store: energy is felt.
- **Felt cues at their bands only:** fatigue, hunger, thirst, cold, burning, breathlessness, each drawn as a distinct
  shape (the fallback font lacks the symbols) with a word. Air hunger also has a breathing sound, synthesized, no asset.
- **The world:** wet skin darker and glossier, rain, night lighting, steam, items as shapes, the room by cut-away.
- **Screens:** a resting screen; a collapse screen that says only that the shift ended. The debug HUD is off in
  counted sessions.

### 3.7 Determinism

Everything timed (relights, rests, a drill's end, slowdowns) counts ticks inside the simulation step. The copy's
package is `slice3_server`, its log `slice3-log-1`, its data versioned on its own, and every tunable is in its config's
file list. The digest covers a full serialization of the state, tested by changing each field. Collapse puts the
simulation in an ended state at its tick, with a stated precedence when two causes cross on one tick; the server keeps
running and metrics stop there. The log adds request records, rest choices and collapse causes. Each drill relights, through `kindle`'s path, from an ordered list of objects, skipping any burnt out.

### 3.8 The shift and its rests

Three drills at different objects. After each, the player chooses where to rest; `rest` steps the world unpaced,
through the same simulation step, to the next drill's tick hours later (in data), so replay is unchanged. Rest under the rain and you wake cold; rest without drinking and you wake
thirsty. At about 1 ms per tick (measured on slice 1's simulation), an hour of world takes about 36 s; week 1 measures
it on slice 3's.

### 3.9 Divergences from the body's contract

Phase 5's body is `docs/design/sem_stimuli.md` §3.1's. This slice is evidence, never that model; its divergences: a held core; fixed skin–core conductance (no vasoconstriction); no
basal heat; the cyberware's heat never reaching the skin; coolant venting in place of sweat; two skin nodes, not a surface; Overdrive's oxygen demand
(about 3.4 L/min at 1.2 kW) with no breathlessness from exertion. Step 5b's design reads nothing from this slice.

## 4. Schedule

| Week | Builds | Exit |
|---|---|---|
| 1 | the stores, the chain, the room's air, rests, their closed forms | a scripted shift: Overdrive empties `M`; dehydration trips the cyberware sooner, monotonically; a rest raises `D` and drains `L`; replay MATCHES; a rest's wall time measured |
| 2 | sources and intents, the vending act, the wire's bands, cues, collapse | a committed replay fixture, on test data, that reaches every band, collapse and a dispense; frames checked for no meters |
| 3 | a scripted shift freezes the tunables; the owner plays one uncounted shift | the frozen data committed |
| 4 | three counted playtests, a fresh player in at least one (ruling R7) | the verdict note |

## 5. Tests the lane keeps

Slice 2's, plus, as closed forms: room O₂ and CO₂ at constant temperature, fan on and off; intake products against
hand values; the extinction ramp; energy's and water's books (outside water never changes `D`; strikes are paid);
the gut's capped transfer; the skin and hand nodes; the oxygenation lag; trip time monotonic in `D`. Also: each
spike's tests import their own package; an instant voice and a timed-out voice give the same digest; a replay under
two hash seeds agrees; a shift's log replays bit-identically.

## 6. Reuse

A copy of slice 2's spike into `spikes/slice3/` under its own names (§3.7), wired into the gate as slice 2's brief
lists, with its `_no_real_pacing` guard. It is deleted when its verdict merges, after its logs are redacted and
committed (O139).

## 7. Cut list

In order: the intake's products; the third drill; the hand node (cold then stays a cue only); the vending machine.
The floor: energy, water, warmth, the room's air, the stall, the rests.

## 8. The verdict

`docs/plans/slice3_verdict.md`, ≤ 1,000 words, the owner's words quoted: N0 to N6 with their numbers; which need was
read first, from what cue; which felt like a chore; what Phase 5's body should take from the slice and what it should
not (§3.9).

## 9. What a Maxim NPC would feel

None runs here (S2-3, O6). The world owns every store; a Maxim NPC would feel each through `world_set_axis` on a drive
with `drift_rate: 0` (the Exp 60 pattern). At Maxim `origin/main` `1bdae2467`: rising `hunger` and `thirst` steer
toward eating and drinking tools by name (`decisions/nac.py:677-678`); `fatigue` toward rest (`:679`); `thermal`
yields a cold need, heat none (R-2, OD-C12); `oxygen` is on the fear allowlist (`:425`) and would carry CO₂-driven
air hunger, while the oxygenation node feeds no drive; `CouplingSpec` is parsed (`embodiment/spec.py:297-313`) but
never read, so the world owns every coupling. Asks the verdict finds go to the upstream lane.

## 10. Open questions for the review

1. Is one fresh player enough for N2 (O112, ruling R7)?
2. Should collapse cost more than the shift, given NPCs remember?
3. How long is a rest?
