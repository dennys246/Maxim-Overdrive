# Step 5 panel page, round 1: the fold (author's account; statuses are the delta reviewer's)

Round 1 read 2b8df1a with five lenses: Executor, Architecture, Wire integrity, Trust boundary, and Client and
rendering. Their reports are `step5p_round1_*.md`. Totals: 2 BLOCKER, 14 SHOULD-FIX, 19 NIT, several of them the
same defect found by more than one lens. The fold is the commit after 2b8df1a.

**Corrections of the author's own claims, first.**
- `closed.py`'s docstring narrowed O189 (1) to fit the code ("closing before a batch runs ends the step there").
  The author told the owner in conversation that the narrowing was harmless. It wasn't. A batch that ran but wasn't
  closed on could still be drawn, labelled and scored after the panel was seen. Architecture A1 caught it.
- 2b8df1a placed the record where the spike tree's digest reads it. The commit message didn't see that cost: every
  close would drift every run (Wire SF-1).

The author proposes each status below; it stays `open` until the delta reviewer reads the tree and sets it.

| Finding (lenses) | What the fold does | Status |
|---|---|---|
| A step's panel column comes from the operator's `--step` (Trust B1, Wire SF-2, Exec SF3) | Owner's ruling O189 (3). `pipelines.yaml` v2 adds `step`, inside the pipeline's digest (run format v2). `runset._check_step` refuses a panel run at another step and a batch of an earlier step. `runsets._check_step` holds a run file to the same rule. Tests: runner, reader (`test_a_run_file_at_another_step_than_its_pipelines_is_refused`) | open |
| A step closes on whichever runs are given; its other batches can still be labelled after the panel (Arch A1, Wire SF-3, Trust S1, Exec SF2) | Guarded where labels are used. `closed.check_sets` refuses a set of a closed step it didn't close on, in `scorer.load` and `labelpage.build`. `scorer.close` needs each set's blind key to equal the C1 candidates of the runs given, so every pipeline's run is present. O189 records how (1) is held | open |
| The record sits inside the spike tree's digest (Wire SF-1, Trust S2) | Moved to `spikes/specgen1c/state/closed.yaml` (`closed.CLOSED_IN_TREE`). `test_closing_a_step_moves_no_runs_provenance` checks that the digest ignores the record and still sees the instrument | open |
| The shipped-record test asserts the record is empty, so the owner's close commit would fail the gate (Exec SF1) | It now asserts the record reads and is exactly as its writer writes it | open |
| The rule is restated in six places (Arch A2) | O189 is its one owner. `closed.py`, `closed.yaml`, `scorer.py` and `panelpage.py` point to it | open |
| The strip's one scale isn't guarded (Exec SF4, M9) | Static pins of `radius = rowR`, the parts radius, the forced caster and the restore. The page's script runs in no gate (S6, the owner's open question) | open |
| Each row change costs 2N+1 `loadItem` calls (Client S1) | The row radius comes from the parts (`primR`, the reviewer's verified rule), which removes one pass. The remaining N+1 `loadItem` calls still redraw the main view and the thumbnails each time. That cost is left as is, about half of the measured one, and not measured again | open |
| A row with no object is unreachable and vanishes (Client S2) | Rows carry a `label`. A notice names every row with no object (`test_a_row_with_no_object_is_named_not_lost`) | open |
| The strip follows x-ray and units (Client S3) | The strip forces the caster, restores x-ray afterwards, and draws no rulers (also Client N1), so units don't apply to it | open |
| `<!--` in data stops the script (Trust N1) | `_json` escapes every `<` as `<`. The test counts `<!--` against the template's | open |
| A missing record is a traceback (Trust N3) | `read_closed` refuses it | open |
| A missing anchor or a bad `--out` is a traceback (Exec N1, N2) | Both are refusals; tested | open |
| The guide claims "B3 first", which holds only by name (Exec N3) | The guide and docstring now say what the code does: step, then name | open |
| The counter counts items; the current column scrolls off (Client N4, N2) | The counter reads `row r of R, <id>`; the current column scrolls into view | open |
| The pyproject comment "they reach no private name" is false (Wire NIT) | It now says a private name is reached only under a `noqa`. The comment was already false on 5b | open |
| `RunSet.shows` default; `check_open`'s unused `c` (Arch A3, A5) | Both removed. The author first wrote here that batch run sets have no `shows`; that was false, because `load` passes it for every run set | open |
| `build` draws the panel rows with `R_AND_D[0]` as a placeholder step (Arch A4) | Not changed: the rows don't depend on the step, and the draw's own refusal guards a step that isn't R&D | open (author: deferred, trigger: the panel draw depends on its step) |
| Private `_stage1_page` and `_gone` reached from two pages (Arch A6) | Not changed: stage 1b's module is frozen, and the build refuses loudly | open (author: rejected) |
| Unused `closed` key in `--out` (Wire NIT) | Kept: it is the owner's record of what a close did | open (author: rejected) |
| N2 hand-written sets never drawn; Exec N4; Client N3 wording | Not folded | open (author: deferred to the delta) |

Mutations of the fold's guards: each guard broken alone turned its tests red, 17 of 17 (`<scratchpad>/panel/mut2.py`).
Checks: 797 spike tests pass at every tier; mypy strict (only the known jsonschema stub error); ruff; the
determinism and isolation tests; `lint_standards --base origin/main`; `lint_paths`. In headless Chrome the rebuilt
page threw no script error, and it shows the strip without rulers, the row counter and the empty-row notice.
