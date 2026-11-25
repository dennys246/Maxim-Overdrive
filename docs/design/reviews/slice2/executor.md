# Slice 2 plan: Executor review (round 1, 2026-11-25)

Reviewer lens: Executor. The question: are the plan's claims about the existing code, documents and numbers true,
and can it be built as written? Read: `docs/plans/slice2.md` at `25fae2a`; `docs/code_review.md`; CLAUDE.md;
`docs/plans/vertical_slice.md`; `docs/roadmap.md`; `docs/design/tile_and_client.md`; slice 1's code, data, tests and
`docs/design/reviews/slice_week4/playtests.md` on `phase1/slice-week4` (tip `8302d03`); `src/simcore/core/`
(`applier.py`, `heat.py`, `deposit.py`, `damage/thermal.py`, `intents.py`, `imagination.py`) and
`data/world/actions.yaml`, `data/materials/core.yaml` at `25fae2a`.

What I ran: arithmetic in Python only (conduction through wood by the semi-infinite-slab closed form; peak fuel
powers by `fire.py::Fuel.peak_power_w`'s formula with `fire.py::exposed_area`). Nothing in the slice was run. Every
"computed" number below is from those, with the inputs named.

Counts: **5 BLOCKER, 7 SHOULD-FIX, 5 NIT.**

## BLOCKERs

### X1. §2 H1 and the preamble misquote slice 1's baseline; the bar is wrong
The plan says the owner "held Overdrive 0.15 to 0.2 s a minute in two sessions" in free play, and sets H1's bar at
"slice 1's highest free-play value (0.2 s/min)". `playtests.md` on `phase1/slice-week4`:
- Session 1: 0.2 s/min (line 72), played on the **old rule**, where Overdrive counted only while moving; standing with
  Shift held showed "Overdrive off" (lines 95–97). It replays only on `a147467` (line 103).
- Session 2, a free playtest on the current rule: **13.1 s per minute**, one trip, 46% of the session tripped
  (line 109–110).
- Session 3, free-play part (ticks 0–4,410): 0.15 s/min (line 151).
- Session 4: not played; its tuning-log row has no log (line 67).

So the highest free-play value on the current rule is 13.1, not 0.2; the "two sessions" are one session on a
superseded rule and one partial session; and the session that contradicts the narrative is left out. Failure
scenario: slice 2's sessions come in at 1–5 s/min, H1 is declared met against 0.2, and the verdict says the
objective made the player spend heat, when session 2 already shows 13 s/min with no objective. Also, 0.2 s/min over
a 15-minute session is 3 s of Shift in total: one tap clears the bar, so as written H1 can't fail. The plan's claim
that "the bar is the baseline's own spread" is false: the spread on the current rule is 0.15 to 13.1, and no bar is
derived from it. (The owner's quoted answer, "I didn't really change my behavior because of heat", line 184, is real
and supports the plan's premise; the numbers don't, and the plan should not pretend they do.)

### X2. §3.3 the wall-to-room coupling doesn't exist on the shipped physics
§3.3: "the room's air: one thermal node fed by the wall's inside face (through the heat field, which already
conducts)"; §4 week 1 exit: "the wall heats the room". Facts:
- `src/simcore/core/heat.py:1-13`: conduction only, "Convection and radiation are not modelled yet: air here only
  conducts, which understates how fast a room heats." Convection is a Phase 2 field (`roadmap.md:118`, "so rooms
  heat realistically"), which §3.3 explicitly excludes.
- Wood (`data/materials/core.yaml`): k 0.15, ρ 600, c 1700, so α = 1.47×10⁻⁷ m²/s. Computed: the slab's L²/α for
  0.4 m is 12.6 days; the semi-infinite-slab rise reaching 0.4 m after 900 s is erfc(17.4) ≈ 10⁻¹³³ of the face's
  rise, after 1,800 s 10⁻⁶⁷. Even one 0.2 m cell's dx²/α is 75 hours. Nothing conducts through the wall in a session.
- What *would* reach the room is an artefact: `applier.py::_ignite` (line 135) puts the fire's heat source at the
  region's **authored centroid**, and `deposit.py` (docstring) spreads it over **solid** cells in the source's sphere
  (`fuel.yaml` `source_radius_m: 0.3`). A 0.4 m wall's centroid is mid-thickness, so the 0.3 m sphere straddles
  both cell layers, and half the convective power lands in the room-side layer whichever face is burning. Whether
  the room heats would then depend on `source_radius_m` versus wall thickness, not on the fire.
