# Stage 1c prompt review, delta round 2: the text as sent (read-only, 2026-12-12, staged fold on 0306ccf)

**Method.** I read the staged diff (`git diff --cached`) and rendered every message the fold changes with the
branch's own code from the worktree's index state: `specgen1b.pack.read_pack(texts.PACK_5, INST)`,
`texts.read_texts(texts.TEXTS_5, pack)`, arm B3 (and B0 for the round), `texts.geometry_instructions` and
`texts.round_instructions` for t2 false and true, `texts.list_messages` and `texts.geometry_messages`. I compared the
texts with pack 5's four examples (`r1_h3`), the list examples, `rounds.py`'s replacement rule, `listcheck.py`,
`imagination._within_world_rules` (where `over_budget` is raised) and the sentence tests. I did not read the sealed
prompts or any test run. Every proposed fix is **unverified**: I did not render a changed text.

**Lengths (B3 system text, words).** Geometry 614 (was 607), T2 geometry 516 (513), round without T2 637 (609),
round with T2 697 (535, +30%), B0 round 452. The T2 round's growth is D1's fold, the list's item form and caps; it
is now the longest system text in the stage. No finding on length alone, but it is the call whose text grew most
and is least tested by any example (no round example exists).

## Statuses (read from the rendered texts)

| Finding | Status | Reason |
|---|---|---|
| D1 | fixed | The T2 round's reply now states the item form and key order, `source`, `count` 1 to 8, the function list, `on` with `["floor"]` alone, unique names, no part named floor, the chain to the floor, 12 parts and counts to 32, in the list call's words. "As the list shown gives it" is gone. The list is still shown as numbered lines without `source` (E5). |
| D2 | fixed | Non-T2 rounds carry the geometry call's scope verbatim ("Build every part the request names. Add only the parts the object can't do its job without."). The T2 round's scope opens with the same two sentences. The goal says "a part the request names". The T2 scope's new "remove" opens a different hole (E2). |
| D3 | fixed | "A pane or a door fills its frame's opening, touching the frame, never sharing its volume." Checked against the locker: the door (x 1 to 39, y 0 to 1, z 1 to 179) shares a face with each side panel (x = 1, x = 39), the bottom (z = 1) and the top (z = 179), and overlaps none. The sentence and the example agree. |
| D4 | fixed | Panels around open space appear only as a remedy in the weight sentence. Consequence, accepted: a light enclosed object (a small wooden crate) is no longer told to be hollow; the locker and aquarium examples still show it. |
| D5 | fixed | The goal says "two primitives overlap", which covers overlaps within a part. |
| D6 | fixed | `failed_m1`: "it broke one of the rules above"; `not_kept`: "something in it was worse than in the object shown". Both now claim no more than the rule for the round they describe. Two residual defects in the same lines, E3 and E4. |
| D7 | fixed | T2's `checks` names three faults, `parts_count` among them, and `parts_count` does run after step 5 (`listcheck.py`), so "after the world accepts the object" holds. `plan_rest` still fires under T2 at step 3, before the world; the bullets state its rule, so the paragraph is no longer false. |
| D8 | fixed | "build every part in it". |
| D9 | fixed | The same sentence in the list call, H1 and the T2 round, and it matches `formats.yaml`'s pattern `^[a-z0-9]{1,8}(_[a-z0-9]{1,7}){0,2}$` exactly. |
| D10 | open (T2 half) | Fixed for B3 without T2: `plan_rest` says "rests on ... in the plan", and the model wrote `rests_on` in its plan. Under T2 the geometry call wrote no plan and was never shown one: its text says "every part it is on" and the list line says "on legs". The sentence still says "rests on part 0 in the plan". The author's reason (the numbered list makes part numbers visible) answers the number, not the word "plan". See E6. |
| D11 | open | The fold defers it with the trigger "step 4's dry run shows a misread column", but plan step 4's "Deferred here" line does not carry it (N9's list doesn't name D11 either), so nothing will fire it. One clause in plan step 4 makes it deferred. |
| D12 | deferred | Plan step 5 says step P's record states it. The trigger (step P's record being written) will fire. |
| A9 | fixed | The name pattern is now stated wherever a model writes a name: the list call, H1, and the T2 round (D1, D9). |
| C2 | fixed | The corner convention stands and D3's sentence agrees with the locker (above). |
| C6 | fixed | No example nouns in any rendered text, and no round uses "needs". |

