# Wire integrity review: stage 1c step 5 panel page (2b8df1a)

Reader: Wire integrity. Export: `<scratchpad>/panel/review/wire`. Repro files I added there:
`spikes/specgen1c/tests/test_wire_repro.py` (fails) and `test_wire_control.py` (passes).

## Contracts touched

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets |
|---|---|---|---|
| `specgen1c-closed` v1 (`closed.yaml`), persisted | none → `scorer.close` via `closed.write_closed` | none → `runset._start` (`check_open`), `panelpage.main` (`read_closed`), `scorer.close` (read-modify-write); **also, unintended: `provenance_1b.spike_tree(HERE)`** via `runset.run_provenance` and `runsets.current_tree` | runner: refusal of a closed step's batch (called, tested). Page: admission (called, tested via `main`). spike_tree: a new digest on every close (finding SF-1) |
| `RunSet.shows` (payload) | none → `runsets.load` (panel kind only) | none → `panelpage.columns` | pipeline name → `for_step`; only reader is the page |
| `--close STEP` (operator surface) | n/a | `scorer.main` → `close` | writes the record, adds `closed` to `--out` JSON (no reader of that key besides tests) |
| `for_step` (existing, newly gating) | `runset.draw(panel=True)`, from operator `--step` | now also `panelpage.columns` admission | admission keyed on an operator-chosen tag (SF-2) |
| Claims: O189, plan step 5 "(Panel, built)", `scorer` docstring | — | — | SF-3, N-1, N-2 |

Owner sections: the record's format is owned by `closed.py`'s docstring plus O189; the closing rule is stated in O189,
the `closed.py` docstring and the `scorer.py` docstring (three copies, wording already differs, see SF-3).

Every new piece has a caller on the shipped path: `check_open` from `runset._start` (before the endpoint, so before
any call; resume goes through `_start` too), `scorer.close` from `scorer.main`, `read_closed()` from `panelpage.main`
reading `closed.CLOSED` at call time (so the tree's record in production, the conftest's tmp record in tests).
`RunSet.shows` has one consumer. No capability without a caller, apart from the `closed` key in `--out` (N-3).

## Findings

### SF-1 (SHOULD-FIX, arguably BLOCKER for the workflow): closing a step changes stage 1c's spike-tree digest, so every run made before the close drifts and a stopped run can no longer resume
`closed.py::CLOSED` sits in `spikes/specgen1c/`, and `specgen1b/provenance.py::spike_tree` hashes every `*.yaml` at
that root. Both `runset.py::run_provenance` (the header a run writes and resume compares) and
`runsets.py::current_tree` (what `drift` compares when scoring) use that digest. So `scorer --close P` moves
`spike_tree.stage1c` for the whole tree.

Failure scenarios:
1. A panel run (or a batch of the next step) stops on a server failure; the owner closes P meanwhile; `runset
   --resume` is refused: "panel-p5-b3.jsonl is another run's (its header differs)". The runner also refuses a second
   panel run of that pipeline into the directory (O187), so the operator must delete samples to recover.
   **Reproduced**: `test_wire_repro.py` (panel run stops after 7 posts, tree record closes P, resume returns 2 with that
   message); `test_wire_control.py`, identical without the close, passes.
2. Any batch run made before a close (P's own runs when re-scored for the report; T1's if T1 runs while P's labels
   are pending) now drifts: `runsets.load` refuses it unless `--rescore-on-this-tree`. **Reproduced** at the function:
   `runsets.drift` on a provenance taken before `write_closed(... "P" ...)` returns `[]`, after returns
   `['spike_tree.stage1c']`. Habitually passing `--rescore-on-this-tree` then hides real code drift, which is the
   flag's whole purpose.

Why tests miss it: `conftest.py::_closed_record` moves `closed.CLOSED` to a tmp path and the panel/scorer tests
monkeypatch `runsets.current_tree`, so no test ever writes the tree's record and then reads provenance. The commit's
"guards proved by mutation" can't cover this interaction. Fix direction (unverified): keep the record out of the hashed
set (exclude it in `spike_tree`'s glob for 1c, or place it outside `spikes/specgen1c/`), with a test that closing a
step leaves `spike_tree(HERE)` unchanged.

### SF-2 (SHOULD-FIX): panel admission keys on an operator-typed `for_step`, which nothing checks against the pipeline
`panelpage.py::columns` admits a column when `c.is_closed(for_step)`; `for_step` is `runset --panel --step X`, checked
only for membership in `R_AND_D` (`runset.py::draw`). `pipelines.yaml` records no step for a pipeline. A T1 arm run
with `--panel --step P` (a typo, or "the first step that shows it" misread) shows on the panel as soon as P closes,
before T1's labels close: the exact bias brief §7 and O189 forbid. O189 says "the rule holds at both ends"; one end
rests on an argument nobody validates. Same for B3: O189 (2) "B3 waits for P" holds only if `p4-b3`'s panel run was
started with `--step P` (the test fixture itself runs `p4-b3` at T1, which is harmless but shows nothing ties them).
Reproduced by reading (the fixture `runs` shows any pipeline accepts any `--step`); no future T1 pipeline exists yet to
run it end to end. Fix direction (unverified): a pipeline's step in `pipelines.yaml`, checked by the runner at
`--panel` and by `columns`.

### SF-3 (SHOULD-FIX): "every batch run of it" is claimed but not checked
O189: the scorer closes a step "only when every batch run of it is complete". `scorer.py` docstring: "when the runs
are every batch of it". `scorer.py::close` checks only the runs passed on the command line: `every` is built from
`rs.outcomes`. Scenario: P-b01..b03 ran; the owner labelled b01, b02; the operator passes only those runs with
`--close P`; P closes, the panel shows P's arms, and b03 is labelled (or scored) after the panel was seen. The scorer
cannot know b03 ran; `closed.py`'s docstring is honest ("the step's runs it reads"), the other two copies are not.
Either the claim narrows to what the code checks (and the procedure is named as the guard), or the scorer reads the
runs directory. Reproduced by reading `close`; not run.

### N-1 (NIT): the page's JS is unmeasured on any path
`_STRIP_JS` and the render hook reference stage 1's globals (`loadItem`, `radius`, `current`, `go`, `orthoFor`,
`BG`, `thumbR`); I checked each exists in `_stage1_page()` with a matching kind (`radius` and `current` are `let`, so
the assignments are legal). The tests check strings only; "a click opens a column", "one scale for the row" and the
strip render are claims seen once in headless Chrome. Disclosed by the author as S6; noted so the hand-off doesn't
read "built" as "measured".

### N-2 (NIT): stale claim in `pyproject.toml`
`"spikes/specgen1c/tests/**" = ["PLR0915"]  # ... they reach no private name, so SLF001 holds`: the new
`test_specgen1c_panel.py` reaches `page_1b._stage1_page` twice (with `noqa: SLF001`). The comment is now false.

### N-3 (NIT): `result["closed"]` in scorer `--out` has no reader
Only a test reads it. Harmless provenance, but it is a second statement of what the record holds; if kept, say it is
an echo.

## Counts
BLOCKER 0, SHOULD-FIX 3, NIT 3. The 20 panel tests pass in my export (`pytest specgen1c/tests/test_specgen1c_panel.py`).
