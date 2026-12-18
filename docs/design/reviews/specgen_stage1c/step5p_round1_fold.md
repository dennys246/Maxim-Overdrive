# Step 5 panel page, round 1: the folds (author's account; statuses are the delta reviewers')

Round 1 read 2b8df1a with five lenses: Executor, Architecture, Wire integrity, Trust boundary, and Client and
rendering. Their reports are `step5p_round1_*.md`. Totals: 2 BLOCKER, 14 SHOULD-FIX, 19 NIT, several of them the
same defect found by more than one lens. The fold is the commit after 2b8df1a.

**Corrections of the author's own claims, first.**
- `closed.py`'s docstring narrowed O189 (1) to fit the code ("closing before a batch runs ends the step there").
  The author told the owner in conversation that the narrowing was harmless. It wasn't. A batch that ran but wasn't
  closed on could still be drawn, labelled and scored after the panel was seen. Architecture A1 caught it.
- 2b8df1a placed the record where the spike tree's digest reads it. The commit message didn't see that cost: every
  close would drift every run (Wire SF-1).

Each status below is the delta reviewer's, read from the tree (`step5p_delta1.md` to `step5p_delta5.md` for folds 1 to 5).

| Finding (lenses) | What the fold does | Status |
|---|---|---|
| A step's panel column comes from the operator's `--step` (Trust B1, Wire SF-2, Exec SF3) | Owner's ruling O189 (3). `pipelines.yaml` v2 adds `step`, inside the pipeline's digest (run format v2). `runset._check_step` refuses a panel run at another step and a batch of an earlier step. `runsets._check_step` holds a run file to the same rule. Tests: runner, reader (`test_a_run_file_at_another_step_than_its_pipelines_is_refused`) | fixed (delta 1) |
| A step closes on whichever runs are given; its other batches can still be labelled after the panel (Arch A1, Wire SF-3, Trust S1, Exec SF2) | Guarded where labels are used. `closed.check_sets` refuses a set of a closed step it didn't close on, in `scorer.load` and `labelpage.build`. `scorer.close` needs each set's blind key to equal the C1 candidates of the runs given. The author claimed this meant every pipeline's run was present; that was false (D1, below) | open (delta 1), merged into D1 |
| The record sits inside the spike tree's digest (Wire SF-1, Trust S2) | Moved to `spikes/specgen1c/state/closed.yaml` (`closed.CLOSED_IN_TREE`). `test_closing_a_step_moves_no_runs_provenance` checks that the digest ignores the record and still sees the instrument | fixed (delta 1) |
| The shipped-record test asserts the record is empty, so the owner's close commit would fail the gate (Exec SF1) | It now asserts the record reads and is exactly as its writer writes it | fixed (delta 1) |
| The rule is restated in six places (Arch A2) | O189 is its one owner. `closed.py`, `closed.yaml`, `scorer.py` and `panelpage.py` point to it | fixed (delta 1) |
| The strip's one scale isn't guarded (Exec SF4, M9) | Static pins of `radius = rowR`, the parts radius, the forced caster and the restore. The page's script runs in no gate (S6, the owner's open question) | fixed, static pins (delta 1) |
| Each row change costs 2N+1 `loadItem` calls (Client S1) | The row radius comes from the parts (`primR`, the reviewer's verified rule), which removes one pass. The remaining N+1 `loadItem` calls still redraw the main view and the thumbnails each time. That cost is left as is, about half of the measured one, and not measured again | deferred (delta 1; trigger: a step with 4 or more columns in a row, or a lag the owner reports) |
| A row with no object is unreachable and vanishes (Client S2) | Rows carry a `label`. A notice names every row with no object (`test_a_row_with_no_object_is_named_not_lost`) | fixed (delta 1) |
| The strip follows x-ray and units (Client S3) | The strip forces the caster, restores x-ray afterwards, and draws no rulers (also Client N1), so units don't apply to it | fixed (delta 1) |
| `<!--` in data stops the script (Trust N1) | `_json` escapes every `<` as `<`. The test counts `<!--` against the template's | fixed (delta 1) |
| A missing record is a traceback (Trust N3) | `read_closed` refuses it | fixed (delta 1) |
| A missing anchor or a bad `--out` is a traceback (Exec N1, N2) | Both are refusals; tested | fixed (delta 1) |
| The guide claims "B3 first", which holds only by name (Exec N3) | The guide and docstring now say what the code does: step, then name | fixed (delta 1) |
| The counter counts items; the current column scrolls off (Client N4, N2) | The counter reads `row r of R, <id>`; the current column scrolls into view | fixed (delta 1) |
| The pyproject comment "they reach no private name" is false (Wire NIT) | It now says a private name is reached only under a `noqa`. The comment was already false on 5b | fixed (delta 1) |
| `RunSet.shows` default; `check_open`'s unused `c` (Arch A3, A5) | Both removed. The author first wrote here that batch run sets have no `shows`; that was false, because `load` passes it for every run set | fixed (delta 1) |
| `build` draws the panel rows with `R_AND_D[0]` as a placeholder step (Arch A4) | Not changed: the rows don't depend on the step, and the draw's own refusal guards a step that isn't R&D | deferred (delta 1; trigger: the panel draw depends on its step) |
| Private `_stage1_page` and `_gone` reached from two pages (Arch A6) | Not changed: stage 1b's module is frozen, and the build refuses loudly | rejected (delta 1: stage 1b is frozen, and the build refuses any anchor count but 1) |
| Unused `closed` key in `--out` (Wire NIT) | Kept: it is the owner's record of what a close did | rejected (delta 1: it records what the close did) |
| Trust N2: a hand-written record is indistinguishable | Not folded in fold 1 | open (delta 1), merged into D1 |
| Exec N4: "refused before any call" is loosely guarded | Not folded | deferred (delta 1; trigger: any reordering of `runset._start`) |
| Client N3: labelling wording left on screen | Not folded | deferred (delta 1; trigger: the owner's first look at a real panel) |

Mutations of the fold's guards: each guard broken alone turned its tests red, 17 of 17 (`<scratchpad>/panel/mut2.py`).
Checks: 797 spike tests pass at every tier; mypy strict (only the known jsonschema stub error); ruff; the
determinism and isolation tests; `lint_standards --base origin/main`; `lint_paths`. In headless Chrome the rebuilt
page threw no script error, and it shows the strip without rulers, the row counter and the empty-row notice.

## Fold 2, for delta 1 (`step5p_delta1.md`)

**Correction first.** Fold 1's text claimed, in O189, in `scorer.close`'s docstring, in its commit message and in
the table above, that the key check meant "every pipeline's run is there". It proved only that the runs given were
the runs the set was drawn from. Delta 1 reproduced both routes past it.

| Finding | What fold 2 does | Status |
|---|---|---|
| D1 BLOCKER: the record names sets, not what they closed on (also Arch A1, Trust N2) | `specgen1c-closed` v2 records evidence: per closed step its pipelines' digests, per set its draw and labels digests (`closed.Seal`). Route 1: `check_runs` in `scorer.load` refuses a batch or pipeline the step closed without, and `panelpage.columns` shows no such pipeline. Route 2: `check_unlabelled` in `scorer.draw` and `labelpage.build` refuses any set of a closed step, and `check_labels` in `read_label_sets` scores a set only as sealed. O189's "How (1) is held" and `scorer.close`'s docstring now say this. `--check` hands its children the parent's record (`--closed-record`) | fixed (delta 2: both routes refused on the shipped CLI paths) |
| D2 NIT: `scrollIntoView` may scroll the page | Not folded | deferred (delta 3; trigger: the owner's first look at a real panel, when P closes) |
| D3 NIT: `primR` copies the template's rule, pinned to nothing | Not folded | deferred (delta 3; trigger: the node-in-the-gate branch, O192 (1)) |

Mutations of fold 2's guards, each broken alone (`<scratchpad>/panel/mut2.py`), 7 of 7 red: `check_runs`'s batch
and pipeline refusals, `check_labels`' seal, `check_unlabelled` in the draw and in the label page, the panel's
membership check, and the record handed to `--check`'s children. Checks: the spike tests at every tier, mypy strict
(only the known jsonschema stub error), ruff.

## Fold 3, for delta 2 (`step5p_delta2.md`)

Delta 2 set D1 fixed and re-ran fold 2's 7 mutations, all red.

| Finding | What fold 3 does | Status |
|---|---|---|
| S1 SHOULD-FIX: `--closed-record` naming an empty record switched every scorer guard off after a close | `closed.check_no_weaker`: a named record must keep every step the tree's record (`closed.TREE`) closed, as it closed; it may close more, never less. Test: `test_a_named_record_may_close_more_than_the_trees_never_less` | fixed (delta 3; see its S-1). Fold 4 removes the flag |
| S2 SHOULD-FIX: two directories of one set closed, and the seal kept only the last | `scorer.close` refuses a set in two label directories. Test: `test_a_step_closes_on_one_directory_per_set` | fixed (delta 3) |
| N1 NIT: every `--check` output names the record's absolute path | `_with_out` hands the children a record only when it isn't the tree's, and the output names it as given | fixed for its case (delta 3; the rest is its N-a) |
| N2 NIT: O189's owner-ruled sentence edited to v2 unmarked; a line past the wrap | The owner's sentence says v1 again; v2's evidence is in the author's "How (1) is held"; rewrapped | fixed (delta 3) |
| N3 observations: the mini's runner reads its clone's record; a stale label page can overwrite a sealed `labels.jsonl` | Not folded: both fail safe (wasted compute; scoring refuses the step). For the owner: keep a copy of each sealed `labels.jsonl` | rejected as defects (delta 3; the owner note goes in the hand-off) |

Mutations of fold 3's guards, each broken alone (`<scratchpad>/panel/mut3.py`), 4 of 4 red: the `check_no_weaker`
call, its comparison, the one-directory refusal, and `_with_out`'s tree check.

## Fold 4, for delta 3 (`step5p_delta3.md`)

**Correction first.** Fold 2 added `--closed-record` for `--check`'s children, and fold 3 guarded it. It never had a
caller on the shipped path: a real scorer's parent reads the tree's record, so `--check` never passed it. It was
capability, not a fix, and it was the surface delta 2's S1 and delta 3's S-1 found. It also couldn't serve the test
that needed it (S-2).

| Finding | What fold 4 does | Status |
|---|---|---|
| S-1 SHOULD-FIX: no test holds "as it closed" in `check_no_weaker` | The flag and `check_no_weaker` are gone: every tool reads the tree's record, and no flag names another. `test_no_flag_names_another_record_and_a_score_names_the_one_it_read` | fixed, removed (delta 4) |
| S-2 SHOULD-FIX: the two-hash-seed test's processes read the tree's record, so closing P turns every gate red | Its children set the test's record in-process, as `conftest.py` does (`_CHILD`), and the test compares the two seeds' scores itself. A copy of the spike can't stand in: run provenance names files relative to the repository. With P closed in the tree's record, 806 pass; with the child's record line removed, the test goes red | fixed (delta 4; it cost the end-to-end `--check`, its SF-1) |
| N-a NIT: a named record's path in outputs; modes disagree | A score names the record it read by digest (`closed_record`, `closed.record_digest`), in every mode, no path | fixed (delta 4; its N-1) |
| N-b NIT: `--close` into a named record | Moot: no flag | fixed, moot (delta 4) |
| N-c NIT: "named as given" held by no test | Moot: no flag | fixed, moot (delta 4) |

## Fold 5, for delta 4 (`step5p_delta4.md`)

Delta 4 set all of delta 3's findings fixed and confirmed fold 4's correction.

| Finding | What fold 5 does | Status |
|---|---|---|
| SF-1 SHOULD-FIX: the exit test no longer ran the shipped `-m` entry or a real `--check` | The test runs the shipped scorer again, `--draw` and `--check`, as at ef378c5. Each process, `--check`'s children included, reads the test's record through a test-only `sitecustomize` on its PYTHONPATH; the shipped code names no other record. Proved: red with `sys.exit(main())` emptied; with P closed in the tree, every spike test passes (807 with N-1's; delta 5 corrected the author's 806), and red with the bootstrap's record line removed | fixed in part (delta 5; the rest is its SF-A) |
| N-1 NIT: panel scoring met a missing record as a traceback | `closed.record_digest` reads the record first, so it refuses. `test_a_score_refuses_a_missing_record_rather_than_crash` on panel runs; red with the read removed (on batch runs it couldn't fail, since `load` reads the record first) | fixed (delta 5) |
| N-2 NIT: a close's output names the record before the close, unsaid | A comment says so | fixed (delta 5) |

## Fold 6, for delta 5 (`step5p_delta5.md`)

| Finding | What fold 6 does | Status |
|---|---|---|
| SF-A SHOULD-FIX: the test's record was the tree's byte for byte, and Python turns a sitecustomize error into a warning, so a broken bootstrap stayed green while P is open | The test's record carries a comment line, so its bytes differ, and every output (`d1.json`, `d2.json`, `r.json`) must name it by digest. With the tree's record open, the test goes red when `check()` doesn't hand its children the test's record (the reviewer's verified fix) | open (author: fixed) |
| N-A NIT: the test's sitecustomize replaces the interpreter's | Its comment says so | open (author: fixed) |
| N-B NIT: a failed draw hid the scorer's refusal | The draw asserts its return code with its stderr | open (author: fixed) |

**Rounds stop here** (author's proposal, the owner may overrule): fold 6 changes one test file and no shipped code;
the gate on its commit is its check.
