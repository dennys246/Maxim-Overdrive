# Stage 1c prompt review, delta 2: Executor and Trust boundary (read-only, 2026-12-12)

The diff read is the staged fold of delta 1 (`git diff --cached` on HEAD 0306ccf), against the delta 1 report
`prompts_delta1_executor_trust.md` and the "Delta 1" section of `prompts_round1_fold.md`. Scope: `feedback.py`
(`template_fields`, `_texts_of`, `_shaped_1b`, `read_sentences_1b`), `texts.py` (`_fields`, `_dollars`,
`_list_example`, `_slots`, `_list_call`), `records.py` (`pipeline`'s `texts`, `_check_pipeline`, `header_record`),
`sentences_1b.yaml`, `feedback.yaml`, `view.py`, and the new tests; the plan's step 1b exit test.

**What I ran.** The suite on the staged tree: 306 passed; every source module in `spikes/specgen1c` at 100% branch
coverage (the one partial branch is `tests/conftest.py`'s `9->exit`, test support, not source). mypy: only stage 1b's
`jsonschema` stub error. ruff: clean. Probes and mutations ran from scratch files under the session scratchpad with
`PYTHONDONTWRITEBYTECODE=1`; each mutation edited one tracked file, ran the suite, and restored the file from a byte
copy. Afterwards `git diff` (unstaged) is empty and the index is as I found it; the two untracked files in `git
status` are the other delta 2 reviewers'. One side effect: the coverage run overwrote the ignored `.coverage` in the
worktree root.

## Mutations run (each restored; every red is a test failure, none a collection error)

| Mutation | First red |
|---|---|
| `template_fields` accepts a conversion or format spec | `test_the_sentence_file_is_refused_unless_every_sentence_names_its_slots` |
| `texts._fields` doesn't catch `ValueError` | `test_the_texts_file_is_refused_unless_it_holds_to_pack_5` (`{prompt`) |
| `_dollars` without `is_valid()` | same test, bare `$` |
| `_dollars` without the identifier subset | same test, `$other` |
| `_slots` without `_dollars` | same test, `scope: ... $nothing` |
| `_list_call`'s system text without `_dollars` | same test, bare `$` |
| `_list_example` doesn't catch `TypeError` | same test, the date |
| `read_sentences_1b` skips `_shaped_1b` | `test_a_malformed_copy_is_refused` |
| `_texts_of` drops the text check | same, `place_codes` |
| `spec_faults` read at depth 1 | the six-sentence pin (the shipped file is refused) |
| `_shaped_1b` without the code-list check | `test_a_malformed_copy_is_refused`, `world_outcome_codes` |
| `_shaped_1b` without the template check | same, `"primitive {primitive"` |
| `_shaped_1b` without the missing-keys check | same, `never_fed` (a `KeyError` then escapes) |
| `closing`, `parse_failure`, `world_outcome` not checked | same, `closing=3` |
| `_check_pipeline` without the `texts` check | `test_the_run_reader_refuses_what_isnt_its_format` |
| `pipeline` leaves `texts` out of the digest | `test_a_run_file_round_trips_and_its_key_is_the_briefs` |
| `header_record` copies shallowly | `test_the_run_reader_refuses_what_isnt_its_format` (the aliasing bites the reader tests too) |
| `over_budget` back to "weighs more than 500 kg." | the six-sentence pin |
| `out_of_range` back to "no thickness" | the six-sentence pin |
| `on_floor_mixed` back to "beside part names" | `test_a_refused_lists_message_names_its_parts_as_written` |
| the view's count back to "built n of m listed" | `test_the_stool_under_t2_reads_as_the_brief_lists_it` |
| stage 1b's `_reach_cm` also bounds a cylinder's low side (extent made unreachable) | `test_an_object_wider_than_300_cm_reaches_step_4_and_is_refused_over_budget` |
| stage 1b's `_reach_cm` refuses reversed `z_cm` (C4 made unreachable) | `test_a_cylinder_whose_top_is_below_its_bottom_reaches_step_4_out_of_range` |

The last two show the reachability tests are real: each goes red when the path it claims exists is closed.

## Probes re-run against the staged tree

- **S-b's seven probes** (`{prompt`, `{prompt!r}`, trailing `$`, `$other`, a date in an example's `on`,
  `{count:{index}}` in `part_line`, `$nothing` in a slot): each now `FileRefused`. Further probes, each `FileRefused`:
  NaN, infinity and NaN-in-`on` in an example (the list check refuses them), bytes and a set (not JSON),
  `{prompt.x}`, `{prompt[0]}`, `{}`, `{0}`, a lone `}`, `{count!s}`, a non-text slot, an integer slot key, `None`
  slots, list headings. Accepted and used without error (all four call builders run): `${functions}`, `$$x` in the
  system text, `$$`, `$$functions` and `$functions` in slot overrides, `$x` and `{x}` in the goal and a heading (the
  goal is appended verbatim; nothing formats it).
- **N-f's probes** and more on `sentences_1b.yaml`: `spec_faults` a list, a code's causes a list, a non-text cause,
  nested `rule_faults`, `place_codes` a list or `None`, `never_fed` a list of lists or a mapping, `world_outcome` a
  list, `parse_failure` `None`, `{x!r}`, a lone `{`, `{part:>3}`, `{part!r}`, a missing `version`, an empty file, a
  `None` or integer cause key: each `FileRefused`. Accepted: an empty `closing`, an unknown extra place code, and a
  missing place code (N2-c).
- **S-a under pack 5's `r1_h3` and arm B3** (the test uses pack 4's `r1`): the 300 cm board plus a cylinder centred
  on x = 0 reaches step 4 as `over_budget`, and the message is "over_budget: the object weighs more than 500 kg or is
  more than 300 cm across on some axis." A cylinder with `z_cm [10, 10]` reaches step 4 as `out_of_range` with the new
  sentence. A cylinder of radius 100 centred at the origin is refused `outside_extent`, a world outcome, not
  `over_budget`, so the extent sentence isn't misapplied there.

