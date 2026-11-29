# Slice 2 plan review: game design and playtest value

Lens: game design and playtest value (asked for by the owner; not a charter lens). Reviewer: one independent reader.
Document: `docs/plans/slice2.md` at `25fae2a`. Evidence read: `docs/plans/vertical_slice.md` §1, §3.3–§3.5, §7, §8;
`docs/design/reviews/slice_week4/playtests.md` on `phase1/slice-week4` (`8302d03`); `docs/roadmap.md` Phases 4–8;
`docs/design/world_v2.md` §10.

## Verdict

**Build a smaller version, after a one-to-two-day paper spike, and reframe the question around the minds.** As
written there is no dilemma: the vendor's douse rule puts the dumpster out on its own, one sprinkler shot at the
dumpster saves both stakes, nothing makes Overdrive useful against the fire, and nothing the player says changes
what either mind does. H1's bar rests on a misquoted baseline and one curious press of Shift meets it. Three weeks
would most likely yield a verdict that can't tell "objectives don't help" from "this scenario had no decision".

The owner's evidence points elsewhere: the one fun thing in slice 1 was a mind that remembered the player. The
riskiest open question is whether **what you say to a mind changes what it does, under a physical threat**. A
smaller slice 2 can test that for less.

Counts: 4 BLOCKER, 8 SHOULD-FIX, 3 NIT.

## BLOCKER

### G1. §3.1, §3.6: the vendor solves the fire before the player can act

The dumpster is "2 m from the stall". Slice 1's vendor (`vertical_slice.md` §3.5, rule 2) douses "a fire under
100 kW within 3 m of the stall, from 1.2 m, while it has a charge", and slice 2 keeps that vendor and adds that it
values the stall. Under slice 1's growth law, power grows as (t / 90 s)², so a dumpster fire spends its first tens of
seconds under 100 kW, inside the vendor's douse radius. Session 3's one douse took 0.3 s from start to doused.

**Playtest failure:** the scripted ignition (or the player's `kindle`) lights the dumpster; within seconds the vendor
walks over and puts it out. The wall never catches, the room never warms, the AI never acts. The session measures
nothing about a dilemma. With the charge gone, the vendor's only other rule is flee: again no conflict.

**The deeper problem:** no element in §3 sets one stake against the other. One sprinkler shot "at the wall or the
dumpster" (§3.5) aimed at the dumpster saves the wall and the stall at once. Pulling the dumpster "away from the
wall" (§3.4) doesn't say where it goes, so it may save both too. A dilemma needs an action space in which every
available action that saves A costs B, or costs something the player values (heat, time, exposure, trust). The plan
names the stakes and never builds the conflict.

*Suggestions (unverified):* make the vendor's douse unable to reach the dumpster (a fence, or a fire past 100 kW
by the time anyone sees it, from a timed ignition already under way); aim the sprinkler at the room and the
wall's inside face only, so it can't help the stall; put the only clear floor for the dumpster between the wall and
the stall, so pulling it from the wall brings it to the stall; give the vendor one charge and two fires.
Then state in §3 why every obvious move costs something.

### G2. §3.4, §2 H1: nothing in slice 2 makes Overdrive useful against the threat

Overdrive buys speed (3 m/s against 1.5) and a harder strike that "can't breach a wall" (`vertical_slice.md` §3.4).
Slice 2 adds `use` (door, fan, pull the dumpster), with no Overdrive effect. Meanwhile slice 1's ladder trips
Overdrive in 31 s at 1 m from a full fire, so fighting the fire in Overdrive is punished, not rewarded.
The owner said heat "needs to be tangentially related to the objective"; the plan ties the objective to fire, and
heat stays a side cost.

**Playtest failure:** the alley is 8 m across; walking it at 1.5 m/s takes about 5 s. No timing in the scenario is
stated, so nothing says 5 s saved matters. The player walks to the dumpster, pulls it, talks to the AI, and wins or
loses without Overdrive. H1 then fails, and the verdict reads "an objective is not the missing piece" (§2), when
what was missing was any use for Overdrive in this objective.

