# Slice 3 plan, delta round 1: game design and playtest value

Lens: game design and playtest value (asked for by the owner for slice reviews; not a charter lens). Reviewer: one
independent reader. Diff under review: `git diff 04ae842..c9aef60` (`docs/plans/slice3.md`, and the author's
`docs/design/reviews/slice3/fold.md`). Round-1 report: `game_design.md` in this folder. Statuses are set from the
tree at `c9aef60` (O25), not from the fold table. The owner's rulings of 2026-12-07 (needs bite through
fast-forwarded rests, nothing scaled; air waits for K1) are decisions and are not reargued. Only how the plan applies
them is reviewed.

Evidence: `spikes/slice/data/body.yaml`, `spikes/slice/slice_server/metrics.py` (`TICK_S = 0.1`),
`spikes/slice/slice_server/config.py` (fire `ambient_c` 20 °C), `docs/plans/slice2.md` (H2, the dilemma),
`docs/design/reviews/slice2/physics.md` C7, and `docs/design/reviews/slice_week4/playtests.md` (sessions 2 and 3).
Arithmetic was run with `python3 -c` on the plan's numbers. Each finding says what was run.

**Correction to my round 1 first.** In G12 I said a strike would cost "7% of faithful `E`". On the folded plan's `M`
(6.8 MJ), a strike (120 kJ delivered plus 6 kJ heat) is **1.9%** (*verified*, `python3 -c`). Session 2's whole
Overdrive spend (7 Overdrive strikes, plus 13.1 s/min over 7.8 min at 1.2 kW) is **15% of `M`**. That number feeds D4
below.

## Status of round 1

| Id | Status | Evidence from the tree |
|---|---|---|
| G1 | fixed | §3.2 adds `L`'s resting draw (45 W), §3.3 adds `D`'s resting loss (0.1 L/h), §3.1 adds night, and §3.8's rests carry them. Hunger, thirst and warmth now draw without Overdrive. Fatigue still doesn't (D4). Whether a rest is long enough is D1 |
| G2 | fixed | S3-2: the slice starts after K1. §3.5: the room is entered and the fire is kindled there. The burn-through miscitation is gone. A collapse can now happen (CO₂ dose, oxygenation, heat harm) |
| G3 | fixed | §2 N0: an unexposed need is scored *untested*, never null. Its bands are partly unstated, and its unit of "need" is ambiguous (D1, D4) |
| G4 | fixed | §3.3: `D` counts the refill the body actually supplies (0.36 L/h = `coolant_refill_kg_s`, *verified*). Rain and the puddle never change `D`, and the puddle is priced by warmth, which stays on the floor |
| G5 | open (narrowed) | The stomach capacity is added, but no value is stated. The alignment is answered "by design", and the reason given is the vending machine's rack cost. The machine is §7's last cut, so it is still not on the floor. The second half of the trade predicate ("a stake act taken while a need is at harm") can't fire for hunger or thirst, which have no harm band (§3.2 gives `L` none, §3.3 grades `D` without one). So food still trades against a stake only through the machine, or through losing the stall (D1) |
| G6 | open (narrowed) | The "one variable" claim is dropped and the changes are listed (§1). S3-2 waits for slice 2's verdict to merge, not for H2 to pass. If slice 2's verdict says no dilemma was felt, N1's "stake" has nothing behind it. N3 still compares across slices, not within the shift |
| G7 | open | N3's bar is still "not below slice 2's lowest" rather than derived from its spread. The plan's own baseline line puts slice 1's sessions 3 and 4 at 0.0–0.15 s/min. If slice 2's lowest is 0.0, N3 cannot fail, and the repo's rule makes a test that can't fail a BLOCKER. "Played minutes" fixes the denominator half |
| G8 | fixed | §4 week 3: a scripted shift freezes the tunables before any counted session. The target the scripted shift is checked against is not written (D1) |
| G9 | fixed | §2 defines relief, stake and trade as log predicates, and energy is off the panel (§3.6), so N2 no longer tests reading a gauge for energy. What the predicates measure is D2 |
| G10 | open (narrowed) | The machine is placed in the data center behind the K1 door, and the AI's inputs are listed (§3.1). The decision rule is not: "charges its rack heat when the tree decides" doesn't say when it refuses or dispenses. The fold's "its rule is listed" overstates this. It is the one food source that trades against a stake, so its rule decides whether N1 can fire |
| G11 | fixed | §7: the intake's products and the third drill are cut first, and warmth is on the floor |
| G12 | fixed | §3.2: `M` pays `overdrive_w` and each strike's 120 kJ plus 6 kJ. §5 tests that strikes are paid |

