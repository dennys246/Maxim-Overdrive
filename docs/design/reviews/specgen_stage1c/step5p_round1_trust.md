# Trust boundary review: stage 1c step 5's panel page and closed record (2b8df1a)

Export: `review/trust`. Probes: `review/trust/spikes/specgen1c/tests/test_zz_trust_probe.py` (reviewer-only, never
fold). Headless Chrome renders in `review/trustprobe/`. All runs used the author's venv with `PYTHONDONTWRITEBYTECODE=1`.

## BLOCKER

**B1. `runsets.py::load` / `panelpage.py::columns`: any pipeline's panel run can say it shows step P, and once P closes
its arms appear on the panel while their own step's labels are still open.** This is the property O189 protects.
`for_step` comes only from the runner's `--step` (`runset.py::draw`, `panel=True`). Nothing ties a pipeline to the step
it is an arm of: `pipelines.yaml` entries name no step, `rescore.entry` rebuilds every header's entry under the name
`"rescored"`, and `pipeline_name` is only a free label (`runsets._at(..., str)`). `columns` then trusts `rs.shows`
(pipeline name: `for_step`) as its only evidence. Two routes reach the panel:
- *Through the tools, with no hand edit:* an operator runs `runset --pipeline <a T2 arm> --panel --step P`, either by
  mistake or because O187 says `for_step` is "the first step that shows it", which reads like a choice. The runner
  accepts that, because P is an R&D step and a panel run of a closed step is allowed on purpose. P closes, and then
  `panelpage` shows the T2 arm's 30 objects before anyone labels T2.
- *By hand edit:* a T1 panel run's header changed to `"for_step": "P"`. `_check_draw` compares the recorded draw
  with `runset.draw(recorded.for_step, ...)`. Every R&D step's panel draw is the same apart from `for_step`, so the
  edited file passes. No digest covers the provenance.

Reproduced. `test_a_t2_arm_panel_run_claiming_step_p_shows_once_p_closes` builds a T2 entry (`entry("t2-arm",
t2=True)`), makes its panel run with step P, and closes only P: `build` succeeds, and the page holds `t2-arm`.
`test_hand_edited_for_step_and_name` edits a T1 panel run's `for_step` to P. `load` accepts it, and `build` shows it.
The new tests can't catch either route, because the fixture `runs` is the opposite case (P's own `p4-b3` labelled
T1, which only withholds more). Fix direction, unverified: make the step an arm belongs to checkable data (an entry's
step in `pipelines.yaml`, or the closed record naming the pipelines its label sets' keys hold), and have `columns`
require it. That is a contract change to O187/O189, so it needs the owner's ruling, not a reviewer's design.

## SHOULD-FIX

**S1. `scorer.py::close`: a step closes on whichever runs the command line passes, not on "every batch run of it"
(O189 (1)).** The check is `sets == every`, where `every` holds the batches present in `rs`. `rs.incomplete` covers
only the files passed. Scenario: P-b01 and P-b02 have both run, P-b01's set is labelled, and P-b02's set is drawn but
not yet labelled. `scorer --runs <P-b01 runs> --labels <P-b01 set> --close P` writes the record. The runner then
refuses P-b02 resumes, and the panel shows P's arms (B3's column included) while the owner still has P-b02 to label
blind. The same holds when only one pipeline's runs are passed: the other pipeline's C1 candidates in the set are never
checked. Found by reading, not run: the existing fixture has only batch 1. The docstring's "closing before a batch runs
ends the step there" covers batches that never ran, not batches that ran with their labels unfinished. Fix direction,
unverified: close on every run file of the step found under the runs directory, or on every set drawn for it.

**S2. `closed.py::CLOSED` sits inside the stage 1c spike tree, so every closing moves `spike_tree.stage1c`.** This
crosses into the Executor lens, but it bears on trust because it wears down a safety check. `provenance.spike_tree`
hashes every `specgen1c/*.yaml`. Verified: writing a P closure changes the digest, and restoring the file restores it
(a one-off script in the export). After any closing, every batch run made before it, such as the closed step's own
runs or a later step's runs started early, shows drift. The scorer then refuses those runs unless
`--rescore-on-this-tree` is passed. That flag is meant to be used "only on purpose", but here it becomes routine at
every closing, which wears down the drift refusal (the check that the tree didn't move under a run). Tests can't see
this, because the autouse fixture moves `CLOSED` to `tmp_path`.

## NIT

**N1. `panelpage.py::_json` escapes `</` but not `<!--`.** A string holding `<!--<script>` puts the HTML tokenizer into
the script's double-escaped state. The page's `</script>` then no longer ends the element, so the page's script never
runs. Reproduced: a panel run whose provenance `pipeline_name` is `x<!--<script>y` (a free string, see B1) builds, and
headless Chrome with SwiftShader shows `#pos` empty and no strip. The clean page shows `1 of 27`. This breaks the page
but runs no injected code: every injected text stays inside a JSON string. Prompts and ids come from authored data,
`mat` is a material-table name (M1 needs known materials before `too_small`), and part names don't reach the page.
Only a hand-edited header reaches this. Verified fix: `json.dumps(v).replace("<", "\\u003c")`. With it, the same page
renders `1 of 27`, `#rid` shows the name as text, and `test_specgen1c_panel.py` passes (20 tests). The fix is applied
in my export.

**N2. A hand-written `closed.yaml` is indistinguishable from one the scorer wrote.** `read_closed` checks only the
set names' form, so `P: [P-b07]` (a set never drawn) is accepted and closes P. Reproduced:
`test_hand_edited_record_closing_p_on_a_set_never_labelled`. The record carries no evidence of what it closed on,
such as the sets' key digests. The header comment saying "never by hand" is the only guard. Low severity, because the
file is committed and changes to it show in a diff.

**N3. A missing `closed.yaml` raises `FileNotFoundError`** (reproduced). The runner catches `OSError` and refuses
cleanly. `scorer.main` catches only `(FileRefused, FileExistsError)`, and `panelpage.main` catches only `FileRefused`,
so both end in a traceback. All three still fail closed.

## Checked and found sound

For `read_closed`, I ran 16 YAML oddities through it. These are refused: duplicate keys, `version: 1.0` or `true`,
`P-b1`, `P-b001`, `P-b00` and `P-b-1`, a `!!python/object` tag, anchors with an extra key, a complex key, a `null`
key, a second document, an empty file, a top-level list, non-UTF-8 text and NUL. `P-b02, P-b10` is accepted, which is
correct: names are zero-padded, so their sort is batch order. Stage order is enforced from the first step, and steps
are distinct.

`write_closed` writes a temporary file and replaces the record in one step. `check_open` runs before the endpoint and
before `--resume`. The panel page's `localStorage` keys differ from the labelling pages', and `LABELS = []`, so the
panel page stores no labels and overwrites none. `cap.textContent`, `#rid` and the prompt are text sinks. The
`innerHTML` sink in `gone` receives only material names and numbers. Panel prompts are left out of batches, so the
panel's ids unblind no batch sample. The single-pass hole fill is correct.

Counts: BLOCKER 1, SHOULD-FIX 2, NIT 3.
