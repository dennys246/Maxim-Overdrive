# Prompt review, lens C: the evidence (stage 1b dev and tuning runs)

Reviewer C, 2026-12-12, read-only, tree at main 43ed88a. **Sources:** `runs/{a3-dev,k01,k02,k03,k04,k04-paired-p02}`, `labels/{k02,k04}`
and the four packs plus `feedback.yaml`. I opened nothing under `_durable/`, no `test*` run, no spend file and no
test score. **Scripts:** `<durable>/specgen1c_prompt_review/c_*.py`. The loader is
`c_load.py` and the geometry helpers are `c_geom.py`; each finding names the script that produced it.

## Read this first

- **Baseline.** C2 reached 0.89 on the test set with the text that gave R 0.30, so the prompt is not R's main limit.
  These runs show where a sentence wastes retries, misdirects, or gets copied.
- **What "kept" means.** It means the next attempt carries the same fault code, not necessarily the same instance.
  Attempts within one sample are one conversation, so they are not independent.
- **Nothing was varied.** Feedback sentences were frozen, so no sentence has a counterfactual. The one partial
  exception is A3's bare code against 1b's sentence, and that pair also differs in system text.
- **Pooling.** Unless I name a run, the counts pool k01 to k04 and k04-paired-p02 across B arms ("B"), with a3-dev
  reported apart ("A3").

## Q1: what the next attempt does after each fed-back fault (`c_transitions.py`)

"pass" means the next attempt passes the loop. "traded" means the next attempt has a different fault.

| Model | Fault fed | n | pass | kept | traded (main next fault) |
|---|---|---|---|---|---|
| R | parts_overlap | 70 | 21 | 36 | 13 (plan_rest 8, disconnected 6) |
| R | plan_rest:part | 55 | 6 | 38 | 11 (over_budget 7, overlap 6) |
| R | over_budget | 46 | 16 | 18 | 12 (overlap) |
| R | out_of_range | 22 | 1 | 12 | 9 |
| R A3 | over_budget | 74 | 40 | 33 | 1 |
| S | out_of_range | 314 | 25 | 236 | 53 |
| S A3 | out_of_range | 227 | 16 | 209 | 2 |
| S | plan_rest:part | 150 | 7 | 101 | 42 (overlap 44) |
| S | over_budget | 122 | 38 | 57 | 27 |
| S | plan_ref:primitive_unknown | 104 | 4 | 79 | 21 |
| S | plan_ref:no_primitive | 72 | 6 | 39 | 27 |
| S | plan_ref:self_rest | 49 | 1 | 18 | 30 |
| S | plan_rest:floor | 25 | 1 | 11 | 13 |

Codes with fewer cases (`parts_disconnected`, `reach`, `rests_on_unknown`, `duplicate_name`) are too few to read.

**Verbatim repeats** (`c_repeat.py`): the next reply is byte-identical to the one the feedback answered.
- S: `out_of_range` 107/541 (A3 and B), `plan_ref:primitive_unknown` 40/104, `plan_rest:part` 24/150.
- R: rare. `out_of_range` 8/40, `plan_rest:part` 6/55, `parts_overlap` 0/67.

**Step 5 feedback on an attempt that already passed M1** (`c_regress.py`), B2 and B3:
- R: the next attempt passes 22/73, still has step 5 faults 40/73, and loses M1 11/73 (8 of them to `plan_rest`).
- S: loses M1 24/59.

The scorer keeps the last M1 pass, so this costs calls, not scores.

## Findings

### C1. SHOULD-FIX: `plan_rest:part` says "touches", but half of R's cases do touch, at an edge

- **Text:** `feedback.yaml` `spec_faults.plan_rest.part`: "part {part} is planned to rest on part {other}, but none
  of its primitives touches part {other}." The pack's H1 text says "shares a face" (pack 2 and 4, `deltas.H1.reply`).
- **Counts** (`c_rest.py`, `c_rest2.py`, `c_rest3.py`, R B1 to B3, all r1 attempts):
  - In 36 of R's 73 `plan_rest:part` faults, the two parts' boxes meet at an edge or corner: 31 box edges, 3 edges with
    a cylinder, 2 corners. Step 3's contact rule doesn't count these as touching. The other 37 have a real gap (1–2 cm 4,
    3–10 cm 17, over 10 cm 16).
  - The next attempt repeats the same (part, other) fault in 15/27 edge cases and 18/28 gap cases. That split doesn't
    separate the two groups, so I can't say the word "touches" is the cause.
  - S's faults are mostly real gaps: 132/200 over 10 cm, where the geometry ignores the plan.
