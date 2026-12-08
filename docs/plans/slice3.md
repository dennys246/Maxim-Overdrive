# Slice 3 plan: the body under the mission (parked draft, 2026-12-07)

A third thin cut, to answer one question by playing: **do a body's needs, layered under a mission, change what the
player does for the mission, and does the player learn to read the world to meet them?** The owner ruled on
2026-12-07 that survival needs sit under the roadmap's missions ("The game's premise and objective"), not in their
place. Slice 3 is slice 2's scene and fire drill (`docs/plans/slice2.md`) plus a body, its sources and rests.
Budget: plan ≤ 2,500 words, verdict ≤ 1,000. Reviews and fold: `docs/design/reviews/slice3/`.

**Parked.** The design review stopped after its delta round (owner, 2026-12-07). Findings still open are recorded in
`docs/design/reviews/slice3/fold.md`, each deferred to the entry re-check (§10). No code starts before that re-check.

Citations: "ruling R*n*" is the owner's (`reviews/slice2/rulings.md`, O117); "physics R*n*" is
`reviews/slice2/physics.md`'s.

## 1. Decisions

| Id | Decision | Who, when |
|---|---|---|
| O143 (S3-1) | Survival needs are a layer under the missions, never the objective on their own | owner, 2026-12-07 |
| O144 (S3-2) | Starts when slice 2's verdict has merged and the entry re-check (§10) has passed | owner, 2026-12-07 |
| O145 (S3-3) | Three needs: energy (hunger), water, warmth. Air is cut: in this scene a fire's heat harms before its gases can (review delta round); it waits for a scene with an air hazard that isn't a fire. Nutrients are cut: deficiency takes weeks | owner, 2026-12-07 |
| O146 (S3-4) | One clock; stores and rates unscaled: every store has its faithful size and every rate its faithful value. Needs bite across **fast-forwarded rests** (§3.6), the time dial's sleep preset, which only the host takes | owner, 2026-12-07 |
| O147 (S3-5) | A session is a **shift**: three drills, each followed by a rest, the body and the world carried through. Collapse ends the shift and costs nothing more | owner, 2026-12-07 (as proposed) |
| O148 (S3-6) | No NPC has needs; the roadmap's Phase 5 economy of needs gets its own closed scene first | owner, 2026-12-07 (as proposed) |
| O149 (S3-7) | Overdrive costs what slice 2's does: heat debt, then pain past a pain point (ruling R4). No energy store pays for it | owner, 2026-12-07 |
| O150 (S3-8) | Time-box: four weeks from the start (§4); overruns cut scope (§7), never extend | owner, 2026-12-07 (as proposed) |

Filed as O143 to O150 (`docs/design/decisions/boundaries/`), ids assigned by the owner on 2026-12-07.

**What changes from slice 2**, stated because N3 is confounded by it: the body, rests, night air, the stall's stock,
a vending machine (a new AI act) and three drills relit at different objects.

## 2. The question, and what would answer it

Pre-registered, read in free play by replaying the log, on the revision each session was played on. Per need, the
log gives each **band crossing**, and these predicates:
- a **relief act**: `eat`, `drink`, resting under shelter, or moving into a fire's radiation while cold;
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
- **N6, the budgets hold:** no tick overrun, voice p95 under its timeout.

Slice 1's free-play Overdrive fell from 13.1 s per minute (session 2) to 0.0–0.15 (sessions 3, 4).

## 3. What slice 3 adds

**Needs are factored to be added (owner, 2026-12-07).** Each need is one store with its own data block, bands,
sources, cue and log fields, registered by name; the step, the wire, the log and the metrics iterate the registry and
name no need. Adding nutrients or air is a new store and its data, never an edit to another need. A test registers a
test-only need from data and checks it reaches the wire, the log and replay.

### 3.1 Sources

- **The stall's stock:** food and drink items inside the stall's fuel object (physics R4), each with mass, water,
  metabolizable energy and carbohydrate in data; burning them adds their water to the fire's books. They burn with the
  stall.
