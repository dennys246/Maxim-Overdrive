# Slice 3 plan review: Client and rendering

Reader: Client and rendering lens (situational, `docs/code_review.md`). Document: `docs/plans/slice3.md` at
`7ff3ecc` (`git diff origin/main...HEAD`, the plan only). Evidence read: CLAUDE.md (client standards, data and
assets); `docs/code_review.md` (the lens row, "Design reviews"); slice 1's spike client and wire
(`spikes/slice/godot/scripts/main.gd`, `net.gd`, `project.godot`; `spikes/slice/slice_server/view.py`, `server.py`);
`docs/plans/vertical_slice.md` §3.2 and §3.6; `docs/plans/slice2.md` at `25fae2a` (unfolded);
`docs/plans/next_steps/slice2.md`; `docs/design/reviews/slice2/client.md`, `rulings.md`, `physics.md` (R1–R6);
`docs/design/client_rendering.md` (audio scope); `docs/design/research/states_of_matter/gameplay.md` §2 and §3.
Slice 2's spike does not exist in this tree yet, so "slice 2's client" below means slice 1's client plus slice 2's
plan and brief.

One probe ran: Godot 4.7.2 headless, `ThemeDB.fallback_font.has_char(...)` over nine symbol code points (C11).
Every other proposed fix is **unverified**.

## Verdict

The plan has a client section this time (§3.7), and its principle is right: an instrument panel for what installed
hardware measures, felt cues only at bands for what the body feels, low O₂ silent. That is the gameplay.md §3 rule
("the player sees what their body or gear can sense"). But §3.7 is a principle, not a contract. It names no wire
field, doesn't say who decides a band, and covers only the meters. Rain, wetness, night, smoke, the stall's stock,
the vending machine, eating and drinking, the drills' rhythm and collapse have no presentation at all. Slice 1's
evidence, quoted in slice 2's client review (C-B1), is that this owner reads numbers and that legibility moved the
headline metric about 65×. N2 ("the world is read") is a legibility hypothesis, so gaps in presentation decide its
result. The client can stay a pure drawer, but only if C1 is written down.

**Counts: 2 BLOCKER, 9 SHOULD-FIX, 3 NIT.**

## BLOCKER

### C1. §3.7, §3.9: the felt needs' wire contract is missing, and slice 1's pattern puts a meter on the wire and band decisions in the client

**Location:** `docs/plans/slice3.md::§3.7`; precedent in `spikes/slice/slice_server/view.py::client_state` and
`spikes/slice/godot/scripts/main.gd::_show_vitals`.

**Defect.** §3.7 says felt cues appear "at their bands only" with "no meter for what the body only feels". It
doesn't say what reaches the client. Slice 1's pattern sends the value and its thresholds (`"heat": {core_c, warn_c,
trip_c, ...}`), and the client decides the band (`var hot: bool = tripped or core >= warn`). Copied for slice 3, the
`state` message carries `E`, `D`, skin temperature and inspired CO₂ with their band edges, and the client compares.