- Then that heat stays in the wall: `damage/thermal.py` degrades wood above `degrade_above_c: 250` at 0.01 per s per
  100 C and Topology destroys cells at zero integrity. Slice 1's crate peaked at 259 C (`playtests.md:79`), barely
  over; a wall with more fuel will run far hotter in its sphere and the engine will **destroy wall cells**, opening a
  hole: the "structural collapse" §3.3 says is out of slice 2.

Failure scenario: week 1's exit fails on the first scripted run (room node rises by about nothing), or passes only
via the sphere artefact and a hole the plan says can't happen. The threat to the AI, the dilemma's first stake, has
no mechanism.

### X3. §3.2 "no new fire law": the wall can't be a fuel object under slice 1's law and the action limits
`sim.py::_check_fits_the_limits` (lines 73–75) raises at `Sim` construction if any fuel's `peak_power_w` exceeds
`max_power_w`, 500 kW (`data/world/actions.yaml:12`). Peak power is burn rate × exposed area × 12.4 MJ/kg, with no
fuel fraction in it (`fire.py:83-84`). Computed with `fuel.yaml`'s 0.016 kg/s/m²:
- `wall_south` as authored (10.8 × 0.4 × 4.0 m, `alley.py:29`): 93.9 m² exposed, **18.6 MW**, 37× the limit;
- a 3 m section: 5.6 MW; a 1 m section: 2.3 MW;
- the largest exposed area that fits: **2.52 m²**, smaller than a 0.8 × 0.4 × 0.8 m block.

