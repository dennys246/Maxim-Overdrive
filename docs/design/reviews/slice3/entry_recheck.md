# Slice 3: the entry re-check (O144)

`docs/plans/slice3.md` §10, run on 2026-12-19 at `e48e5176` (slice 2 merged, #161). No code. Maxim was read and run
at `origin/main` `2f6aeb16d` (pymaxim 1.3.6). Step 5b's PR (2) was read on `phase1/bodies-state` (`f55bfbbc`,
unpushed). The upstream lane's findings (`phase3/upstream-slice2`) are provisional; the agent line's cut (O223) had not landed.
Resolutions are the author's proposals; the plan changes only after the owner rules.

## 0. The result

**The re-check does not pass as the plan stands.** Three findings block code:
1. **N3 cannot fail.** Slice 2's lowest session is 0 s per minute, so G7's condition has come true.
2. **N1's stakes rest on a premise slice 2 found null** (H2).
3. **The rest still has no presentation or replay contract** (Client D1, DD1).

5b's warmth is pending, and energy and water are outside 5b by design, so building now means a second body. On
the owner's question: **Maxim at `2f6aeb16d` has no fix for any of the four NPC gaps slice 2 found**, no embeddable
agent contract ships, and the path to Maxim NPCs runs through steps 5b and 7, the agent line and Maxim's 1.5 line.
§4 recommends a split.

## 1. What changed since the plan (§10.1)

- **H1 null makes N3 vacuous.** N3's bar is "not below slice 2's lowest free-play session". Slice 2's sessions read
  0.2, 0, 0.3, 0, 0.1, 3.6 and 0 s per minute (`slice2_verdict.md`), so the bar is 0 and N3 cannot fail. A bar that
  cannot fail is a BLOCKER (G7).
- **H2 null hollows N1.** Asked what he was saving, the owner named nothing: "more trying to explore how the
  different NPCs can interact". The log shows no trade. N1 needs a trade between a relief act and a stake, and slice
  2 shows the stakes don't pull yet. G6 asked for entry to wait on H2 passing, and H2 did not pass.
- **The player is still the owner.** R7 was unmet in slice 2 (no fresh player), and O112 keeps the owner alone
  "until the game has an objective". Slice 3's week 4 requires a fresh player (§4), but no ruling sets that aside.
- **The owner redirected the scene.** After session 5 the owner proposed a crewmate in place of the vendor, and a
  destroy-and-build world in place of the alley. After session 7 the owner made Maxim the priority. Slice 3 is
  slice 2's alley and drill plus a body (§0 of the plan). The verdict says those records are "the next records",
  and none is written yet.
- **The voices changed.** Session 7's typed snapshot is how slice 2's voices stay grounded. The vending AI in §3.1
  must use the same snapshot, which the plan predates.
- **Pace.** Slice 2 was built in six days of a four-week box (2026-12-13 to 2026-12-18). Week 1's port risk (plan
  and scope D2) is smaller, since slice 2's copy is on `main`'s `src/`.
