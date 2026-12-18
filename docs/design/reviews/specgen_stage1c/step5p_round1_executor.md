# Executor report: stage 1c step 5 panel page (2b8df1a on 7c8ba37)

Lens: Executor. Export: `review/executor`. Everything below was run in the export with the author's venv.

## What I ran

- `test_specgen1c_panel.py`, `test_specgen1c_runset.py`, `test_specgen1c_scorer.py`: **99 passed** (190 s).
- 11 mutations, each applied to the export, the named test run with `-k`, the file restored (script:
  `review/exec_tools/mut.py`). 10 went red, 1 survived:

| Mutation | Test | Result |
|---|---|---|
| M1 drop `closed.check_open` in `runset._start` | runset `closed_steps_batch` | RED |
| M2 `panelpage.columns` admits unclosed steps | panel `only_closed_steps`, `tool_writes` | RED |
| M3 `scorer.close` skips the every-C1-labelled check | scorer `closes_on_its_labelled` | RED |
| M4 `scorer.close` skips the every-batch-has-a-set check | same | RED |
| M5 columns sorted by name, not stage | panel `only_closed_steps` | RED |
| M6 `closed.close` skips stage order | panel `close_in_stage_order` | RED |
| M7 `scorer.close` skips the stopped-short check | scorer `closes_only_on_its_own` | RED |
| M8 drop the `drawStrip` call from the render hook | panel `holds_the_rows` | RED |
| M9 strip draws each column at its own radius (drop `radius = rowR`) | whole panel file | **survived** |
| M10 one-pass hole fill made sequential | panel `hole` | RED |
| M11 `runsets.load` stops filling `shows` | panel `only_closed_steps` | RED |

- I built a page from fixture panel runs (P closed, `p4-b3` and `p5-b3` at P) with a temporary probe test (removed
  afterwards). `node --check` on its inline script: syntax OK. I tried headless Chrome too; see the end.

The Python guards the commit claims are real: every closing and admission check I broke turned its test red.

## Findings

### SHOULD-FIX 1: closing the step in the tree turns the gate red
`spikes/specgen1c/tests/test_specgen1c_panel.py::test_the_trees_record_closes_nothing_yet_and_is_as_its_writer_writes_it`
asserts that the shipped `closed.yaml` equals `Closed({})`. O189 says the record is committed, and the next real use
is the owner running `scorer --close P` and committing the result. When that happens, this test fails, and since
`spikes/specgen1c/tests` is in `testpaths` it fails the gate on the closing commit. The conftest fixture's docstring
says the design aims for the opposite ("so a step the owner closes doesn't turn the runner's tests red"); this test
undoes that. Failure scenario: P's labels close, the owner commits `closed.yaml`, prepush fails, and the obvious
quick fix is to edit the record or the test. Reproduced by reading the code, not by running it (it would mean writing
the shipped record). Fix (unverified): check only that the shipped record parses and round-trips through `text()`,
not that it is empty.

### SHOULD-FIX 2: O189 requires every batch that ran, but `--close` checks only the batches it was given
`spikes/specgen1c/scorer.py::close` compares the label sets read with the batches present in the `--runs` it was
passed (`every`). O189 (1) says a step closes "only when every batch run of it is complete". The module docstring
narrows this to "the step's runs it reads". Failure scenario: P-b01 and P-b02 have both run, and the owner passes
only P-b01's runs and set. The record closes P on `[P-b01]`. The runner then refuses new batches, but P-b02 has
already run and its C1 candidates were never labelled. The panel opens, and P-b02 can be labelled afterwards,
unblinded, which is exactly what brief §7 forbids. Not reproduced with a two-batch fixture; this comes from reading
`close`, which has no source for which batches exist beyond `rs.outcomes`. The fix needs a source of truth for the
batches that ran (for example, the run directory's `P-bNN-*.jsonl` files). That is a design call for the author.

### SHOULD-FIX 3: a panel run's `for_step` is self-declared, so a later arm can appear under an earlier closed step
`spikes/specgen1c/panelpage.py::columns` decides admission from `rs.shows` (pipeline name → `for_step`), and
`for_step` is whatever `runset --panel --step X` was given. `pipelines.yaml` binds no pipeline to a step, and
`runset._start` skips `check_open` for panels, so nothing checks it. Failure scenario: P is closed and T1 is being
labelled. Someone runs `runset --panel --step P --pipeline <T1 arm>`. The runner accepts it, the page admits it
because P is closed, and the T1 arm is shown before T1's labels close. That breaks O189's "no panel before the
labels". The fixture already shows the binding is free: `test_specgen1c_panel.py::runs` records B3 (`p4-b3`, P's arm
per O189 (2)) as showing T1, and the code accepts it. Reproduced in part: the fixture builds and admits a P arm under
T1, and the reverse direction uses the same unchecked path. O187/O189 own whether this is in scope.

