# Prompt review, lens A: the instruction text (read-only, 2026-12-12, tree 43ed88a)

**Method.** I rebuilt each arm's system text from `pack.py::Pack.instructions` (common, then `slots`, then each of
the arm's deltas; `$functions` filled from the instrument). B0 is 318 words and B3 541. `Pack.messages` adds the
four examples in the arm's form as user/assistant turns, then `Design: {prompt}`. Retry turns come from
`feedback.py::message` (`"<code>: <sentence>"` per fault, then `closing`). Evidence is from the dev runs
`runs/k04/*` (pack 4, 20 prompts per cell) and the `labels/k04` notes. I read no test runs, test scores or
`_durable`. Where a fix is proposed, it is **unverified**.

Each finding says what fixing it needs. **P5** means pack 5 or stage 1c's own files can change it. **Owner** means
unfreezing stage 1b's instrument (`feedback.yaml`, the function list, the name pattern) or a reader contract.

## BLOCKER

**A1. The scale-down clause steers possible prompts away from the request.** `pack_04.yaml::instructions.common`:
"If the request can't be met within these limits, make the closest object that fits, scaled down only as far as
the limits require."
- *Failure:* every dev prompt is a possible one. Still, 14 of 160 scored k04 replies say in their intent that they
  shrank the object. Examples: R-B2, "A scaled-down wooden door frame … to reduce weight". R-B0, "A compact steel
  frame bus shelter … scaled down to fit weight limits". S-B3, "A very small steel ticket booth … scaled down
  significantly".
- *Cause:* the limit a model actually hits is mass (see A4). This sentence is the only remedy the text offers, and
  shrinking is the wrong one. Thinner sheets, hollow frames or wood keep the size the request implies. A shrunken
  door reads as "another object" or as wrong proportions, which are two of the diagnostic's main semantic misses.
- *Fix (unverified, P5):* replace it with "If the object would be too heavy, use thinner parts, open frames or a
  lighter material; keep its real size."