- **Failure scenario:** R builds a rail whose end meets a post along an edge and is told it "doesn't touch". In
  ordinary language it does. The model keeps the geometry, rewrites the plan or moves the rail into an overlap, which
  the overlap counts in Q1 show it does 6 times. Stage 1c keeps step 3 judging `on` as `rests_on`. In 1c's baseline
  (B3), `plan_rest` is R's second fault: 12 attempts in k02, 9 in k04.
- **Fix (unverified):** say what counts: "…none of its primitives shares a face with part {other}; meeting along an
  edge or at a corner is not contact."

### C2. SHOULD-FIX: overlaps are joinery, and the prompt states the rule but not the convention

- **Text:** common text: "Primitives may touch, but never overlap: two primitives may share a face, never any
  volume." H3's box slot covers only stacking in z ("its at_cm z is the lower box's at_cm z plus its size_cm dz").
  Feedback `rule_faults.parts_overlap`.
- **Counts** (`c_overlap.py`, `c_overlap2.py`, B arms):
  - Overlap is R's dominant fault in B3: 22 attempts in k02 and 26 in k04 have one.
  - R's 579 overlapping pairs:

    | Shape of the overlap | Pairs |
    |---|---|
    | Corner joint (each box runs full length into the corner) | 235 |
    | One box inside the other (a pane inside a frame, a handle inside a door) | 163 |
    | One box's end buried in the other | 117 |
    | A cylinder involved | 52 |
    | Partial | 12 |

  - Depth of the overlap: 2–5 cm in 373 pairs, 1 cm in 164, over 5 cm in 42.
  - S's pattern is similar: 108 corner joints, 196 one inside the other, 139 buried ends.
  - After overlap feedback, R's next attempt passes 21/70. When it changes geometry, it trades the overlap for a gap
    (`plan_rest`) 8 times.
- **What I could not show** (`c_overlap3.py`): 326 of R's 579 pairs lie within one part, and the sentence says "parts
  may touch". I expected that wording to mislead on same-part cases, but those messages are fixed more often, not less:
  pass 9/17, against 11/36 for different-part messages, which stay at the same or more overlaps 18/36.
- **Failure scenario:** R runs every board to the corner and sets glass inside the frame; each corner is a 2–5 cm
  overlap, listed by number (up to 28 in a message; 40 of 129 carry 5 or more). R shortens some and opens gaps.
- **Fix (unverified):** one sentence giving the convention: "Where two boards meet at a corner, one ends at the
  other's face. A pane or door sits beside its frame, never inside it." The locker example already does this, implicitly.

### C3. SHOULD-FIX: `over_budget` is always mass, the sentence doesn't say so, and the model scales the object down

- **Text:** `place_codes.over_budget`: "the object is over a limit: more than 500 kg, wider, deeper or taller than
  300 cm, or more than 32 primitives." The common text's last line: "…make the closest object that fits, scaled down
  only as far as the limits require."
- **Counts** (`c_budget.py`, `c_budget2.py`, `c_shrink.py`, `c_echo.py`):
  - The cause is mass in 196 of 197 B cases and 139 of 139 A3 cases. Size and primitive count almost never trigger it.
  - The mass is in solid blocks. In the median over-budget object, 98% of the mass sits in primitives at least 10 cm
    thick on every axis (n = 335). Examples: a wardrobe as one solid 100 × 40 × 200 cm wood block, a stair from solid
    100 × 40 × 20 cm steel steps.
  - The next attempt's bounding-box volume has median ratio 0.36, and 244/300 retries shrink it by more than 30%.
    Thickness also falls (median ratio of the smallest dimension 0.8).
  - R's retry intents say "smaller" or "scaled" in 103/120 retries after `over_budget`.
  - About a quarter of R's first attempts weigh over 500 kg: 21/80 in k02 and 16/80 in k04.
- **What the labels show:** among labelled samples, 10/18 that had an `over_budget` before their scored attempt are
  yes, against 30/54 without one. That is no measurable harm, and the counts are too small to show any.
- **Failure scenario:** a solid wardrobe weighs 1,133 kg. Told only "over a limit", R obeys the scale-down clause and
  returns a smaller solid wardrobe, not a hollow one of panels: it passes at the wrong size, or misses again (18/46).
- **Fix (unverified):** name the limit and the amount ("weighs {mass} kg; the limit is 500 kg"). Whether an
  engine-computed mass may fill a slot is a feedback-rule question for the owner. Separately, say that objects such as
  cabinets and booths are built of panels, not solid blocks.

### C4. SHOULD-FIX (min/max arms only): `out_of_range` names no primitive, so S repeats itself

- **Text:** `place_codes.out_of_range`: "a value is outside its range, such as a box whose max_cm isn't above its
  min_cm on every axis…".