### SHOULD-FIX 4: the strip's shared scale is unguarded (M9 survived)
`panelpage.py::_STRIP_JS` / `drawStrip`: the module and the page guide both promise that every column is drawn "at
one scale for the row, so sizes compare". Removing `radius = rowR` (so each column is drawn at its own scale) passes
all 20 panel tests. The only checks on the JS are substring tests (`"function drawStrip" in page`), so any behaviour
inside the strip can break silently: scale, the click-to-viewer link, the `cur` highlight, and restoring `back`.
This is the S6 question the commit itself raises (no browser in the gate). I'm reporting it as a fact the author's
"16 guards" count doesn't cover, not as a new design ask.

### NIT 1: a changed stage 1 page can raise a traceback instead of a refusal
`panelpage.py::_guide` and `substitutions` use `page.index(...)` for the guide and "Saving" anchors. If stage 1's
template loses one of them, the result is a `ValueError`, which `main` doesn't catch, so you get a traceback instead
of `panelpage: refused`. Reproduced: my probe replaced "Judge shape and parts" in the template, and
`pytest.raises(ValueError)` around `panelpage.build` passed. The stage 1 page is frozen, so the impact is low.
`test_a_change_to_stage_1s_page...` covers only the `<title>` anchor.

### NIT 2: `panelpage.main` writes `--out` outside its try
If `--out` names a missing directory, `Path(args.out).write_text` raises `FileNotFoundError` as a traceback.
`scorer.main` checks the directory first. The test name "refuses without a traceback" doesn't cover this path.
Reading only, not run.

### NIT 3: "B3 first" holds by name order, not by rule
Both the guide text and the docstring say "B3 first". Within a step, `columns` orders by pipeline name, and `p4-b3`
sorts before `p5-b3` only by accident. A future P-step pipeline whose name sorts lower would come before B3. Reading
only.

### NIT 4: "refused before any call" is guarded only loosely
`test_a_closed_steps_batch_is_refused_before_any_call...` checks `server.posts == 0` and that no `.jsonl` exists. If
`check_open` moved later (after `check_server`'s props request, or into `run` before the header is written), the test
would still pass. Reading only.

## Nothing found at BLOCKER

The Python on the shipped path does what its docstrings say, and every Python guard I mutated has a test that goes
red. I ran 11 mutations and did not re-run all 16 of the author's; the claims I sampled held.

## The page in a browser

`node --check` passes on the built page's script. I started headless Chrome (SwiftShader) to exercise `drawStrip`;
its result is appended below if it finished.

**Result (headless Chrome 7 min, SwiftShader, `--dump-dom`):** no script error (title unchanged by the error hook);
the strip held 2 columns, captioned `1. P p4-b3`, `2. P p5-b3`, none disabled; both canvases drawn (24,251 non-
background pixels each: the fixture's two pipelines give identical objects, so this can't show scale differences);
one `cur` column; after three `next` clicks the viewer was at `4 of 54` and `cur` followed to item 3. So the strip
runs on the shipped page today; it is still in no gate (SHOULD-FIX 4).
