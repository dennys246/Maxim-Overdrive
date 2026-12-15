# Stage 1c prompt review, delta round 2: Architecture and Wire integrity

Diff reviewed: the delta 1 fold, staged on `phase6/specgen1c-step3` over HEAD 0306ccf (`git diff --cached`), read
from the working tree. Context read: `CLAUDE.md`, `docs/code_review.md`, the three delta 1 reports, the fold table's
"Delta 1" section, O164, O165, O165a, `stage1c_brief.md` and `stage1c_plan.md`. Nothing under the sealed paths was
opened.

What I ran:
- `.venv/bin/pytest -p no:cacheprovider spikes/specgen1c/tests` with `PYTHONDONTWRITEBYTECODE=1`: 306 passed.
- `scripts/lint_standards.py` on the working tree: PASS, 0 findings (the decisions index and O165a's record read).
- A probe that builds B3's geometry and round system texts, T2 and not, with `texts.geometry_instructions` and
  `texts.round_instructions`, and diffs each round against its geometry call. Its output is the evidence for N1 and
  N2 below.
- A probe that builds `records.pipeline` with `texts={}` and with `texts={"anything.txt": <sha>}` and runs
  `records._check_pipeline` on each. Both are accepted (D2-1).
- `diff` of HEAD's lens C report, from "Q2 to Q6" on, against the new `prompts_round1_C_evidence_q2_q6.md`.
- `grep -rn O165 spikes/specgen1c docs/design/research/specgen_spike`, and `wc -w` on the brief, the plan and the
  review files.

Nothing in the tree was changed. The probes live in the session scratchpad.

## Statuses (reviewer-set, O25)

| Finding | Status | Reason, read from the tree |
|---|---|---|
| N1 | fixed | The probe's T2 round now states the item form, the key order, `source`, the function list (`$functions` filled), the name rule and the caps (12 parts, 1 to 8, 1 to 4 `on`, counts to 32). `test_a_t2_round_states_the_lists_item_form_and_caps_as_the_list_call_does` holds it to the list call's phrases. The list is still shown as numbered lines, but the form is now stated, which was the defect. |
| N2 | fixed | By the probe, the non-T2 round differs from B3's geometry call only in the blanked `checks` paragraph and the appended goal; `scope` is the geometry call's. Under T2 the round's scope is pack 5's common sentence plus the permission to change the list. Brief §5 now says the round drops the fault paragraph and why. A test holds each round to the geometry text with only those slots changed. |
| N3 | fixed | `not_kept` is "something in it was worse than in the object shown". I re-ran both failure scenarios by hand against `rounds.replaces`: in the trade (0 and 2 faults against 1 and 0) the step 5 count is worse, so the line is true; for a new M2 flag the flag is worse, so the line is true without naming it. A tie is kept, so no refused revision is "equal". `failed_m1` ("broke one of the rules above") is true in a round, whose system text states the rules above the history. O165a records the change to O164's item 15 as the author's. |
| N4 | fixed | O165a says plainly that O165 rules three recommendations and nothing else. It says the view's contents, `on_floor_mixed`, the history lines and the H1/H2/H3 delta edits are the author's, went ahead under "go ahead", and may be overruled. It also says the delta found them cited as O165's. Every remaining `O165` citation in `spikes/specgen1c` and the two spike documents points at one of O165's three rulings: step P, the sentence copy, or `round-1`. The view, `on_floor_mixed`, grids and history-line citations now say O165a. Two gaps remain, filed as new findings: the plan §3 heading still says "ruled: O164, O165" (D2-4), and O165a doesn't cover the delta's own contract edits (D2-2). |
| N5 | open | The contract half is done: brief §9 names "every other text file its calls are built from", `PIPELINE_KEYS` has `texts`, and the digest covers it. The failure scenario still holds on the path a run will take, though. Nothing derives the map from the files a call reads (`Texts.sha256` is still read by nothing), plan step 5 doesn't say the runner fills it, and `_check_pipeline` accepts `{}` (probe). A runner that passes `{}` leaves the digest unchanged by an edit to `feedback.yaml`. See D2-1 for the small remaining fix. |
| N6 | deferred | Plan step 4's "Deferred here" carries it: a revised list refused as `parts_budget` is warned and counted by call role. Trigger: building step 4's `round.py`, which is a planned step, so it can fire. |
| N7 | fixed | H1's "from 0 up to one less than the number of parts" is restored, and the test `test_h1_states_the_name_rule_and_the_part_number_range` pins it. O165a says the fixes reach H1, H2 and H3. |
| N8 | fixed | `plan_rest` says "rests on", r1's own key. Under T2 the same sentence says "in the plan" to a model that never wrote one. That is the text lens's D10, which the author proposes as fixed in part; I leave it to that lens. |
| N9 | fixed | Plan steps 2, 4 and 5 now carry S-3, N-4, N-d, N6, N-3, N-5, D12, C4 and A8. Two of their triggers can't fire as written; that is a new finding (D2-3), not a reason to keep N9 open. |
| N10 | fixed | The lens C evidence report is 2,682 words. Its Q2 to Q6 section matches the new file word for word by `diff`, and its Count section stays in place. Brief §5 quotes no history sentence. `test_the_round_1_reply_text_names_its_keys_in_the_schemas_order` holds the prose to `ROUND_KEY_ORDER`. T4's "with its own review" is back in brief §2. |
| A14 | open | The owner's: neither O165 nor O165a rules on pack 5's examples, which are still pack 4's. |
| S-8 | fixed | Brief §5: "the current object re-serialized from its spec in the arm's form (`r1p` under T2)". |

## Contract against code

- **Brief §5, the round:** "the geometry call's rules in its words, less the fault paragraph and, under T2, with the
  list open to change". This matches the probe's two diffs exactly. It describes what a round carries, not
  `texts_05.yaml`'s wording, so it restates nothing that file owns.
- **History lines:** "in `feedback.yaml`'s words, naming no code" points at the owner file and quotes none. The second
  copy N10 found is gone.
- **Brief §9:** "every other text file its calls are built from" names no file list. The list lives once, in
  `records.pipeline`'s docstring, which is the right owner for a mechanism. Plan §3 item 16 extends O164's ruled
  hashing rule to those files.
- **`specgen1c-run` v1 changing before any run:** `records.VERSION` stays 1. The repo holds no `specgen1c-run` file
  outside the tests (grep: only docs, `records.py` and `test_specgen1c_records.py`), so no record is orphaned and no
  migration or bump is owed. Once step P writes its first header the format is fixed, so this was the last free
  moment to change it.
- **`header_record` now deep-copies:** a header can't alias its caller's nested `texts` or `decoding`. A test shows the
  aliasing it removes.
- **Layering:** `texts.py` now imports `feedback.template_fields`. `feedback` imports only `parts` and `HERE`, so
  there is no cycle, and one template rule serves both readers. That is the right direction.
- **Word budgets** (`wc -w`):
  - Brief: 2,500, exactly at its budget (2,499 at HEAD).
  - Plan: 2,493 (2,307 at HEAD).
  - Fold table: 2,550.
  - Lens C evidence: 2,682.
  - Delta 1 reports: 2,779, 2,011 and 2,629.
  - Everything is within budget, but the brief has no room left: any further brief fold must cut as much as it adds.

## New findings

### D2-1. SHOULD-FIX: the pipeline's `texts` has no caller that fills it, and an empty map is accepted

`records.py::pipeline`, `records.py::_check_pipeline`; plan step 5 (`runset.py`).

- **What the code does:** `texts` is whatever the caller passes. `_check_pipeline` checks only that it is a mapping
  of strings to 64-hex values, so `{}` and `{"anything.txt": ...}` both pass (probe). No function says which files
  an arm's calls are built from, and nothing reads `Texts.sha256`.
- **What the plan does:** step 5's runner, the only future caller, doesn't mention `texts`.
- **Why the exit test doesn't cover it:** step 1b's "an edit to any text file changes the pipeline digest" is proven
  only on a hand-built map in the test.
- **Failure scenario:**
  - Step P's runner is written from the plan and passes `texts={}`, or only `texts_05.yaml`'s hash.
  - Between two batches, `sentences_1b.yaml` is corrected.
  - Both batches carry one pipeline digest, and the panel or a kept-pipeline carry-forward compares them as one
    pipeline. That is N5's original scenario, now behind a field that looks like it closes it.
  - The rule "a fix ships with a caller" applies: the field is capability until something fills it from the files.
- **Fix (unverified):** two small edits, either of which also needs a plan line.
  - Plan step 5 says the runner builds `texts` from the bytes of the files the arm's calls actually read: for B3 on
    pack 4, `sentences_1b.yaml` and `feedback.yaml`; under T2 also `texts_05.yaml`.
  - `_check_pipeline` refuses an empty `texts`.
  - Better still, one function returns an arm's text files with their SHA-256, the runner calls it, and step 5's
    exit test edits one file and sees the digest change.

### D2-2. SHOULD-FIX: O165a doesn't record the delta fold's own contract edits, which no ruling covers

`docs/design/decisions/npcs_and_sem/O165a-*.md`; brief §5 and §9; plan §3 item 16.

- **What changed without a ruling:** the delta 1 fold changed three contract points. None is cited to a ruling, and
  O165a doesn't list them.
  - Brief §5: a round now drops the geometry call's fault paragraph. My delta 1 N2 said this needed the brief to say
    so "with the owner's ruling".
  - Brief §9: the pipeline definition now covers every text file, not "the pack".
  - Plan §3 item 16: it extends the hashing rule O164 ruled "as written" to those files.
- **Why it matters:** O165a exists to say what went ahead without a ruling. It is dated before these edits and
  stops at the round 1 fold's changes. I think all three edits are right (the first makes the brief true to the
  round's text; the second closes N5).
- **Failure scenario:** a later session reads O164's "item 16 stands as written" and O165a's complete-looking list,
  and concludes that the §9 change, or the dropped fault paragraph, was ruled or was never made. This is the same
  provenance gap N4 named, one fold later.
- **Fix (unverified; a sentence or two):** add a (4) to O165a naming these three edits as the author's, made in the
  prompt delta's fold. Alternatively, put them to the owner with the open A14.

### D2-3. SHOULD-FIX: two deferral triggers name a dry run that no step plans, and two more name a count nothing records

Plan step 4, "Deferred here" (N-3); the fold table's D11 row; plan step 5, "Deferred here" (C4, A8).

- **The dry-run triggers:**
  - N-3 reopens on "a dry-run round that 'corrects' an orientation".
  - D11 reopens when "step 4's dry run shows a misread column". D11's trigger is in the fold table only, not in
    the plan.
  - Step 4 plans no dry run: its exit test runs a fake model. Plan and brief, grepped for "dry", mention one only in
    N-3's line.
  - So neither trigger can fire, which makes both silent drops.
- **The count triggers:**
  - C4 reopens "if [step P's] attempts repeat a cylinder's `out_of_range`".
  - A8 reopens "if they keep overlapping within a part".
  - Neither step 5's scorer nor step P's record is asked to count either, so these fire only if someone happens to
    look.
- **Failure scenario:**
  - Step 4 ships with fake-model tests only, so nobody sees a model read a grid column wrongly. T3 then runs on
    `view-1` with D11 and N-3 never reopened.
  - Step P's record is written without these two counts, so C4 and A8 stay closed whatever the data shows.
- **Fix (unverified):**
  - Plan step 4 adds a dry run: a handful of real rounds on dev prompts before T3, read by the author. Its N-3 and
    D11 lines then name it, and D11's trigger moves into the plan.
  - Plan step 5 asks step P's record for two counts: `out_of_range` retries by primitive shape, and within-part
    overlap faults repeated after their feedback. Each count gets a threshold that reopens its finding.

### D2-4. NIT: plan §3's heading still says every choice is ruled

`stage1c_plan.md` §3 heading: "Choices where the brief is silent (ruled: O164, O165)".

- **The conflict:** items 3, 11 and 15 now cite O165a, which says they are not ruled. The plan's first paragraph
  carries the right caveat ("unless O165a records it as the author's"), but the heading contradicts it.
- **Failure scenario:** a reader who jumps to §3 takes items 3, 11 and 15 as rulings.
- **Fix (unverified):** "(ruled: O164, O165; the author's where O165a says so)".

### D2-5. NIT: the brief dropped the view's two-hash-seed test without a record

Brief §5.

- **What changed:** at HEAD, §5 said the view "is tested for one output under two `PYTHONHASHSEED`s". The fold cut
  that sentence, apparently to fit the word budget. The test exists and the plan lists its spawn in
  `ALLOWED_SPAWNS`, and a test is a mechanism, so moving it out of the contract is right by the "design documents
  stop at the contract" rule.
- **What's missing:** the fold table doesn't say the sentence was removed. The brief's §9 scorer requirement still
  names two hash seeds, so a reader may think the view lost its guard.
- **Failure scenario:** a later edit deletes the view test as "not in the brief".
- **Fix (unverified):** one fold-table line, or the plan's step 1b exit test naming the view's two-seed check.

## Count

- **New findings:** 0 BLOCKER, 3 SHOULD-FIX (D2-1 to D2-3), 2 NIT (D2-4, D2-5).
- **Statuses:**
  - fixed: N1, N2, N3, N4, N7, N8, N9, N10, S-8;
  - deferred: N6 (trigger: step 4's `round.py`);
  - open: N5 (the binding has no caller; D2-1), A14 (the owner's);
  - rejected: none.
