# Stage 1c prompt review, delta round 1: Architecture and Wire integrity

Diff reviewed: `git diff 9409607 0306ccf` (the fold, O165), read from the tree at 0306ccf. Context read: the three
round 1 reports, `prompts_round1_fold.md`, O164, O165, `stage1c_brief.md`, `stage1c_plan.md`, and the changed code
and data in `spikes/specgen1c/`. Nothing under the sealed paths was opened.

What I ran:
- `.venv/bin/pytest -p no:cacheprovider spikes/specgen1c/tests` with `PYTHONDONTWRITEBYTECODE=1`: 272 passed.
- I built B3's round system text with `texts.round_instructions` (T2 and not) and diffed the non-T2 round against
  `texts.geometry_instructions`. That output is the evidence for N1 and N2 below.
- An AST count of code lines per function in `texts.py`.
- `diff` of pack 4 against pack 5's instructions, and of stage 1b's `feedback.yaml` against `sentences_1b.yaml`.
- `wc -w` on the brief, the plan and the evidence report, at both commits.

## Fold statuses (reviewer-set, O25)

| Finding | Status | Reason, read from the tree |
|---|---|---|
| A2 | fixed | `texts_05.yaml::geometry_t2.slots.reply` replaces H1's reply under T2, and `texts.instructions` applies the slots after the deltas. No `r1` or `parts` instruction reaches the T2 geometry call. |
| A10 | fixed | `texts.numbered` gives the list numbered from 0 as user text. `sentences_1b.yaml` uses numbers, which match it. Adding names to stage 1b's sentences wasn't ruled, and nothing claims it was. |
| A14 | open | For the owner: O165 doesn't rule on the examples. Pack 5's header says the examples are pack 4's, unchanged. |
| A15 | rejected | The owner ruled that the function list is a check and stays (O165). The author's watch, the share of `other` in T2 lists, is a sensible follow-up. It is not a deferral the ruling made. |
| B-2 | fixed | As A2. The `scope` slot replaces pack 4's example nouns, and no T2 text asks for a part the list lacks. |
| S-2 | fixed | `view.chains` is gone. `view.floating` reads `solids.judge`, so the view prints no route that could contradict the list's `on`. |
| S-6 | fixed | `round.goal` states the aim in the view's terms. The keep rule's drift risk was already called visible in the labels by S-6 itself. The new `not_kept` line misstates the rule; that is new finding N3, not this one. |
| S-7 | fixed | `round-1` is in brief §5 and §9, `texts.round_schema` derives it from `parts-1` and `r1p`, and `rounds.LIST_REFUSED` isn't in `ENDS`, so the loop goes on. |
| S-8 | open | Brief §5 still says the object is shown "in the arm's form", and under T2 that could mean r1 or `r1p`. The fold puts the choice in step 4's serializer. The form shown to the model is contract, because it sets the round's digest and what `round-1` echoes, so it belongs in §5: one clause. |
| S-10 | fixed | Numbered, given as user text, headed "Parts list, fixed:". |
| S-11 | fixed | For the list call and the T2 geometry call: `count` and `on` are defined and the caps are stated (12, 1 to 8, 1 to 4, 32). A round under T2 doesn't carry them; see N1. |
| S-12 | fixed | `texts.round_instructions` builds the round from pack 5's common text, so the world and format rules are carried word for word. The fold also rewrites `scope` and blanks `checks`, which departs from brief §5's "in the geometry call's words"; that is new finding N2. |
| N-4 | deferred | Trigger: step 4's `round.py`. But plan step 4 doesn't list it, so nothing carries the trigger to the builder; see N9. |
| N-5 | deferred | Trigger: step 5's scorer. Plan step 5 doesn't list it either; see N9. |
| C5 | fixed | The list call's examples include the locker, a box-like object with no `leg` part. Pack 4's legs cue stays only in the footstool and the aquarium, which are stage 1's fixed objects. |
| C7 | rejected | I agree, for a different reason than the fold gives. "Pack 3's clauses aren't reused" is C7's failure scenario, not an answer to it. The answer is that no stage 1c text calls pack 3 harmful: O165 says its run "taught nothing", which is what C7 asks the record to say. |

