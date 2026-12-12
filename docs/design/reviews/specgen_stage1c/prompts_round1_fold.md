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
| A4 `over_budget` four causes | fixed | `sentences_1b.yaml`: "the object weighs more than 500 kg". The test proves extent and count can't reach step 4 on stage 1c's paths. |
| A5 kg/m3 | fixed | Weights per 1,000 cm3, with a worked 39 kg sheet. |
| A6 four words for contact | fixed | "touch" is defined once (a shared patch of a face; an edge or corner isn't). `rests_on` and `on` are glossed with it, and the sentences say "touching primitives". |
| A7 H3's pronoun | fixed | "the lower box's size_cm dz", plus boxes side by side. |
| A8 overlap sentence | fixed in part | The wrong clause is gone and the rule is stated once, in the pack. One line per pair remains, because stage 1b's message builder writes one per fault. |
| A9 name pattern mangles | fixed in part | The pattern stays (O165: a check). Both the list call and H1 now state it in words. |
| A10 names to indices | fixed in part | The list is given numbered (`texts.numbered`). Stage 1b's sentences keep numbers, which match it. |
| A11 `on_unknown` and `parts_count` misstate | fixed | `on_floor_mixed`; "needs at least {count}". |
| A12 history jargon, false "no better", no goal | fixed | Plain lines naming no metric; the round's goal (`texts_05.yaml::round.goal`). |
| A13 coverage can't say missing | fixed | `view.parts`: "built n of m listed"; "present" is gone. |
| A14 examples (1 cm sheets, solid basin, no handle) | **open for the owner** | Stage 1b's reader fixes the examples to stage 1's four objects. Changing them is a reader change O165 didn't rule on. |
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
| C4 `out_of_range` names no primitive | deferred | `place` gives no index, and B3's grammar makes the fault unreachable on the baseline. Trigger: a min/max arm in an R&D step. |
| C5 plan-first legs on box-like objects | fixed in part | The list call's examples include the locker, which is box-like with no legs. The risk is measured by T2's labels (missing or beyond-prompt parts). |
| C6 example nouns copied | fixed | As A3. |
| C7 pack 3 dropped on unpaired slices | rejected as a code finding | Step P is paired by design (brief §7: both pipelines on the same prompts). Pack 3's untested clauses aren't reused. |
| C8 to C11 | no change | C9 is helped by the numbered list; C10's cost is small; C11 is answered by the view. |

## Checks

- Stage 1c's tests: 272 pass. Its source modules are at 100% branch coverage.
- `mypy --strict` on `spikes/specgen1c` reports only stage 1b's existing missing `jsonschema` stubs.
- ruff is clean.
- Guards proven by mutation: the floating primitive (2 red), edge contact (1), the copy pin (1), cause indices (1), `on_floor_mixed` (4), `list_refused` (2), T2's scope slot (1), the round's blanked checks (1), and the reader's counts (1).
