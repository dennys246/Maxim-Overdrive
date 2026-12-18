# Delta round 1: stage 1c step 5 panel page, fold fd5f937 (on 2b8df1a)

Reader: delta reviewer (Executor, Architecture and Trust boundary). Export: `<scratchpad>/panel/review/delta`, the
same as the author's worktree for every file the fold touches.

**Summary: 1 BLOCKER, 0 SHOULD-FIX, 2 NIT.** The fold closes the round-1 step-binding hole and moves the record out
of the digest correctly. But the main closing guard, "no set of a closed step is drawn, labelled or scored except the
ones it closed on", holds only by set *name*. A set's name is per batch, not per pipeline or per draw. That leaves
two routes that reach post-panel labels through the shipped CLI, and I reproduced both. So the Arch A1 row stays
open.

## What I ran
- `test_specgen1c_panel.py`, `_scorer.py`, `_runset.py` and `_records.py`: 215 passed (187 s).
- I re-ran 9 of the author's 17 mutations (`mut2.py`, with paths adjusted and a subset taken, run from the export).
  All 9 went RED: runner panel at its step; reader no earlier batch; step inside the digest; record outside the
  digest; scorer load checks sets; close every pipeline's runs; label page checks sets; escape every `<`; strip caster
  forced. I didn't re-run: runner no earlier batch, reader panel for_step, missing record, check_sets refuses, anchor
  refusal, `--out` refusal, strip no rulers, empty rows named.
- On the shipped path, I took `spike_tree(HERE)` on the real `spikes/specgen1c`, wrote `P: [P-b01]` through
  `closed.write_closed()` to `state/closed.yaml`, and took it again. The digest is identical. Afterwards I restored
  the file.
- I built a page from fixture panel runs (`mk.py` adapted; P closed; p4-b3 and p5-b3; 30 rows, 54 items) and ran it
  in headless Chrome (SwiftShader, `--dump-dom`) with an error hook and a probe script:
  - no script error;
  - `#pos` reads `row 2 of 30, f16 s1 · P p4-b3`;
  - `.cur` sits on the right column, including after moving within a row without a strip redraw;
  - after every strip draw, `radius === primR(current)`, `current` is the item navigated to, the caster is visible
    and the helpers (rulers) are visible again;
  - with x-ray on, navigating to another row leaves `xray=true`, `parts.visible=true` and `caster.visible=false`, so
    x-ray is restored;
  - the empty-row notice names `g19 at seed 0, 1, 2`. The fixture has three rows where M1 failed on both arms;
  - both strip canvases are non-blank.
- Two new tests in the export reproduce D1 (`test_delta_*`, appended to `tests/test_specgen1c_scorer.py`). Both pass: the bypass works.

## Fold table statuses (set from the tree)

