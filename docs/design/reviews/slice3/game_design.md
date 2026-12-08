# Slice 3 plan review: game design and playtest value

Lens: game design and playtest value (asked for by the owner for slice reviews; not a charter lens). Reviewer: one
independent reader. Document: `docs/plans/slice3.md` at `7ff3ecc` (`git diff origin/main...HEAD`). Evidence read:
`docs/plans/slice2.md` (still the unfolded draft at `25fae2a`), `docs/plans/next_steps/slice2.md` (door cut until
K1), `docs/design/reviews/slice2/game_design.md`, `rulings.md` (R3: "Burn-through and smoke wait") and
`physics.md` R3; `docs/design/reviews/slice_week4/playtests.md` (sessions 1 to 3); `spikes/slice/data/body.yaml`;
`docs/roadmap.md` (premise, Phase 5's economy of needs). Arithmetic below was run with `python3 -c` on the plan's
and `body.yaml`'s numbers; each such suggestion says so.

## Verdict

**Not ready to build as written.** The question is a good one and the energy-heat-water chain is a genuinely
interesting design. But as specified, no need is likely to bite in free play, and the plan has no check that tells
"needs don't change choices" from "no need was ever in play". Three reasons: every need but warmth is drawn only by
Overdrive or a fire, and slice 1's free play held Overdrive 0.15 to 0.2 s a minute; the air need lives in a room the
player can't enter (the door is cut until K1, and burn-through waits, R3); and the one food source is aligned with
the mission's stake rather than against it. Three weeks would most likely end with N1 and N2 null and a verdict that
reads "needs don't help", which the design never gave a chance to be false. The fixes are mostly cheap: a resting
draw, a precondition bar, an honest cut order, and scales fixed before the counted sessions.

Counts: 3 BLOCKER, 9 SHOULD-FIX, 3 NIT.

## BLOCKER

### G1. §3.2–§3.4: the needs are drawn only by Overdrive, and Overdrive is what slice 1's player didn't use

§3.3 leaves out the resting draw, so `E` falls only while Overdrive is held. §3.4's `D` rises only when coolant boils,
which needs the cyberware above 45 °C: Overdrive or standing near a fire. Run on the plan's numbers (*verified*,
`python3 -c`): over a 30-minute shift, slice 1's free-play rates (0.15 and 0.2 s/min) draw 5.4 to 7.2 kJ, 0.3 to
0.4% of `E`. Session 2's outlier (13.1 s/min) draws 28%. Even that is short of any band.

