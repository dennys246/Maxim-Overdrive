# Stage 1c prompt review, delta round 1: the text as sent (read-only, 2026-12-12, tree 0306ccf)

**Method.** I rendered every message with the branch's own code, not by reconstruction:
`specgen1b.pack.read_pack(PACK_5, load_instrument())`, `pack.messages` for B0 and B3,
`texts.list_messages`, `texts.geometry_messages` (T2, B3), `texts.round_instructions` (t2 false and true, every
B arm) and `view.render('view-1', ...)` on a five-part bookcase built with `parts.insert` and a stage 1c test list.
The worktree was being mutated while I worked: `sentences_1b.yaml` (`over_budget` read "the object is too big") and
later `view.py` held uncommitted edits, presumably another reviewer's guard plants. So I re-rendered from a
`git archive HEAD` export and compared: every rendered message is byte-identical to HEAD's. Sentences are quoted
from `git show HEAD:`. I did not read the sealed prompts, the test runs or the test scores. Every proposed fix is
**unverified**.

**Lengths (system text, words / characters).** Pack 4's B0 was 318 words and its B3 541 (lens A).

| Call | B0 | B3 |
|---|---|---|
| Step P geometry | 383 / 2,089 | 607 / 3,342 |
| T2 geometry | | 513 / 2,799 |
| Round, no T2 | 436 / 2,412 | 609 / 3,376 |
| Round, T2 | | 535 / 2,952 |
| List call | 231 / 1,228 (one text) | |

Pack 5 adds 65 words to B0 (+20%) and 66 to B3 (+12%). Almost all of it is the touch definition, the corner and
pane convention, and the weight table. Each of those carries a rule except one sentence (D4). The round's system text
is as long as the geometry call's, and the object and view come on top of it. The view for a 180 cm bookcase is 51
lines, 19 of them front-grid rows. No length finding on its own.

## Fold statuses (read from the tree)

| Finding | Status | Reason |
|---|---|---|
| A1 | fixed | The scale-down clause is gone. Mass is named as the limit, with "thinner or hollow, or a lighter material; keep the size". The new sentence beside it is D4. |
| A3 | fixed | `$scope` and the list call say "every part the request names" plus only what the object "can't do its job without", with no example nouns (grep: only the function list says handle or drawer). The round loosens this again: D2. |
| A5 | fixed | Weights per 1,000 cm³. The worked figure checks: 5,000 cm³ × 7.85 / 1,000 = 39.25 kg. |
| A6 | fixed | "Touch" is defined once (part of a face; an edge or corner is not), and H1's `rests_on`, T2's `on` and the list call's `on` are glossed with it. The view's "contact" stays as a fifth word, but its edge line says "which is not contact", so it reads consistently. |
| A7 | fixed | "the lower box's size_cm dz", plus the side-by-side clause. |
| A8 | fixed; remainder deferred | The wrong "parts may touch" reason and its repetition are gone (HEAD line 46). Still no depth or axis in the geometry loop. Deferred, trigger: step P's retry analysis shows `parts_overlap` turns clearing at or below k04's 10 of 21. |
| A9 | open | The pattern is now stated in the list call and in H1. But T2's round writes a new list under `slots_t2.reply`, which replaces H1's and states no name rule (D1). |
| A12 | fixed | No "M1"; a goal sentence exists. A residual overclaim in `not_kept` is D5. |
| N1 | fixed | The refusal list is cut, and the extent is stated once. |
| N2 | fixed | "The floor is z = 0, the object's lowest level" in the pack. `plan_rest.floor` and `parts_disconnected` say "lowest level, which is the floor" or "lowest level". This agrees with `solids` (the lowest z) because the text also puts the lowest corner at the origin. |
| N3 | fixed | B3 renders scope, then reply, then checks. |
| N6 | fixed | The legend: "A part thinner than a cell still fills it; the extents give true sizes." |
| N8 | fixed | "how many primitives ... the part will be built from, 1 to 8. Several alike pieces can be one part with that count." |
| S-3 | fixed; token alignment deferred | The legend and the row labels render as stated (bookcase above). Token alignment is deferred, trigger: step 2's harness loads the pinned tokenizer. Columns still carry no x label (D9). |
| S-4 | fixed | Extents read "(x, y, z) low corner to high corner" in cm. |
| S-5 | fixed | As A12, and see D5. |
| N-2 | fixed | As N2. |
| N-3 | deferred | Each title names its axis ("Front (from -y; x right, z up)"). I accept the trigger: a round reply that "corrects" orientation in step 4's dry run. |
| C2 | fixed | The corner convention is in the common text, and the locker and aquarium examples follow it (each side panel runs full depth, and the back, bottom, top and door end at its faces). The pane and door sentence, which C2 itself proposed, is ambiguous as written: D3. |
| C3 | fixed | `over_budget` says mass, and the scale-down clause is gone. The amount is still not given (an owner question, unchanged). |
| C6 | fixed | No nouns in the pack or the list call. The round's "needs" reopens the door: D2. |