| Finding | Status | Why |
|---|---|---|
| Step from the operator's `--step` (Trust B1, Wire SF-2, Exec SF3) | **fixed** | `pipelines.yaml` v2 `step` is inside the digest (`records.pipeline`, read back by `_check_pipeline`). `runset._check_step` runs in `_start` before any connection, and `runsets._check_step` runs in `load`. Mutations re-ran RED. A hand forge would need to rewrite step, digest and every sample key. |
| Closes on whichever runs are given (Arch A1, Wire SF-3, Trust S1, Exec SF2) | **open** | Fixed for *another batch* of a closed step (`check_sets` in `scorer.load` and `labelpage.build`, mutations RED). Not fixed for the same batch: a third pipeline's run, or a redraw, under the closed set's name. See D1, reproduced. The fold's and O189's claim "so every pipeline's run is there" is false. |
| Record inside the spike digest (Wire SF-1, Trust S2) | **fixed** | `spike_tree` globs only the root `*.py`/`*.yaml` and `packs/*.yaml`. Measured unchanged on the real tree after a close. `.yaml.tmp` lands in `state/` too. The test fails with the record moved back (mutation RED). |
| Shipped-record test asserts empty (Exec SF1) | **fixed** | `test_the_trees_record_reads_and_is_as_its_writer_writes_it` round-trips `state/closed.yaml`. A record written by `write_closed` passes it. |
| Rule restated in six places (Arch A2) | **fixed** | `closed.py`, the `closed.yaml` header, the `scorer.py` module docstring and `panelpage.py` point to O189. `scorer.close`'s docstring still restates the mechanism and carries the false "every pipeline's run is here", which is folded into D1. |
| Strip scale unguarded (Exec SF4, M9) | **fixed** (static pins) | The pins exist and the caster pin re-ran RED. I confirmed the behaviour in Chrome (`radius === primR`). The script running in no gate stays S6, the owner's open question; it isn't this row. |
| 2N+1 `loadItem` per row (Client S1) | **deferred** (reviewer's trigger) | One pass was removed (`primR` matches `loadItem`'s radius exactly; checked against `build3d.py` lines 531-536 and in Chrome). The rest, N+1 loads, each with `renderThumbs` and `snap`, is unmeasured. Trigger: the first step that puts 4 or more columns in a row (T1), or a lag the owner reports. |
| Row with no object vanishes (Client S2) | **fixed** | The notice is seen in Chrome on the fixture's real empty rows. |
| Strip follows x-ray and units (Client S3, N1) | **fixed** | Seen in Chrome: x-ray is forced off in the strip and restored, and the helpers are hidden in the strip and rebuilt by `loadItem(back)`. |
| `<!--` in data (Trust N1) | **fixed** | Every `<` becomes `<`, which is safe because the data is only JS-parsed. The mutation re-ran RED. |
| Missing record traceback (Trust N3) | **fixed** | `read_closed` refuses it; tested. |
| Missing anchor or bad `--out` (Exec N1, N2) | **fixed** | Read in the diff and tested. I didn't re-run its mutations. |
| "B3 first" (Exec N3) | **fixed** | The guide and docstring match `columns`' sort (step index, then name). |
| Counter and scroll (Client N4, N2) | **fixed** | Seen in Chrome. See the scroll NIT D2. |
| pyproject comment (Wire NIT) | **fixed** | |
| `shows` default, `check_open`'s `c` (Arch A3, A5) | **fixed** | Both are gone. A5's broader point (a hidden global, held up by the autouse fixture) is accepted for spike code, as A5 itself says. |
| `R_AND_D[0]` placeholder (Arch A4) | **deferred** | I accept the author's trigger: the panel draw comes to depend on its step. |
| Private `_stage1_page`, `_gone` (Arch A6) | **rejected** | Accepted: stage 1b's module is frozen, and `build` refuses on any anchor count other than 1. |
| Unused `closed` key in `--out` (Wire NIT) | **rejected** | Accepted: it records what the close did. |
| Trust N2 (hand-written record indistinguishable) | **open**, merged into D1 | Same root cause as D1: the record holds names, not evidence. "Deferred to the delta" names no trigger, and D1 makes it more than a NIT. |
| Exec N4 ("refused before any call" loosely guarded) | **deferred** | Trigger: any reordering of `runset._start`. Low risk today, because `check_open` runs before `host.Connection`. |
| Client N3 (labelling wording left on screen) | **deferred** | Trigger: the owner's first look at a real panel (P closing). |

