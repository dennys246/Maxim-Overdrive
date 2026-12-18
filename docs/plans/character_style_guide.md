# Character style guide: an input for step 8's figure

**What this is.** The art direction for how bodies are drawn, written with the owner on 2026-12-17 as they began
making character art. It is an input for step 8's figure (`docs/plans/checklists.md`, "Step 8, the tile") and the
brief for the owner's reference work. It rules nothing and restates no contract: the body's contract is
`docs/design/bodies.md` §3–§4 and the body standard's rulings O91–O96 (`docs/plans/body_standard_note.md` §5), and
reach is O194. Where this guide and those disagree, they win and this guide is wrong. Its open points are §8.

## 1. Pillar

**Stylised, true-proportioned.** Simple solid forms, flat colour, real human proportions. The body a player sees is the
body the world simulates: the same size, posture, reach and appearance.

Stylised, not cartoon-proportioned. A big head or long arms would show players a size and a reach the world doesn't
have (O194), and the game's subject (fire, burns, pain an NPC feels) doesn't suit a comic look. Stylisation is chosen
for authoring cost, for consistency with a world drawn in 0.2 m cells with flat material colours, and for legibility on
the laptop tier. It is not chosen for frame cost: bodies are a small share of it next to the cell raymarch.

## 2. What the figure is

One body spec with many views (O91). Step 8's client draws each body as about 11 capsules in one batched draw
(`body_standard_note.md` R6): head, torso, pelvis, two upper arms, two forearms, two thighs and two shins, with the
capsule ends standing for hands and feet. The figure is generated from the archetype's part tree, never hard-coded as
a human, so a body with other parts draws without new client code. No hand-modelled mesh ships in v1. Hand-made models
and sketches are reference, until a later view of the same spec calls for one.

## 3. Proportions come from data

Height, radius, posture heights, shoulder sites and `reach_m` are the archetype's data (`bodies.md` §3.2, O194). The
drawn figure is built from those numbers, never by eye: an arm drawn shorter than `reach_m` stops short of what it
grabbed, and one drawn longer overshoots. Until step 5b's data lands, reference work uses provisional numbers, marked
as such: 1.8 m tall, inside a 0.5 m-wide cylinder, shoulders about 1.45 m up and 0.40 m apart, crouch about 1.2 m.

Size at gameplay distance: the golden camera's 72 px/m (`client_rendering.md` §1) draws a 1.8 m body about 130 px tall,
seen from 40° above (`iso_camera.gd`). So limbs are at least 8 cm thick, and nothing under about 5 cm is drawn.

## 4. Posture and motion

- **Postures** are the archetype's (`bodies.md` §3.2). The drawn crouch puts the shoulders where crouch's shoulder sites
  are. Reaching is drawn with two-bone inverse kinematics from shoulder to hand, never past `reach_m`.
- **Motion is drawn, never simulated** (`body_standard_note.md` R3). In order of priority:
  1. **Gaze first** (BS6): the head turns toward the server's gaze target, pauses, then the body follows.
  2. An idle breath, and a lean that follows acceleration.
  3. A procedural walk, in place, with the stride locked to distance travelled so feet never slide.
- The tuning that stops procedural motion looking mechanical (easing, a little overshoot, the length of a pause) is
  taken from the owner's motion sketches (§7).

## 5. Colour and appearance

Appearance is world state the server owns (`bodies.md` §4, O93); the client draws what it is sent.

- **Skin tone** comes from Maxim Prime's population distribution, set by the owner or the writers (O95). This guide
  doesn't choose it.
- **Clothing colour** is chosen in body data from a palette this guide proposes (§8). A palette colour:
  - stands apart from every material colour in `client/game/palette.tres`;
  - is not orange-red, which the renderer uses for heat; a body that reads as glowing says something the world doesn't;
  - separates from the materials by brightness as well as hue, so the figure still reads in greyscale;
  - survives the laptop tier's half resolution, without bloom.
  Palette colours are recorded in CIELAB, the server's form (`bodies.md` §4), so "distinct enough" is a perceptual
  distance that can be checked.
- **Scars** come only from damage the body lived through (O94). None is painted, and none is decoration.
- **Never colour alone.** Bodies of one archetype differ only by colour in 5b. Step 8 gives each body a shape or
  marking cue (checklist "Step 8"), and any such cue is server-owned appearance too. State such as injury changes shape,
  pose or shading as well as colour.

## 6. Shading and budget

One material shared by every body, with colour per instance. Flat or simple lighting, no textures. A cool emissive
accent is allowed only once it is server appearance, and it must also read as a brighter shape where bloom is off.
Budget, to measure at step 8 and not yet measured: about 11 capsules and one material per body, with the crowd in one
batched draw.

## 7. The owner's reference work, before step 8

Each item feeds step 8's figure. None ships as an asset. Any image committed to the repository is first listed with
its source and licence: rights reserved for canon, `content/poc/` (CC BY 4.0) for the proof of concept (O151).

1. **A proportion sheet:** front, side and top on a 0.1 m grid, standing and crouched, inside the 0.5 m × 1.8 m
   cylinder, with the shoulder sites and the reach circles marked.
2. **A capsule mock-up** at the sheet's sizes, standing and crouched, captured from 40° above. It passes the
   silhouette test: filled solid black, its facing and its posture still read.
3. **A palette proposal:** 6–8 clothing colours, painted on the mock-up against each material and checked in
   greyscale, at a quarter size or blurred, and under each colour-blindness filter.
4. **Motion sketches:** the gaze turn first, then the idle breath and a walk stride at the walking speed
   (`tile_and_client.md` §2.1), for step 8's tuning.

## 8. Open, for the owner

- **The clothing palette**, from item 3 above. The ruling is recorded as a decision, and the palette enters body data
  through step 5b's or a later step's file gate.
- **The second cue step 8 gives each body** beyond colour (a silhouette by role, a marking): it is a new appearance
  field, so it is a server change with its own ruling.
- **Timing:** nothing here changes slice 1's vendor (BS2).