## Contract against code

- **Brief §5, the view:**
  - Item 1 (built against listed under T2) matches `view.parts`.
  - Item 2 (edge-only meetings, floating primitives from step 5) matches `view._pair` and `view.floating`. On
    whole-centimetre boxes a zero gap with no touch and no overlap can only be an edge or a corner, so the sentence
    holds there.
  - Item 3 (extents) matches `view.extents`.
  - Item 4 (legend, row heights) matches `grids.LEGEND` and `grids.grid`.
- **Brief §5, the round:** `round-1` (a list, then an `r1p` object, the list refused first) matches
  `texts.round_schema` and `rounds.LIST_REFUSED` for the parts that exist. The split itself is step 4's, as the
  plan says. "The generator's rules in the geometry call's words" does not match `texts.round_instructions`; see N2.
- **Brief §3:**
  - `sentences_1b.yaml` differs from stage 1b's file in exactly the six sentences the header names, by `diff`.
  - Stage 1b's file is untouched.
  - The function list and the name pattern are unchanged in pack 5's schemas.
- **Brief §2 and §7, and the plan:**
  - `records.STEPS` has `P` first.
  - Plan step 5 says both of P's arms are fed `sentences_1b.yaml`. Nothing contradicts that: brief §3 routes every
    stage 1b code through the copy.
  - So step P measures pack text alone, on B3. See N7 on which text.
- **Sizes:**
  - `texts.py` is 279 lines. Its longest function, `read_texts`, has 30 code lines. Every module in
    `spikes/specgen1c/` is under 300 lines.
  - `texts.py` holds two concerns, reading `texts_05.yaml` and building messages. Both serve one file's contract, so
    I raise nothing.
- **Word budgets:**
  - Brief: 2,500 at 9409607, 2,499 at 0306ccf.
  - Plan: 2,307, under 2,500.
  - Fold table: 1,486.
  - `prompts_round1_C_evidence.md` is still 3,107; see N10.

## New findings

### N1. SHOULD-FIX: a round under T2 must write `parts-1` items it is never shown or told about

`texts_05.yaml::round.slots_t2.reply`, `texts.round_schema`.

- **What the round requires:** a `round-1` reply's `parts` follows `parts-1`, so every item is
  `{name, source, count, function, on}`.
- **What the round's system text says:** I built it for B3 under T2. It never mentions `source`. It doesn't give the
  item's form, the function list (`$functions` is only in the list call and H1's reply, and T2's reply slot replaces
  H1's) or the name pattern. It doesn't give the caps: 12 parts, 1 to 8 per count, 1 to 4 `on` entries.
- **What it points to instead:** it says "as the list shown gives it", but the list is shown as `texts.numbered`
  prose lines, not as JSON items.
- **Failure scenario:**
  - Locally, the grammar forces the keys, so the model fills `source` and `function` blind. `source` is recorded
    for the labels' "beyond the prompt" reading (brief §4), and a round's guesses would pollute it.
  - On the hosted lane, where the schema is checked only on our side, the model can write the items in any shape.
    Each one is a refusal, scored `list_refused`, and burns one of three rounds.
  - A 13-part revision is `parts_budget`, and nothing in the round told the model the limit is 12.
- **Scope:** this is S-11's "the caps in force" for the round under T2, which the fold doesn't cover.
- **Fix (unverified):** the round's T2 `reply` slot states the item form and the caps in the list call's words,
  with `$functions`, or shows the current list as `parts-1` JSON beside the numbered lines. Either is a texts_05 edit
  before any run uses it.

### N2. SHOULD-FIX: a round's rules aren't "the geometry call's words", and the non-T2 round undoes A3's fix

`texts_05.yaml::round.slots`, `texts.round_instructions`; brief §5.

- **What the diff shows:** the non-T2 round, against B3's geometry instructions, changes two slots.
  - `scope` goes from "Build every part the request names. Add only the parts the object can't do its job without."
    to "Build every part the request needs."
  - H2's `checks` paragraph is blanked.