**The author's corrections, checked.** (1) 2b8df1a's `closed.py` docstring did narrow O189 (1) ("closing before a
batch runs ends the step there"). That correction is accurate. (2) 2b8df1a's record sat at `specgen1c/closed.yaml`,
which `spike_tree`'s root `*.yaml` glob reads. Accurate. But one correction is missing: this fold adds a new false
claim, in O189's "How (1) is held", in `scorer.close`'s docstring, in the commit message and in the fold table, that
the key check means "every pipeline's run is there". It proves only that the runs given are the runs the set was
drawn from (D1).

## New findings

### BLOCKER D1. `closed.py::check_sets` (and `Closed`, `scorer.py::close`): the closed record names sets, and a set's name is per batch. A same-named set drawn after the close is drawn, paged, labelled and scored, and an arm whose batch candidates were never labelled enters the panel.

`labels.set_name(step, batch)` gives every pipeline's batch-1 run the one name `P-b01`. The record stores only that
name (`steps: {P: [P-b01]}`). `check_sets` passes any set with a closed name. `scorer.draw` and `labels.write_set`
refuse only an existing directory, not a set name already closed on. `labelpage.build` checks only the name, and
`read_label_sets` matches labels to the key in the set's own directory. The key check in `close` compares the key
with the runs given. That can't detect a run of the batch that wasn't given and wasn't drawn from.

**Route 1: a third pipeline's run that ran but wasn't drawn.** This is the Arch A1 scenario in the same batch.
Pipelines p4-b3, p5-b3 and a third, X, all with `step: P`, ran batch 1. The operator draws P-b01 from p4-b3 and
p5-b3, labels it, and runs `scorer --close P` with those two runs. The key equals their candidates, so the close
succeeds. The panel page now admits X's column at P, because `columns` checks only `is_closed(for_step)`, so the
owner sees X's panel objects while X's batch candidates were never labelled. Then
`scorer --runs <all three> --draw new/` writes a new `P-b01` holding X's candidates. It passes `check_sets`,
`labelpage.build` pages it, and the owner labels X after seeing the panel. Both halves of O189 (1), "no panel before
the labels" and "no labels after the panel", fail.

Reproduced: `test_delta_third_pipeline_left_out_of_close`, using `make_run(entry("p5-t2", t2=True), "P", 1)` as the
third run. The close returns 0, then the three-run draw returns 0: "drew set P-b01: 20 items" against the closed
set's 12.

**Route 2: a redraw and relabel of the closed set.** After the close, `scorer --draw again/` from the same runs
writes `P-b01` again, and `labelpage.build(again/items.jsonl)` builds its page. Labels written there (all `not_yes`)
are scored by `scorer --labels again/` with exit 0. The output shows `c1: 0.0`, replacing the closed set's all-`yes`
labels. Reproduced: `test_delta_redraw_of_a_closed_set_after_the_panel`.

Severity: this is the bias brief §7 and O189 exist to prevent, it is reachable through the shipped CLI, and the
fold's text claims it is closed. Root cause: the record holds no identity for what it closed on. That is also Trust
N2. Direction, unverified, not a design: the record names each set's key draw digest (`Key.draw`, and perhaps the
pipeline digests it covered). `check_sets` then compares draws wherever a set is drawn, paged or read
(`scorer.draw`, `labelpage.build` through the items header's `draw`, `read_label_sets` through the key's), and
`panelpage.columns` admits only pipelines the closed sets covered. Either that, or the owner rules that O189 (1)
holds only "for the runs given" and the claim is struck. Either way, the text in O189, `scorer.close` and the fold
table has to change in the same fold.

### NIT D2. `panelpage.py::substitutions` (`_RENDER_HOOK`): `scrollIntoView({block: "nearest"})` runs on every `render()`.
The strip sits above the viewer. If the owner has scrolled down so the viewer fills the window, every navigation
scrolls the page vertically back to the strip, because `block: "nearest"` scrolls whenever the element is out of
view. `inline: "nearest"` alone with a horizontal-only scroll (for example `strip.scrollLeft`) would leave the page
alone. Not reproduced: headless `--dump-dom` has no meaningful viewport scroll. Found by reading.

### NIT D3. `panelpage.py::_STRIP_JS::primR` copies `loadItem`'s radius rule from stage 1's template.
Today it is exact: I checked it against `build3d.py` lines 531-536, and it held in Chrome on 54 items. But the copy
is pinned to nothing. If the template's rule changed (for example the 0.02 floor), the strip and the viewer would
disagree, and no test would see it, because the script runs in no gate (S6). Low risk while stage 1 is frozen. Not reproduced.

## Nothing found
- `scorer.close`'s new key check is correct for what it can see: the right path (`key/key.jsonl`, the one
  `read_label_sets` uses), the right types (`SampleKey` equals `o.key`, and the close test passes), and a `final` or
  foreign set can't reach it, because `sets == every` runs first. Its gap is only D1.
- The step binding can't be bypassed through the tools. The runner check runs before any connection, the reader
  check runs on every loaded run, and the digest covers the step on both write and read.
- With the record in `state/`, the spike digest is unchanged on the shipped path (measured on the real tree).
- The JS strip changes behaved correctly in Chrome, apart from the NITs above.