## Statuses (set by this reviewer, from the tree)

| Finding | Status | Evidence |
|---|---|---|
| S-a, A4 | fixed | `over_budget` names mass and extent; the extent test reaches step 4 with a light 350 cm object and goes red when stage 1b's reach check is made to close that path; the mass test holds; the count test checks both schemas' `maxItems` and refuses a 33rd primitive at step 1 under each. Correct for the local grammar lane. A third cause, the name's length, reaches step 4 on the hosted lane only: N2-a. |
| S-b | fixed | Every delta 1 probe and 20 more now refuse with `FileRefused`; seven mutations each turn a refusal test red. |
| N-a | fixed | `["floor", "floor"]` gives "a's on list names floor with other entries", tested; the old wording turns it red. |
| N-b | fixed | "2 built, at least 2 listed"; pinned by the stool view. |
| N-c | fixed | `CHANGED_FIXED` and `CHANGED_PLACE` pin all six texts; reverting `over_budget` or `out_of_range` turns the pin red (it was 0 red in delta 1). |
| N-d | deferred | Reason: today's only callers pass `read_parts` output; `list_message`'s docstring now states the precondition. Trigger: plan step 4 ("its `round-1` list read by `parts.read_parts`"), which fires when the round's list is first read. Accepted. |
| N-e | fixed | `out_of_range`: "a primitive whose end is not past its start on some axis"; reversed `z_cm` reaches step 4, and the test goes red when that path is closed. |
| N-f | fixed | `read_sentences_1b` holds the shape the frozen reader assumes before calling it; nine refusal tests; every mutation of the shape check is red. A residue that stage 1b's own design leaves to `sentence` time: N2-c. |
| C4 | deferred | The false reason is replaced in the Delta 1 section: rare (lens C counted one on B3 in k04), with a trigger that can fire, plan step 5: "if its attempts repeat a cylinder's `out_of_range`, C4 reopens". The fault is reachable on the baseline (my probe and the new test), and step P runs B3. Accepted. The round-1 table row still carries the old reason: N2-d. |
| N5 (lens A/W) | fixed in part | `texts` is in the pipeline digest and the reader refuses a malformed `texts` (two mutations red). Nothing holds which files it names or computes their hashes: N2-b. |
| `header_record` aliasing | fixed | `copy.deepcopy` for the pipeline and provenance; a shallow copy turns two tests red. |