## New findings

### SHOULD-FIX

**E1. `over_budget` now offers "shrink it" for the common cause, to cover a rare one.**
`sentences_1b.yaml::place_codes.over_budget`: "the object weighs more than 500 kg or is more than 300 cm across on
some axis."
- *The text is now true but not useful.* `imagination._within_world_rules` raises the same code with no field for
  both causes ("too large" and "too heavy" exist only in the message, which is not fed). So the model never learns
  which one fired.
- *Which one fires.* Step 2 bounds every primitive's high side at 300 cm and the schema keeps a box's corner at 0 or
  more. So extent can only be reached by a cylinder whose centre minus radius falls below 0 in an object near 300
  cm across (the sentence test builds exactly that: a 300 cm board plus a cylinder centred on x = 0). Mass is the
  ordinary case: any solid steel or concrete object of furniture size.
- *Why it matters.* A1 and C3 removed the scale-down clause because a model told "too big" shrinks the object. The
  common text says "keep the size the request implies". This sentence puts "300 cm across" back in front of every
  over-weight object, and the cheapest edit that answers "or is more than 300 cm across" is to shrink.
- *Failure.* "A steel locker" built from 5 cm steel sheets (40 by 45 by 180 cm) weighs over 1,000 kg. The model is told it
  weighs more than 500 kg or is more than 300 cm across. It halves every dimension: 90 cm tall, about a quarter of
  the mass, passes M1, and is a
  locker a person can't use. In the extent case the sentence doesn't help either: the real error, a cylinder below
  the floor, breaks the stated bound "every point lies between 0 and 300", and nothing names it.
- *Root, and fix (unverified).* The ambiguity comes from step 2 checking only the high side. If step 2 also refuses
  a cylinder whose centre minus radius is below 0 (with the bounds sentence step 2 already feeds), extent can no
  longer reach step 4 on stage 1c's paths and `over_budget` can say mass alone, as the round-1 fold had it. The
  alternative, feeding the cause, needs `place` to carry it (a field), which is engine code. Either is the
  author's call; the present sentence is the band-aid between them.

**E2. The T2 round permits removing any part, and the loop rewards removal.**
`texts_05.yaml::round.slots_t2.scope`: "Build every part the request names. Add only the parts the object can't do
its job without. You may change the parts list to do that: add, remove or change parts."
- *The gap.* "Remove" has no limit: nothing says to keep a part the object can't do its job without, only not to
  add others. "To do that" is meant to scope the permission, but a small model reads the colon's list as the
  permission itself.
- *The incentive.* `rounds.replaces` keeps a revision that passes M1 with no more step 5 faults, no more list faults
  and no new M2 flag. Deleting the part that carries the faults lowers both counts.
- *Failure.* A table whose four legs overlap the top by 2 cm (step 5 faults on every leg). Under T2 the round, told
  to fix overlaps and allowed to remove parts, drops `legs` and sets the top's `on` to `["floor"]`, a slab at
  z = 0. The list passes, M1 passes, faults fall from 4 to 0, and the revision is kept and scored. A named part
  can't be dropped this way, but every implied part can: the legs of "a table", the sides of "a locker".
- *Fix (unverified).* "Build every part the request names, and keep every part the object can't do its job
  without. You may add a missing part, change a part, or remove one the object doesn't need."

### NIT

**E3. `not_kept` compares with "the object shown", which is the wrong object in a later round.**
`feedback.yaml::rounds.not_kept`. History lines accumulate (`rounds.py`: each outcome becomes a line in every later
round). If round 1's revision is not kept and round 2's is, round 3 shows round 2's object and the line "round 1's
revision was not used: something in it was worse than in the object shown". Round 1's revision was compared with
the original object, not this one, so the line is false, and it tells the model its current object beats round 1's
revision, which nobody measured. Small effect, but this file's purpose is lines that claim no more than the rule.
*Fix (unverified):* "something in it was worse than in the object it would have replaced."