*Suggestions (unverified):* give the stakes a single action that only Overdrive can do (pulling a full dumpster
takes an Overdrive pull; the jammed door opens only to an Overdrive strike), and a clock that walking can't beat
(the wall's inside face reaches the room's damage point in N s; walking there and back takes more than N).
Overdrive near the fire then costs heat the player has a reason to pay (`world_v2.md` §10).

### G3. §2 H1: the baseline is misquoted, and the bar is trivially met

The plan says the owner held Overdrive "0.15 to 0.2 s a minute in two sessions", and sets H1's bar at "slice 1's
highest free-play value (0.2 s/min)". The playtest notes record three free-play values: session 1 at 0.2 s/min (on
the old rule, Overdrive only while moving), **session 2 at 13.1 s/min** (free play, on the current rule, with a trip
that held 46% of the session), and session 3's free part at 0.15 s/min. The highest free-play value is 13.1, not
0.2. Leaving session 2 out may be defensible (it was the first session after the rule change, and novelty plausibly
drove it), but the plan doesn't say it left it out or why, and calls the result "the baseline's own spread".

Even as written, 0.2 s/min is 2 s of Shift in a 10-minute session: one curious tap clears it, and the
designer-player, knowing the hypothesis, can clear it by intent. A spread of 0.15 to 13.1 also shows the measure's
noise exceeds any effect the slice could produce.

**Playtest failure:** H1 passes in all three sessions because the owner presses Shift out of curiosity or habit; the
verdict reports "heat gets spent" when it was never spent on a stake.

*Suggestion (unverified):* measure purpose, not volume. Count Overdrive seconds in service of a stake (while within
reach of the dumpster, door or stall during the threat window, or immediately before an Overdrive-only action), and
compare them with Overdrive seconds outside the threat window in the same session. State session 2's value and the
reason for excluding it, if it is excluded.

### G4. §3.5, §3.4, §2 H3: talking can't change what either mind does

The plan keeps slice 1's rule: "a line can't become an act". The vendor's `say` "can change what the NPC says, never
what it does" (`vertical_slice.md` §3.5), and the AI's tree decides its acts from a value table. Nothing lets the
player ask the AI to fire the sprinkler, open the door, or hold off; nothing lets the player talk the vendor into
leaving the stall. So the minds' acts are the same whatever the player says.