- **Maxim facts at `2f6aeb16d`** (571 commits after `1bdae2467`; four touch the cited files, none changes
  behaviour). Each was run as well as read:
  - `world_set_axis` with `drift_rate: 0`: holds (`embodiment/audio_localization.py:694`).
  - Hunger and thirst steer to tools by name: holds (`decisions/nac.py:677-678`).
  - `CouplingSpec` is parsed and never read: holds (`spec.py:297-313`).
  - **"Thermal yields a cold need, heat none" is true but misleading.** A root drive named `thermal` at +0.8 steers
    to `warm_by_fire`, exactly as at −0.8 (lesson 81). Drift still runs on the wall clock (OD-I8; #1361 S4 unbuilt).
- **A correction to the merged verdict,** found by the upstream lane and checked here
  (`slice2_build/session1_forensics.md:10`). "Maybe only one use?" was about the vendor's single charge. The verdict
  reads it as the owner taking the AI's refusal for a bug. The usable refusal evidence is session 6: the AI heard 8
  lines, and none asked it for a spray. The fix is the owner's to order.

## 2. The stores on step 5b's body (§10.2)

What 5b provides today is **formats only**. PR (1) (#178) merged the need-file and coupling-file formats, with bands
and margins, stores, effectors and initial values per archetype (`core/body/need_files.py`). It also merged the
body instance (`core/body/spec.py`). PR (2), on `phase1/bodies-state`, adds the actor table, motion, held things,
`body_points` (`body/store.py`), vocabulary v1 and log v2; it is not reviewed or merged. PR (3), the need registry
and warmth, and PR (4), the wire, are not started. `bodies.md` §8.4 builds no game need beyond warmth, because
"slice 3 is parked … its server is its own copy".

| Slice 3 part | 5b's home | State | What the slice keeps |
|---|---|---|---|
| A store per need, by name, with data, bands and margins (§3) | need file v1, `need_files.py` | **merged** | nothing: the spike reads its need files through this format |
| Starting fill per body (GD1's "starting fill") | body instance `initial` | **merged** | nothing |
| The registry, the `linear` law, a test-only need (§3, §5) | `core/body/needs/registry.py` | pending, PR (3) | its own until PR (3) |
| Warmth: held core, fixed conductance, no basal heat (§3.4, §3.8) | core node, M about 80 W, stand-in controller (`skin_blood_flow`, `sweat_rate`, `metabolic_rate`, so shivering too) | pending, PR (3) | if it waits for PR (3): nothing, and three §3.8 divergences go |
| Skin node for felt cold (§3.4) | one skin node per point, 58 points in 17 regions (O201), `thermo_skin` pooled by area mean | pending, PR (3) | as above |
| Hand node for dexterity (§3.4, BF7) | the hand regions' points | pending, PR (3) | as above. BF7 closes with them: the hand gets its own area and conductance |
| Burning (§3.4, Q3, BFD4) | per-point node, lumped in depth; `noci_heat` pooled by max | not covered | its own surface model (Q3's semi-infinite profile) whatever 5b does |
| Energy: liver `L`, gut (§3.2) | none (§8.4); the interface fits (§8.3); the draw reads `metabolic_rate`'s accumulator | not built, by design | its own module, in 5b's format. Its draw must read the controller's metabolic rate, not a share of a resting constant |
| Water: `D`, the refill coupling (§3.3) | none; §8.2 names "dehydration capping sweat" as a coupling example | not built, by design | its own need and a coupling into a plant input. The coupling never writes `sweat_rate` (AD4) |
| Coolant, the cyberware (§3.3) | none | slice-only fiction | its own |
| `eat`, `drink` (§3.1) | each would be a vocabulary bump (`bodies.md` §6.1) | none | the spike's own intents |
| Actor, `join`, the needs table on the wire | PR (2), PR (4) | pending | the spike's own body and wire |
| Cues (§3.5) | "built with their first consumer (… slice 3)" (§8.2) | none | the slice builds them |

**What this means.** The spike runs its own body beside the engine's `Simulation`
(`slice2_server/sim.py:54-55`). 5b's laws run inside the engine's step, over `body_points`.
So "slice 3 reads 5b's body" means moving the spike's player onto the engine's actor table after PRs (2) and (3).
That is a port, not an import. The alternative is copying warmth now and diverging, which is AD1, S9 and plan and
scope D3's "second body". **An owner choice (Q2 below):** wait for PR (3) and port, or build now on the formats
alone, with §3.8's divergences named against `bodies.md`.

## 3. The fold's deferred findings (§10.3)

39 findings: 17 left open from round 1 and 22 new in the delta round, one of them a BLOCKER. All resolutions are
the author's proposals. A reader sets each status when this folds (O25). "Owner" marks a finding that needs a
ruling.

**The rest's contract (Client D1 BLOCKER; C9, DD1, DD2, DW4, GD1, GD5, plan and scope D4; NITs DD5, DD6).** The
contract I propose:
- A rest is a host record in the log (`rest_begin`: tick, wake tick, place), read by replay through the same reader
  as intents. It is never an intent (ruling 8), and it does not open a second input channel. This answers DD1(a)
  and (b).
- While resting, the server refuses every client intent with the reason `resting` (DD1(c), Client D1(d)).
- The client receives one summary frame per world minute: the drill and rest state, the wake tick and each felt
  band. It never receives a frame per tick (Client D1(c), DD2(b)).
- The rest wakes early on any harm band or on collapse (Client D1(a)).
- A fire still burning at a drill's end burns through the rest, and the waking screen shows the world as it is
  (Client D1(b), GD5).
- Voice is off and N6 meters rest ticks separately (DD2).
- `rest` is valid only between a drill's end and the next drill's tick. That tick is absolute and in data (DW4).
- Gate tests use short-rest test data; the full shift runs in the slow tier (plan and scope D4, DD5).

**GD1's arithmetic says hunger may never be exposed.** At faithful rates `L` (about 1.7 MJ) pays about 15 W, so it
empties in about 31 h. Thirst's band at 0.8 L takes 8 h at 0.1 L/h. Three 8 h rests take about 15 min of wall time
(derived, not run). Whether hunger crosses its band in a shift depends on the
starting fill, which the body instance can set (merged). **Owner (Q3):** a fed, rested start, which leaves hunger
likely untested under N0, or a body that starts the shift half-depleted.

**The bars (G7, G6, GD2, AD5, Game design D6).**
- N3: proposed reported only. Slice 2's spread includes 0 and gives no source to derive a bar from (B30).
- N1 counts a trade only while the lost stake was reachable and threatened, within a window, and never on the forced
  rest (GD2).
- N6's rest wall time is reported only (AD5).
- G6 is the H2 question. It goes to the owner with §4.

**The body findings (A2, AD1, AD4, S9, plan and scope D3, BF7, BFD3, BFD4, Q3, BFD8).** Waiting for PR (3) folds
BF7, BFD3, AD4 and the held core into 5b's warmth. Either way, burning reads a surface profile from incident flux,
and the mean node keeps felt cold only (Q3, BFD4). §8's "what Phase 5's body should take" becomes a proposed edit
through the step owning `bodies.md` §8 (A2, AD1, BFD8). §3.3's "(sweat rate falls)" becomes "coolant refill
falls" (AD4).

**The wire and client findings (C6, Client D2, D4, D6, D7, DW2, DW3; NITs Client D8, D9).** The wire carries the world
state the client draws (water film, rain region, stock per item, drill and rest state, collapse), never a felt
need's store (Client D6, C6). The server sends each instrument's alarm (DW2), with a closed reason set (DW3). Each
need has its own levels, harm shown by shape as well as colour, checked in greyscale (Client D4, D7). A play HUD is
kept apart from the debug HUD (Client D2). Collapse reads "You collapsed; the shift is over" (Client D8).

**The plan's own gaps (A3, D8, W7, W11, W13, G5, G10, DD3, DW6, DW7, DW9, DD4, Physics N3).** The meta records the
commit, a clean-tree flag and the scene, material and limits hashes (D8). The request mapper is named: deterministic,
at its tick, never the voice (DD3, DW6). `eat` and `drink` get a target, an item and refusals (full stomach, no stock,
stall burning) (W7). Item mass counts as stall fuel (W13). A scripted relight is not the player's kindle (W11).
`dispense` gets a rack-heat rule (G10), the stomach a capacity (G5), and water's books every term (Physics N3).
Replay recomputes collapse causes (DD4, DW7). The copy's files are named (DW9). A3's door remainder is moot.

**Roadmap and records (A5, S3, S8; NITs AD6, AD7, plan and scope D5).**
- Slice 3 has no roadmap row and no named briefer (A5, S3). Whoever the owner names takes both.
- §9 shrinks to a pointer to this report (S8).
- R7 and O139 are cited as precedent (AD6, AD7).

**Moot:** air and muscle glycogen (rulings 5, 6), and Game design D8.

## 4. The owner's question: needs, Maxim, or split

**Would Maxim solve what slice 2 showed?** The verdict lists four things the scripted AI could not do. At
`2f6aeb16d`:
1. **Who is addressed.** Maxim reads "addressed" from the source channel and has no addressee model. The
   listener's half is Maxim's (lesson 79: #1928, C5); our design only delivers speech (§5.2).
2. **Speech held to the body's state.** Maxim's body-state prompt section is off by default, and no live plan owns
   turning it on (upstream lane: "which plan owns this?"). Its auto-sense reads the body when a new percept
   arrives, which is close to session 7's snapshot fix.
3. **A model of the player.** None exists; the nearest class is called only by its own test (upstream lane).
4. **A legible refusal.** #1743 rules a declined turn is dropped with no retry, but no shipped loop runs it and a
   decline has no type, reason or addressee (upstream lane).

Over the script, Maxim adds drive-to-tool selection by keyword (run: hunger 0.9 picks `eat_food`, 0.63), memory
and affect, and its drive layer has the heat inversion. **On today's evidence, real Maxim brings a lived mind and
learning, which no slice has tested. It does not fix the four gaps the owner saw**.

**What a Maxim-NPC slice needs that isn't built.**
- **Maxim:** no embeddable agent contract ships. The stepped `think` (candidate B1) lands "after the 1.4.0 cut" on
  the 1.5 line. 1.3.6 shipped on 2026-12-17, 1.3.7 is proposed, and no 1.4.0 date was found (O29 asked for one).
- **The two sides wait on each other** (confirmed from both trees; the upstream lane owns it): Maxim's A4 waits
  for our plan to pass review (`overdrive_refactor_candidates.md:417`); our v7 draft records Maxim's SOUND and waits
  on its acceptance. The world clock's A-pre has merged in
  part; PR 5 waits on #1200, which has no owner.
- **Overdrive:** the rest of 5b, 6.0b, the content store and the O202 pass, then step 7, then the agent line. Its
  size, order and waits are the agent-line audit's draft cut (O223, `phase1/agents-audit`, under review), not this
  report's; its parts 1 and 3, the scripted double behind the real worker channel, are the most a slice could carry
  first, and only after O205's status pass. No part of it puts real Maxim in an NPC: that waits on the mutual wait
  below and Maxim's stepped `think`, after 1.4.0. **A slice with real Maxim NPCs, under O6, is months away**, and
  relaxing O6 would not bring it nearer (the shadow's paragraph says why).
- **The interim alternative,** calling `propose_via_substrate` from the spike every tick, breaks O6 ("no interim
  mode"). It runs on the wall clock, can't replay, and exercises only the keyword layer. I recommend against it.

**The options.**
- **(a) Keep the needs slice, folded as §3 proposes.** Four weeks, for a question whose stake half slice 2 found
  null, played by an owner who plays to probe minds. Likely: N1 null or untested.
- **(b) Make slice 3 the Maxim-NPC slice.** Not buildable now; slice 3 would wait for the chain above.
- **(c) Split (recommended).** Re-park the needs slice. Its new trigger: 5b PR (3) merged, and the owner's
  crewmate and destroy-and-build records written, since those change the scene and its stakes. Meanwhile, two
  pieces move the owner's priority without breaking O6:
  1. **A Maxim shadow measurement, offline.** Replay slice 2's seven logs. At each vendor decision tick, build its
     view through the merged SEM bridge, ask Maxim's hippocampus and NAc, driven by hand, what they would pick,
     and compare with the script. Predictions pre-registered; no authority; about a week. **Said plainly** (the
     agent-line audit's run at `2f6aeb16d`): this is Maxim's parts, not a Maxim agent. `create_npc_agent` is one
     LLM call per turn with no memory between turns, and it reads the wall clock 9–17 times a step. The parts are
     not bit-identical across processes either (NAc only with `time.time` frozen; Hippocampus never, uuid4 memory
     ids, `hippocampus.py:931`). So it gives numbers, not a replay. Whether it is inside O6 is the owner's ruling.
  2. **Unblock the Maxim path** (the upstream lane's): the mutual wait, 1.4.0's date range (O29), the four gaps.

## 5. Slice 2's carried findings

- **The "AI heard" note belongs in the talk window** (session 4). It is a few lines of client code for whichever
  slice next plays slice 2's client: slice 3 under (a), or slice 2's spike before the shadow measurement under (c).
- **The vendor's flight sticks for about 210 s** (sessions 4 and 6), which hides the fire stakes. Under (a) it is a
  week-1 item if the vendor stays; it leaves with the vendor if a crewmate replaces it. Under (c), the shadow is
  measured at exactly these ticks.
- **Three barks in 0.6 s** (session 7). The fix merges changes within one tick only. A bark rate across ticks
  belongs to any slice that keeps scripted voices; under Maxim it is floor-holding (C5, OD-H5).
- **The vendor-to-crewmate transition record** the owner asked for: a decision plus "what the vendor taught every
  NPC". Every option needs it before the next scene is fixed (Q5).

## 6. Questions for the owner

1. Slice 3: (a), (b) or (c)? And is an offline Maxim shadow, with no authority, inside O6?
2. If the needs slice runs, does the body wait for 5b PR (3) and the port, or is it built now on the formats with
   named divergences?
3. Does the shift start fed and rested, or half-depleted?
4. N3 reported only, and the rest's contract as §3 proposes?
5. Who writes the crewmate transition record, and the fix to the verdict's "one use" attribution?
6. Which "remaining issues" did the owner mean? The four in the verdict, or others? The answer to Q1 depends on it.