**E4. `failed_m1`'s "the rules above" sits directly under the view.**
`feedback.yaml::rounds.failed_m1`. The rules are in the system message, so "above" is true across the conversation.
But in the round's user message the history comes last, after the list, the object and the view, and the nearest
text "above" is the view's contact and floor lines. A small model may read "the rules above" as those lines and
look for a fault in the current object, which passed M1. *Fix (unverified):* "it broke one of the rules you were
given."

**E5. The T2 round asks for fields the list it shows doesn't carry, and states `count` two ways.**
`texts_05.yaml::round.slots_t2.reply` against `geometry_t2.part_line`.
- The round shows the list as "0: seat (seat), 1 or more primitives, on legs". It has no `source`, so the model
  must invent `source` for every existing part it copies. `source` is recorded, not enforced (brief §4), so only
  the record suffers: a part's label can flip between the list call and the revision.
- The same reply text says "count is how many primitives the part is built from" and, one bullet later, "Each part
  has at least its count of primitives". The list line says "N or more". Exact or minimum: the text says both.
  The checks treat it as a minimum. *Fix (unverified):* "count is the least number of primitives the part is built
  from, 1 to 8", and show the list as `parts-1` JSON in the round (D1's original fix), which removes the
  translation and the missing `source` together.

**E6. Under T2, `plan_rest` speaks of a plan the model never saw.** `sentences_1b.yaml::spec_faults.plan_rest`
(D10's remainder). The T2 geometry call gets "part 2 rests on part 0 in the plan, but none of its primitives shares
part of a face with part 0". Its text has "Parts list, fixed" and "every part it is on"; no "plan", no "rests on".
The part numbers do line up with the numbered list. Likely effect: the model looks for a plan to fix and can't
write one (`r1p` has no `parts` key), then moves primitives at random. *Fix (unverified):* word the sentence for
both callers, e.g. "part {part} rests on part {other} in the parts list ...", and in T2's geometry bullets gloss
`on` as "rests on", as the T2 round already does.

**E7. `out_of_range`'s example uses words B3's text doesn't use.** `sentences_1b.yaml::place_codes.out_of_range`:
"a primitive whose end is not past its start on some axis". In B3 the schema holds every `size_cm` at 1 or more,
so the only way to reach this is a cylinder whose top is not above its bottom, and the text calls those "bottom"
and "top". The sentence is shared by every arm (B0 and B2 write `min_cm`/`max_cm`, where "start" and "end" fit), so
this is the cost of one sentence for all arms. A model will most likely still find the reversed `z_cm`. No fix
needed unless step P shows repeated `out_of_range` (C4's trigger already covers it).

## Checked and sound

- The T2 round's reply and the T2 geometry text agree: both say a part has at least its count of primitives and
  touches every part it is on, and a part on the floor has a primitive standing on the floor. The round's key
  order (format, parts, intent, name, primitives) matches `round-1`.
- The list call, H1 and the T2 round state the name rule, the caps and floor's rule in the same words.
- T2's `checks` matches what the T2 loop feeds after the world: overlaps, no chain to the floor (step 5) and
  `parts_count` (the list check after step 5).
- The weight sentence: "If the object would be too heavy, build it from panels around open space, make its parts
  thinner, or use a lighter material; keep the size the request implies." Conditional, with the remedies in one
  place, and no example contradicts it.
- The goal names faults in the view's own terms and asks for nothing the view can't show.
- No rendered text carries an example noun, a code or a metric.

**Counts:** BLOCKER 0, SHOULD-FIX 2 (E1, E2), NIT 5 (E3 to E7). Statuses: fixed 12 (D1 to D9, A9, C2, C6), deferred 1
(D12), open 2 (D10's T2 half, D11 for want of a home in plan step 4).