This is the most important finding here, because it is the part the owner loved ("remembered me and reacted to
me") and the refined idea is to "work with NPCs" and the AI. A negotiation the other side can't be moved by is a
cutscene. H3 measures the player's reaction to flavour text, not whether the minds are worth dealing with.

**Playtest failure:** the owner asks the AI to sprinkle the dumpster; it answers in words ("Understood, diverting
coolant") and does whatever its tree says, which may be the opposite. Session 3 already showed lines
contradicting acts. The verdict reports that minds don't matter, when the slice was built so they couldn't.

*Suggestion (unverified):* keep the safety rule and still let talk matter. A `say` near the AI is matched, by code,
not by the LLM, against a closed list of requests (sprinkle wall, sprinkle dumpster, run fan, open door, lock door,
hold), or the client offers them as buttons beside free text. The tree weighs it against its value table, rack heat and
exposure, grants or refuses it, and the voice words the decision. The LLM never writes an act; the player's words
reach the decision as a validated intent.

## SHOULD-FIX

### G5. §3.3: the threat to the AI is absent from the physics as written

A 0.4 m wooden wall has a conduction time scale L²/α of about 10⁶ s (my estimate, α about 1.5 × 10⁻⁷ m²/s): days. The room is fed "by the wall's inside face (through the heat field)", and slice 1's fuel law has no
burn-through. So in a session the room barely warms unless a constant the designer set makes it.

**Playtest failure:** the wall burns; the room's temperature crawls up a degree; the AI's stake never becomes real,
and the dilemma collapses to "save the stall".

*Suggestion (unverified):* make the link explicit and gamey, as slice 1's heat debt was: the wall's burning power
feeds the room's node through one named, commented coupling sized so the rack trips at a stated time after the wall
lights. State that time in §3; it is the dilemma's clock (G6).

### G6. §3, §4: there is no scenario script and no dilemma clock

The plan doesn't say who lights the dumpster in free play, or when. If the player lights it with `kindle`, the
threat is self-inflicted and avoidable. The times from ignition to the wall catching, the rack tripping and the
stall burning are never given, and those three numbers are the whole design of a timed dilemma.

**Playtest failure:** nothing is burning; the owner wanders, then lights the dumpster to see what happens: a
sandbox again, the condition slice 1 said produced no pressure.

*Suggestion (unverified):* an ignition the player doesn't control (a fire already started when the session opens,
or one at a fixed tick), and a table in §3 of the three loss times from the fuel and coupling laws, computed before
code. If the table shows one action saves both, stop before week 1.

### G7. §2, §7 (slice 1): one designer-player can't answer H2 or H3

The owner wrote the value table and reads every log. H2's evidence is the answer to "what were you trying to save,
and why?", a question that names the dilemma it tests for; the designer will name a choice whether or not one was
felt. By session 2 the player knows the timings, and the dilemma is a puzzle with a known answer.

The owner's ruling ("the owner plays the sessions until an objective exists") ends exactly when slice 2 ships: it
is that objective. Slice 1's §7 asked for two fresh players, and recorded the cost of having none.

**Playtest failure:** H2 passes on the owner's informed answers; the first stranger never notices the wall burning.

*Suggestions (unverified):* the cheapest fresh signal is one person, 20 minutes, over a screen share, thinking
aloud, told only "you're a scientist; this is your alley; your AI is in that building", with the owner silent and
recording. One such session is worth more for H2 than the two later designer sessions. Ask "what happened?" before
the named-stake question. Without a fresh player, §2 should say H2 tests only "is there a decision at all", not "is
it felt".

### G8. §1 S2-3, §3.5, §4: a behaviour tree is the costly way to prototype the AI

Week 2 builds the AI's tree, value table, acts and voice. Whether an AI partner is worth dealing with in a crisis is
answered faster by a Wizard-of-Oz prototype: a human drives the AI's acts and types its lines from a debug console
while the player plays. That needs the acts and the console, not the tree. It also responds to what the player actually says, as a Maxim AI is
meant to. With a fresh player (G7), the owner is the ideal wizard. The tree can follow, written from what the wizard
did.

**Playtest failure for the plan as written:** the designer plays against a value table they wrote, and the session
tests whether the designer's guess is fun to the designer.

*Suggestion (unverified):* cut the tree from slice 2; build the acts, the console and logging of the wizard's
choices (the wizard's acts are intents in the log, so replay holds).

### G9. §2: the central question is aimed at heat; the evidence says aim it at the minds

The owner said heat didn't change behaviour "because heat also doesn't really affect me", and that NPC interaction
"will definitely be a highlight". Slice 2 still leads with heat. Heat is a cost, and a cost matters only once the
player wants something; the minds are the want.

**Playtest failure:** H1 and H2 pass and physics breadth is scheduled; that the minds made the session fun is one
sentence in the verdict instead of its result.

*Suggestion (unverified):* reword the question to "under a shared physical threat, does what the player says to two
minds that want different things change the outcome, and is heat what the player pays to back their choice?" Put the
minds first, measured as requests made, granted and refused, and, with a coded request matcher (G4), whether the
outcome differs from a replay with the player's `say` intents removed.

### G10. §2 H3: "a line, then a change of course within 10 s" has no base rate

A player changes course every few seconds. Without the same window measured after random moments, the rule counts
coincidence, and with a designer expecting H3, deliberate compliance.

**Playtest failure:** H3 passes because the player turned around 6 s after an AI line, while heading to the
dumpster they had already decided to pull.

*Suggestion (unverified):* compare with 10 s windows after random ticks; better, use G9's measure.

### G11. §3.5, §7: exposure is a number with no cost, and the cut list cuts the wrong thing first

Exposure rises with every AI act and "what it costs is out of scope". A cost-free counter is noise: nothing to trade
against. And the cut list cuts "the camera's speaker" first, the AI's voice, closest to what the owner found fun,
while the fan and door survive.

**Playtest failure:** the owner ignores exposure; the verdict reports "exposure didn't matter", which the design
guaranteed. Or the speaker is cut and H3 is tested on a voiceless AI.

*Suggestions (unverified):* give exposure one consequence (past a threshold the AI goes dark for the rest of the
session, or refuses requests), or cut it first. Reorder the cut list: fan, door, exposure's display, then the
speaker last.

### G12. §3.5: a second voiced mind on a voice that already fails

Session 3 found answers "fast but weak": parroting, contradicting the vendor's acts, looping; part of the cause is a
prompt that repeats the player's last lines. Slice 2 adds a second mind on the same voice, with no fix named.

**Playtest failure:** the AI says "I'll protect the stall" while the tree sprinkles the wall; the owner reads the
mind as broken. H3 fails on the voice, and the verdict can't separate a bad voice from a pointless AI.

*Suggestion (unverified):* fix the known prompt defect before week 2 (the duplicated "player said" lines), and have
the voice word only the decision the tree or wizard already made, given as a field.

## NIT

### G13. §2: a null overclaims

"A null on H1 or H2 is a result: it says the objective is not the missing piece." With G1 and G2 unfixed, a null
would be on this scenario, not on objectives.
*Suggestion:* "says this objective didn't supply it; the verdict says whether the scenario or the idea failed".

### G14. §9: the premise enters the roadmap before slice 2 tests it

§9.1 writes the premise into the roadmap while slice 2 is "its first test"; §9.3 and §9.5 aren't tested by slice 2
at all. *Suggestion:* move §9 to its own short proposal, reviewed apart, and record
§9.1 as "proposed, pending slice 2's verdict".

### G15. §3.5: the AI is written as a stranger, not the player's creation

The player made this AI, yet the value table says nothing about the player. The creator relationship is the
story's hook and free to test: does the AI weigh its maker's request above its own rack?
*Suggestion:* one row in the value table for the player, and one line of intro that tells the player who the AI is.

## The smaller slice 2 I'd build

1. **Paper spike, one to two days, no code.** Compute the dilemma clock (G6) from the fuel law and one gamey
   coupling (G5). Run it as a tabletop round: the owner plays, someone (a Claude session is fine) runs the vendor
   and AI from their rules, 5 s per turn. Redesign if one action saves both stakes, Overdrive is never worth paying,
   or no request changes the outcome. This answers G1, G2 and G4 in days.
2. **Build, about two weeks:** the wall, the dumpster with a timed ignition, one gamey room-and-rack coupling, the
   sprinkler aimed at the room only, `use` with one Overdrive-only pull, the vendor with a douse it can't use on the
   dumpster, and the AI's acts behind a wizard console with a closed request list from `say` (G4, G8). No fan, no
   door, no exposure unless it has a cost.
3. **Play:** one designer session to shake out bugs, then at least one fresh player with the owner as wizard and
   silent observer (G7), then a designer session.
4. **Measure:** requests made, granted and refused; Overdrive
   seconds in service of a stake against outside the threat window (G3); the fresh player's unprompted account of
   what happened.

On open question 1: slice 1 shows heat without an objective doesn't engage this player. It doesn't say whether a
mind you can bargain with under threat is the game, the most important thing left to learn before Phases 2 and 4
spend months. Worth testing, not with this design or at this cost.
