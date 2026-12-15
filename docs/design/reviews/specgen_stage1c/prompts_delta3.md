# Stage 1c prompt review, delta round 3: Executor, Trust boundary and the text as sent (read-only, 2026-12-12)

Diff reviewed: the fold of delta 2, the unstaged working-tree diff (`git diff`) on `phase6/specgen1c-step3` over
0306ccf, with delta 1's fold staged beneath it. Context: the three delta 2 reports and the "Delta 2" section of
`prompts_round1_fold.md`. Nothing under the sealed paths was opened. No tracked file was left changed; each mutation
and probe restored its file from a byte copy, checked with `cmp`.

## What I ran

- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q spikes/specgen1c/tests -p no:cacheprovider --cov=spikes/specgen1c
  --cov-branch`: 312 passed. The command exits non-zero: total 99.96% against `fail-under=100`, from one partial
  branch, `spikes/specgen1c/tests/conftest.py` line 9 (`9->exit`). Unchanged since 691a5dc, so not delta 2's; but the fold
  table's "312 tests pass" omits that this command fails. Every source module is at 100%.
- mypy (the brief's command): one error, stage 1b's `jsonschema` stub, as expected. `ruff check spikes/specgen1c`:
  clean. `scripts/lint_standards.py --base origin/main`: PASS, 0 findings. That covers O165a's record and the
  regenerated decisions index.
- Ten mutations, each restored. Every red below is an assertion failure, not a collection error:

| # | Mutation | Result |
|---|---|---|
| M1 | `_check_pipeline` without `set(texts) != names` | 2 red (`{}`, `other.yaml`) |
| M2 | `TEXT_FILES` without `SENTENCES_1B` | 56 red |
| M3 | `text_hashes` with `sha3_256` | 1 red |
| M4 | `_shaped_1b`'s place-code check removed | 2 red |
| M5 | the same check weakened to "a superset of stage 1b's codes" | 1 red (the extra-code case) |
| M6, M7 | "the fewest primitives" put back to "how many" in the list call, then in the round | 1 red each |
| M8 | the round's bounded removal put back to "add, remove or change parts" | 1 red |
| M9 | `failed_m1` put back to "the rules above" | 1 red |
| M10 | "in the plan" put back into `plan_rest.floor` | 1 red |

- **Probe, load against hash:** call `feedback.load_sentences_1b()`, edit `sentences_1b.yaml`, then call
  `records.text_hashes()`. The loaded sentence is still the old one ("weighs more than 500 kg"), and the hash is of
  the edited bytes. See F1.
- `wc -w`: the plan is at 2,497 words against its 2,500 budget. The brief is unchanged by delta 2.

## Statuses (set by this reviewer, from the tree)

| Finding | Status | Reason |
|---|---|---|
| D2-1 | fixed | `_check_pipeline` now requires exactly `texts_05.yaml`, `feedback.yaml` and `sentences_1b.yaml`, each with 64 hex characters. `{}` and a partial map are refused (M1). `text_hashes()` supplies all three names. The runner is still unwritten, but a runner that leaves a file out now writes records the reader refuses. F1 and F2 are residuals of the same field. |
| N2-b | fixed | Same as D2-1. |
| D2-2 | fixed | O165a (4) names the fault paragraph a round leaves out (brief §5) and the wider pipeline digest (brief §9, plan item 16) as the author's. The delta 2 fold's own exact-names rule goes beyond "built from" (F2) and isn't recorded. |
| D2-3 | fixed in part | C4 and A8: step 5 has step P's record count repeated `out_of_range` and overlap messages over 2,000 characters, and either count can fire. On B3 any `out_of_range` comes from a cylinder (E7's reasoning), so the scorer can count it from raw replies. N-3 and D11: the dry run is conditional, "with the owner's go". Without that go, nothing fires (F4). |
| D2-4 | fixed | The §3 heading names O165a's items as the author's. |
| D2-5 | fixed | Step 1b's exit test names the view's two-hash-seed check. |
| E1 | open, correctly | The sentence is still "more than 500 kg or more than 300 cm across", the cue to shrink the object. But the fold table frames the choice as either changing a stage 1b check or keeping this sentence, and there is a third option: change only the text. Step 2 caps every primitive's high side at 300 cm on every axis (`reply.py::_reach_cm`: box max, cylinder centre plus radius, cylinder top). So on stage 1c's paths an object more than 300 cm across must have a primitive reaching below 0. A sentence such as "the object weighs more than 500 kg, or a primitive reaches below 0 cm on some axis" is true and doesn't point the model at shrinking. Unverified: not run against the extent test. The owner should see all three options, listed with A14. |
| E2 | fixed | The T2 scope bounds removal: only a part the request doesn't name and the object can do its job without. M8 shows the test can fail. What remains is the incentive in `rounds.replaces`, a check outside the text; T2's labels for missing parts would show it. |
| E3 | fixed | "the object it would have replaced" is true in every round (M9's sibling assertion). |
| E4 | fixed | "the rules in the instructions" (M9). |
| E5 | fixed in part | The count half is fixed: one phrase in the list call and in the round (M6, M7). The `source` half is open. The round still shows the list as `geometry_t2.part_line`, which has no `source`, so a copied part's `source` must be guessed again. The fold's "source is defined beside it" says what `source` means, not what each part's `source` was. Fix (unverified): add `{source}` to `part_line`. |
| E6, D10 | fixed | Neither `plan_rest` sentence says "in the plan" any more (M10). The sentence reads true under T2 (the list's `on`) and without T2 (the plan's `rests_on`). |
| E7 | rejected (no change), accepted | The lens asked for no fix, and C4's trigger now has a count behind it (D2-3). |
| N2-a | deferred, but the trigger names the wrong field | Plan step 4 carries it, so the trigger can fire. But the plan says "as hosted r1 plan names must be". The defect is the object's `name`: `r1_h3` allows up to 64 characters, `Budget.max_name_chars`. A plan part name is capped at 24 and can't reach `over_budget` (F3). |
| N2-c | fixed | Copied place codes must equal stage 1b's set. A missing code and an extra code are both refused (M4, M5). |
| N2-d | fixed | Rows A4 and C4 are marked "(claim false; see Delta 1)". |
| D11 | deferred, conditionally | It is now in plan step 4, behind the owner's go (F4). |

## New findings

0 BLOCKER, 1 SHOULD-FIX, 4 NIT.

### SHOULD-FIX

**F1. `text_hashes` hashes the files when it is called, not the bytes the calls were built from.**
`spikes/specgen1c/records.py::text_hashes`; `feedback.py::load_sentences_1b`, `::load_sentences` (both `@cache`).
- **What the code does:** the loaders read each file once, at first use, and keep it. `text_hashes()` reads the
  files again whenever it is called. The probe shows the two can differ: the loaded sentence was the old one, and
  the hash was of the new bytes. `Texts.sha256` and `Pack.sha256` also read their file separately from the YAML read.
- **Failure scenario:** R&D edits the text files between batches (that is how step P and T1 work).
  - A batch runs for hours on the local model.
  - The runner writes the header with `text_hashes()` at the start, but `sentences_1b.yaml` loads lazily at the
    first fault.
  - The author saves the next batch's edit to `sentences_1b.yaml` mid-run. The record then names bytes that no
    call used.
  -
  - Two batches fed different sentences share one pipeline digest, or one batch splits in two. That is N5's
    scenario again, reached through timing.
- **Trigger, if deferred:** step 5's runner, the first caller. Better to fix it now, while `text_hashes` has no
  caller.
- **Fix (unverified):** one read per file. Each loader keeps the SHA-256 of the bytes it parsed, as `Texts` does but
  from the same read. `text_hashes` takes the loaded objects, not the paths, and the runner loads everything before
  the first call.

### NIT

**F2. The exact-names rule makes step P's records name files their calls never read.**
`spikes/specgen1c/records.py::_check_pipeline`, `TEXT_FILES`; O165a (4) and brief §9, "every text file a call is
built from".
- **What step P reads:** step P runs B3 on pack 4 and on pack 5, both fed `sentences_1b.yaml` (plan step 5).
  Neither arm has a list call or rounds, so, as the plan describes them, neither reads `texts_05.yaml` or
  `feedback.yaml`.
- **What the reader requires:** all three names. So every step P record claims its calls were built from all three
  files, which the brief's wording doesn't support.
- **Failure scenario:** step 3 or 4 edits `texts_05.yaml` (T2's or T3's text) while step P is running in batches.
  B3 on pack 4 before the edit and after it gets two pipeline digests, though every call it made is
  byte-identical. The panel and any pooling by pipeline then split one arm in two.
- **Fix (unverified):** either define the rule as "every stage 1c text file, read or not" in O165a (4) and the
  `pipeline` docstring (it over-splits, but never merges, and the cost is stated), or key the required set by the
  arm's calls (`sentences_1b.yaml` always; the other two only under T2 or rounds).

**F3. N2-a's deferral names plan names; the defect is the object's name.**
`docs/design/research/specgen_spike/stage1c_plan.md`, step 4, "Deferred here".
- **The text:** "as hosted r1 plan names must be (N-d, N2-a)".
- **The facts:** `pack_05.yaml`'s object `name` pattern allows 64 characters (5 × 12 + 4), equal to
  `max_name_chars`. A plan part's pattern allows 24 (8 + 1 + 7 + 1 + 7).
- **Failure scenario:** the step 4 author holds plan part names to a full match, ticks off N2-a, and a hosted
  64-character object name plus a newline still reaches `over_budget (name)` with the mass-or-extent sentence.
- **Fix:** "the object's name and the plan's part names, held to a full match on the hosted lane".

**F4. The dry run that fires N-3 and D11 is conditional, with no fallback.**
Plan step 4: "with the owner's go, R's rounds dry-run on three dev prompts".
- **The gap:** the fold table says "(owner's go)", but no record shows the go was given, and no open question
  puts it to the owner. Without the go, both triggers are dead, which is D2-3's defect again.
- **Fix:** either cite the go if it was given, or list it with E1 and A14 as an owner question and say what
  reopens N-3 and D11 without it (for example, T3's not-yes labels naming orientation or the grid).

**F5. "The fewest primitives" can read as an instruction to minimise.**
`spikes/specgen1c/packs/texts_05.yaml`, `list_call` "count" and `round.slots_t2.reply`.
- **The risk:** "count: the fewest primitives (boxes or upright cylinders) the part will be built from" can be read
  as "build each part from as few primitives as you can", or as "write the smallest count that could work".
- **The cost:** a lower count weakens `parts_count`, the one check T2 adds for a part built short. Example: "legs,
  count 1" where four were meant, so three missing legs never fire the check. This is unmeasured; it is a text
  risk of the kind the round 1 review found in pack 4's scale-down clause.
- **Fix (unverified):** keep "how many primitives the part will be built from, 1 to 8" and let the later bullet
  say "at least its count". A planned number that is a floor for the build is one consistent meaning.

## Checked and sound

- No import cycle: `records` imports `feedback` and `texts`, and neither imports `records`.
- `_shaped_1b`'s new check runs after `place_codes` is accepted as a mapping; a refusal of stage 1b's frozen file
  would name that file, loudly. Its tests edit only copies under `tmp_path`.
- The `TEXTS` fixture names the same three files as `TEXT_FILES`, and a test asserts it.
- O165a (4) is accurate for delta 1's fold and passes the lint.