The loop also closes on itself. If the needs work as a cost on Overdrive (the plan's own N3 worry), the player uses
less Overdrive, and then the needs stop. A careful player who never holds Shift has no hunger and no thirst for the
whole shift. That isn't a decision; it's an off switch. Survival games that make needs carry a decision all run a
**baseline drain** that sets the clock, and add activity on top. The Long Dark burns calories at rest and more when
you sprint or carry. Don't Starve and Subnautica drain hunger and water on a fixed clock whatever you do. RimWorld
and Oxygen Not Included do the same for colonists. The activity term shapes the decision ("is this sprint worth it?"),
but the baseline is what guarantees there is one.

**Playtest failure:** three shifts are played. The player overdrives once or twice per drill, as in slice 1. `E` never
leaves its top band, `D` never reaches thirst (G4), and the verdict records N1 null ("needs under a mission don't
change choices at this scale", §2). In fact no need was ever in play.

*Suggestions (unverified):* add a resting draw to `E` and `D`, scaled per S3-4, sized so that a player who never
overdrives still crosses the warning band once per shift. Then Overdrive's draw becomes the choice that brings the band
closer. Or, if `E` is meant to be Overdrive's fuel and nothing else, say so, rename the question for energy
("does a finite Overdrive fuel change the mission?"), and drop "hunger" as a felt body need.

### G2. §3.6, §3.8: the air need can't reach the player, so the shift has no fail state

The body "reads the air of the zone it is in". The only zone with O₂ and CO₂ is the data centre's room, and the player
can't enter it. Slice 2's brief cuts the door until K1 ("the door is cut ... the room's air loses heat through the fan
alone"), and §3.6 itself says "without a door (K1)". §3.6's fire in the room has two routes, and neither is available:
- "The wall burned through, slice 2 R3": the rulings say "The wall is a barrier, not fuel. Burn-through and smoke
  wait."
- "One the player kindles": `kindle` has a 1.5 m reach (`body.yaml`), from outside a sealed room.

Intake air is about 0.7% CO₂ at 100 K excess (§3.6's own figure), below air hunger's 3 to 5%. So no zone the player
stands in ever moves the air need. Low O₂ is the only cause of collapse (§3.3: "no death from hunger"; §3.5: "no
hypothermia"), so **collapse can't happen**. §3.8's fail state, N2's "names the cause of every collapse" and open
question 3 are all vacuous, and N1's own example ("leaving the rack's room to breathe") is impossible. Yet "air in the
room" is on §7's floor, so it is the one need the cut list protects.

**Playtest failure:** a week of air physics is built and closed-form tested. In three sessions the O₂ readout never
moves, N2's collapse clause passes vacuously, and the verdict can't say anything about air.

*Suggestions (unverified):* either make slice 3 wait for K1 and say so in S3-2, or move the air need to a place the
player can stand (a sheltered dead end, a doorway alcove, the dumpster's lee) where the plume's products or a kindled
fire pool. Otherwise cut air from §7's floor and from N1's examples.

### G3. §2: no precondition bar, so a null can't be told from "no need-relevant decision"

§2 says a null on N1 means needs don't change choices, and a null on N2 means the cues aren't readable. Both readings
assume that each need entered its warning band while a stake was still open. Nothing in §2 checks that. Given G1 and
G2, the likeliest outcome is that some needs never cross a band in some sessions. N2's "at least once in each session"
then either fails (and reads as unreadable cues) or is undefined.

This is the same defect slice 2's review raised (that review's G1 and G6: "a verdict that can't tell 'objectives don't
help' from 'this scenario had no decision'"), one layer down.

*Suggestions (unverified):* pre-register an **N0, exposure**. From the log, for each session and each need: did it
cross its warning band, and when, against the drill's open stakes? A need that never crossed is scored "untested" in
N1 and N2, not null. The verdict may claim a null only for a need that was exposed in at least two sessions. N0 needs
no new telemetry: §3.9 already logs band crossings.

## SHOULD-FIX

### G4. §3.4: water's arithmetic uses the wrong rate; thirst can't arrive in a shift even with constant boiling

§3.4 says 2% takes "about 45 minutes at slice 1's evaporation cap (0.6 g/s)". But §3.2 and §5 make the body's loss
the **coolant refill** ("body water drawn equals coolant refilled from the body"), and `coolant_refill_kg_s` is
0.0001, which is 0.1 g/s. Boiling first spends the 30 g of coolant in the loop, then is capped by refill. Worst case,
boiling for the whole 30-minute shift, `D` reaches 0.21 kg (*verified*, `python3 -c`). Thirst starts at 0.8 kg, and
1% alone takes 2.2 hours at 0.1 g/s. Worse, the puddle (10 g/s) and rain refill coolant at no body-water cost, so a
player who cools in the puddle never loses water at all.

**Failure:** tuning in week 3 finds the scale has to be about 4× just to reach thirst under nonstop boiling, which no
real session approaches. With G1, the real factor is much larger. N5's report then rests on a premise the plan
misstated.

*Suggestion (unverified):* restate §3.4 on the refill rate. Decide whether refill from the body is raised to what sweat
really costs, which is a faithful sweat rate of the order the 0.6 g/s cap already implies. Say what the puddle costs
in water terms, or admit that only G11's cold prices it.

### G5. §3.1, §3.3: the food stake is aligned with the mission, eating can be front-loaded, and the one real trade-off is cut second

"The food stake *is* the stall stake" (§3.1). Saving the stall serves the mission and the need at once, so it is never
"a need at a stake's cost". This repeats slice 2's G1 ("one sprinkler shot ... saves both stakes"). The gut `G` has no
capacity stated, so the dominant play is to eat the stall's whole stock during the first quiet minute (or before drill
1) and bank it. After that the stall burning costs the body nothing. The one source that *does* trade a need against a
stake is the vending machine: every dispense heats the AI's rack, which is the other stake. That is §7's second cut.

**Playtest failure:** the player eats everything at the start, and energy never bites again. N1 can only be met by the
AI's vending machine, which was cut in week 3.

*Suggestions (unverified):* cap `G` at a stomach's size and make the stock perishable by the fire, not edible up front.
Put food or water where getting it costs a stake (in the plume's lee, behind the burning dumpster). Move the vending
machine below warmth on §7, or onto the floor, since it is the slice's only built-in need-versus-stake trade.

### G6. §1 S3-2, §2: "one variable" is not true, and slice 3 inherits slice 2's mission whatever slice 2's verdict says

Slice 3 adds the body, and also:
- the shift (three drills where slice 2 had one);
- night air (which also changes slice 1's tuned heat ladder through `h_a_w_k`, so cold air cools the cyberware and
  makes Overdrive cheaper, which pushes N3 the opposite way to the needs);
- rain;
- a new AI act (the vending machine);
- repeated ignitions.

N3's comparison with slice 2 is confounded by at least the shift and the night. The players also confound it: R7 puts
the first fresh player on slice 2, and whoever plays slice 3 will have played the drill before.

Separately, "unchanged" binds slice 3 to slice 2's mission even if slice 2's H2 comes back null (no dilemma felt). In
that case N1's "a stake at a need's cost" has no stake to pay with.

*Suggestions (unverified):* drop the "one variable" claim and list the variables. Make slice 3's start conditional on
slice 2's H2 passing, or on its verdict naming the mission fix slice 3 carries. Compare N3 within the shift (drill 1
against drill 3) rather than across slices.

### G7. §2 N3: the bar is not derived from the source's spread, and the denominator moved

"At or above slice 2's lowest free-play session" is a rule picked for its looseness, not derived from scatter. Slice
1's three free-play values span 0.15 to 13.1 s/min, a factor of 87 (`playtests.md`, sessions 1 to 3). With n = 3
against n = 3, "≥ the lowest" passes almost anything; it is a floor near zero if slice 2 looks like slice 1. Shift
sessions also include the quiet minutes, when there is no reason to overdrive, which lowers s/min mechanically. And the
plan *designs* the needs to tax Overdrive, so N3 failing is the intended mechanism working, not evidence that the core
mechanic died.

*Suggestions (unverified):* derive the bar from slice 2's three values with the spread written down (for example, the
lowest divided by the max/min ratio, to admit the measured scatter). Or make N3 reported, not barred, as N4 and N5 are.
Either way, count only drill time in the denominator.

### G8. §4 week 3, S3-4: the scales are tuned during the counted sessions, toward the outcome being measured

"Tuning (scales first) and three playtests" in one week means the scales change between counted sessions, or are tuned
by the owner playing until needs "bite", and then measured by the same player. A scale tuned until the owner feels
hunger makes N1 pass by construction, and three sessions on three scales aren't three samples of one design.

*Suggestion (unverified):* fix each scale before the first counted session, with the target written first. For
example: "under slice 2's median Overdrive rate plus the resting draw, `E` crosses its warning band in drill 2." Check
it with a scripted shift at week 2's exit. Then apply slice 2's one-change-per-session rule.

### G9. §2 N1, N2: not measurable from the log as written

- **N1**'s "an act that served a need at a mission stake's cost" has no log definition. Which events count as a relief
  act, which as a stake cost, in what window, and who codes it before reading the interview? "Saving the stall because
  the food is there" is a motive, not a log event.
- **N2**'s "relief act in the warning band at least once" is met by any top-up habit. Its subject is "the world is
  read", but energy is shown as a number on the panel (§3.7), so for energy N2 tests reading a gauge, not the world.
  Thirst's harm is "trips sooner" (§3.4), and no cue ties a sooner trip to water, so the interview is the only reader of
  that link.

*Suggestions (unverified):* pre-register N1's event pairs, such as "relief act within N s of a stake's damage event,
when the player could reach the stake", from §3.9's fields. Restrict N2 to the felt-only needs (thirst, cold, air
hunger). Add one interview question that asks the player to explain a trip that happened while dehydrated.

### G10. §3.1: the vending machine is unspecified: where it stands and when the AI dispenses

"A component on the AI's motherboard" doesn't say where the machine stands. If it is in the sealed room (G2), the
player can't reach it. The AI is scripted from a closed set with a value table (R1). The plan adds "feed or refuse"
without a rule: what it reads, how the player asks (`say` mapped to which request), and what the exposure costs. This
is the one place where slice 1's highlight (a mind that answers you) meets the needs. Left unspecified, it gets built
in week 2 by guesswork.

*Suggestion (unverified):* place it on the alley side of the wall. Add `dispense` to the AI's closed set with its
value-table rule, for example: refuse while rack heat is above X; dispense on a request when exposure is below Y.

### G11. §7: the cut list cuts first the only need that bites at faithful values, and with it the puddle's only cost

Warmth is the one need the plan says bites "in minutes ... unscaled" (§3.5). Energy and water need scales (G1, G4).
Warmth is also what prices the puddle: rain and the puddle cost no body water (§3.2), so once warmth is gone the puddle
is free cooling, and water's trade-off collapses as well. Cutting warmth first protects the two needs least likely to
bite and removes the cleanest decision §3.5 names ("the puddle that saves your cyberware chills you").

*Suggestion (unverified):* reorder §7 to cut the intake's products and the third drill first. Put warmth and the chain
on the floor, and air last (or out, per G2).

### G12. §3.2, §3.3: the energy books leave out Overdrive's strike, the act the player actually used

§3.2 draws `E` at `overdrive_w` only. An Overdrive strike delivers 120 kJ (`strike.overdrive_energy_j`) and heats the
cyberware 6 kJ, from no store. Session 3 had 13 strikes. If a strike drew its energy faithfully, each one would be 7% of
faithful `E` (*verified*, `python3 -c`), which makes strikes the main energy cost. As written they are free, so the
hardest-hitting use of Overdrive is exempt from the need that is meant to tax it. "Energy conservation is the link"
then holds only for moving.

*Suggestion (unverified):* have each strike draw its delivered energy plus its heat from `E`, and add the strike to
§5's energy-books test.

## NIT

### G13. §3.8: three identical drills invite rote play

Relighting "at a scripted object and time" three times means drill 3 is played from memory, and a fixed one-minute
quiet gap turns eating and drinking into a scheduled routine. That is Don't Starve's "eat at dusk" habit, which N4
would then measure as chore-like behaviour the design itself invited. Vary the ignition object or the timing per drill
from the data file. On open question 2: the shift is the right unit for this question. Persistence across sessions
would drop n below three and would need a save format.

### G14. §10 Q3: collapse versus revival is moot until something can collapse the player

See G2. Every need's harm is a soft penalty (no Overdrive, slower walking, clumsy hands). Soft penalties carry decisions
in RimWorld and Oxygen Not Included because those games run for hours. In a 20-minute shift, the player may simply
accept them. Say in §2 whether a soft penalty that the player shrugs off counts as "the needs moved the mission".

### G15. §2 N5: "whether energy and water bite within one mission at faithful sizes" is already answered on paper

G1 and G4 show that, at faithful sizes, energy and water don't bite within a mission or a shift at slice 1's rates.
Record that as the prior now, so N5 reports how far the scale had to move rather than rediscovering it.
