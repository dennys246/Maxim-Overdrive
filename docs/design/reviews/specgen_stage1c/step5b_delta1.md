# Step 5b, delta round 1 (fold 2d22500 on 2687b6f)

Reviewer: one reader for the delta, every lens of round 1 (Executor, Architecture and Wire integrity, Trust boundary
and Determinism). Tree: the export of 2d22500 (`<scratchpad>/rev5b_d1/tree`); the diff is
`git -C <worktree> diff 2687b6f 2d22500`, read only. Runs and mutations were made in copies (`<scratchpad>/rev5b_d1/work`,
`fix`, `mut/<name>`, `js`), with `<worktree>/.venv` read only, `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`, from
`spikes/`. I did not open any sealed path. No network, API or LLM call.

Baseline: `test_specgen1c_scorer.py` and `test_specgen1c_labels.py` gave **85 passed**. I did not run the slow
`test_specgen1c_scorer_check.py` (it needs git; the export has none).

**Summary.** No BLOCKER. Of the 37 round-1 ids, 32 are `fixed`, 2 are `rejected` with reasons I accept, and 3 are
`open` (S6/E12: the deferral has a reason but no trigger; trust N4: half done). The load-bearing
claims hold: the draw digest binds key, labels, items (through the page's header) and browser storage to one draw; a
swapped, renumbered or re-stepped key is refused; the panel exemptions don't let a batch run or another panel
definition through; C1's new numerator and denominator follow brief §7 and stage 1b's C1. New: **one SHOULD-FIX**
(the header's new `draw` field reaches the page's script unvalidated: a script injection the set-name regex
used to prevent) and **four NITs**. Every Python guard the fold added that I broke went red; every JS guard it added
survives the whole suite, which is S6's point, now larger.

## Status of round 1's findings (set by this reviewer, from the tree)

| Id | Status | Evidence |
|---|---|---|
| S1 | fixed | `labelpage.py::LINE` escapes U+0085, U+2028, U+2029; JSON.stringify already escapes U+0000–U+001F, so every other `str.splitlines` separator (VT, FF, FS, GS, RS) is covered. Ran: the page's own save (node, the built page's handlers) of a note `a b\u0085c`, then `read_labels`: accepted. Not guarded by a test (see S6). |
| S2 | fixed (text level) | Header line exact, every row `line(r) === lines[n]`. Ran in node: blank line, two final newlines, duplicate key, spaced JSON, CRLF, `1.0` all refused (author's 19 plus my 8 variants). Two byte-level gaps remain: new NIT D1-N1. |
| S3 | fixed | A `rater: judge` header and another draw's header are refused by the exact header comparison (ran, node). |
| S4 | fixed | `scorer.py::read_label_sets` refuses `rater != "owner"`; test `test_a_judges_labels_are_refused_for_rnd`; mutation red (table). |
| S5 | fixed | (1) key swap/renumber: `read_key` re-derives the blind order, mutation red. (2) labels of another draw: `read_labels` draw check, mutation red. (3) browser store: `KEY`/`NOTES_KEY` carry 16 hex of the draw. (4) a label of another batch: `read_label_sets` batch check, mutation red. Draw is the SHA-256 of the key rows, ids included, so it fixes ids-to-samples exactly. New SHOULD-FIX D1-S1 on the field itself. |
| S6 | open | Deferred in the plan with a reason (no node in the gate, the owner's toolchain call) but **no trigger** ("before step P's labels close" binds to the panel page only). The risk grew: the fold's three new JS guards (escape, canonical lines, exact header) each survive mutation with the suite green. Becomes `deferred` once a trigger is named and the owner rules on node. |
| SF-1 | fixed | `runsets.py::load`: a panel run skips the instrument-hash check and the moved-tree refusal; its draw is still re-derived on this tree and compared (`_check_draw`), moves are named in `rescored_on_a_moved_tree`. Holes checked below (§ panel). Test `test_a_panel_run_shown_at_a_later_step...`; both exemption mutations red. |
| SF-2 | fixed | `scorer.py::draw` refuses `rs.incomplete` and fewer than two pipelines; mutations red. |
| SF-3 | fixed | As S5 (2), (3). |
| SF-4 | fixed | As S4. |
| SF-5 | fixed | `labelled` takes only samples of batches whose set was read; result names `label_sets`; mutation red. |
| SF-6 | fixed | `check` copies the checked output to `--out` on PASS only; unit test asserts both; mutation red. |
| E1 | fixed | As S4. |
| E2 | fixed | yes and not-yes count only candidates' labels; mutation red. |
| E3 | fixed | `test_a_c1_candidate_passes_m1_with_no_m2_flag_and_no_step_5_fault`; step-5 mutation red. |
| E4 | fixed | The drift test is parametrized over all seven fields (`frozen`, `src_tree`, `lockfile`, `data_sha256`, `spike_tree.stage1`, `spike_tree.stage1c`, `files`), which are exactly `drift`'s `TREE`, `SPIKES` and `files` (read). |
| E5 | fixed | Test drives `Recorded` with seed+1 and expects the S-1 refusal, and checks the record reader's schedule refusal (read; matches the code). |
| E6 | fixed | `_runs1c.Scripted` answers a 400 overflow; `test_a_context_overflow_is_replayed...` asserts overflows occurred and replay agrees; overflow-branch mutation result in the table. |
| E7 | fixed | Counts pinned through `outcomes.outcome` and `pipeline_counts` with distinct values (not through a run file, as the fold says). |
| E8 | fixed | New `test_a_retrys_request_is_held_to_the_run_as_the_first_is` matches `call 1: ... isn't the one the run sent`. The old test keeps its misleading name (cosmetic). |
| E9 | fixed | As SF-5. |
| E10 | fixed | `Rederived.scored`, `list_faults`, `Outcome.stratum`, `list_faults` removed; no reader left (grep). |
| E11 | fixed | As SF-6; a missing `--out` directory is refused in `main` before `check`. |
| E12 | open | As S6. |
| E13 | fixed | `read_key` refuses a row of another step; `read_label_sets` refuses a label of another batch; both mutations red. |
| N-1 | fixed | As E6. |
| N-2 | rejected (author) | Reason accepted: the round branch is T2's until O182 is built; the assert now says so. The other half of N-2 (`scored_object` re-states each loop's check) is not addressed and stays a NIT for whoever builds O182. |
| N-3 | fixed | As E10. |
| N-4 | fixed | `main` loads, scores, draws as three steps. |
| N-5 | fixed | `set_batch` reads `draws.R_AND_D` and `max_batches`. |
| N-6 | fixed | Every `noqa` and the `type: ignore` say why; `write_set`'s docstring says what the sheet is for. |
| N-7 | fixed | Missing run file refused (`scorer.load`); a missing labels directory was already a `FileRefused` (`read_jsonl` catches `OSError`). |
| N-8 | fixed | Plan: the exit test's last clause deferred with the panel page; §2 lists the new spawns. |
| Trust N1 | fixed | Sibling directory and one rename; tested with a failing last file. The comment overstates the race: new NIT D1-N2. |
| Trust N2 | rejected (author) | Reason accepted: an extra call key is counted as `verdicts_disagree`; a later format bumps the header's `version`, which the reader refuses. |
| Trust N3 | fixed | `math.fsum` in `outcomes.outcome` and `pipeline_counts`. |
| Trust N4 | open | Only `scorer.check`'s grandchildren got `PYTHONDONTWRITEBYTECODE=1`. N4 was about the slow test's own spawns: `test_specgen1c_scorer_check.py`'s `env` is still PATH, HOME, PYTHONPATH, so its `--draw` children and the `--check` parent still write `.pyc` into the tree. NIT. |

## Checks asked for

**Does the draw bind labels, key, items and storage to one draw?** Yes. `write_set` computes `_key_digest(key_rows)`
once and writes it into all three headers; `read_key` recomputes it from the rows; `read_labels` requires the labels'
draw to equal the key's; the page copies the items' draw into `HEADER` (saved into the labels) and into the storage
keys. So items of draw A with a key of draw B produce labels the scorer refuses. A redraw with the *same* candidates
gives the same digest, which is correct (same ids, same samples). Residual: the items' content is not in the digest
(a rescore that changed a candidate's scored object but not the candidate set keeps the draw). Labels then judge the
old picture; `labelled_not_candidates` doesn't see it. Low weight (replies are replayed, so the scored object only
moves when a check moves); I note it, not a finding.

**Can a redraw or swapped key slip through?** Not without recomputing the header digest *and* keeping the blind
order, which a swap breaks (ids are fixed by the samples' SHA-256). A hand-built key with other samples and a
matching digest is a deliberate forgery; it is then still held to the runs' samples and to its set's batch.

**Is the page's resume at least as strict as `read_labels`?** On decoded text, yes (driven in node, 27 variants). On
bytes, no: D1-N1.

**Panel exemptions.** A batch run can't pass as a panel: `kind` comes from the header's `step`, mixing kinds is
refused, and a panel-stepped file must hold the panel's re-derived draw and only its samples. A panel run of a
different panel definition (`panel.yaml`, the instrument's panel seed) fails `_check_draw` ("isn't the one this
tree's instrument makes"), which the new test exercises (`seeds` edited). An instrument edit that changes only checks
is rescored and named (via `spike_tree.stage1c`, which covers `instrument.yaml`); an edit that changes the prompt text
is refused by S-1. No hole found. The cost is that a panel run made on another lockfile or `src/` is rescored
silently except for the `rescored_on_a_moved_tree` entry; that is the O187 (2) reading the author chose, and it is
named, so I don't count it.

**C1 per brief §7.** Stage 1b's C1 is M1, no M2 flag, labelled yes, no step 5 fault, i.e. yes among current C1
candidates; brief §7 reads "its yes rate over the step's batches". The fold's `yes / samples of the batches whose
sets were read` is that rate over the labelled batches, with `label_sets` naming them. Correct. Edge: a set whose
labels file holds no row is left out of `sets` (and its candidates out of `unlabelled_candidates`); harmless and
visible in `label_sets`.

**`write_set`'s sibling-then-rename.** Sound for a crash or exception mid-write (the temporary directory is removed;
test). The comment's race claim is wrong (D1-N2).

**Plan.** 2,484 words by `check_plan.py`'s rule (`len(text.split())`), ≤ 2,500 (was 2,449). The 5b bullet, "Deferred
here" and §2 agree with the code, except that S6's deferral names no trigger (S6 above).

## New findings

### D1-S1. SHOULD-FIX: `labels.py::rows` / `labelpage.py::substitutions`: the new header field `draw` reaches the page's script unvalidated

`rows()` checks only that `draw` is a string. `substitutions` pastes `draw.removeprefix('sha256:')[:16]` raw into two
JavaScript string literals (`KEY`, `NOTES_KEY`), and `json.dumps(head)` (which doesn't escape `</`) into `HEADER`.
Round 1 listed "no set name can carry a path or markup trick" among the checks that held, because `label_set` is
regex-bound; the fold added a field with no such bound.
**Failure scenario (ran):** an `items.jsonl` whose header draw is `sha256:a"+alert(1)+"x</script><b>x` builds without
refusal; the page holds `const KEY = "specgen1c-labels-P-b01-a"+alert(1)+"x</", ...` (code runs when the owner opens
it) and a raw `</script>` in `HEADER` (the script element ends early). The items file is ours, so this needs a
hand-edited or foreign file, but it is the same class round 1 credited the set-name regex with closing.
**Fix (verified):** in `labels.rows`, refuse a draw that isn't `sha256:[0-9a-f]{64}`. Ran in `<scratchpad>/rev5b_d1/fix`:
the crafted file is refused ("draw ... isn't a sha256 digest"), and `test_specgen1c_labels.py` plus
`test_specgen1c_scorer.py` pass (85). Add a row for it to `test_a_labels_header_outside_the_format_is_refused` and an
items-file case.

### D1-N1. NIT: `labelpage.py::_LOAD`: a BOM or invalid UTF-8 passes the page and not `read_labels`

`f.text()` (Blob) decodes by the Encoding spec: it strips a leading BOM and replaces invalid bytes with U+FFFD. Ran
with node's `buffer.Blob` in place of the harness's `readFileSync(..., "utf8")` (which keeps the BOM, so the fold's
"a BOM is refused" holds only in that harness): a BOM-prefixed file and a note holding byte `0xFF` are both
**accepted** by the page and refused by `read_labels`. Also, a row with its keys in another order is accepted by both,
though the docstring says only lines "the save would write". Harm is small: a re-save writes clean lines, but a bad
byte in a note silently becomes U+FFFD. Fix (unverified): read `await f.arrayBuffer()` and decode with
`new TextDecoder("utf-8", {fatal: true, ignoreBOM: true})`, refusing on a BOM or a throw; or correct the fold note and
docstring.

### D1-N2. NIT: `labels.py::write_set`: "the rename refuses an out_dir made meanwhile" is half true

Ran (macOS, `Path.rename`): renaming a directory onto an existing **empty** directory succeeds (POSIX `rename`
replaces it); onto a non-empty one it raises `OSError` (`ENOTEMPTY`), not `FileExistsError`, so `scorer.main` shows a
traceback. Only a race between the `exists()` check and the rename reaches either, so a NIT. Fix (unverified): correct
the comment, or catch `OSError` at the rename and raise `FileExistsError`.

### D1-N3. NIT: `labels.py::set_batch` reads the instrument on every header

`set_batch` calls `load_instrument()` per call (each `rows()` and `read_key`), so the label readers now depend on
`instrument.yaml`'s `max_batches`, which is frozen per step: a later step's instrument with a lower bound would refuse
an earlier step's sets. Not reachable today; noted so the next instrument edit checks it.

### D1-N4. NIT: S6's deferral has no trigger, and the fold widened what it leaves unguarded

Covered as S6's status. Mutations below show that the escape (S1), the canonical-line check (S2) and the exact
header (S3) can each be deleted with the suite green. The fold note's "checked by hand" is real (I reproduced it), but
nothing reruns it. Fix (owner's call): name the trigger, e.g. "before step P's labels close", beside the panel page.

## Mutations (each in its own copy; result over the named file, `-x`)

| Mutation | Guards | Result (failing test) |
|---|---|---|
| `read_key` draw-digest check off | S5 | RED (`test_a_key_not_as_its_draw_wrote_it_is_refused[...digest...]`) |
| `read_key` blind-order check off | S5 (1) | RED (same test, blind order) |
| `read_key` step check off | E13 | RED (same test, step T1) |
| `read_labels` draw check off | S5 (2), SF-3 | RED (`test_labels_of_another_draw...`) |
| `write_set` `exists()` check off | Trust N1 | RED (`..._never_half_written`) |
| page storage key without the draw | S5 (3) | RED (`test_the_page_offers_yes...`) |
| page `LINE` regex without U+2028 | S1 | **GREEN** (38 passed) |
| page canonical-line check off | S2 | **GREEN** (38 passed) |
| page exact-header check off | S3, S5 | **GREEN** (38 passed) |
| panel instrument exemption removed | SF-1 | RED (`test_a_panel_run_shown_at_a_later_step...`) |
| panel drift exemption removed | SF-1 | RED (same) |
| yes counted on non-candidates | E2 | RED (`test_c1_is_over_the_labelled_batches...`) |
| C1 over every batch read | SF-5, E9 | RED (same) |
| only sets with labels: `read.add` removed | SF-5 | RED (`test_a_batch_draws_its_c1_candidates...`) |
| rater check off | S4, SF-4, E1 | RED (`test_a_judges_labels_are_refused_for_rnd`) |
| label-batch check off | E13, S5 (4) | RED (`test_labels_of_another_batch...`) |
| `draw` incomplete check off | SF-2 | RED (`test_a_draw_is_one_batchs...`) |
| `draw` two-pipelines check off | SF-2 | RED (same) |
| `check` doesn't copy to `--out` | SF-6 | RED (`test_check_hands_its_children...`) |
| overflow replay branch dead | E6, N-1 | RED (`test_a_context_overflow_is_replayed...`) |
| `c1_candidate` without step 5 | E3 | RED (`test_a_c1_candidate_passes_m1...`) |

Every Python guard the fold added that I broke went red; the three JS guards survived.

## What I ran

- Both 5b test files on the export: 85 passed; again with the D1-S1 fix: 85 passed.
- Node: the built page's save and load handlers (the author's harness, its file read switched to node's `Blob.text()`
  to match a browser) against 8 new variants and the judge and other-draw headers; `read_labels` on each.
- `Path.rename` onto empty and non-empty directories (D1-N2).
- The crafted items file through `labelpage.build`, with and without the fix (D1-S1).
- `check_plan.py`'s word rule on the plan.