- **Counts** (`c_oor.py`, `c_oor2.py`):
  - Every place-level `out_of_range` in these runs is a flat or inverted box: R 47/47, S 686/686.
  - The sentence's example works. Compared with A3's bare code ("The world refused that object: out_of_range."),
    S's next attempt shrinks the object by more than 30% in 44/314 cases (100/227 under A3) and says
    "smaller", "scaled" or "within" in 28/314 (178/227 under A3). A3 also differs in system text, so this comparison
    is indicative only.
  - What's left is that the model can't find the box. Verbatim repeats rose to 91/314 (16/227 under A3), and S kept
    the fault in 236/314.
- **Failure scenario:** S writes one board as a plane, can't tell which of its boxes is meant, and resends the same
  reply (29% of these retries).
- **Stage 1c:** this doesn't reach 1c's baseline path. B3's grammar makes every size at least 1, and R's B3 had one
  such fault in k04.
- **Fix (unverified):** fill in the primitive index, as `reach` already does.

### C5. SHOULD-FIX: plan-first replies put four legs on box-like objects, and 1c's list keeps the cue

- **Text:** the `leg` entry in the function list (the H1 delta, the r1 schema and 1c's `formats.yaml`). The footstool
  and aquarium examples, whose r1 plans hold a "legs" part.
- **Counts** (`c_copy.py`, `c_copy2.py`, `c_copy3.py`, first attempts). The box-like prompts are a doghouse, hope
  chest, planter, fridge, cabinet, kitchen counter, filing cabinet, shop counter, crate, wardrobe and ticket booth.
  - Four corner legs appear on these prompts in 3/42 r0 replies (A3, B0) and 18/60 r1 replies (B1 to B3).
  - 30/60 of those r1 plans list a part whose function is `leg`.
  - On k04's slice, R's doghouse has legs in B1, B2 and B3 and none in B0. The owner labelled one of these (k04, R
    B1): "Added in legs like a table".
  - Exact-number copying is rare. The stool seat 40 × 40 × 4 appears in R 1/310 and S 2/550 first attempts, and a
    40 × 40 footprint in R 9/310 and S 26/550 (finding C8).
- **Caveat:** the prompts are not balanced across arms. A3 covers every prompt, the B arms their slices. n = 102 in
  all, and only one label bears on it.
- **Failure scenario:** 1c's list call asks for parts with a `function` drawn from a list that has `leg` third, plus
  `source: implied`. "A wooden doghouse" gets `{"name": "legs", "count": 4, "source": "implied"}`, and the
  geometry call is then held to build four legs by `parts_count`. The check enforces the mistake.
- **Fix (unverified):** if the 1c list call has examples, include one box-like object whose plan has no legs.

### C6. SHOULD-FIX: pack 4's example list gets pasted by S

- **Text:** pack 4's common text: "Include every part the object's use needs, as the request implies: a way in, wheels
  to roll on, a handle to grip." Pack 4 is 1c's baseline pack.
- **Counts** (`c_implied2.py`). On k04's slice, S with pack 4 against S with pack 2 (the only paired comparison):
  - Handles the prompt never names: 9/80 first attempts, against 0/80. They show up on a sign, a doghouse door, a
    glass lantern and a lounge chair.
  - Wheels: 1/80 against 0/80.
  - R under pack 4: 0/80. Loop outcomes on the pair didn't move: S passes 23 against 26, M1 38 against 36
    (`c_packs.py`). That is noise at n = 80.
- **Failure scenario:** stage 1c's final test includes S-class local models. An "implied" clause written as a list of
  examples is read as a list of parts to add. This matches the owner's direction: an instruction should say what it
  wants, not illustrate it with parts the model will copy.
- **Fix (unverified):** "Include the parts the object needs to do what it is for", with no list.

### C7. SHOULD-FIX (evidence quality): pack 3 was dropped on a comparison across different prompts

- **What happened:** pack 4's header attributes the fall from 25/80 to 12/80 C1 candidates, and inverted boxes rising
  from 36 to 70, to pack 3. But k02 ran slice 2 and k03 ran slice 3, and the two slices share 2 of 20 prompts
  (`c_slices.py`). Only pack 4 got a paired run on the same prompts (k04-paired-p02).
- **Consequence:** two of pack 3's clauses were never tested, and both concern 1c's list:
  - "List each part once, one way or the other…" (group-and-member plans);
  - the thickness clause.

  Under pack 3, my rough detector finds group-and-member plans in 10/212 S attempts, against 1/200 in k02 and 9/225
  in k04-paired. That is too small, and too confounded, to say anything.
- **Failure scenario:** 1c avoids pack 3's wording as "known to hurt" when the data can't show it.

### C8. NIT: copying of the examples' numbers is rare

`c_copy.py` and `c_board.py`, first attempts:
- 80 × 40 footprint: R 2/310, S 18/550.
- 3 × 3 × 70 leg: S 2/550.
- 4 × 4 × 30 leg: S 4/550.
- A 1 cm wood, concrete or drywall box: R 11/310, S 48/550.
- Pack 2's worked board, y 40–45: R 8/254 under packs 2 and 4, none under pack 1. Small.

What gets copied is layout (C5) and lists of examples (C6), not numbers.

### C9. NIT: part numbering is S's problem; 1c moves the numbering out of the reply

- **Counts** (`c_primunk.py`): `plan_ref:primitive_unknown` is S-only, 140 attempts. In 74 of them the highest part
  number is exactly one past the plan; 66 go further. R has none.
- **Stage 1c:** under 1c, `r1p` primitives number parts from a list the model wrote in a separate call. R has never
  faced that, and the runs can't predict how it will do.
- **Fix (unverified):** show the list with its index numbers written out.

### C10. NIT: parts named "floor"

`c_floorname.py`: R 6/302 and S 25/1071 r1 attempts name a part `floor`. Stage 1c refuses that name (`floor_name`),
so each one costs a list retry. The cost is small.

### C11. NIT: 1c's round lines name no fault

- Feedback that doesn't locate the fault is repeated verbatim: S, 29% after the `out_of_range` sentence (C4).
- R rarely repeats: 0/67 after overlap feedback.
- 1c's rounds carry the view, which does locate faults. For R the data predicts no backfire. For S it can't say.

## Q2 to Q6, briefly

- **Q2, copying:** see C5, C6 and C8.
- **Q3, recurring failures:** see C2, C3 and C4.
  - The only clean pack comparison is pack 2 against pack 4 on k04's slice for S, and their box text is identical.
    Flat boxes: 63 against 70 attempts. Inverted: 37 against 36. Over-budget attempts: 32 against 41, with median
    first-attempt mass 168 against 260 kg (`c_packs.py`). The rise in mass under pack 4 fits "include every part",
    but n = 80 can't separate it from noise.
  - Disconnection is too rare to trace (R fed it 6 times).
- **Q4, granularity:** R's plans are coarse (`c_rest.py`, `c_gran.py`).
  - Of R's 166 M1-passing r1 attempts, 137 have 2–4 parts, and 334 of R's 512 parts are one primitive.
  - Where R has legs, it groups them: one "legs" part with 4 primitives in 34 of 55 plans that have legs, copying the
    footstool.
  - S splits more: 117 plans with 2 or more leg parts, 38 of them pairing a "legs" group with its members.
  - No plan reached 1c's caps (8 primitives in a part, 12 parts). `count` per part fits R's habit.
  - `plan_rest` faults: in 45 of R's 73 the target is below the part, in 20 beside it, in 8 above it.
- **Q5, echoes** (`c_echo.py`, `c_shrink.py`):
  - First attempts rarely echo instruction text: "scaled" or "smaller" in R 8/310, S 1/550.
  - Retries do, driven by the scale-down clause. Retry intents carry "smaller" or "scaled" in R 124/296 and S
    353/1210, mostly after `over_budget` (C3) or A3's bare `out_of_range` (C4).
  - After plan, overlap or disconnection faults R shrinks by over 30% in only 9/133 retries: no misplaced obedience.
- **Q6, labels** (`c_labels.py`): 72 labels; 32 not-yes.

  | Note or tag | Items |
  |---|---|
  | Missing part (an opening twice, an entrance, wheels, legs twice, a truss's cross bars) | 7 |
  | Shape or proportion (door too thick, sign is a box, square manhole, seat small, cage is a box, sawhorse like a table) | about 8 |
  | Placement (`floating` three times, handle orientation) | about 4 |
  | Beyond the prompt (doghouse legs, well top) | 2 |
  | No note | 11 |

  - Under pack 4's B arms in k04, missing-part notes still appear 3 times (sauna bench legs twice, truss bars), so the
    "include every part" clause shows no visible effect.
  - The labels point at what the model knows about objects, not at a sentence, which fits C2 reaching 0.89 on the same
    text. They are too few to attribute to any prompt wording.

## Count

0 BLOCKER, 7 SHOULD-FIX (C1 to C7), 4 NIT (C8 to C11). None reaches BLOCKER. The strongest effects run through the
retry loop:
- the overlap and `plan_rest` sentences, which send R back without a convention to follow;
- the `over_budget` sentence together with the scale-down clause;
- the example lists that get copied (the legs layout, pack 4's handles and wheels).

No sentence is clearly followed by a worse fault; the worst trades are overlap into `plan_rest` (R 8/70) and the
reverse (S 44/150).