So the wall must become dozens of named boxes, each its own fuel with its own skin, centroid and growth clock (and
`exposed_area` counts faces flush against the neighbouring segment, overstating each), or burn rate becomes
per-object (a law change: it's per material, `fire.py::FuelMaterial`), or `actions.yaml` (main's data, not the
slice's) changes. Further, one fuel object lights and burns whole (`fire.py::Fire.step`): an unsegmented wall goes
from cold to an 18 MW fire at once, and one douse (`_commit`, line 138) puts the entire wall out. The plan's
"the wall with a burnable share of its box" doesn't address any of this. The same limit caps the dumpster: a
1.6 × 1.0 × 1.2 m dumpster is 1.56 MW (computed), so the dumpster can be no bigger than slice 1's crate (357 kW).

### X4. §3.4 `use` "pull the dumpster away" can't be built with `src/` untouched (S2-1)
The applier has three actions, `Strike`, `Ignite`, `Extinguish` (`intents.py:91`); none moves a region. A fire's
heat source sits at the region's authored footprint centroid (`applier.py:84-86`), collision reads cells
(`sim.py:96-97`, `body.py::blocked`), and `imagination.place` only adds a region. Moving the slice's `Fuel` dataclass
alone (it is mutable) would leave the dumpster's cells, collision and heat source where they were while its radiation
moved: two truths for one object. The lane rule (`vertical_slice.md` §2) is that "a core need it finds becomes a row
in §8", and slice 2 has no §8. Failure scenario: week 1 builds `use`, finds the dumpster can't move, and either
touches `src/` against S2-1 or ships a split-brain dumpster.

### X5. §3.1, §3.6: the stall is not a thing; one of the two stakes has no world state
`alley.py::scene` (lines 24–36) has no stall: the stall is two numbers, `stall_x`/`stall_y` in `npc.yaml:5-6`, where
the vendor stands. Nothing can burn, crack or lose it. "A dumpster fire that threatens both the wall and the vendor's
stall" (S2-2) and "the vendor's stall ... stay where they are" (§3.1) assume an object that doesn't exist. Making it
a fuel box puts the vendor's spawn inside a solid, which `Sim.__init__` refuses (`sim.py:64-67`). With X2, neither
stake has a working damage path, so H2 ("an action that served one stake at the other's cost") has nothing to read.

## SHOULD-FIX

### X6. §3.1 the room doesn't fit slice 1's grid; the plan says it does
"Slice 1's alley, 0.2 m grid, with ... the data center: one room behind the wall". The tile is 12.0 × 4.0 × 4.8 m,
60 × 20 × 24 cells (`tile_and_client.md` §1.1, `alley.py:13`), and `wall_south` spans y 0–0.4 at the domain edge,
whose boundary is insulated (`heat.py:1-7`). There is no "behind". A 3 × 4 m room plus an outer wall needs the
extent grown to about 7.8–8.8 m in y (about 60 × 40–44 × 24 cells, 2.0–2.2× slice 1's 28,800), every alley
coordinate shifted (spawn, puddle, stall, crates, `npc.yaml`'s points), and the tile spec departed from. Cost is not
the problem (tick p95 0.45 ms, max 6.5 ms, `playtests.md:24,112`); the claim of "slice 1's alley" is, and see X13.

### X7. §3.3, §5 the room's air would be two truths
If the room is in the grid (X6), its air is cells, read by any body in it through `sim.py::air_mean_c`; the plan
adds a lumped node for the same air, which the rack reads and the fan cools. No applier action removes heat
(`Ignite.check` bounds `power_w` to [0, max], `intents.py:79`), so the fan can't cool the cells. Failure scenario:
the player stands in a room the HUD says is 60 C while their own `air_c` reads 20 C. §5's "the AI's acts change the
world only through the applier" is then either vacuous (only the sprinkler touches the world; fan, door, exposure
and talk are slice state) or false; a test that can't fail is a BLOCKER by CLAUDE.md, so the plan should say which
acts are world changes before §5 lists it.

### X8. §3.1, §3.4 the door has no mechanism
A door that blocks bodies is cells; opening it needs cells removed and closing needs them added, neither of which the
applier does (X4). A wall region with a doorway carved through it may have its centroid in air, a known gap the
applier's own comment names (`applier.py:131-134`). The plan doesn't say whether the door is geometry or a flag, and
the door also appears in the room node's loss term, the AI's acts ("open or lock") and the player's `use`.

### X9. The scenario, with slice 1's vendor unchanged, ends itself in seconds
§3.6 keeps the vendor's tree. `npc.py::_douse` douses any fire under `small_fire_w` (100 kW) whose bounds are within
`douse_range_m` (3 m) of the stall, with one charge. The dumpster is "2 m from the stall" (§3.1). Computed: a
crate-sized dumpster (the most X3 allows, 357 kW peak) passes 100 kW at about 48 s; the vendor walks 1.2 m/s
(`effort` 0.8 × 1.5 m/s) and reaches it in about 2 s; early flux on the wall is a few hundred W/m² (1.1 kW of fire at
5 s), far from lighting a 300 C skin. So in free play the vendor puts the dumpster out before the wall can light,
and the dilemma never forms, unless the vendor is changed, which the plan doesn't say. Also unstated: who lights the
dumpster and when. If the player must `kindle` it (`sim.py::_kindle`), the "shared threat" is self-inflicted; if a
script lights it, that script is a new mechanism with no line in §3 or §4.

### X10. §2 H3 (and H2) are not readable from slice 1's log as written
"A line, then a change of course within 10 s" has no definition of "change of course"; the log records every intent
on every tick that has one (`server.py:152`), and a player orbiting and walking changes `dir` constantly, so nearly
any line is followed by a change within 10 s: unfalsifiable. "Talks to the AI or the vendor about the fire" needs a
classification of free text that nothing in `metrics.py` does. H2's "an action that served one stake at the other's
cost" needs the stakes' state in the replay (X5). Each needs a definition the metrics can compute before the
sessions, as slice 1's §7 numbers had.

### X11. §3.4 "say near the door or the camera reaches it, as near the vendor reaches the vendor": slice 1 has no "near"
`server.py::_handle` (lines 250–262) sends every `say` to the vendor's voice from anywhere in the alley; there is no
distance check. Two listeners need routing that doesn't exist, plus a rule for a player in range of both. The voice
is also vendor-shaped: one persona (`npc.yaml` `voice.persona`), canned lines keyed on the vendor's states
(`config.py::NPC_STATES`), and `_last_npc_event` as the only memory of what it saw (`server.py:104`).

### X12. §3.7, §5 replay MATCHES only covers what `Sim.digest` lists
`sim.py::digest` (lines 251–271) hashes a hand-written list: cells, body, command, heat, vendor, charges, fuels,
sources. Every new piece of state (room node, rack node, AI state, exposure, door, fan, tank) must be added to it, or
a diverged replay still MATCHES and §3.7's admission rule ("a session is one of the three only if its replay
MATCHES") admits the wrong session. §5 needs a test that fails when any one of them is left out of the digest (break
the AI's state on replay, watch MATCHES turn false).

## NITs

### X13. §6 the "extend before then" option contradicts S2-6, and extending breaks slice 1's replays
S2-6 starts the clock "the day slice 1's verdict merges"; `roadmap.md:91` puts the slice's deletion at step 10's
close, which follows that verdict. So slice 2 can't extend `spikes/slice/` "before then" on its own schedule without
amending step 10. And extending in place breaks slice 1's evidence: replay rebuilds `alley.scene()` from code
(`sim.py:51`), while the log's `meta` records only the YAML data, so any scene change (X6) stops sessions 2–4 from
replaying. That is the concrete answer to §10 Q2 below.

### X14. §3.1, §3.5 the sprinkler is in the room but fires "at the wall or the dumpster" in the alley
A room-ceiling head can't reach an alley dumpster. Also `sim.py::_after_fire` (lines 227–235) books every douse as
the vendor's and spends `self.charges`; a second douser needs that changed.

### X15. §3.7 logging the AI's state duplicates what replay derives
Slice 1's rule is "read out by replaying it, not stored twice" (`vertical_slice.md:148-149`, `metrics.py`
docstring). Logging rack heat, room air and exposure beside the intents makes two sources that can disagree. Lines
and the voice's latency are rightly logged; sim state belongs to the `Observer`. Any log change also bumps
`LOG_VERSION`.

### X16. §4 the schedule omits the client and the review round
Every week lists server work only. The room, wall segments, door, fan, sprinkler, rack heat, exposure HUD, the AI's
lines and a `use` key are all client work (slice 1's client is about 730 lines of GDScript: `main.gd` 542, `net.gd`
83, `voxels.gd` 108), and the lane keeps one review round (`vertical_slice.md` §2). On code size the three weeks are
credible: slice 1's weeks 1–3 were committed in one afternoon (`48aed9e` 12:20 to `cfb1fff` 15:29, 2026-11-21) and
the server is about 2,300 lines. The time risk is X2–X5's redesign and the owner's playtest time, not typing.

### X17. Preamble and S2-6 cite a verdict that doesn't exist yet
"After the first slice's verdict": `docs/plans/vertical_slice_verdict.md` doesn't exist on `phase1/slice-week4` or
here, session 4 isn't played, and `playtests.md` (cited) is only on the unmerged branch. Say the plan is drafted from
the playtest notes ahead of the verdict, and that H1's baseline must be re-read once session 4's numbers exist.

## Claims checked and true
- Slice 1's actions are `move`, `kindle`, `strike`, `say` (`intents.py:41`); Overdrive is on while held
  (`sim.py:155`, `0e0febb`).
- The heat-debt node can serve as a rack with its own constants: `heat_debt.step` takes `air_c` and radiant flux as
  arguments and trips at `trip_c` for `trip_s` (`heat_debt.py:58-76`); coolant can be set to zero.
- The heat-debt node has a closed-form test (`test_heat_debt.py:18`), so a room node's exponential-approach test is
  writable for constant inputs (fan and door fixed), as §5 says.
- "A line can't become an act" holds for the vendor (`voice.py` docstring; `test_voice.py`).
- Douse exists, with one charge (`npc.yaml` `charges: 1`, `Fire.douse`).
- Replay reads the log's data (`metrics.py`; the log's `meta.data` in `session_slice-log-2.jsonl`).
- Roadmap claims in §9: hacking as a `target_effect` (`roadmap.md:408`), action energy and homeostasis (`:410`),
  smoke, sound, light, convection and structural support as Phase 2 fields (`:115-119`). Step 10's deletion of the
  slice (`:91`).
