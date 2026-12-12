# Stage 1c prompt review, round 1: the fold (author's proposals; reviewers set the statuses)

The review O164 asked for: lenses A (instruction text), B (flow) and C (evidence), `prompts_round1_*.md`. The
owner's rulings on it are O165: (1) step P measures pack 5 against pack 4 before T1; (2) stage 1c feeds stage 1b's
codes through its own corrected copy of stage 1b's sentences, and the checks, the function list and the name pattern
stay; (3) under T2 a round may revise the list (`round-1`). The table gives the author's proposed disposition. Every
status stays **open** until a delta reviewer reads the tree and sets it (O25).

**Where each fix lives:**
- `spikes/specgen1c/packs/pack_05.yaml` (stage 1b's format, read by stage 1b's reader);
- `packs/texts_05.yaml` and `texts.py` (the list call, T2's geometry slots, the round);
- `sentences_1b.yaml` (stage 1b's sentences, six corrected);
- `feedback.yaml` and `feedback.py`;
- `view.py` and `grids.py`;
- `parts.py`, `rounds.py` and `records.py` (step `P`);
- the brief (§2 P, §3, §5, §9) and the plan (step 1b, steps 3 to 5, §3).

## Lens A

| Finding | Proposed | Where, and what |
|---|---|---|
| A1 scale-down clause | fixed | Pack 5's common text: mass named as the limit, "thinner or hollow, or a lighter material; keep the size". `test_no_arms_text_brings_back_what_the_review_removed`. |
| A2 pack 5 inherits H1's reply | fixed | `texts_05.yaml::geometry_t2.slots.reply` (r1p) replaces H1's under T2. `test_under_t2_the_geometry_call_builds_the_fixed_list_and_is_never_asked_for_parts`. |
| A3 named parts; leaked nouns | fixed | `$scope` slot: "Build every part the request names. Add only the parts the object can't do its job without". The list call says the same; no example nouns anywhere. |
| A4 `over_budget` four causes | fixed (claim false; see Delta 1) | `sentences_1b.yaml`: "the object weighs more than 500 kg". The test proves extent and count can't reach step 4 on stage 1c's paths. |
| A5 kg/m3 | fixed | Weights per 1,000 cm3, with a worked 39 kg sheet. |
| A6 four words for contact | fixed | "touch" is defined once (a shared patch of a face; an edge or corner isn't). `rests_on` and `on` are glossed with it, and the sentences say "touching primitives". |
| A7 H3's pronoun | fixed | "the lower box's size_cm dz", plus boxes side by side. |
| A8 overlap sentence | fixed in part | The wrong clause is gone and the rule is stated once, in the pack. One line per pair remains, because stage 1b's message builder writes one per fault. |
| A9 name pattern mangles | fixed in part | The pattern stays (O165: a check). Both the list call and H1 now state it in words. |
| A10 names to indices | fixed in part | The list is given numbered (`texts.numbered`). Stage 1b's sentences keep numbers, which match it. |
| A11 `on_unknown` and `parts_count` misstate | fixed | `on_floor_mixed`; "needs at least {count}". |
| A12 history jargon, false "no better", no goal | fixed | Plain lines naming no metric; the round's goal (`texts_05.yaml::round.goal`). |
| A13 coverage can't say missing | fixed | `view.parts`: "built n of m listed"; "present" is gone. |
| A14 examples (1 cm sheets, solid basin, no handle) | kept as is (owner, O165b) | Stage 1b's reader fixes the examples to stage 1's four objects. Changing them is a reader change O165 didn't rule on. |
| A15 no wheel or roof function | deferred (O165) | The function list is a check and stays. Trigger: T2's labels show a part forced into `other`. |
| N1 grammar-enforced rules | fixed | The extent rule is stated once; the refusal list is cut. |
| N2 floor and lowest level | fixed | "The floor is z = 0, the object's lowest level", and the lowest corner is at the origin. |
| N3 H2 before parts are defined | fixed | `$reply` now comes before `$checks`. |
| N4 `out_of_range` names `max_cm` | fixed | `sentences_1b.yaml`: "a primitive with no thickness on some axis". |
| N5 disconnected names no neighbour | deferred | Rounds show it (`view.floating`). Trigger: a geometry-loop retry analysis in step P. |
| N6 grids draw thin parts thick | fixed | The legend says so and points at the extents. |
| N7 forward `rests_on` in examples | deferred with A14 | Under T2 the list's `on` uses names. |
| N8 `count` undefined | fixed | The list call defines it. |

## Lens B

| Finding | Proposed | Where, and what |
|---|---|---|
| B-1 view hides a floating primitive | fixed | `view.floating` reads `solids.judge`, step 5's source. `test_a_floating_primitive_inside_a_grounded_part_is_shown`; proven by removing it (2 tests red). |
| B-2 pack 5 contradicts r1p | fixed | As A2; the scope slot too. |
| S-1 constant sections | fixed | Parts show built against listed counts; part chains are gone. |
| S-2 plan `on` and view chain disagree | fixed | No geometric chain is printed; only breaks are. |
| S-3 no legend or row heights | fixed in part | `grids.LEGEND` and row labels. Token merging needs the pinned tokenizer: deferred to step 2, where the harness has it. |
| S-4 thin parts; no positions | fixed in part | Extents corner to corner in cm. Cells stay 10 cm (brief §5). |
| S-5 history lines | fixed | As A12. |
| S-6 the keep rule and the round's goal | fixed in part | The goal is stated, and nothing promises how a revision is judged. The keep rule is the brief's and is unchanged; drift shows in the labels. |
| S-7 T2 round can't add a part | fixed (O165) | `round-1` (brief §5, `texts.round_schema`, `rounds.LIST_REFUSED`). The split itself is step 4's. |
| S-8 the round's object form | fixed in part | The heading says "write intent and name afresh". The object is shown as `r1p` under T2 in step 4's serializer. |
| S-9 list faults by index | fixed | Faults name parts as written; `LIST_AT` holds each cause's indices. |
| S-10 numbered list | fixed | `texts.numbered`, given as user text, "fixed". |
| S-11 definitions and caps | fixed | The list call defines `count` and `on` and gives 12 parts and a sum of 32. The geometry call obeys the list's `on`. |
| S-12 a round carries the rules | fixed | `texts.round_instructions`: the same text, `checks` blanked. |
| N-1 edge reads "0 cm apart" | fixed | "meet only at an edge or corner, which is not contact". |
| N-2 one word for floor | fixed | As A N2. |
| N-3 "front" implies an object front | deferred | Each title states its axis. Trigger: a round reply that "corrects" an orientation in step 4's dry run. |
| N-4 primitive numbers need counting | deferred to step 4 | One primitive per line in the round message. |
| N-5 call budget | deferred to step 5 | T3's calls per C1 candidate are reported apart from T2's. |

## Lens C

| Finding | Proposed | Where, and what |
|---|---|---|
| C1 `plan_rest` "touches" | fixed | `sentences_1b.yaml`: "shares part of a face …; meeting only at an edge or corner is not contact". |
| C2 overlaps are joinery | fixed | The convention is in pack 5 ("one ends at the other's face"; panes and doors beside their frame). |
| C3 `over_budget` and shrinking | fixed | As A1 and A4. Panels around open space, not solid blocks. |
| C4 `out_of_range` names no primitive | deferred (claim false; see Delta 1) | `place` gives no index, and B3's grammar makes the fault unreachable on the baseline. Trigger: a min/max arm in an R&D step. |
| C5 plan-first legs on box-like objects | fixed in part | The list call's examples include the locker, which is box-like with no legs. The risk is measured by T2's labels (missing or beyond-prompt parts). |
| C6 example nouns copied | fixed | As A3. |
| C7 pack 3 dropped on unpaired slices | rejected as a code finding | Step P is paired by design (brief §7: both pipelines on the same prompts). Pack 3's untested clauses aren't reused. |
| C8 to C11 | no change | C9 is helped by the numbered list; C10's cost is small; C11 is answered by the view. |

## Checks

- Stage 1c's tests: 272 pass. Its source modules are at 100% branch coverage.
- `mypy --strict` on `spikes/specgen1c` reports only stage 1b's existing missing `jsonschema` stubs.
- ruff is clean.
- Guards proven by mutation: the floating primitive (2 red), edge contact (1), the copy pin (1), cause indices (1), `on_floor_mixed` (4), `list_refused` (2), T2's scope slot (1), the round's blanked checks (1), and the reader's counts (1).

## Delta 1

Three lenses read the fold's diff (`prompts_delta1_executor_trust.md`, `prompts_delta1_architecture_wire.md`,
`prompts_delta1_text.md`). **Two of the author's claims were false**, both found by the executor lens: `over_budget`
is not only mass on stage 1c's paths (step 2 bounds a primitive's high side only, so a cylinder centred on x = 0 makes
a light object 350 cm across), and C4's reason above is false (a cylinder with `z_cm [20, 5]` passes B3's schema
and reaches `out_of_range`). The author also cited O165 for changes it doesn't rule; O165a now records them.