## New findings

### SHOULD-FIX

**D1. T2's round asks for a new parts list but carries none of the list's rules.**
`texts_05.yaml::round.slots_t2.reply`: "\"parts\" is the whole parts list, as the list shown gives it, changed
where a part must be added, removed or changed."
- *Missing:* the rendered T2 round text (535 words) never defines `source`, `count`, `function` or `on`. It doesn't
  list the functions, because H1's slot is replaced. It also never says "at most 12 parts", "floor goes alone", "no
  part is named floor" or the name pattern. The only budget it states is the common text's 32 primitives.
- *"As the list shown gives it" can't be followed:* the list a round shows is `texts.numbered` ("0: seat (seat), 1
  or more primitives, on legs"). It has no `source`, writes the count as "N or more", and writes `on floor` without
  quotes. The model has to invent `source` and translate the rest.
- *Why it matters:* O165 holds the revised list to the list call's refusals first, and a refused list is not kept.
  The round is the only call allowed to add a part.
- *Failure:* R adds the missing drawer as the 13th part, or writes `"on": ["floor", "base"]`, or names a part
  `underside_panel` (9 letters before the `_`), which the grammar silently cuts, as it did `underssb` in k04. The list is refused, the round is
  spent, and the history line ("its parts list was refused") says nothing it can act on. That is the A9 and A11
  failure mode moved into the call that matters most for missing parts.
- *Fix (unverified):* put the list call's key definitions and its two caps into `slots_t2.reply`, and show the list
  in the round as `parts-1` JSON, not numbered lines.

**D2. The round widens the scope the fold just narrowed.**
- `texts_05.yaml::round.slots.scope`: "Build every part the request needs."
- `slots_t2.scope`: "Build every part the request needs; you may add, remove or change parts in the list."
- `round.goal`: "If a part the request needs is missing ...".
- *The conflict:* the geometry call and the list call say "names", plus only what the object "can't do its job
  without". "Needs" is the old implied-parts wording that A3 and C6 measured as a leak (9 of 80 unrequested handles
  on S). The round is a revision prompt that asks the model to look for missing parts, so a loose criterion is
  over-obeyed most there.
- *Failure:* "a steel manhole cover in its frame" passes M1. The round, asked whether a part the cover "needs" is
  missing, adds a handle, now with permission to add a part under T2. The revision passes, has no more faults, and is
  kept. The label goes `beyond_prompt`.
- *Fix (unverified):* use the pack's own scope sentence in all three places, word for word.

**D3. "A pane or a door sits beside its frame, never inside it" can be read against the examples.**
`pack_05.yaml::instructions.common`.
- *Where the examples put it:* the locker's door is at x 1 to 39, between the two side panels, flush in the opening.
  That is inside the frame's opening, in the plain sense of "inside".
- *What the sentence is aimed at:* C2's evidence (163 "one box inside the other" pairs) is about shared volume. The
  sentence says "inside", not "sharing volume".
- *How it gets read:* "beside" invites a horizontal reading.
- *Failure:* for "a window with a wooden frame", a literal model sets the pane against the frame's front face,
  covering it, instead of filling the opening. It passes every check, and the object looks like a slab, not a
  window. Alternatively it puts a door next to a booth rather than in its wall.
- *Fix (unverified):* "A pane or a door fills its frame's opening, touching the frame's inner faces, and never shares
  volume with it."

**D4. "Build an enclosed object from panels around open space, never as a solid block" is an unconditional rule
that no check enforces and the examples contradict.** `pack_05.yaml::instructions.common`.
- *Unconditional:* it sits apart from the conditional sentence after it ("If the object would be too heavy..."),
  which already carries the remedy. "Enclosed object" is undefined, and "never" is absolute.