- Thin-feature rule: a 0.4 m wall is two 0.2 m cells, as stated.

## §10 open questions this lens can speak to

**Q1 (worth building?).** Not my lens to decide, but the evidence matters: as written, slice 2 tests a dilemma whose
two stakes have no damage path (X2, X5) and whose fire the vendor puts out in seconds (X9). Building it as written
would produce a null H2 that says nothing about objectives. Either the physics gaps are scoped in, or the plan
admits the stakes are scripted (a gamey "room heat" term fed by the wall's fire power, say, commented as slice 1's
heat debt was) and the verdict reads H2 with that caveat. Which is a design choice, not mine.

**Q2 (extend or copy?).** Copy, on the facts: extending changes `alley.scene()`, which every slice 1 log replays
through, so sessions 2–4 would stop replaying (X13); and extending can't start "before" step 10's close on S2-6's
own clock. Unverified that a parameterised scene would avoid it; it would need the log to name its scene.

**Q3 (missing physics?).** Yes, one, and not the two it names: convection, or a stand-in for it. Without it nothing
carries the wall's fire into the room (X2), which is the AI's whole stake. Smoke and sound don't block the
question; heat transport does.

**Q5 (H1–H3 measurable, bars honest?).** No. H1's baseline is misquoted and its bar can't fail (X1); H3 can't fail
either and H2 has no world state to read (X10, X5). H4 is measurable as slice 1's was, but its voice bar hides the
cold-start miss (`playtests.md:29-31`); keep the warm-up step the playtests adopted (`:53-54`) and say so.

**Q6 (§9 duplicates?).** The two Phase 5 items cited exist as described; §9.2 and §9.3 extend them rather than
duplicate. I did not search Maxim (§9.4 says that search is still to do, which is honest).
