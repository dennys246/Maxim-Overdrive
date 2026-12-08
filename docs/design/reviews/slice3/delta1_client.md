# Slice 3 plan review, delta round 1: Client and rendering

Reader: Client and rendering lens (situational, `docs/code_review.md`). Under review: the fold of round 1,
`git diff 04ae842..c9aef60` (`docs/plans/slice3.md` and the author's record `docs/design/reviews/slice3/fold.md`).
My round-1 report: `client.md` in this folder. Statuses below are set from the tree at `c9aef60`, not from
`fold.md` (O25).

Evidence read: slice 1's spike (`spikes/slice/slice_server/server.py::Server._tick`,
`::MAX_OUTBOX`, `view.py::client_state`, `sim.py::Sim.__init__` (`tick_s = 0.1`), `godot/scripts/main.gd::_process`,
`::_place_camera`, `::_hud_text`, `net.gd::poll`); `docs/plans/vertical_slice_verdict.md` (about 1.5 KB per snapshot);
`docs/design/kinematics.md` (K1's sliding door); `docs/design/reviews/slice2/rulings.md` R3, R5;
`docs/design/reviews/slice2/client.md` C-B2; `docs/design/client_rendering.md` §1–§2. Nothing ran; every fix is
**unverified**. Numbers marked "derived" are arithmetic on the cited constants.

## Verdict

Bands-only on the wire (C1) is now a stated rule, and air waits for
K1 so the player can actually breathe the room (C2). Most SHOULD-FIXes landed as decisions in §3.6. Two round-1
findings stay open: C6's wet-skin visual has no input the client may use, and C9's shift presentation was never
addressed. The fold also added a new feature with no presentation at all: the **fast-forwarded rest**. A rest lasts
hours of world time and minutes of wall time. The world keeps burning, cooling and dosing the body through it, and
the plan says only "a resting screen". That gap is the round's one BLOCKER. It decides what goes on the wire, whether
the slice's client survives a rest, and whether N2 and N5 can be scored.

## Status of round 1

| Id | Sev | Status | Evidence in the tree |
|---|---|---|---|
| C1 | BLOCKER | fixed | §3.6: "The server decides every band; the wire carries each felt need's band (none, warning or harm) and each instrument's value, and the client derives nothing." Store values are no longer on the wire. A residual ambiguity ("graded" thirst) is raised as D4. |
| C2 | BLOCKER | fixed | S3-2: starts only after K1 merges; §3.5: "Once K1 lets the player in", the fire is "kindled there", and the burn-through miscitation is gone. The camera half of my fix ("what the camera does there") is answered with "the room by cut-away", which is new text, so it is raised as D3. |
| C3 | SHOULD-FIX | fixed | §3.5, §3.6: the readout shows *inspired* O₂, with "an instrument alarm"; the slowdown stays unlabelled. How the alarm is perceived is unstated, and since that is text the fold added, it is raised as D5. |
| C4 | SHOULD-FIX | fixed | §3.6: "No energy store: energy is felt." |
| C5 | SHOULD-FIX | fixed | §3.2 ("each refusal sent with its reason"), §3.4 (dexterity slowdowns "sent with their reason"). Where the reason is shown is affected by D2. |
| C6 | SHOULD-FIX | open | §3.6 names "wet skin darker and glossier, rain, night lighting". But wetness is neither a felt need nor an instrument, so §3.6's wire sentence gives the client no water film, and "derives nothing" forbids inferring it from `in_puddle`. Drawn from `in_puddle`, the skin dries the moment the player steps out, which is exactly C6's failure scenario (cold arrives minutes later with nothing on screen linking it to the water). See D6. |
| C7 | SHOULD-FIX | fixed | §3.5: "Smoke stays out (ruling R3)." The decision I asked for is made. The confound note for N2 that I suggested is not in §2. That is a NIT now: the verdict can note it. |
| C8 | SHOULD-FIX | fixed | §3.1: `eat` and `drink` at the source, nothing carried; §3.6: "items as shapes". The stock's wire field isn't named (D6). How a dispense or a refusal is shown at the machine is unstated, and I leave that to the build. |
| C9 | SHOULD-FIX | open | The collapse half is fixed (§2 and §3.6: the collapse screen never names the cause). The shift half was not addressed: no drill index, no cue that a drill has ended and a rest can be taken, no server field for either. Rests replaced the quiet minute, so this now folds into D1. |
| C10 | SHOULD-FIX | fixed | §3.6: debug HUD off in counted sessions; §4 week 2: "frames checked for no meters". What "the debug HUD" means is undefined, raised as D2. |
| C11 | SHOULD-FIX | fixed | §3.6: cues "drawn as a distinct shape (the fallback font lacks the symbols)"; the breathing sound "synthesized, no asset". With bands only on the wire, the sound can only follow the band. |

NITs C12–C14: C12 taken (§3.3, steam as "the visible cost of body water"). C13 and C14 were left to the build, which
is the author's call (charter); I accept it.

## New findings (text the fold added or changed)

### D1. BLOCKER: the fast-forwarded rest has no presentation or wire contract, and the world changes unseen for hours

**Location:** `docs/plans/slice3.md::§3.8` ("`rest` steps the world unpaced ... to the next drill's tick hours
later"), `::§3.6` ("a resting screen"), `::§1 S3-4` ("with no input"), `::§2 N2, N5`; precedent in
`spikes/slice/slice_server/server.py::Server._tick` (one full `client_state` sent per tick) and `::MAX_OUTBOX`.

**Defect.** §3.8 makes the rest a core loop, the moment where needs bite (S3-4). The only presentation it gets is
three words, "a resting screen". The plan doesn't say:
- what the screen shows: world time passing, the rain, the body's bands as they turn on (you wake *because* you're
  cold), or nothing;
- what reaches the wire while the server steps unpaced (every tick, every Nth tick, or a summary at the end);
- whether anything ends a rest early: a harm band, a fire reaching the sleeper, collapse;
- what happens to a fire still burning when the drill ends: does it burn on through the rest?
- how the player learns that a drill has ended and a rest is available, and how they choose where (C9's shift half).

**Failure scenarios.**
(a) *Collapse off screen.* Resting near a fire for warmth is one of §2's relief acts, so a cold player does it. Over
the hours the fire spreads to the stall, the skin node passes the harm band, and the shift ends during the rest. The
player sees the resting screen, then "the shift ended". N2 requires the player to "name the cause of every
collapse", and this one happened where they couldn't see it. N2 fails by construction, and the verdict reads it as
"the cues are not readable".
(b) *Stake lost unseen.* The drill's fire burns the stall during the rest. The player wakes to ash. N1's trade
predicate ("a relief act whose stake is lost within the drill") doesn't count it, and the player's answer to "what
were you trying to save?" has nothing to name.
(c) *The client is dropped mid-rest.* Slice 1's server sends a full state (about 1.5 KB, slice 1's verdict) every
tick, and slice 2 and 3 add fields to it. At §3.8's "about 1 ms per tick", that is about 1,000 states and 1.5 MB per
wall second (derived), 36,000 states per world hour. The Godot client parses every frame in `_process`
(`net.gd::poll`, then `_on_message`), and it interpolates the body over `_tick_s` = 0.1 s. If it drains more slowly
than the server writes, the outbox passes `MAX_OUTBOX` (8 MiB) in about 5 s and the server drops the client with
"client is not reading" (derived, not run). The session ends mid-rest as a disconnect.
(d) *Input during a "no input" rest.* `main.gd::_send_move` resends the last `move` every `RESEND_S` while a key is
held. Nothing says the client stops sending, or that the server refuses intents during a rest. A held key walks the
sleeping body.

**Fix (unverified):** state in §3.6 and §3.8: what the resting screen shows, sourced only from server fields (world
clock, the bands, the rain region); the wire cadence during a rest, decimated or a summary, never one full state per
tick; which events end a rest (at least any harm band and collapse), so a collapse is never off screen; what happens
to a burning fire at the drill's end; and that the client sends no intents during a rest while the server refuses
any it gets, with a reason. Add a drill/rest state field (drill index, "rest available") for C9's shift half.

### D2. SHOULD-FIX: "the debug HUD" is undefined, and slice 1's HUD mixes play-critical text with meters

**Location:** `docs/plans/slice3.md::§3.6` ("The debug HUD is off in counted sessions"), `::§4` week 2;
`spikes/slice/godot/scripts/main.gd::_hud_text`.

**Defect.** Slice 1 has one HUD string. It holds the debug numbers (state KB, drive work), the controls line, the
vendor's state, one line per fire (with `skin_c`, a meter), and the event lines, which carry refusals and NPC lines.
Slice 2 puts the AI's words and exposure on the HUD too (`slice2.md` §3, "shown on the HUD"; cut list "the AI talks
only by the HUD"). If the whole string is turned off, a fresh player loses the controls, the AI's speech and C5's
refusal reasons. If it stays on, the fire lines' skin temperatures remain a meter of something the body can't sense.

**Failure scenario.** In a counted session the HUD is off. Overdrive refuses at an empty `M`, and the reason ("no
fuel") goes to the event lines, which aren't drawn. The player sees Overdrive do nothing, which is C5's original
failure. The fresh player (ruling R7) also never sees the key for `rest`.

**Fix (unverified):** split the HUD into a play HUD (controls, AI speech, refusal and slowdown reasons, felt cues,
the panel) and a debug HUD (state KB, drive work, fire fuel and skin lines). Only the debug one is off in counted
sessions, and week 2's frame check covers the play HUD.

### D3. SHOULD-FIX: "the room by cut-away" names a camera designed for looking in from the alley, not for a body inside a 3 × 4 m room

**Location:** `docs/plans/slice3.md::§3.6`; `fold.md` C2 ("the room is seen through slice 2's cut-away camera");
`spikes/slice/godot/scripts/main.gd::_place_camera`, `::CAMERA_DISTANCE_M`; `reviews/slice2/rulings.md::R5`;
`reviews/slice2/client.md::C-B2`.

**Defect.** Slice 2's ruling R5 is "a glass window ... plus a cut-away camera", chosen so a player in the alley can
see into the room (C-B2's scenario). Slice 3 is the first slice where the body stands *inside* the room, which is
where its air need, the fan, the vending machine and the CO₂ hazard all are. The spike's follow camera sits 5.5 m
behind the body (`CAMERA_DISTANCE_M`). From anywhere in a 3 × 4 m room, every yaw puts the camera beyond a wall,
looking back through it (derived). A cut-away keyed to "the body is north of the south wall" doesn't cut the room's
other walls. The real client's rule (`client_rendering.md` §2, a sightline from the body towards the camera) would,
but the spike doesn't use it.

**Failure scenario.** The player enters through K1's door to cool the rack. The screen shows the room's outer wall
faces. The air hunger glyph and the O₂ alarm fire while the player can't see the fan, the fire or the door they
need to leave by. N2's relief act "leaving the room while an air band is active" turns into a hunt for the door.

**Fix (unverified):** state the cut-away's rule for a body inside a zone: which walls are cut (any wall between the
body and the camera, as `client_rendering.md` §2 does), hatched so a cut wall doesn't read as burnt, and checked in
week 2's frames from inside the room at every yaw.

### D4. SHOULD-FIX: one three-level band enum for six needs, with "harm" undefined for most and thirst "graded"

**Location:** `docs/plans/slice3.md::§3.6` ("each felt need's band (none, warning or harm)"), `::§3.3` ("Thirst is
graded from about 1%"), `::§3.2`, `::§3.4`, `::§3.5`.

**Defect.** The wire enum has three levels for every need, but the plan defines a harm level only for burning
(collapse past a band) and air (CO₂ dose). Fatigue's "empty" is a refusal, not harm. Hunger and thirst have no harm
state in a shift. Cold has no hypothermia, and dexterity is a separate hand-node threshold. "Graded" thirst suggests
more than two levels, or a continuous grade. Each reading leads the build somewhere wrong: a continuous grade on the
wire is a meter (C1's leak again), and inventing harm levels for hunger and thirst means the client draws "harm"
for a state the simulation doesn't have.

**Failure scenario.** The build sends thirst as `none | warning | harm`, with harm at the 2% "performance falls"
point, which isn't in this plan's mechanics. The client draws the harm form of the thirst cue, and nothing in the
world changes. The player learns that "harm" cues can be ignored, and then ignores burning's harm cue.

**Fix (unverified):** for each need, state its wire levels and what each one means in the simulation: which needs
have only none/warning, what fatigue's empty and the hand node send, and that "graded" thirst reaches the wire only
as those levels.

### D5. SHOULD-FIX: the O₂ instrument alarm has no stated owner or modality

**Location:** `docs/plans/slice3.md::§3.5` ("with an instrument alarm"), `::§3.6` ("with the alarm"); round 1 C3.

**Defect.** C3's failure scenario was a player fighting a fire, not watching a number in a corner. An alarm helps
only if it reaches a player who isn't looking at the panel. The plan doesn't say whether the alarm is a sound, a
shape change, or a colour change on the panel. It also doesn't say whether the alarm is a server-decided field (the
"every band" sentence covers felt needs and doesn't clearly cover instrument thresholds), or how it is told apart
from the air-hunger breathing sound. The two can fire together, since §3.5's intake air is about 3.9% CO₂ while a
fire draws O₂ down.

**Failure scenario.** The build turns the readout red below the threshold. A player in the room watching the rack
misses it, the oxygenation node passes its bands 30 s later, and the shift ends. N2 records an unexplained collapse,
which is C3's original failure, now with an alarm on paper. Under red–green colour blindness the alarm doesn't exist
at all.

**Fix (unverified):** the alarm is a server field (on/off, decided at an O₂ band); it is perceived as a distinct
sound plus a shape or motion change on the panel, never colour alone; and its sound is unlike the breathing sound.

### D6. SHOULD-FIX: §3.6's wire sentence reads as a closed list, and the bullets under it need fields the list leaves out

**Location:** `docs/plans/slice3.md::§3.6` (first paragraph versus "The world" and "Screens"), `::§3.1`, `::§3.3`.

**Defect.** "The wire carries each felt need's band ... and each instrument's value, and the client derives nothing"
is the contract the build will code to, and it lists two kinds of field. The same section draws things that need
more:
- wet skin, from the skin's water film (C6);
- the stall's items and their loss, from the stock per item;
- the rain region (slice 1 sends only `puddle`);
- refusal and slowdown reasons (§3.2, §3.4);
- the alarm (D5);
- drill and rest state (D1);
- the collapse state (§3.7).

**Failure scenario.** A builder holding to "derives nothing" sends none of these, and the wet skin and items aren't
drawn. A builder who draws them anyway derives them, wetness from `in_puddle`, say, so the skin dries the instant the
body leaves the puddle and C6's chain (wet, then cold minutes later) has no visual link.

**Fix (unverified):** say that the wire also carries world state the client draws (a list, each item one line) and
events with reasons, and that none of them is a store value of a felt need.

### D7. SHOULD-FIX: six cues with three levels, and nothing says warning and harm differ by more than colour

**Location:** `docs/plans/slice3.md::§3.6` ("each drawn as a distinct shape ... with a word"), `::§4` week 2 ("frames
checked for no meters"); CLAUDE.md, client standards ("State is never shown by colour alone").

**Defect.** The shape tells you *which* need. Nothing tells you *which band* by anything other than colour, which is
the natural build (amber, then red). Week 2's frame check tests that meters are *absent*. It doesn't test that each
cue at each level is present and distinguishable, which is the "data checked, picture not" failure (slice 2 C-S2).

**Failure scenario.** Burning goes from warning to harm by turning red, at the body, while flames fill the screen in
the same hues. The player doesn't see the change and collapses from heat harm. N2 records a collapse that wasn't
read, and the cause is the colour choice.

**Fix (unverified):** the harm level differs from warning in shape or motion as well (a heavier outline, a pulse,
the word changes), and week 2's captured frames include each cue at each of its levels, checked in greyscale.

## NIT

### D8. §3.6: the collapse screen and the normal end of the shift both say "the shift ended"

If a collapse (hypoxia is sudden and unfelt) shows the same screen as the scripted end, the player may not know they
collapsed until the interview asks about it, and the question itself becomes the cue. "You collapsed; the shift is
over", with no cause, keeps N2 clean.

### D9. §3.6: wet skin "darker" and night lighting compress the same value range

A darker value is hard to read in a darker scene, and gloss shows only where a light falls on the skin. Name a light
on the body (a street lamp, or the cyberware's own glow) and check the wet frame at night in week 2.

## Checked and fine

Pure drawer: bands, reasons and the alarm all come from the server. Shapes, not font glyphs, and a synthesized
breath are cheap in the Compatibility spike. Low O₂ unfelt but on an instrument, and no energy on the panel, are right.

## Counts

Round 1: 9 fixed, 2 open (C6, C9), 0 deferred, 0 rejected.
New: **1 BLOCKER (D1), 6 SHOULD-FIX (D2–D7), 2 NIT (D8, D9).**