**Failure scenario.** (a) The meter leaks. `_hud_text` already prints debug numbers (state KB, drive work, each
fire's skin °C). One more line for `D` "while tuning" goes in, and the owner, who reads numbers, answers N2's
interview from it. N2 passes on reading a number, which is what N2 exists to rule out. (b) The bands drift. Tuning
changes a store's scale (S3-4, N5) in the data file. The server's bands gate Overdrive's refusal, the cold
slowdown, collapse and the log's "band crossing" (§3.9), which N2's "taken while its need is in the warning band"
is scored from. A client that compares raw values, with any hysteresis or rounding of its own, shows "thirsty" a
tick or a band away from the server's state. Then the cue the player saw and the band the log scored are
different facts. Either way N2's result is uninterpretable.

**Fix (unverified):** state in §3.7 that, for each felt need, `state` carries only the server's band (an enum such
as `none | warn | harm`, decided in the sim and logged as §3.9's crossing). Panel instruments carry numbers.
Store values go to the log, never the wire. The client derives no band and computes nothing from need values. The
slice's playtest build hides the debug HUD (see C10).

### C2. §3.6, §7: no part of the air need can reach the player's screen, because the player can't be in the room

**Location:** `docs/plans/slice3.md::§3.6` ("the body reads the air of the zone it is in, or the open alley's"),
`::§7` (the floor includes "air in the room"); `docs/plans/next_steps/slice2.md` ("the door cut until K1 lands
after step 5b"); `docs/design/reviews/slice2/rulings.md::R3` ("The wall is a barrier, not fuel. Burn-through and
smoke wait").

**Defect.** Slice 2 has no door, and per R3 its wall doesn't burn through. §3.6's cited fire in the room ("the wall
burned through, slice 2 R3") contradicts the ruling it cites. A fire "the player kindles" in the room needs the
player inside it. The player is in the open alley, whose air the plan never changes. Intake products affect only the
room. So for the whole slice the O₂ readout shows alley air, the breathlessness glyph and its breathing sound never
fire, and hypoxic collapse can't happen to the player.

**Failure scenario.** Week 2 builds the O₂ readout, the air-hunger glyph and the breathing sound. Week 3's three
sessions show 20.9% and no air cue at any point. N2's "relief act ... leave the room" never occurs, and the verdict
has nothing to say about whether the air cues read. The floor (§7) spends build time on a need no player meets.

**Why here.** This decides what the client must show, and it decides the camera. If the player does get in
(K1's door, a breakable window), slice 1's follow camera sits 5.5 m back (`main.gd::CAMERA_DISTANCE_M`). Inside a
3 × 4 m room it lands outside the walls, looking through them. Slice 2's cut-away (R5) is designed for looking into
the room from the alley, not for a body inside it. Out of my lens, Executor and Physics may rate the scope side
higher.

**Fix (unverified):** state how the player's body enters a zone whose air changes (a door after K1, an opening, or
an alley zone that does change), and what the camera does there. Otherwise cut air from §7's floor and §3.7, and say
so in N2.

## SHOULD-FIX

### C3. §3.6, §3.7: low O₂ "only on the readout" makes hypoxic collapse the collapse a fresh player can't explain, and the readout's quantity is unnamed

**Location:** `docs/plans/slice3.md::§3.6`, `::§3.7`, `::§2 N2`.

**Defect.** N2 says a collapse the player can't explain is a readability failure. The plan's only cue for hypoxia
is one number among four on a panel, while the player fights a fire. Gameplay.md §2 lists the faithful world-side
cues for low O₂: "an O2 monitor's alarm, a collapsed NPC". An installed O₂ sensor that alarms is an instrument, not
a felt cue, so an alarm keeps the fiction. §3.7 also doesn't say whether the readout shows inspired O₂ (an ambient
monitor) or the lagged oxygenation node (a pulse oximeter). They differ by about a minute (§3.6's time constant),
and that changes what a glance tells the player.

**Failure scenario** (once C2 is resolved). O₂ falls to 15% over six minutes. The player watches the fire. The
silent slowdown starts, then collapse. The interview answer is "I don't know, I just died". N2 fails, and the cause
is the presentation, not the faithful design the plan means to test.

**Fix (unverified):** name the readout's quantity and its wire field. Decide whether the instrument alarms at a
band, with a sound plus a shape change on the panel, never colour alone. Keep the slowdown itself unlabelled.

### C4. §3.3, §3.7: energy is both metered on the panel and felt as hunger, so N2 and N4 measure a meter for energy

**Location:** `docs/plans/slice3.md::§3.7` ("its fuel supply `E`"), `::§3.3` ("Felt hunger below a band of `E`"),
`::§2 N2, N4`.

**Defect.** The panel shows `E`, and hunger is the felt band of the same `E`. For energy the player has a meter, so
"the world is read" (N2) reduces to reading the panel. N4's top-up signature is what meters produce, so N4's energy
share is predetermined by the presentation.

**Failure scenario.** The verdict reports that energy was managed early and topped up often (N4 high) and reads it
as "hunger is a chore". The cause was the meter on the panel.

**Fix (unverified):** decide whether the panel shows `E`. If it does, say in N2 and N4 that energy is metered and
report it apart from water and warmth.

### C5. §3.3–§3.6: the consequences of bands have no cue, repeating slice 1's silent refusals

**Location:** `docs/plans/slice3.md::§3.3` (Overdrive won't start at empty, walking slows), `::§3.5` (`strike` and
`use` slow when cold), `::§3.4` (the evaporation cap falls past 2%); `main.gd::_show_vitals` ("Overdrive ON/off",
no reason).

**Defect.** Each of these changes what the player's input does, with no stated cue. In slice 1 a refused strike was
shown "only as a raw event line" (13 refusals in session 3, slice 2 C-S4).

**Failure scenario.** `E` hits empty mid-drill. The player holds Shift, the client sends `overdrive: true`, and the
panel says "Overdrive off". The player reads it as a bug and quits Overdrive for the session. N3 falls, and the
verdict blames needs for killing the core mechanic when the cause was an unexplained refusal.

**Fix (unverified):** the server sends the reason (for example `overdrive_blocked: "fuel"`), and the panel says it in
words ("no fuel"), since an implant reporting why it won't engage is in the fiction. The client never infers a
reason from a value. For the cold slowdown the felt glyph is enough, as long as it is shown whenever the slowdown
applies.

### C6. §3.1, §3.5: rain, wetness and night have no visuals, though wet-skin chill is the slice's central trade-off

**Location:** `docs/plans/slice3.md::§3.1` ("Night and rain"), `::§3.5`; gameplay.md §2 ("Wetness: none ... felt
as cold") and §3 ("Wet surface: lower roughness ... and a darker value").

**Defect.** §3.5's trade-off ("the puddle that saves your cyberware chills you") is only learnable if the player
can see that they are wet and stay wet after leaving the water. Wetness has no receptor, but you can see your own
wet skin and clothes. The plan gives no wet-skin visual and no rain visual. Rain is a region "at the puddle's
awning gap", so the client needs its extent from the server, as `puddle` is sent today. The night has no lighting
statement. Slice 1's scene is lit by an ambient light and a 0.8 directional "sun" (`main.gd::_build_scene`).

**Failure scenario.** The player stands in the puddle, cools the rig, walks off, and the cold glyph appears a minute
later. Nothing on screen connects the two. The interview names "the night" as the cause, and N2 records a misread
cause.

**Fix (unverified):** the server sends the skin's water film (a fraction) and the rain region. The client shows wet
skin by roughness and value (not hue) plus drips, and rain as particles over the region. A cheap faithful cold cue
is visible breath vapour, driven by the server's air temperature. Say whether the alley gets darker, and keep the
cues readable if it does.

### C7. §3.6: "heat and smoke" names smoke, which nothing models or draws, and the spike's renderer can't use fog volumes

**Location:** `docs/plans/slice3.md::§3.6` ("the threat is heat and smoke"); `slice2/rulings.md::R3` (smoke
waits); gameplay.md §3 (`FogVolume` needs Forward+); `spikes/slice/godot/project.godot`
(`renderer/rendering_method="gl_compatibility"`).

**Defect.** Smoke appears in the plan's reasoning but in no store, wire field or visual. A 100 kW fire in a closed
room with clear air while O₂ falls teaches the wrong reading. Smoke is the cue a real person uses for "this room is
bad". If smoke is added, Godot's volumetric fog isn't available under Compatibility, so it would be billboard
particles or a screen tint.

**Fix (unverified):** decide. Either keep smoke out and say so, recording "no smoke" as a known confound for N2's
air reading, or add physics.md's R6 (one mass per zone) with a Compatibility-safe drawing driven only by the
server's value.

### C8. §3.1, §3.3, §3.4: eating, drinking, the stall's stock and the vending machine have no client surface

**Location:** `docs/plans/slice3.md::§3.1`, `::§3.3`, `::§3.4`.

**Defect.** The plan doesn't name the intent that eats or drinks (`use` on the stall? new `eat` and `drink`?), or
whether items are carried. If they are, the client needs an inventory display that the server feeds. It doesn't
say how the player sees the stall's remaining stock. N1's food stake is "the stall stake", so the player has to see
food on the stall and see it burn. It doesn't say how the vending machine shows a dispense or a refusal by the AI.

**Failure scenario.** The stall burns. The HUD's fire line shows `stall fuel [####----]` (slice 1's
`_show_fires`), and the stock disappears without a sign. N1's "saving the stall because the food is there" can't
occur, because the player never saw the food as being there. Or the AI refuses to dispense, the refusal lands in
the four-line event log, and it reads as a broken machine.

**Fix (unverified):** name the intent and the item model. The server sends the stock per source and any carried
items. Items are labelled primitives, since visuals come from the snapshot, not art. A dispense or refusal is said
in words at the machine (a `Label3D`, as slice 1's NPC lines are, slice 2 C-S4).

### C9. §3.8: collapse and the shift need screens, and the collapse screen can contaminate N2

**Location:** `docs/plans/slice3.md::§3.8`, `::§2 N2` ("the player names the cause of every collapse").

**Defect.** The plan gives the shift no presentation: which drill this is, the quiet minute's countdown, when the
next fire comes. It says nothing about what collapse looks like. If the end screen states the cause (the natural
build), N2's interview scores an answer the screen supplied.

**Failure scenario.** The screen reads "COLLAPSED: hypoxia (O₂ 13%)". The player repeats it in the interview, and
N2 records a readable cause.

**Fix (unverified):** the collapse screen says that the shift ended, not why, until the interview is done. The cause
stays in the log. The drill and the quiet minute are shown from a server field (drill index, ticks until the next
fire), not a client timer. After collapse the client stops showing the world as live, as
`main.gd::_show_disconnected` does.

### C10. §3.7, §4: the playtest screen has no budget, and its debug text undoes "no meter"

**Location:** `docs/plans/slice3.md::§3.7`, `::§4` (week 2's exit "the owner plays one shift");
`main.gd::_hud_text`, `::_show_vitals`; `slice2/client.md::C-S2`.

**Defect.** At 1280 × 720, slice 1 already shows four debug lines, one line per fire (fuel bar and skin °C), four
event lines, and a 20 px vitals block at y = 560. Slice 2 adds the room, the rack, exposure and the AI. Slice 3 adds
four instruments, four felt cues and the shift. For R7's first fresh player that is a screen of text, with cues in
a corner where onset is easy to miss. The fire lines' skin temperatures are themselves a meter the body doesn't
have. Week 2's exit is a play session, not a captured frame, which is the "data checked, picture not" failure slice
2's C-S2 named.

**Fix (unverified):** a playtest mode that hides the debug HUD. Felt cues placed near the body or screen centre,
with onset motion. Week 2's exit adds a captured frame per cue and band (`--capture` exists in `main.gd`), reviewed
before the playtests.

### C11. §3.7: the "distinctly shaped glyph" can't come from Unicode symbols in the default font, and the breathing sound needs a source

**Location:** `docs/plans/slice3.md::§3.7`; `spikes/slice/godot/scripts/main.gd` (no audio nodes); CLAUDE.md "Every
non-code asset is listed with its source and licence before it is committed".

**Defect, glyphs (verified).** I ran Godot 4.7.2 headless with
`ThemeDB.fallback_font.has_char(cp)` for U+2744 ❄, U+26A0 ⚠, U+1F4A7 💧, U+2668 ♨, U+25B2 ▲, U+25CF ●, U+2665 ♥ and
U+2191 ↑. All were `false`; only U+2248 ≈ was `true`. A `Label` showing them depends on the OS's fallback fonts
(unverified whether macOS fills them in), so the glyphs differ by machine or show as empty boxes. The CI image is a
likely case of the latter.

**Defect, sound.** The spike has no audio. A recorded breath is an asset that needs a source and licence entry. The
plan doesn't say which cue the sound goes with (all four, or only air hunger), or whether its rate follows a band
(discrete) or a continuous value. A continuous rate would be a meter you hear, though rising ventilation with CO₂ is
arguably faithful. Either way it is a decision, and if the rate follows a value, that value is a wire field.

**Fix (unverified):** draw the glyphs as vector shapes in a `Control._draw` (no font, no asset). Synthesize the
breath with `AudioStreamGenerator` (filtered noise), or list the asset. State that the sound follows the server's
band.

## NIT

### C12. §3.2: slice 1's steam is now the visible cost of thirst; say so

`main.gd::_show_cooling` emits steam when the server's `boiling_w > 0`. From slice 3, that boiling draws on body
water (§3.2). Naming the steam as the cue that "this is costing you water" is free legibility for the chain the
slice tests.

### C13. §3.7: "two displays, kept apart" doesn't say where

A diegetic panel (on the arm, or a cyber-eye overlay) and screen-space cues read differently. One line would stop
the build from improvising it.

### C14. §3.8: scripted relights need flames that follow the server's region

Slice 2's C-N1 still applies. `main.gd::_show_flames` places a flame once, at the first `at`, and never moves it.
Three relights at scripted objects reuse those emitters. State that each relight re-sends `at`, and that the client
re-places its flame from it.

## Checked and fine

- **Pure drawer.** Nothing in the plan asks the client to compute anything that feeds back into the world, provided
  C1 holds (bands are decided by the server) and C5 holds (refusal reasons are sent by the server). A display-only
  trend on panel values, like `_track_core_rate`, stays allowed.
- **The panel and felt split** matches gameplay.md §3's invisible-hazard rule, and keeping low O₂ unfelt is right.
- **Spike capacity.** Everything above is cheap in the Compatibility spike: labels, `_draw` shapes,
  `CPUParticles3D` for rain, drips, breath and smoke sheets, roughness changes on the body's material, and
  `AudioStreamGenerator`. Fog volumes are the one exception (C7).