## New findings

### BLOCKER

None.

### SHOULD-FIX

None.

### NIT

**N2-a. On the hosted lane, `over_budget` can be the name's length, and the message then says the object is too
heavy or too wide.** `spikes/specgen1c/sentences_1b.yaml::place_codes.over_budget` and its header comment ("both
causes a reply can reach here"). `r1_h3`'s name pattern allows at most 64 characters, which is exactly
`Budget.max_name_chars`, but JSON Schema's `pattern` searches and `$` matches before a final newline, so a 64-character
name plus `"\n"` passes the schema. Ran: `checked(..., B3, schema=r1_h3, grammar=False)` on a one-box object with such
a name gives `(4, 'over_budget', 'over_budget (name)')`, and stage 1b's `sentence` makes "over_budget (name): the
object weighs more than 500 kg or is more than 300 cm across on some axis." A local call can't produce it (the grammar
has no newline there), and a model would have to write a 64-character name, so the cost is tiny. It is the same root
cause as delta 1's N-d and its out-of-fold note (names held by a search). Trigger: the hosted lane (the final test).
Fix (unverified): hold a hosted reply's names by a full match before step 2, as `parts.read_parts` does for the list;
or have the comment say "on a local lane".

**N2-b. The pipeline's `texts` is not held to the files it must name, and nothing computes their hashes.**
`spikes/specgen1c/records.py::pipeline`, `::_check_pipeline`; plan step 1b's exit test ("an edit to any text file
changes the pipeline digest"). The docstring names three files (`texts_05.yaml`, `feedback.yaml`,
`sentences_1b.yaml`), but `_check_pipeline` accepts any mapping of names to hex, `{}` included, and only
`texts_05.yaml`'s hash is computed anywhere (`Texts.sha256`). Scenario: step 2's runner passes
`{"texts_05.yaml": texts.sha256}`; an edit to `feedback.yaml` between steps then leaves the pipeline digest unchanged,
two different feedback texts share one `SampleKey.pipeline`, and every record still reads. The exit test is true of
the digest function, not of a run. Since `pipeline` has no caller yet, this is a NIT. Trigger: step 2's runner, its
first caller. Fix (unverified): one function that hashes the three files the call texts are built from, and
`_check_pipeline` holding `set(texts)` to exactly those names.

**N2-c. A copy missing a place code is accepted and raises `KeyError` when that code fires.**
`spikes/specgen1c/feedback.py::_shaped_1b`. Ran: popping `place_codes.over_budget` reads cleanly; the first
`over_budget` fault then raises `KeyError` in stage 1b's `sentence`, which says so by design ("a code missing here is
a bug, raised loudly"). The shipped file is held by the six-sentence pin (it indexes every frozen place code), so only
an edited copy is exposed, and an unknown extra place code is accepted too. It contradicts `read_sentences_1b`'s "a
malformed copy is refused, never a traceback" only for this case. Fix (unverified): `_shaped_1b` holds
`set(place_codes)` to the frozen file's keys.

**N2-d. The round-1 table still states the two claims delta 1 showed false.** `prompts_round1_fold.md`, rows A4 ("The
test proves extent and count can't reach step 4 on stage 1c's paths") and C4 ("B3's grammar makes the fault
unreachable on the baseline"). The Delta 1 paragraph says both are false, but the rows don't point to it, so a reader
of the table alone is misled. Fix: append "(false; see Delta 1)" to each, or strike the claim.

## Counts

New findings: 0 BLOCKER, 0 SHOULD-FIX, 4 NIT (N2-a to N2-d). Statuses: fixed 9 (S-a, A4, S-b, N-a, N-b, N-c, N-e,
N-f, header aliasing); fixed in part 1 (N5); deferred and accepted 2 (N-d, C4); open 0.
