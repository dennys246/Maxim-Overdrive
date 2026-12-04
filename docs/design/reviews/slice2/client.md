# Slice 2 plan review: Client and rendering (perceivability)

Reader: Client and rendering lens, weighted on perceivability. Document: `docs/plans/slice2.md` at `25fae2a`.
Also read: the lens row, CLAUDE.md client standards, `client_rendering.md` §1–2, and slice 1 on
`phase1/slice-week4` via `git show` (client scripts and shader, `view.py`, `fire.py`, `alley.py`, `sim.py`,
`vertical_slice.md` §3.6, `playtests.md`).

Summary: 2 BLOCKER, 7 SHOULD-FIX, 5 NIT. The plan has no client section at all. The only client statement it makes
is "exposure ... shown on the HUD" (§3.5), and the cut list (§7) cuts the AI's voice and exposure's display first.
The plan's hypotheses depend on the player perceiving a room behind a wall, and slice 1's evidence is that a
HUD-and-tint client was not perceivable even to its author. As written, a null on H1–H3 would not tell the
objective apart from the presentation. All suggested fixes are **unverified**; I ran nothing.

## BLOCKER

### C-B1. §2, §3, §4: the hypotheses are confounded by perceivability, and the plan has no client contract to remove the confound

**Defect.** Slice 1's plan had a client section (`vertical_slice.md` §3.6: MultiMesh voxels, never colour alone,
flames, HUD, NPC lines as billboards). Slice 2 has none. §3 lists ten new world things (wall, room, rack, fan,
sprinkler, door, camera, exposure, room air, rack heat), and only exposure gets a presentation ("a number ... on the
HUD"). §4's schedule has no client line item. Nothing in §5 or the week exits checks what the player sees.

**Evidence from slice 1 that this is load-bearing, not polish:**
- The owner's answer to question 3: read the alley's state "just because I'm a coder", and it "definitely needs to
  be better illuminated visually/audibly/etc. and just enable user's to percieve the state rather than read".
- The heat view: "I really don't feel like I'm seeing it". The replay showed a peak 24% blend, hue only, debug-only
  (H), solids only (`voxel.gdshader`, `view.py` `HEAT_LOW_C, HEAT_HIGH_C = 20, 500`).
- Overdrive: session 1 at 0.2 s/min with "I don't think I understood how to properly use it". Session 2, after the
  rule and client change, ran 13.1 s/min. Whether the player understands the mechanic moved the H1 metric by about
  65×. H1 is very sensitive to legibility.
- Silent refusals: 13 Overdrive strikes refused in session 3, shown "only as a raw event line" (playtests.md, check 4).
- The playtester is the owner only ("The owner plays the sessions until an objective exists"), and he reads numbers.
  So a pass on H2 can come from reading HUD numbers, and that says nothing for a player who doesn't.

**Failure scenario.** Week 3 runs three sessions. The wall's burn shows as a `fuel [####    ]` line and a skin
temperature in the HUD's text list. The room's air and the rack heat are two more numbers. The AI's lines go to
the four-line event log (the speaker was cut, §7). The owner fights the dumpster fire near the stall, never looks
at the room, and H2 comes back null. §2 then says "it says the objective is not the missing piece". That inference
is unsupported: the player never perceived the second stake. The verdict draws a wrong conclusion that steers
Phases 2–5.

**Why BLOCKER.** §2 pre-registers what a null means. Without a stated minimum of perceivability, the null is
uninterpretable, and the plan's own reading of it is wrong. This is a contract gap in the plan, not a mechanism to
defer: H1–H3's validity depends on it.

**Suggested direction (unverified, not a design):** add a short client section stating, for each stake and each AI
act, the in-world, non-numeric cue it gets and the wire field that drives it. Add a perception check to the
readout, for example a question asked before the log is shown: "what was happening in the room when you chose X?",
compared with the log. Then a null can be attributed to the objective only when the stake was perceived. Restate
§2's null clause on that condition.

### C-B2. §3.1: the room is behind a wall the slice camera cannot see past, and the plan doesn't say how the player sees inside

**Defect.** The room (3 × 4 m, with rack, fan, sprinkler, camera) sits behind the south wall. Slice 1's camera is
a perspective follow camera 5.5 m back at 35° default pitch (`main.gd`: `CAMERA_DISTANCE_M = 5.5`,
`CAMERA_PITCH_DEG = 35`, target body + 0.6 m), with no cut-away and no camera collision. The alley's walls are
4.0 m tall above a 0.4 m floor (`alley.py`: `wall_south` top at z 4.4 m, extent z 4.8 m). My estimate from those
constants (derived, not run): the camera sits about 3.15 m above a target near 1 m, so roughly 4.2 m, below a
4.4 m wall top. At default pitch, looking south, the player sees the wall's face and nothing of the room. Steep
pitch (to 80°) sees in only if the room has no ceiling. If the camera orbits to the south, it lands inside or
beyond the room and looks back through the far wall. Slice 1's renderer draws every exposed cell face
(`voxels.gd::_exposed`), so the outer face blocks the view. `client_rendering.md` §1 derived the same problem for
the real client ("a 4 m wall hides 4.8 m of floor ... so the cut-away is needed") and solved it in §2. The slice
has none of that.

**Failure scenario.** The AI fans, then fires the sprinkler at the wall from inside, then trips its rack. None of
it is on screen. The player sees, at most, a flame emitter on the wall's alley side vanish. H3's "an exchange
changes what the player does next" can't be caused by an act the player never saw, and H2's room stake is
invisible by construction.

**Why BLOCKER.** Which view is chosen decides the client scope (and so the time-box), the wire fields, and whether
H2/H3 are testable. Options, none of them verified: a slice cut-away (hide the wall region's cells when the body is
north of it, hatched so it doesn't read as burnt); a feed from the AI's own camera (a `SubViewport` rendered from the
camera's pose, on a HUD panel or a diegetic screen by the door); a roofless room with a forced high pitch; or
"HUD only", accepting the confound and saying so in §2. The plan must pick one.

## SHOULD-FIX

### C-S1. §7: the cut list cuts readability first, and the floor contains no presentation

**Defect.** The cut order is the camera's speaker, then the door, then the fan, then exposure's display. The floor
is "the fire, the wall, the room, the rack and one AI act". The two most perceivable things go first. The floor
promises no way to see the room or hear the AI. Client work is also unbudgeted in §4. With "overruns cut scope,
never extend" (S2-6), unbudgeted readability is what gets cut.

**Specifics.**
- **The speaker.** In slice 1 the vendor's line is a `Label3D` billboard over its speaker (`main.gd::_style_line_label`).
  That pattern is the highlight the owner named ("chatting with the NPC was a ton of fun"). A speaker over the
  camera is the same node on a different parent, and the AI's talk act is needed anyway. My guess is that cutting it
  saves almost nothing while moving the AI's voice into the four-line event log (`_log_event` keeps the last four
  entries, interleaved with raw JSON events). The new acts (fan, sprinkler, door, rack and exposure events) will
  churn that log faster than in slice 1. Scenario: the AI says "pull the dumpster off my wall", and two fan events
  and a refused `use` scroll it out within a second. H3's "a line, then a change of course within 10 s" never fires.
- **The door.** It is one of the two places `say` reaches the AI (§3.4). It is also the only opening between alley
  and room, and so the only line of sight in if no cut-away is built. Cutting it removes both.
- **Exposure's display.** See C-N3.

**Suggested direction (unverified):** put a minimal presentation in the floor (the view chosen in C-B2, AI lines
over the camera, the room's stake shown in-world), and give client work its own rows in §4.

### C-S2. §4 and §5: the exits are verified in the log, not on screen, which is slice 1's heat-view mistake again

**Defect.** Week 1's exit is "the wall heats the room; replay MATCHES", and week 2's is "the AI fans, sprinkles and
talks". Both are log facts. Slice 1's notes name this exact failure: "The data was checked by replay; the picture
wasn't." The slice client already has a frame capture (`main.gd::_maybe_capture`, `save_png`), and §5's tests add
none for the picture.

**Failure scenario.** Week 1 passes and week 2 passes. In week 3's first session the owner says "I couldn't tell
the room was heating". The remaining time goes on presentation, the second and third sessions change two things at
once (session 2 of slice 1 did the same: "can't separate them"), and H1–H3 lose their comparability.

**Suggested direction (unverified):** add to each week's exit a captured frame, or a short scripted capture, that
shows each new stake and act. Review it before the playtests.

### C-S3. §3.3: the stakes live in lumped nodes the cells don't show, so the heat view can contradict the HUD

**Defect.** The room's air is "one thermal node", and the rack is "slice 1's heat-debt node". Neither is a cell
field. Slice 1's only per-cell heat presentation is the `heat` channel from `frame.temperature`, drawn on solid
cells only. Air is never drawn (`view.py`, `voxels.gd`). So the room's air can't appear in the voxel view at all.
The rack's cubes would show the heat field's temperature for those cells, not the node's. Nothing in §3.3 couples
the node back into the rack's cells.

**Failure scenario.** The rack node reaches its trip limit, and the HUD says tripped. With H on, the rack's cubes
sit at byte 0 (cell temperature near ambient), because the node's heat never entered the cells. The player sees
two truths about the same object. Or the client, to show "the room is hot", averages the `heat` bytes of room
cells. That is the client deriving a world quantity from a display-quantized channel (20–500 C over 255 steps,
about 1.9 C per step, solids only), and it disagrees with the server's node.

**Suggested direction (unverified):** the plan states that each node's value (room air, rack heat, tripped) travels
in the `state` message as its own field, that the client draws those objects' heat from that field only, and that
the client derives no world quantity from the cell channels. §3.7 lists these values for the log; the wire needs
them too.

### C-S4. §3.4, §3.5: AI acts, refusals and the rack trip have no stated cue; slice 1's refusals were silent

**Defect.** The plan adds acts aimed at the player ("open or lock the door") and a new intent with new refusals
(`use`: out of reach, door locked, dumpster too heavy or hot). It also adds a state that ends the AI's agency (a
tripped rack). Slice 1 showed a refusal "only as a raw event line" (`_on_message` → `JSON.stringify`), and that
cost real play: "I have to move before I can hit again".

**Failure scenario.** The AI locks the door to stop the player venting its room. The player presses `use` on the
door, and the reply is `{"type":"event","what":"use","ok":false,"error":"..."}` in a scrolling list. The player
reads it as a bug, not as the AI acting against them. The AI's most interesting move toward the player, an H3
moment, is lost. Likewise, when the rack trips the AI goes silent, and the player can't tell "can't act" from
"chose not to".

**Suggested direction (unverified):** name a cue for each: a refusal said in words at the target (a `Label3D`, as
the puddle label does), a visible lock, and a shown "offline" on the camera (a light out plus a word).

### C-S5. §3: no new state is given a cue beyond colour

**Defect.** CLAUDE.md: "State is never shown by colour alone." Slice 1 held this for crack (shape), glow
(brightness) and vitals (words and bars). The plan's new states (room heating, rack heat, rack tripped, fan
running, sprinkler fired and tank empty, door open, locked or closed, camera watching or talking, exposure rising)
have no presentation, so nothing holds them to the rule. The easy build is a tint, and a tint is what failed.

**Failure scenario.** Week 3 tuning adds "rack glows redder as it heats" and "camera LED green or red". Both are
colour only. Both fail the standard and fail a colour-blind player, and the rack reproduces the faint heat view.

**Suggested direction (unverified):** require each new state to have a non-colour channel (shape, motion,
brightness, a word, a sound), listed beside its wire field.

### C-S6. §3.3 and §10 Q3: "audibly" is unanswered, and presentation audio is conflated with sound physics

**Defect.** The owner named audio ("visually/audibly/etc."). The plan rules out "sound" as a Phase 2 field, which is
correct for sound as physics an NPC perceives. It says nothing about client presentation audio driven by snapshot
state: a fire's crackle scaled by its power, a rack fan's whine, an alarm when the rack nears its limit, the
sprinkler's hiss. The client may add purely presentational effects, and audio from snapshot fields computes nothing
that feeds back. Slice 1 has no audio. `client_rendering.md` scopes audio out of the real client, so this is a
deliberate slice decision either way.

**Failure scenario, two ways.** (a) No audio. The rack's approach to its trip, behind a wall the player can't see
through (C-B2), has no cue at all, and sound is the one channel that passes walls for free. (b) An alarm is added
in week 3, and the vendor's tree is made to "react to the alarm". There is no sound field, so the vendor reacts to
a value it could never sense. That is an oracle percept (the slice already perceives "by oracle", `sim.py`
`_vendor_step`), and it would teach the wrong lesson about Maxim (Bio-faithful lens).

**Suggested direction (unverified):** state whether presentation audio is in slice 2. If it is, state that it is
client-only and that no NPC or AI branch reads it.

### C-S7. §3.2: the wall "burning through" has no geometric expression, so the stake's climax is invisible

**Defect.** The fire is slice 1's per-object fuel budget: a burning object is a heat source at its centroid, and a
burnt-out object is a flag. The cells are never removed (`fire.py`, `sim.py` `Ignite` at `decision.region`).
Collapse is excluded (§3.3). The client draws one `CPUParticles3D` per burning region, a 0.5 × 0.5 m emission box at
the centroid + 0.3 m (`main.gd::_make_flame`). For a wall of the alley's size (up to 10.8 × 0.4 × 4.0 m), that is
one small plume hanging mid-wall. Its burnt fraction shows only as the HUD's `fuel [bar]`.

**Failure scenario.** The wall's fuel falls to 20% and its inside face heats the room. On screen, the wall stands
intact with a small floating flame. The player, judging by what they see, doesn't believe the room is threatened,
and H2's wall stake reads as nothing at stake.

**Suggested direction (unverified):** a display-only expression of the burnt fraction driven by the server's `fuel`
field (char or crack on the wall's cells, set by the server as display channels; flames spread over the region's
face), with no geometry change in the world. Or state in the plan that the wall's threat is shown only on the HUD,
and carry that into §2 as a known confound.

## NIT

### C-N1. §3.4 `use` "pull the dumpster away from the wall": the flame stays where it was created

`main.gd::_show_flames` creates a region's flame once, at the `at` of its first `burning` entry, and never moves
it. Pull a burning dumpster and its flame stays by the wall. The
voxels do rebuild on a material change, so the dumpster moves while its fire doesn't.

### C-N2. §3.4: who hears a `say`, and the client must not work out the reach itself

"`say` near the door or the camera reaches it, as near the vendor reaches the vendor." By the stall and the door
both may be in range. The plan doesn't say who answers, and the client has no way to show who is listening. If the
client draws a "the AI can hear you" hint from its own distance check, it duplicates a server rule that can drift.
Suggested (unverified): the server sends the listeners in `state`.

### C-N3. §3.5, §7: decide whether exposure is a stake for the player

Exposure costs nothing in slice 2 and appears only as a HUD number. If it is the AI's rationale ("I can't fan again,
they'll see me"), the player needs to see it, and cutting its display hides why the AI refuses. If it isn't a stake
for the player, it needs no display, and the cut entry is moot. The plan should say which, because H3's "the minds
matter" partly rests on the AI's reasons being legible.

### C-N4. §2: slice 1's session 4 (the cooling readability change) isn't cited

The tuning log lists session 4 with "cooling made readable" and no log yet. It is the only slice 1 test of whether
a readability change moves behaviour, which is exactly C-B1's question. The plan should cite its result, or say it
wasn't played.

### C-N5. Out of lens, for Executor: H1's baseline

§2 says slice 1's highest free-play value was 0.2 s/min, but session 2, not marked directed, ran 13.1 s/min. If it
is excluded for its rule change, the plan should say so.

## Checked and fine

The plan implies no client computation that feeds back: slice 1's client derives only display values
(`_track_core_rate`, the `say` echo). The new risks are C-S3 and C-N2. Typed GDScript and snapshot-driven visuals
carry over.