- **A vending machine** on the alley face of the data center's wall: a component on the AI's motherboard (S2-5) with
  the act `dispense`. The AI reads only the player's logged request record (words mapped to the closed set at its
  tick, ruling R1), the stock and the rack's heat, never the player's body. The act is decided inside the simulation
  step, and each dispense charges its rack heat when the tree decides.
- **Night:** one cold ambient temperature in data, used both as the alley air cells' start and boundary and as the
  fire law's ambient. Rain stays slice 1's, at the puddle.

Items are used at their source with `eat` and `drink`; nothing is carried.

### 3.2 Energy

- **Liver glycogen `L`,** about 100 g, about 1.7 MJ, pays its share of the resting glucose draw: about a third of the
  liver's output of about 2 mg per kg per minute, the rest coming from gluconeogenesis (shares checked against their
  source at build). It lasts about a day unfed and drains noticeably over a rest. Felt: **hunger**, which the
  stomach's fill relieves at once, before absorption.
- **Gut:** eating fills a stomach with a capacity; carbohydrate absorbs into `L` at about 1 g per minute. Fat pays the
  rest of the resting metabolism and is not a store.

### 3.3 Water

- **A deficit `D`,** in litres, raised by the resting loss (breath, skin and urine, about 0.1 L per hour at rest) and by
  the coolant refill the body actually supplies (`coolant_refill_kg_s`, at most 0.36 L per hour, within the range of
  real sweat rates). Rain and the puddle refill the coolant from outside and never change `D`.
- **Thirst** is graded from about 1% of body mass (about 0.8 L); drinking relieves it at once, and water absorbs at a
  gut rate in data.
- **Dehydration lowers the coolant refill rate** (sweat rate falls), so the coolant buffer runs dry sooner and the
  cyberware trips sooner. Trip time is monotonic in the refill rate, not in the evaporation cap, so the coupling is on
  the refill.
- The coolant boils inside the cyberware node and vents as steam, the visible cost of body water. It never wets the
  skin; that is the fiction, and it is marked as a divergence (§3.8).
- The puddle is not drinkable: dirty water's real cost is a delayed malaise, which needs a drive with delayed credit.

### 3.4 Warmth

- **A skin node** for felt cold, and **a hand node** for dexterity. Each loses heat to the air, and by evaporating a
  water film where rain or the puddle wets it. Each gains heat from fires' radiation (slice 1's law, physics R2's line
  of sight, each area counted once) and from a held core. Radiation and evaporation are linearised about the
  operating point, so each node has an exponential closed form.
- **Felt cold** from the skin node's band. **Dexterity:** below the hand node's threshold (about 12–16 °C), `strike`
  and `use` slow, decided with a margin band and sent with their reason.
- **Heat harm:** skin above a pain band is felt as burning; past a harm band it causes collapse.

### 3.5 What the player sees

The server decides every band; the wire carries each felt need's band and each instrument's value, and the client
derives nothing.
- **The cyberware's panel:** its temperature and coolant. No energy store: energy is felt.
- **Felt cues at their bands only:** hunger, thirst, cold, burning, each drawn as a distinct shape (the fallback font
  lacks the symbols) with a word.
- **The world:** wet skin darker and glossier, rain, night lighting, steam, items as shapes.
- **Screens:** a resting screen; a collapse screen that says only that the shift ended. The debug HUD is off in
  counted sessions.

### 3.6 The shift and its rests

Three drills at different objects. After each, the player chooses where to rest and asks for it; the host takes the rest as the time dial's sleep preset
(`docs/design/world_v2.md` §0, items 2, 4 and 8: time control is host-only), logged as a host act, never an intent. It
steps the world unpaced,
through the same simulation step, to the next drill's tick hours later (in data), so replay is unchanged. Rest under
the rain and you wake cold; rest without drinking and you wake thirsty. At about 1 ms per tick (measured on slice 1's
simulation), an hour of world takes about 36 s; week 1 measures it on slice 3's.