**A2. Pack 5's geometry call must not inherit H1's `reply` slot.** `stage1c_plan.md` §1 step 3 says pack 5 is
"pack 4's text, plus the list call's instructions". H1's slot says: `Reply with {"format": "r1", … "parts": [...],
"primitives": [...]}` and "Plan the parts before any geometry".
- *Failure:* under T2 the geometry call decodes `r1p`: `format` "r1p", and no `parts` key. If H1's text is carried
  over, the instructions require a key the grammar forbids, and give a `format` value the grammar won't emit. Local
  models follow the grammar and are left confused. A hosted model, whose schema is checked only on our side, writes
  `parts`; plan §3 Q7 then turns that into a `plan_form` fault and a wasted call (C2 already spent 14 retries on a
  schema detail).
- *Fix (P5):* give the T2 geometry call its own `reply` slot. It shows the given list with each part's **index**
  beside its name (see A10), and says "every primitive starts with "part": its part's index in the list".

## SHOULD-FIX

**A3. Nothing asks for the parts the request names; the "use" sentence asks only for implied parts, and its
examples leak.** `common`: "Include every part the object's use needs, as the request implies: a way in, wheels to
roll on, a handle to grip."
- *Failure (missed parts):* the diagnostic's largest group is a part the prompt names that never appears (21 of 48
  notes: a clock face, a drawer, a door handle, a roof). No sentence says "build every part the request names".
- *Failure (leaked parts):* the three concrete nouns get copied. In k04's scored replies, S adds a `handle` to "a
  wooden sign on a concrete base", "a shop counter with a glass top" and "a steel manhole cover in its frame", and a
  `wheel_base` plus a `handle` to "a steel-framed wooden lounge chair" (twice). R-k04's label r002 reads "a wooden
  doghouse … Added in legs like a table" (`beyond_prompt`).
- *Failure (examples contradict it):* the locker example has a door and no handle. Four examples outweigh one
  sentence.
- *Stage 1c:* the list call's `source: named | implied` is the place to fix this. As drafted (field order `name,
  source, …`), the model picks a part first and labels it afterwards. Nothing makes it list the named parts first.
- *Fix (unverified, P5):* "First list every part the request names; then add only the parts the object can't work
  without." Drop the three nouns, or ask for named parts in the list's order.

**A4. `over_budget` feedback names four causes, and only one of them can happen.** `specgen1b/feedback.yaml::
place_codes.over_budget`: "the object is over a limit: more than 500 kg, wider, deeper or taller than 300 cm, or
more than 32 primitives."
- *Why only mass:* `imagination.py::_within_world_rules` raises `over_budget` with no field for extent and for mass.
  Extent can't exceed 300 cm under a grammar whose coordinates stop at 300, and step 2 catches reach. The grammar
  caps primitives at 32. Mass is the only reachable cause in a constrained arm.
- *Failure:* it is the most frequent step-4 refusal on R in k04: 9, 8 and 3 in B1, B2 and B3. The model is told four
  things it may have done wrong and must guess. Three of them push it toward shrinking (A1), and none points at
  thickness or material.
- *Owner* (frozen). In stage 1c's own sentence file, if the owner allows that split: "the object weighs more than
  500 kg."

**A5. Densities are in kg/m3 while every length is in centimetres.** `common`: "concrete 2400 kg/m3, steel 7850 …";
"weighs more than 500 kg (volume times density …)".
- *Failure:* the model has to convert cm³ to m³, a factor of 10⁶, in its head, and an off-by-1,000 slip is easy. The
  mass limit is the binding one (A4).
- *Fix (unverified, P5):* state densities per litre (steel 7.85 kg per 1,000 cm³). Optionally give one worked
  figure: a 100 × 50 × 1 cm steel sheet weighs 39 kg.

**A6. Four words for one relation.**
- The common text says "Every primitive must **stand on** the floor or on another primitive, through a chain of
  **touching faces**".
- H1 says "`rests_on`", defined as "**touches** … shares a face".
- H2 says "no **chain of touching primitives**", and its sentence says "chain of touching **parts**".
- Stage 1c's list says "`on`", and the view says "Chains to the floor".
- The check behind all of these is `solids.joined`: any face contact, sides included (O104), or overlap.
- *Failure:* "stand on" reads as support from below. A literal model then makes side-mounted parts (a handle on a
  door, a shelf between two side panels) rest on top of something, or drops them. The locker example teaches the
  opposite: `top` rests on `[0, 1, 2]` through side faces only. Under T2, "on" invites a vertical-only reading
  again.
- *Fix (unverified, P5):* use one verb ("attached to": shares part of a face, side or top) and define it once.
  Keep `rests_on` and `on` as key names, but gloss them with that verb.

**A7. H3's stacking rule has an ambiguous pronoun and covers only vertical contact.** `deltas.H3.box`: "its at_cm
z is the lower box's at_cm z plus its size_cm dz".
- *Failure:* the sentence's subject is the upper box, so "its size_cm dz" reads naturally as the upper box's own
  height. That misreading gives either a gap or an overlap.
- The rule also says nothing about side-by-side boxes, where x and y must abut. `parts_overlap` is still B3's
  dominant fault: 118 at the scored attempts of R-B3 in k04, and 299 in the test results.
- *Fix (unverified, P5):* "A box on top of another has at_cm z = the lower box's at_cm z + the **lower** box's
  dz; a box beside another starts where it ends on that axis the same way."

**A8. The `parts_overlap` sentence gives the wrong reason for overlaps inside one part, repeats itself, and gives
no size.** `feedback.yaml::rule_faults.parts_overlap`: "primitive {primitive} (part {part}) overlaps primitive
{other_primitive} (part {other_part}); parts may touch, never overlap."
- *Failure:* k04's R-B2 message reads "primitive 0 (part 0) overlaps primitive 1 (part 0); **parts** may touch …".
  Both primitives are in one part, so the stated reason doesn't fit.
- The clause repeats for every pair: messages of 1,300 to 2,800 characters in k04.
- No sentence says by how much or along which axis, so the model can't tell what to move. In R-B3 k04, 10 of 21
  fed `parts_overlap` turns cleared it.
- *Owner* (frozen). In stage 1c, the view's overlap depth (A13) covers this in rounds, but not in the geometry
  retry loop.

**A9. The part-name grammar silently mangles names, and the text never states the limit.** The text says "a short
lowercase_snake_case name". The pattern is `^[a-z0-9]{1,8}(_[a-z0-9]{1,7}){0,2}$`, kept in pack 4's r1 and copied
by `specgen1c/formats.yaml`.
- *Failure:* in k04's B1 to B3 attempts the grammar cut names to `underssb`, `undersss`, `underssh`, `underssr` and
  `leg_connect` (from `leg_connector`). Names that hit the cap exactly: 61 of 948 on S, 17 of 527 on R. C2's 14
  retries were all this pattern.
- In stage 1b a name was a label. In stage 1c names are the keys: `on` entries must repeat them exactly, and
  `parts_count` and the view print them. A mangled name the model can't reproduce becomes an `on_unknown` fault, and
  the view shows names that are hard to read.
- *Fix:* the pattern is the owner's to change. At P5 at least, state it: "at most 8 letters, then up to two `_`
  words of at most 7".

**A10. Under T2 the geometry call must map names to indices, and stage 1b's plan sentences speak of a plan the
model didn't write.** `r1p` primitives carry `"part": <index>`, and `on` uses names.
- *Failure:* if the list goes into the geometry call as parts-1 JSON, the model has to count list positions. S
  already made 27 `primitive_unknown` faults in B1 k04 against its own plan.
- `plan_rest` then says "part 2 is planned to rest on part 1": numbers only, the word "planned", and the verb "rest
  on", while the list said `on` with names. `parts_count` alone gives both index and name.
- *Fix:* P5, show the list numbered. *Owner*, for adding names to stage 1b's sentences.

**A11. Two list-call sentences misstate what happened.** `specgen1c/feedback.yaml`:
- `on_unknown`, "entry {entry} of part {part}'s on list names no part in the list". `["floor", "seat"]` matches the
  grammar's name branch, because `floor` fits the pattern. Plan §3 Q3 makes it `on_unknown` at the floor's entry.
  The sentence then tells the model that "floor" is no part, which suggests a typo, when the real rule is "floor
  stands alone".
- `parts_count`, "is listed with {count} primitives but has {built}". The check is *at least* count. "Listed with
  4" reads as "exactly 4", which can push a model to delete primitives on a part that already has enough.
- *Fix (unverified, P5):* add an `on` cause for floor-with-names whose sentence says floor goes alone. Write "needs
  at least {count} primitives, has {built}".

**A12. The round history lines use jargon and misstate the keep rule.** `specgen1c/feedback.yaml::rounds`.
- "round {round}'s revision failed M1": the model has never seen "M1".
- "passed M1 but was not kept, since it was no better" is false. `rounds.replaces` keeps a tie, so "not kept" means
  the revision was **worse** on at least one count (a new M2 flag, more step 5 faults or more list faults).
- Each round is a fresh conversation (brief §5), so the model never sees the revision being described. The line
  gives no change to make and invites a repeat.
- The brief also names no single goal for the round. The view lists facts; nothing says "compare the parts with the
  request; fix a missing named part or a part that isn't attached; otherwise reply done". With no goal, the model
  either churns or stops at once.
- *Fix (unverified, P5):* "round k's revision was refused by the world" / "round k's revision added a fault and was
  dropped". Give pack 5's round text one goal sentence that points at the view.

**A13. The view's coverage item can't show the miss it's named for.** `view.py::coverage` prints `present` or
`missing`, and `contacts` prints "overlap by … cm".
- *Failure:* the loop runs only on M1 passes. An M1 pass has passed step 3, whose `no_primitive` cause makes every
  plan part own at least one primitive. So `missing` can't occur, and every line says `present`. Under T2,
  `parts_count` already covers the count.
- The heading "Coverage" suggests the request is covered, but it checks only the plan against itself (the brief
  says as much: "not a part the list forgot"). The model reads "all present" as "nothing is missing", which is the
  owner's main complaint.
- *Fix (unverified, P5):* rename it "Parts". Drop `present` (it carries no information), or show the listed and
  built counts only where they differ.

**A14. The examples teach things that cost the world or contradict the text.** `pack_04.yaml::examples`. They are
fixed to stage 1's four objects by `pack.py::_check_examples`, so changing them is the owner's call (a reader
change).
- The locker's sheets and the aquarium's panes are 1 cm thick. In k04 scored and retried attempts, 1 cm primitives
  are 14% of R-B3's (62 of 452) and 26% of S-B3's. The world drops 36 to 78% of M1-pass primitives at 0.1 m
  (`voxel_survival.json`), which stage 1c deliberately doesn't show the model.
- The birdbath's "shallow basin" is a solid disc, which teaches that a solid stand-in is fine (the `hollow` theme).
- The locker's door has no handle (A3).
- All four examples use 2 to 10 primitives against a budget of 32. With brief §1's "local models stop early"
  (median 350 tokens), they model short objects.
- *Not found:* copying of the examples' proportions. No dimension of theirs appears among R's 15 commonest primitive
  sizes in k04.

**A15. The function list has no word for the parts the text asks for.** H1: "function": one of seat, back, leg, …
hook, other. The common text asks for "wheels to roll on"; the diagnostic's misses include a roof, a clock face and
a pane.
- *Failure:* none of these has a function, so they become `other` or get forced into a furniture role. The list
  nudges toward furniture readings ("looks more like a desk", "more like a half dresser", label r019).
- *Owner* (instrument list; `formats.yaml` refuses any other).

## NIT

- **N1.** `common`: the extent rule is stated twice ("every point … lies between 0 and 300" and "wider … than 300
  cm, or reaches past 300 cm"). The grammar enforces both, as it does "uses any other material" and H1's "with the
  keys in that order" and "0 up to one less than the number of parts". P5: cut them; keep the 32-primitive line,
  which helps planning.
- **N2.** `common` says "z = 0 is the floor"; H1, H2 and `plan_rest.floor` say "the object's lowest level". These
  differ when the lowest z isn't 0 (3 R-B0 attempts in k04). P5: one phrase.
- **N3.** In B2 and B3, H2's `checks` text ("reported by primitive number and part number") comes before parts are
  defined in `reply`. P5: order it.
- **N4.** `place_codes.out_of_range` tells B3 about "a box whose max_cm isn't above its min_cm". B3 writes
  `size_cm` (at least 1) and never sees `max_cm` (1 of 4 out_of_range turns in R-B3 k04). Owner.
- **N5.** `parts_disconnected` names no neighbour or gap, so the model doesn't learn what to move. The view's gap
  line fixes this in rounds only. Owner.
- **N6.** The view's grids draw a 1 cm pane as a full 10 cm cell, so they show thin parts about ten times too
  thick. Read sizes from item 3, not the grid. P5: say so in one line.
- **N7.** The examples' `rests_on` points forward: the footstool's `seat` rests on `[1]`. A model writing top-down
  has to know later indices (S: 12 to 15 forward references per r1 arm in k04). Names under T2 remove this.
- **N8.** `count` (1 to 8) needs a definition in pack 5: primitives, not copies. "legs: 4" works, but a "frame" of 12
  bars can't be listed, and a model that reads `count` as copies will under-list a part that is made of several
  boxes.

## Checked and sound

- Assembly: slots override disjoint keys, so arms share every word outside their deltas. Every arm says "may
  touch, never overlap". Each arm's examples match its grammar form, and the r1 and r1_h3 examples convert to the r0
  object.
- B0's box sentence ("both positions and never a size", with a worked y = 40/45 example) is clear. H3 removed S's
  `out_of_range` (40 to 3 in the test results), and this text is why.
- The `plan_ref` sentences (`self_rest`, `duplicate_name`, `no_primitive`, `primitive_unknown`) each name one fault
  and one index, with nothing extra.
- The `world_outcome` sentence carries no cause, as D36 (3) intends. It is unactionable by policy, not by mistake.
- The `parts_read`, `parts_budget` and `no_chain` sentences are accurate and short. `closing_list` is clear.
- The view (`view.py`, `grids.py`) reads the spec alone, and its orientation labels match the axes: front from −y
  with x to the right, side from +x with y to the right.
- No copying of the examples' proportions was found (A14).