**Statuses the delta's reviewers set on round 1's findings:** fixed: A1, A2, A3, A5, A6, A7, A10, A11, A12, A13,
B-1, B-2, S-1, S-2, S-4, S-5, S-6, S-7, S-9, S-10, S-11, S-12, A N1, A N2, A N3, A N6, A N8, B N-1, B N-2, C1, C3,
C5; fixed in part: A8 (the rest deferred to step P), S-3 (the rest to step 2); deferred: N-3, N-4, N-5; rejected:
A15 (a ruled check, not a deferral), C7 (no stage 1c text calls pack 3 harmful; O165 says its run taught nothing);
open: A4, A9, A14 (the owner's), C2 and C6 (reopened by D3 and D2), C4, S-8.

**The delta's findings, with the author's proposed status** (the delta 2 reviewers set them):

| Finding | Proposed | Where, and what |
|---|---|---|
| S-a `over_budget` can be extent; A4 | fixed | `sentences_1b.yaml`: "weighs more than 500 kg or is more than 300 cm across on some axis". Tests reach step 4 under the r1 schema with the 350 cm cylinder (extent) and the steel block (mass), and show the schema stops a 33rd primitive. |
| S-b `read_texts` tracebacks | fixed | `texts._fields` (via `feedback.template_fields`: no spec, no conversion), `_dollars` (valid `$` naming only `$functions`, in the list call's system text and every slot override), a YAML value JSON can't hold. Each probe is a refusal test. |
| N-a floor twice | fixed | "names floor with other entries"; `["floor", "floor"]` tested. |
| N-b "built 5 of 4" | fixed | "5 built, at least 4 listed". |
| N-c the copy pin | fixed | All six texts pinned exactly. |
| N-d `written` provenance | deferred to step 4 | Docstring says it must come from `read_parts`; plan step 4 reads `round-1`'s list through it. |
| N-e; C4 | fixed; deferred | `out_of_range`: "a primitive whose end is not past its start on some axis"; reversed ends tested reaching step 4. C4 (no primitive index) is rare; trigger in plan step 5: step P's attempts repeat a cylinder's `out_of_range`. |
| N-f stage 1b's reader on a bad copy | fixed | `feedback.read_sentences_1b` checks the shape the frozen reader assumes, then calls it; nine refusal tests. |
| N1, D1 the T2 round's list form | fixed | The round's T2 reply gives the item form, `$functions`, the name rule and the caps in the list call's words; a test holds both texts to the same phrases. The list is still shown as numbered lines. |
| N2, D2 the round's scope | fixed | Non-T2 rounds keep the geometry call's scope; under T2 it is pack 5's sentence verbatim plus permission to change the list. Brief §5 says a round drops the fault paragraph and why. A test holds each round to the geometry text with only those slots changed. |
| N3, D6 history lines | fixed | "something in it was worse than in the object shown"; "it broke one of the rules above". Pinned. O165a records the change to O164's item 15. |
| N4 attribution | fixed | O165a (author's record) lists what went ahead without a ruling; brief §5 and plan items 3, 11 and 15 cite it. |
| N5 pipeline binding | fixed | `records.pipeline` takes `texts`, each other text file's SHA-256, inside the digest; brief §9 says so. `header_record` now copies, after a test showed it aliased the caller's mapping. |
| N6 `parts_budget` in rounds | deferred to step 4 | In plan step 4. |
| N7 H1's range; deltas edited | fixed | Range restored; O165a says the fixes reach H1, H2 and H3. |
| N8 "rests on" | fixed | `plan_rest` says "rests on", the plan's own word. |
| N9 homes for deferrals | fixed | Plan steps 2, 4 and 5 carry S-3, N-4, N-d, N6, N-3, N-5, D12, C4 and A8. |
| N10 | fixed | C's Q2 to Q6 moved verbatim to `prompts_round1_C_evidence_q2_q6.md` (2,682 words left); brief §5 quotes no history sentence; a test holds `round-1`'s prose key order to `ROUND_KEY_ORDER`; T4's "with its own review" is back. |
| D3 pane in frame | fixed | "fills its frame's opening, touching the frame, never sharing its volume". |
| D4 panels rule | fixed | Panels only as a remedy for weight. |
| D5 the goal's overlaps | fixed | "two primitives overlap". |
| D7 T2's fault count | fixed | T2's `checks` names three faults, `parts_count` included. |
| D8 "build each part on it" | fixed | "build every part in it". |
| D9 name rule | fixed | "one to three words of lowercase letters or digits joined by _, the first at most 8 characters and each other at most 7", in the list call, H1 and the T2 round. |
| D10 `plan_rest` vocabulary | fixed in part | "rests on" (N8); under T2 the list is shown numbered, so the part numbers it names are visible. |
| D11 grid columns | deferred | Extents cover it. Trigger: step 4's dry run shows a misread column. |
| D12 thin sheets | deferred to step 5 | Step P's record says it. |

**Checks:** 306 tests pass; source modules at 100% branch coverage; mypy reports only the `jsonschema` stub; ruff is clean.
Guards proven by mutation (each red, none a collection error): the six pinned sentences (3 tried, each 1 red),
`texts` refusals (7 mutations, 1 to 3 red each), the stage 1b shape check (4, 1 to 7 red), the pipeline's `texts`
check (2) and the header copy (1), `on_floor_mixed`'s wording (2), the view's count wording (2), and the prompt
texts (10 reverts of D1, D2, D3, D5, D6, D7, N3, N7 and N10, each 1 or 2 red).

## Delta 2

Three lenses read delta 1's fold (`prompts_delta2_*.md`): 0 BLOCKER, 3 + 2 SHOULD-FIX (architecture, text), 4 + 2
+ 5 NIT. **Statuses they set:** fixed: S-a/A4 (local lane), S-b, N-a, N-b, N-c, N-e, N-f, N1 to N4, N7 to N10, S-8,
D1 to D9, A9, C2, C6; fixed in part: N5; deferred: N-d, C4, N6, D12; open: N5's caller (D2-1), D10's T2 half, D11,
A14 (the owner's). **The fold of delta 2, with the author's proposed status:**

| Finding | Proposed | What |
|---|---|---|
| D2-1, N2-b `texts` has no caller | fixed | `records.text_hashes()` hashes the three files; the reader requires exactly their names. |
| D2-2 unruled contract edits | fixed | O165a (4). |
| D2-3, D11 triggers can't fire | fixed | Plan step 4 has a dry run (owner's go) that fires N-3 and D11; step P's record counts what fires C4 and A8. |
| D2-4 §3 heading | fixed | Names O165a. |
| D2-5 hash-seed test | fixed | Step 1b's exit test names it. |
| E1 `over_budget` names extent to a heavy object | **open for the owner** | Root fix changes a stage 1b check (step 2 bounds a cylinder's low side). |
| E2 unbounded removal | fixed | Remove only a part the request doesn't name and the object can do without. |
| E3, E4 history lines | fixed | "the object it would have replaced"; "the rules in the instructions". |
| E5 count | fixed | "the fewest primitives" in the list call and the round. `source` is defined beside it. |
| E6, D10 "in the plan" | fixed | Dropped from both `plan_rest` sentences. |
| E7 | no change | As the lens says. |
| N2-a hosted name newline | deferred | Same root as N-d; trigger: plan step 4, beside N-d. The YAML comment now says "local". |
| N2-c place codes | fixed | Held to stage 1b's set. |
| N2-d false rows | fixed | Marked. |

Checks: 312 tests pass; source modules at 100% branch coverage; mypy and ruff as before.