- **Why that breaks the contract:** brief §5, as amended in this fold, says a round carries "the generator's rules in
  the geometry call's words". S-12 asked for word for word. O165 rules neither change.
- **Failure scenario:**
  - "Needs" is the open-ended wording A3, C6 and O165's preamble identify as what draws in example parts.
  - Under T3 without T2 (T1's kept pipeline), every round invites extra parts that the geometry call was told not
    to add. A revision that adds a handle passes M1 with no more faults and is kept, so the scored object drifts
    toward exactly what pack 5 was built to stop.
  - Step P can't see this, because P has no rounds. T3's verdict would mix in a scope change nobody ruled on.
- **Fix (unverified):** keep pack 5's `scope` in non-T2 rounds. If `checks` is meant to be blanked, the brief has to
  say so. Or the brief says which slots a round replaces, with the owner's ruling.

### N3. SHOULD-FIX: the `not_kept` history line claims more than the keep rule found, and replaces a sentence O164 ruled to stand

`feedback.yaml::rounds.not_kept` ("it had more faults than the object shown"), `rounds.replaces`.

- **Failure scenarios:**
  - **A trade:** the current object has 0 step 5 faults and 2 list faults; the revision has 1 and 0. `replaces`
    refuses it, because counts are compared one kind at a time. The line then says it "had more faults", though it
    had fewer in all.
  - **A degenerate revision:** a revision with a new M2 flag (degenerate) and equal faults is refused. The line
    calls that a fault, which the model was never shown.
- **The rules this breaks:**
  - O164 (2): "claims no more than its check established".
  - O164 itself ruled that "the third history sentence stands for now (item 15)". The fold replaced it and cites
    O165 in plan §3 item 15, but O165 says nothing about history lines.
- **Fix (unverified):** a sentence true for every refusal, such as "was not used: it did not improve on the object
  shown without making something worse". Or get the owner's ruling on the change.

### N4. SHOULD-FIX: contract changes attributed to O165 that O165 doesn't rule

Brief §5 items 1 to 4 ("It shows (O165)"); plan §3 items 3, 11 and 15; plan header ("each ruled by the owner").

- **What O165 rules:** its three numbered recommendations: step P, stage 1c's own copy of the sentences, and a round
  that may revise the list. Its "This is a brief change (§5)" refers to (3).
- **What cites it anyway:**
  - The view's new contents: counts, edge-only meetings, floating primitives in place of chains, extents in place
    of sizes, the legend.
  - `on_floor_mixed` as a new `parts_ref` cause (item 3).
  - The history lines (item 15).
- **What O164 said earlier:** O164 ruled items 3, 11 and 15 "as written", and the fold rewrote all three. O164 (3)
  lets the review's findings shape pack 5, not the view's contract (O154 and O156's `view-1`) or the list's refusals.
- **Failure scenario:** a later session reads §5 as ruled and freezes `view-1` with contents the owner never
  approved. The record then misstates its own provenance, which is the overstatement O25 exists to stop.
- **Fix (verified by reading O164 and O165):** ask the owner to rule on these changes (or amend O165), and until then
  mark them as the author's in the plan and the brief.

### N5. SHOULD-FIX: nothing binds `texts_05.yaml` or the sentence files to a run's pipeline

`records.py::pipeline`, `PIPELINE_KEYS`; brief §9.

- **What the pipeline holds:** `pack` is one file's SHA-256 (`Pack.sha256`, pack_05.yaml only).
  `texts.Texts.sha256` is computed and read by nothing.
- **What it leaves out:** `feedback.yaml` and `sentences_1b.yaml`, which now decide every feedback message, aren't
  in the key either.
- **Failure scenario:** an edit to `texts_05.yaml` (the list call, T2's reply, the round), or to either sentence file,
  between two runs leaves the sample keys and the pipeline digest identical. The panel and a kept-pipeline carry
  forward would then compare different texts as one pipeline. Only the per-call `messages_digest` would differ, and
  the key never reads it.
- **Why it's a defect now:** O165 makes the sentence file a pipeline variable (step P feeds both arms through it), and
  brief §9's pipeline definition was written when a pack was one file.
- **Fix (unverified):** the brief §9 pipeline names every text file a call is built from (pack, texts, both sentence
  files), and `records.PIPELINE_KEYS` follows. Trigger if deferred: before step 5's runner writes its first header,
  which is step P's.

### N6. SHOULD-FIX: O164's loud `parts_budget` warning is planned for the list call only

Plan step 3 (`listcall.py`) against plan step 4 (`round.py`).

- **What O164 asks:** "a list refused as `parts_budget` is reported loudly ... counted in the run record per sample and
  per step".
- **What's missing:** since O165, a `round-1` revision's list is held to the same refusals. Plan step 4 maps a refusal
  to `list_refused`, and has no warning and no count.
- **Failure scenario:** rounds that keep hitting 12 parts (likely, given N1) are invisible in the counts O164 asked
  for, and the owner reads "the limit doesn't bind" when it does.
- **Fix (unverified):** plan step 4 adds the same warning and count for a round's `parts_budget`, by call role.

### N7. NIT: pack 5 edits H1, H2 and H3's deltas, while O165 says "in its common text"; one cut removes a rule the grammar doesn't enforce

`pack_05.yaml::instructions.deltas.H1.reply`.

- **The deltas:** pack 5 changes H1's name text (the pattern in words), drops two H1 sentences, and changes H2's and
  H3's wording. B3 uses all three, so step P still measures text only. But the ruling's scope is narrower than the
  diff, and the owner should know.
- **The cut sentence:** "one of the numbers `parts` has, 0 up to one less than the number of parts". N1 justified the
  cut as grammar-enforced, but it isn't: pack 5's own schema comment says an index past the plan's length is step
  3's `plan_ref`.
- **Failure scenario:** `primitive_unknown` rises under pack 5 (S made 27 in B1 k04), and step P can't separate that
  from the rest of the rewrite.
- **Fix (unverified):** restore the clause.

### N8. NIT: stage 1b's `plan_rest` sentence now says "on" to arms whose plan key is `rests_on`

`sentences_1b.yaml::spec_faults.plan_rest.part`.

- **The mismatch:** "part {part} is on part {other} in the plan" uses T2's word. Step P and T1 run non-T2 B3, whose
  H1 text and r1 key say `rests_on`. The fold's A6 note says "on is the plan's word under T2", but the sentence is
  fed to every arm.
- **Failure scenario:** the two words that A6 asked to make one are now split the other way in step P's arms.

### N9. NIT: deferred items with no home in the plan's step checklists

Plan steps 4 and 5.

- **What's missing:**
  - N-4 (one primitive per line in a round's object) is absent from step 4.
  - N-5 (T3's calls per C1 candidate reported apart from T2's) is absent from step 5.
  - S-3's token merging, deferred to step 2, is absent from step 2.
- **Failure scenario:** a build session follows the plan and drops all three. The deferrals' triggers live only in
  the fold table.

### N10. NIT: word budgets and stale copies

- **The evidence report is over budget:** `prompts_round1_C_evidence.md` is 3,107 words, over the 3,000 limit for a
  review report (B24). This fold didn't change it, so the overrun was carried in, not caused here.
- **Brief §5 quotes history sentences that differ from the live file:** it quotes "round 2's revision broke a world
  rule", while `feedback.yaml` says "was not used: it broke a rule of the reply format or the world". That is a
  second copy of a contract owned by `feedback.yaml`, and it is already stale (one owner per contract).
- **`round-1`'s key order is stated twice:** in `texts.ROUND_KEY_ORDER` and in `texts_05.yaml`'s reply prose. The
  test pins the schema to the constant, but not the prose, so an edit to either can split them.
- **A process requirement was cut from the brief:** the brief dropped "with its own review" from T4's contract.

## Count

- **New findings:** 0 BLOCKER, 6 SHOULD-FIX (N1 to N6), 4 NIT (N7 to N10).
- **Statuses:**
  - fixed: A2, A10, B-2, S-2, S-6, S-7, S-10, S-11, S-12, C5;
  - open: A14, S-8;
  - deferred: N-4, N-5;
  - rejected: A15, C7.
