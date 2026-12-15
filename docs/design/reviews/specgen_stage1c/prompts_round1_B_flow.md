# Stage 1c prompt review, lens B: the flow (list call, geometry call, rounds)

Tree at 43ed88a, read-only. Pack 5 is unwritten; I judged the flow the brief (§3 to §6), the plan and the step 1
code define. Scripts and views: this directory's `render_b.py`, `render_c.py`, `render_d.py` and `views/`.

**What I rendered.** I rendered `view-1` for:
- the four pack 4 examples in `r1_h3` form;
- the scored M1 pass of all 18 R/B3 samples in `specgen1b/runs/k04/p04-tuning-k04-R-B3.jsonl` (tuning, not test);
- three hand-built T2 objects through `parts.insert` → `check_attempt(B3)` → `view.render`: a cabinet with a
  3 × 2 × 12 cm handle, the same cabinet with 1 of 4 listed legs built, and a stool with one floating leg.

**Token numbers.** B3's first-attempt prompt is 6,389 characters and 2,025 to 2,029 `prompt_tokens`, about 3.15
characters per token. Views run from 490 to 1,729 characters; the grids alone run up to 1,139 characters (b39).

## BLOCKER

**B-1. The view says a floating primitive is grounded, though the replacement rule counts it as a fault.**
- **Location:** `view.py::chains` and `view.py::_adjacent`, which work at part level; brief §5 item 2.
- **What I ran:** `render_d.py`. The stool has four leg primitives in one part, and the fourth floats from z 5 to 25
  touching nothing. `check_attempt` passes M1 with `parts_disconnected (primitive 4, part 1)`.
- **What the view prints:** `part 1: 1 -> floor`. The contacts line is `parts 0 and 1: touch`. The front and side
  grids are identical to a sound stool, because 5 cm doesn't show at 10 cm.
- **Failure scenario:** under B3 the scored attempt is often the last M1 pass that still carries step 5 faults
  (g17 in k04 has 9). The round shows a view that says every part reaches the floor. The model answers `done`, or
  edits something else, and the fault the rule counts stays. Worse, a revision that brings in such a fault is
  invisible to the model. The view claims more than it computes.
- **Fix (unverified):** chain each primitive, not each part. Or add a line per disconnected primitive, e.g.
  "primitive 4 (part 1 legs): touches nothing that reaches the floor", read from `solids.judge(...).disconnected`,
  the same source step 5 uses.