### 3.7 Determinism

Everything timed (relights, rests, a drill's end, slowdowns) counts ticks inside the simulation step. The copy's
package is `slice3_server`, its log `slice3-log-1`, its data versioned on its own, and every tunable is in its config's
file list. The digest covers a full serialization of the state, tested by changing each field. Collapse puts the
simulation in an ended state at its tick, with a stated precedence when two causes cross on one tick; the server keeps
running and metrics stop there. The log adds request records, rest requests and the host's rest acts. Each drill relights, through
`kindle`'s path, from an ordered list of objects, skipping any burnt out.

### 3.8 Divergences from the body's contract

Phase 5's body is `docs/design/sem_stimuli.md` §3.1's. This slice is evidence, never that model; its divergences: a
held core; fixed skin–core conductance (no vasoconstriction); no basal heat; the cyberware's heat never reaching the
skin; coolant venting in place of sweat, its rate set by the world rather than a controller; two skin nodes, not a
surface. The entry re-check decides what comes from step 5b's body instead (§10).

## 4. Schedule

| Week | Builds | Exit |
|---|---|---|
| 1 | the stores, the chain, rests, their closed forms | a scripted shift: dehydration trips the cyberware sooner, monotonically; a rest raises `D` and drains `L`; replay MATCHES; a rest's wall time measured |
| 2 | sources and intents, the vending act, the wire's bands, cues, collapse | a committed replay fixture, on test data, that reaches every band, collapse and a dispense; frames checked for no meters |
| 3 | a scripted shift freezes the tunables; the owner plays one uncounted shift | the frozen data committed |
| 4 | three counted playtests, a fresh player in at least one | the verdict note |

## 5. Tests the lane keeps

Slice 2's, plus, as closed forms: water's books (outside water never changes `D`); the liver's draw and the gut's
capped transfer; the skin and hand nodes; trip time monotonic in `D`. Also: the test-only need of §3; each spike's tests import their own
package; a request delivered late is logged at the tick it applied and replays without the voice; a replay under two
hash seeds agrees; a shift's log replays bit-identically.

## 6. Reuse

A copy of slice 2's spike into `spikes/slice3/` under its own names (§3.7), wired into the gate as slice 2's brief
lists, with its `_no_real_pacing` guard. It is deleted when its verdict merges, after its logs are redacted and
committed, as slice 1's are (O139).

## 7. Cut list

In order: the third drill; the hand node (cold then stays a cue only); the vending machine. The floor: energy,
water, warmth, the stall, the rests.

## 8. The verdict

`docs/plans/slice3_verdict.md`, ≤ 1,000 words, the owner's words quoted: N0 to N6 with their numbers; which need was
read first, from what cue; which felt like a chore; what the slice suggests for Phase 5's body.

## 9. What a Maxim NPC would feel

None runs here (S2-3, O6). The world owns every store; a Maxim NPC would feel each through `world_set_axis` on a drive
with `drift_rate: 0` (the Exp 60 pattern). At Maxim `1bdae2467`: rising `hunger` and `thirst` steer toward eating and
drinking tools by name (`decisions/nac.py:677-678`); `thermal` yields a cold need, heat none (R-2, OD-C12);
`CouplingSpec` is parsed (`embodiment/spec.py:297-313`) but never read, so the world owns every coupling. Asks the
verdict finds go to the upstream lane.

## 10. The entry re-check

When slice 2's verdict merges, and before any code, the session that starts slice 3:
1. rechecks this plan against slice 2's verdict and its folded plan, and states what changed;
2. maps each store onto step 5b's body where it has merged and provides it, keeping the slice's own nodes only where
   it doesn't, each named in §3.8;
3. resolves every finding `fold.md` defers to this re-check, or asks the owner to rule on it.