- *Contradicted:* the birdbath's pedestal and basin, and the footstool's seat, are solid blocks.
- *Over-obeyed:* a small model hollows things that are solid by nature: a concrete base, a step, a bollard, a counter
  top. Each panel shell has more primitives, more corner joints (the source of 235 of R's 579 overlapping pairs, C2),
  and more 1 cm sheets (A14's voxel loss).
- *Failure:* "a wooden sign on a concrete base" (180 kg solid, well under the limit) comes back with a five-panel
  hollow base and two corner overlaps.
- *Fix (unverified):* fold it into the weight sentence: "If a large object such as a cabinet or a booth would be too
  heavy, build it from panels around open space, with thinner parts or a lighter material; keep its size."

**D5. The round's goal leaves out overlaps within a part, half of what the view lists.**
`texts_05.yaml::round.goal`: "...overlapping another, or not reaching the floor..."
- *What the view lists:* "part 0: primitives 0 and 1 overlap by 5 cm" for overlaps inside one part. Step 5 counts
  them, and they decide replacement. C2 found 326 of R's 579 overlapping pairs within one part, mostly corner joints
  of a frame part.
- *The gap:* "overlapping another" names only part against part.
- *Failure:* a frame whose four bars meet with 3 cm corner overlaps, its parts otherwise right. The model reads
  every listed fault as not its concern and replies `done-1`, so the round fixes nothing it could have fixed.
- *Fix (unverified):* "...two primitives overlapping, or a primitive not reaching the floor...", in the view's own
  terms.

### NIT

**D6. Two history lines claim more than the rule that writes them.** `feedback.yaml::rounds`.
- *`not_kept`:* "it had more faults than the object shown". `rounds.replaces` rejects a trade (one fewer step 5
  fault, one more list fault: the same total) and any new M2 flag, which the model has never heard of. Both are
  "not used" without "more faults".
- *`failed_m1`:* "it broke a rule of the reply format or the world". The commonest M1 failure of an r1 revision is a
  step 3 plan fault (`plan_rest`), which the model knows as "a part touches everything it rests on", neither format
  nor world.
- *Failure:* the model reads "format" as a JSON problem.
- *Fix (unverified):* "it added a fault the object shown doesn't have, or traded one fault for another" and "it broke
  one of the rules above".

**D7. Under T2, H2's text says "two faults" and the loop feeds more.** `pack_05.yaml::deltas.H2.checks` in the T2
geometry call: "it is also checked for two faults".
- *What the loop feeds:* the T2 geometry loop also feeds `parts_count` ("needs at least {count} primitives and has
  {built}") and `plan_rest` from the inserted plan.
- *What was cut:* pack 4's H1 had "A fault in the plan is reported by part number", and pack 5 cut it. Nothing in the
  T2 text says those faults exist.
- *Failure:* small, since each sentence is self-explanatory. But the text is false under T2.

**D8. `texts_05.yaml::geometry_t2.slots.scope` is ambiguous.** "The list is fixed: build each part on it." In a
prompt where "on" is the part-to-part relation, "build each part on it" can read as "on top of it". *Fix
(unverified):* "build every part in it".

**D9. The name rule's wording is elliptical.** `list_call.system` and `H1.reply`: "a short name of at most 8
lowercase letters or digits, then up to two more of at most 7, joined by _". "Two more" of what? Letters can be
read. *Fix (unverified):* "one to three words joined by _: the first at most 8 lowercase letters or digits, each
other at most 7".

**D10. `sentences_1b.yaml::plan_rest.part` speaks of a plan in the wrong vocabulary for both callers.** "part
{part} is on part {other} in the plan". Under B3 without T2 the model wrote `rests_on` with numbers. Under T2 it wrote
no plan: it was given a list whose `on` uses names. The fault still names parts by number only (A10's owner
remainder).

**D11. The grids' columns carry no coordinate.** The legend gives row heights. Nothing says that columns start at the
object's low corner (x or y = 0) and step 10 cm, so a model locating a part across a 19-column grid counts
characters. The extents cover the case; this is a reading aid only.

**D12. The weight remedy steers toward 1 cm sheets.** "Make its parts thinner", with the worked 1 cm steel sheet, does
that, and the world loses 36–78% of such primitives at 0.1 m (brief §1, line 17). Stage 1c scores specs, not voxels,
and thin parts in the world are out of scope (S1), so this is deliberate. It is worth one line in the step P record,
so that a pack 5 win isn't later read as a win in the world.

## Checked and sound

- The B0 and B3 texts no longer contradict their grammars. T2's geometry reply matches `r1p` (no `parts`, format
  "r1p"), and T2's round reply names `round-1`'s keys in the derived schema's order (format, parts, intent, name,
  primitives).
- The four list examples agree with the system text: names within the pattern, `floor` alone, and counts that are the
  examples' built primitives (held by `texts._list_example`). The examples' corner joints follow the new corner
  sentence.
- `over_budget` (HEAD) is mass alone, `out_of_range` has no form-specific key, `parts_overlap` states one pair's
  fact, and `parts_disconnected` says primitives.
- The rendered view's contact lines are clear: "touch; overlap by 2 cm" for a corner-jointed shelf part, "meet only
  at an edge or corner, which is not contact" for a top sitting on the sides' edges, and "Not reaching the floor:
  none". The legend reads correctly against the grid.
- The round goal can be acted on from the view for overlaps, floating primitives, extents and listed-versus-built
  counts. For "missing", it can only compare against the request, which is the intent.

**Counts:** BLOCKER 0, SHOULD-FIX 5 (D1 to D5), NIT 7 (D6 to D12).