**B-2. Pack 5 as the plan describes it would give the geometry call instructions its grammar forbids.**
- **Location:** `stage1c_plan.md` §1 step 3 ("pack 4's text, plus the list call's instructions"), and
  `pack_04.yaml::instructions` (`deltas.H1.reply`, and `common`'s last paragraph).
- **What B3's system text says now:**
  - "Plan the parts before any geometry. Reply with {"format": "r1", ... "parts": [...] ...}"
  - "every part has at least one" primitive
  - "Include every part the object's use needs ...: a way in, wheels to roll on, a handle to grip."
- **Why that breaks under T2:**
  - The geometry call decodes under `r1p`, which has no `parts` and `format` "r1p".
  - It can't add a part: every `part` index must be the list's.
  - If the text is carried over, the instructions contradict the grammar on every call. A missing part the list
    forgot can only be crammed into some other part's index, or silently left out.
- **Must:** pack 5's geometry text replaces H1's reply slot wholesale, and drops or rewrites the "include every part"
  sentence (it belongs in the list call). Only then can the T2 comparison be read as "list vs no list", not "list
  plus contradictory text".

## SHOULD-FIX

**S-1. Two of the view's sections are constant on every object a round sees.**
- **Location:** `view.py::coverage` and `view.py::chains`; brief §5 items 1 and 2.
- **Why they are constant:**
  - The loop runs only on M1 passes.
  - Step 3 (`plan.py::_no_primitive`, `plan_rest`) fails M1 unless every part has a primitive and touches what it
    is planned on. `check.py::check_attempt` returns before the verdict on a plan fault.
  - Under T2, the list's `no_chain` guarantees a grounded graph.
- **Result:** every coverage line says `present`, and every part chains to the floor, in every round message. In
  the k04 views these lines are 30 to 50% of the non-grid text. They take attention from the parts of the view that
  change (overlaps, gaps, sizes, grids). That goes against the owner's direction that rounds stay on the dynamic
  view.
- **The one fact that varies is buried.** A short count shows as `part 3 legs (leg): primitives 3; listed 4;
  present` (`render_c.py`, cabinet_short). The model has to count indices to see a shortfall, and "present" reads
  as fine. `parts_count` is a fault the replacement rule counts.
- **Fix (unverified):** write "built 1 of 4 listed", and drop "present". Replace part chains with B-1's
  per-primitive line.

**S-2. The plan's `on` and the view's chain disagree on sound objects.**
- **Location:** `view.py::chains` (plan §3 item 11: "It is not the list's `on`").
- **Examples:**
  - Pack 4's locker plans `door` on `bottom` (3); the view prints `part 5: 5 -> 0 -> floor` (the lowest-index tie).
  - k04 f28 plans `bottom_rails` on 0, 1 and 2; the view prints `4 -> floor`.
- **Failure scenario:** the round holds the list (door on bottom) and a view that routes the door through the left
  side. A model told to "fix what's wrong" reconciles the two by moving the door. That may break `plan_rest`, so
  the revision fails M1: a wasted call and a "failed M1" history line.
- **Fix (unverified):** state the list's relations as the view's support fact ("door on bottom: touches"). The
  geometric chain is either dropped or reported only where it breaks (B-1).

**S-3. The grid has no legend in the text the model reads.**
- **Location:** `grids.py::views` (header "Views (each character is 10 cm):" only).
- **What is missing:**
  - that a character is a part's index;
  - that "." is empty;
  - that `a` to `f` are parts 10 to 15, while coverage writes "part 10";
  - where the origin is;
  - row coordinates. Rows print top first, so row k of the front view is z = (H/10 − 1 − k)·10 cm, and the model has
    to invert that by counting.
- **Tokenization (unverified):** I couldn't load Qwen3.5's tokenizer. If it keeps Qwen2's pre-tokenizer, digits are
  single tokens, but runs of "." and of letters merge into multi-character tokens. Then columns in rows like
  `0......1.......2` or ones with `a` to `f` aren't token-aligned, and column counting gets harder.
- **Fix (unverified):** a legend line in the view, and a z label (cm) at the start of each front and side row. Use
  a glyph for empty that doesn't merge, or test merging on the pinned build's tokenizer before freezing `view-1`.

**S-4. At 10 cm, thin and small things are drawn at the wrong scale, and the view gives no positions.**
- **Location:** `grids.py` (`CELL_UM`), `view.py::sizes`.
- **Thin and small parts:**
  - The locker's 1 cm side walls take 2 of 4 columns: `0551` front, `0441` top.
  - The 3 cm handle shows as a 10 × 20 cm block (`render_c.py`).
  - The footstool and birdbath grids are 4 × 4 and 6 × 6. They say nothing the sizes don't.
  - A 5 cm float is invisible (B-1).
- **Positions:** "Sizes" gives extents with no positions, and a multi-primitive part's size is the union box
  (`legs: 60 x 37 x 10`, `chords: 196 x 2 x 200`). That reads like one box's `size_cm`. So the model has no number
  that connects a view fact to an `at_cm`.
- **Failure scenario:** the model "thins" walls that are already 1 cm, or copies a union size into a primitive.
- **Fix (unverified):** give each part's extent as from (x, y, z) to (x, y, z) in cm, which matches `at_cm` arithmetic.
  Call it "extent", not "size".

**S-5. The history lines use jargon, give nothing to act on, and the "not kept" line claims more than the rule does.**
- **Location:** `spikes/specgen1c/feedback.yaml::rounds`; brief §5.
- **The jargon:** "round 2's revision failed M1". The model is never told what M1 is.
- **The overclaim:** "not kept, since it was no better". `rounds.replaces` judges only "no new M2 flag, no more
  step 5 or list faults", never "better". "Was kept" likewise implies an approval nobody gave.
- **Failure scenario:** a not-kept or failed revision leaves the state as it was. The model never sees what it
  tried or why that failed, so round k+1 has round k's context plus one opaque line, at another seed: a resample.
  Nothing stops it proposing the same rejected change again.
- **Fix (unverified):** drop the lines, which needs a brief change since §5 lists them. Or word them plainly: "Your
  last revision was not used: it broke a world rule." / "... it added a fault (an overlap, a primitive with no
  chain, or fewer primitives than listed)." / "Your last revision replaced the object shown below."

**S-6. What a round counts as "better" isn't what a round can see or do.**
- **Location:** `rounds.py::replaces`; brief §5.
- **The mismatch:**
  - Any fault-neutral revision is kept and scored, whatever it does to the object's meaning.
  - Three rounds of a model asked to "improve" can drift: remove a back to kill an overlap, rotate a panel.
  - "Never lowers M1 or C1 candidates" holds; the yes rate can fall. The labels will show it, so this isn't hidden.
- **The goal is also unstated.** The round's text has to say what to aim for, and the only fault-shaped things the
  view shows are overlaps and gaps. Pack 5 has to name the goal in the view's own terms.
- **Must:** "Compare the views with the request. If a part is missing from where the request needs it, wrongly
  shaped or oriented, or overlapping another, reply with the corrected object; otherwise reply done."
- **Must not:** promise that a revision is judged better, or imply that "done" is checked.

**S-7. Under T2, a round can't add the part that is most often missing.**
- **Location:** brief §5 ("`r1p` under T2, so its parts stay the list's"); §1 (35 of 48 weak R items are semantic,
  missing parts first).
- **Failure scenario:** the view shows a cart with no wheels, and the list has no `wheels` part. The model has two
  choices. It can put the wheels under `base` (passes, but mislabels the part, and `count` no longer means what was
  listed), or it can say `done`.
- **Must not:** pack 5's round text must not ask for missing parts under T2.
- **For the owner:** T3 under T2 can't address the leading failure class. Allowing a round to return a revised list
  would be a new mechanism and a brief change. I'm raising it, not designing it.

**S-8. The round's object isn't in the form the model must reply in, and the brief is ambiguous about which form it is.**
- **Location:** brief §5 ("in the arm's form ... without `name` or `intent`"), plan step 4.
- **The form clash:** `r1p` requires `intent` and `name` (r1_h3 without `parts`). The round shows the object without
  them and asks for a reply with them.
- **The ambiguity:** "the arm's form" under T2 could be r1, with `parts` and `rests_on` indices (what steps 1 to 5
  read), or `r1p`.
- **Failure scenario:** if r1 is shown, the round holds two plan encodings at once: the list's `on` by name, and the
  object's `rests_on` by index. The grammar forbids echoing the one shown. On the hosted lane, where the schema is
  checked on this side, copying the shown shape fails the schema.
- **Fix (unverified):** show the object exactly as an `r1p` reply minus only `intent` and `name`, and have the text
  say that those two are written fresh. Or keep `intent`, which is engine-checked text the model wrote: note that
  §3's exception covers only part names.

**S-9. The list call's feedback names parts by an index the model never wrote, and from an unstated base.**
- **Location:** `feedback.yaml::list_faults`, `parts.py::_duplicate_name`, `_on_unknown`, `_no_chain`.
- **The mismatch:** the list call writes names. Feedback says "part 3 has the same name as part 1" and "entry 1 of
  part 2's on list names no part", 0-based, and nothing says 0-based. Stage 1b's H2 text said "counted from 0"; the
  list call has no equivalent.
- **Fix (unverified):** §3 already allows list names in feedback. Use `{name}` for `on_self`, `no_chain`,
  `on_unknown` (the entry is pattern-held text) and `floor_name`. Keep the index only for `duplicate_name`, with
  "counted from 0".

**S-10. The geometry call must map list names to part numbers, and every geometry feedback sentence it gets is by number.**
- **Location:** `parts.py::plan_parts`; `specgen1b/feedback.yaml::plan_rest`, `rule_faults`.
- **Why it matters:** `primitive.part` is a list index. `plan_rest` reads "part 2 is planned to rest on part 1"; the
  model planned "window on walls".
- **Must:** pack 5 shows the list to the geometry call (and to the round) numbered from 0, one line per part: index,
  name, function, count, `on` by name. Don't paste raw `parts-1` JSON, which leaves the model counting array
  positions for up to 12 parts.
- **Placement:** whether the list arrives as the model's own earlier turn or as user text is unspecified in brief §4
  and plan step 3. User text, stated as fixed, matches the contract.

**S-11. `count` and `on` need definitions that match their checks, and the list's `on` binds the geometry.**
- **Location:** `formats.yaml::parts_1`, `listcheck.py`, `plan.py::plan_rest`.
- **What the checks mean:**
  - `count` is "at least this many primitives". Its feedback says "listed with {count} primitives", and the budget
    sums it against 32.
  - `on` means "one primitive shares a face with one of that part's", not "sits on top of".
- **Must:** pack 5 states both, and the caps in force: 12 parts (the grammar allows 16, so a 13- to 16-part list is
  a wasted call refused as `parts_budget`), 4 `on` entries, 8 per count, 32 primitives in all.
- **What I ran:** in `render_c.py` my first cabinet list said `body` on `floor` while the geometry stood it on legs.
  Every geometry attempt fails M1 (`plan_rest floor`), and the retries replay the same list.
- **Must:** say plainly that the geometry must obey the list's `on`, because the list can't change at that stage.
- **Examples:** each example's `count` should equal its built primitives.

**S-12. A round has to carry the world and format rules itself.**
- **Location:** brief §5 (the round's contents are the prompt, the list, the object, the view and the history).
- **The gap:** a fresh conversation with none of pack 4's rules has no definition of `at_cm` and `size_cm`, the
  limits, "touch, never overlap", or the materials. Revisions then fail M1 or trade faults.
- **Must:** pack 5's round system text carries the same rules as the geometry call, word for word, so the two calls
  never state a rule two ways.
- **Must not:** reuse the four prompt → object examples unchanged (another task shape).

## NIT

- **N-1. Edge contact reads as "0 cm apart".** In `render_c.py`, the door and legs meet along an edge and the view
  prints `parts 1 and 3: 0 cm apart` (`view.py::_pair`). That reads like touching, which it isn't under step 5's
  face rule. Write "meet only at an edge or corner".
- **N-2. One notion, four words.** "floor" (the list, view headings), "z = 0 is the floor" (common text), "the
  object's lowest level" (H1, H2, `plan_rest.floor`, `rule_faults`) and the base within 1 mm (the view). Pack 5
  should define "floor" once ("the object's lowest level, z = 0") and use only that word.
- **N-3. "Front" and "Side" imply an object front pack 4 never defines;** f28's "front" shows its panels edge-on,
  which a model may "correct". Only "from -y" is a fact.
- **N-4. Primitive numbers need counting** in the object JSON ("primitives 8 and 9 overlap"). One primitive per
  line in the round message fixes it at no contract cost.
- **N-5. The call budget.** Worst case per sample: 4 list + 4 geometry + 3 rounds = 11 calls, against `C_max` = 10
  per C1 candidate (a mean). Report T3's calls per C1 candidate apart from T2's.

## Checked and found sound

- **Grid orientation is right-handed and matches the titles.**
  - From −y with z up, right is +x.
  - From +x with z up, right is +y.
  - From above with y up the page, right is +x.
  - The locker's door sits on the bottom row of the top view (y = 0, the front), as it should.
- **Thin parts are never missing.** A 1 cm wall and a 3 × 2 × 12 cm handle each mark their cells; ties go as stated.
- **The view has real signal on real objects.** Two k04 errors show plainly in the grids:
  - b39's "bracing" is two flat 140 × 140 × 1 slabs, and the top view is all `2`.
  - f28's "folding screen" is a slab box: the top view is all `3`, and the front view is a frame.
- **Context fits.**
  - A round is a fresh conversation, so nothing grows across rounds.
  - Estimate: about 3,100 characters of rules, a list of about 300, an object of 450 to 1,500, a view of 500 to
    1,700 (grids at about 1 token per digit, assumed), and history under 200. That is roughly 2,000 to 2,500 tokens
    without examples; a 300 cm object's three 30 × 30 grids add about 2,800 more.
  - Well under stage 1b's longest R prompt (10,082); geometry retries append as in stage 1b, at most 3.
  - Thinking text is never fed back (brief §6; `loop.run_sample` appends `reply.content` only).
- **The replacement rule matches the brief exactly** (`rounds.replaces`: flags as subsets, counts compared
  separately, never summed). The loop can't lower M1 or C1 candidates.
- **`parts.insert` drops any model-written plan**, so under T2 the plan is stored once and the list's relations
  always hold in an M1 pass.