NITs (the author's call): G13 is taken for objects but not for timing. Relights are still at fixed ticks, but rests
now break the rote rhythm, so this is fine. For G14, I found no sentence in §2 saying whether a shrugged-off soft
penalty counts. G15 is moot now that nothing is scaled.

## New findings (text the fold added or changed)

### D1. SHOULD-FIX. `docs/plans/slice3.md::§3.8, §3.2, §3.3, §10 Q3`: whether a rest makes a need bite depends on numbers the plan leaves open, and the arithmetic says a rest must be about a night

The owner's ruling depends on rests crossing the bands. Run on the plan's own faithful numbers (*verified*,
`python3 -c`):

- **Thirst.** During a rest the cyberware sits below 45 °C, so nothing boils. The coolant loop refills its 30 g within
  300 s and then draws nothing more. In a rest, `D` rises only at the resting loss of 0.1 L/h. Thirst starts at 0.8 L,
  so from `D` = 0 a single rest must last **8 h** to wake thirsty. A player who never drinks crosses at the third rest
  if each rest is at least 2.7 h. Played minutes add little: even boiling nonstop, a 10-minute drill adds 0.06 L. Since
  drinking "relieves it at once", a player who drinks at the stall before lying down never wakes thirsty from a rest
  shorter than about 8 h. §3.8's "rest without drinking and you wake thirsty" is true only for rests of a night's
  length, or after several rests without a drink.
- **Hunger.** `L` drains 0.16 MJ per hour of rest, about 9.5% of `L`. A rest of 2, 4, 6 or 8 h takes 19%, 38%, 57% or
  76%. No hunger band is stated, and no starting fill is given. Eating "fills a stomach" and relieves hunger at once,
  and it absorbs at 1 g/min, about 60 g/h, into a 100 g `L`. So eating before each rest keeps `L` near full through
  the rest. While the stall stands, eat-and-drink-then-rest is the dominant routine, and it stops both needs. Hunger
  and thirst then bite mainly after the stall's stock is lost. That is a real delayed cost, but it lands on the stall
  stake (G5).
- **Wall time.** At §3.8's 36 s per world-hour, an 8 h rest is 4.8 min of watching. Three are about 14 min a shift,
  likely more than the played time. That is a chore risk N4 doesn't count, and N6 sets no bar on it (D6).

The levers that decide N0 are free: rest length (open question 3), each store's starting fill, the hunger, fatigue and
cold bands, and the stomach's capacity. Week 3 "freezes the tunables" with a scripted shift that has no written
target. That is the G8 risk in a new form. Nothing is scaled, but the rest length is tuned until needs bite, and it is
tuned on the owner's own uncounted shift.

**Playtest failure:** rests are set at 2–3 h to keep wall time down. The player tops up at the stall before each rest,
as any survival-game player learns to. Thirst and hunger never cross in two sessions, N0 scores both *untested*, and
four weeks answer only warmth and air.

*Suggestion (unverified):* state each store's starting fill and each felt band in §3. State the rest length, or the
rule that sets it, with its target written before week 3. For example: "a player who neither eats nor drinks crosses
thirst by rest 3 and hunger by rest 2", which the numbers above size at 2.7 h or more. Say in §2 that a top-up before
resting is expected, and that the stall's loss is the designed route to hunger.

### D2. SHOULD-FIX. `docs/plans/slice3.md::§2` (the predicates): the trade fires on nearly any relief act, and the forced rest counts as a relief act

- **Trade, first clause:** "a relief act whose stake is lost within the drill". Slice 2's mission is a dilemma, with
  two stakes and a fire that threatens both (`slice2.md` S2-2, H2). Its whole design aims for a stake to be lost in
  most drills. So any `eat` or `drink` in such a drill counts as a trade, whether or not it cost the stake anything.
  The predicate also doesn't say which stake a relief act "has", or whether the relief came before the loss. N1's log
  half is then met by habit, and N1 rests on the interview half alone.
- **Relief, rest:** "resting under shelter" is a relief act, and every drill ends in a rest the player must take
  (§3.8). Any need in its warning band at a drill's end (fatigue, cold) gets a relief act "begun inside its warning
  band" by construction. N2 then passes for those needs whether or not anything was read.
- **No need-to-act mapping.** The predicates don't say which act relieves which need. "Moving into a fire's radiation
  while cold" is also what a player does to fight the fire.

**Playtest failure:** each session, the player eats once and loses the stall to the fire. N1's log half passes in
three of three. Cold is in its band at each drill's end, and N2 passes for warmth by the forced rest. The verdict
reports "needs moved the mission" and "the world is read" on data that would read the same with no needs at all.

*Suggestion (unverified):* map each relief act to the need it relieves. Count a trade only when the relief act came
while the lost stake was reachable and threatened, within a window stated in seconds before the stake's damage
events. Exclude the forced rest from N2, or count only where the player rested, against the bands at that moment.

### D3. SHOULD-FIX. `docs/plans/slice3.md::§3.5`: air hunger can't arrive apart from heat, so the air need can't be told apart in N0, N2 or the collapse interview

- §3.5 says the intake's "about 3.9% CO₂" is "inside the band where air hunger is felt (from about 3%)". The 3.9% is
  a **mass** fraction (§3.5 carries mass fractions). It is 2.6% by **volume** (*verified*: 390 K × c_p ÷ 13.1 MJ/kg O₂
  × 0.95 × 44/32 = 3.9% mass, 2.6% vol), and physiology states CO₂ thresholds by volume. If the band is volumetric, the
  intake never reaches it. Also, 390 K is C7's centreline value under a plume, so it holds only for a drill whose fire
  sits under the intake.
- More important for play: the same fire heats the same air. A well-mixed room reaches 3% CO₂ by volume (4.5% by mass)
  only after the fire has released enough heat to warm that air by **448 K** adiabatically (*verified*, same
  calculation). The intake case is the same: air at 390 K excess, with a room time constant of about 60 s (C6). Wall
  losses take some of that heat, but the room is at §3.4's heat-harm band long before, or at the same time as,
  breathlessness. Low O₂ is never felt (§3.5). The only air cue that arrives alone is the instrument alarm.

**Playtest failure:** the player leaves the room because it's burning. The log scores it as an air relief act ("leaving
the room while an air band is active"). A collapse is logged as CO₂ dose by the precedence rule, and the player says
"it got too hot". N2's "names the cause of every collapse" fails on a cue the player had no way to tell apart. N0
marks air *exposed* although the player never met it as anything but heat.

*Suggestion (unverified):* state the band's units. Have the week-1 scripted shift report the room's temperature when
CO₂ first crosses air hunger. Score air in N0 and N2 only where the air band crossed while the heat bands didn't, and
say in §2 that otherwise air is untested in this slice.

### D4. SHOULD-FIX. `docs/plans/slice3.md::§2 N0, §3.2`: N0's "need" is ambiguous, and fatigue will likely never be exposed while "energy" counts as exposed through hunger

§1 S3-3 counts four needs, but energy has two felt cues on two stores (§3.2). `M` drains only through Overdrive and
strikes, and it refills during rests. Session 2, the most Overdrive-heavy free play recorded, spent 15% of `M`
(*verified*). Even three such drills spend about 45% before rest refills. Unless fatigue's band sits above about 55%
fill, fatigue is never crossed. If N0 counts "energy" exposed when hunger crosses, the slice reports that energy was
tested when its Overdrive half never was. That half is the one tied to N3.

*Suggestion (unverified):* score N0, N1 and N2 per felt cue (fatigue, hunger, thirst, cold, burning, air hunger, O₂
alarm), not per need.

### D5. SHOULD-FIX. `docs/plans/slice3.md::§3.8, §3.7, §3.1`: what fires and night do over hours of unpaced stepping is unstated

`rest` steps "the world unpaced, through the same simulation step" for hours. The plan doesn't say whether a drill's
end puts out a fire still burning. If it doesn't, the stall, the wall, or the room can burn down during a rest, while
the player has no input. A stake lost then is not a decision, and the trade predicate's "within the drill" has no
meaning across it. The stall's stock (the food source, §3.1) can vanish in rest 1. Relights "skip any burnt out"
object, and the ordered list can run out before drill 3. Separately, night is "the alley's air cells start cold". The
plan doesn't say what keeps the alley cold for hours: slice 1's fire law uses a fixed 20 °C ambient (`config.py`), and
fires heat the cells. Warmth's exposure in drills 2 and 3 then depends on a boundary nobody stated.

*Suggestion (unverified):* state what a drill's end does to a burning fire, and what holds the night's air temperature
across rests. Add both to week 1's scripted-shift exit.

### D6. NIT. `docs/plans/slice3.md::§2 N6`: "a rest's wall time as measured in week 1" is a bar set by its own measurement

It can't fail. Write the wall-time budget a rest may take (for example, from the tolerable wait D1 implies) before
week 1 measures it.

### D7. NIT. `docs/plans/slice3.md::§3.5, §3.6`: low O₂ is instrument-only, so its N2 tests reading a gauge

Round-1 G9 raised this for energy, and the fold fixed it. The fold made it true for O₂. That is a faithful choice,
but N2's "the world is read" should exclude the O₂ alarm or report it apart.

### D8. NIT. `docs/plans/slice3.md::§3.4, §3.8`: a cold rest has no memory

With a held core and a skin node whose time constant is minutes, a rest in the rain ends at the same steady state as
standing there. "Wake cold" lasts as long as it takes to reach a fire. The rest's location costs a few minutes of slow
hands at the next drill's start, and no more. That is fine if intended, but N5's "where the player chose to rest"
will then mostly read danger (heat, CO₂), not warmth.

## Counts

Round 1: 8 fixed (G1, G2, G3, G4, G8, G9, G11, G12), 4 open (G5, G6, G7, G10), none deferred or rejected.

New: 0 BLOCKER, 5 SHOULD-FIX (D1–D5), 3 NIT (D6–D8).
