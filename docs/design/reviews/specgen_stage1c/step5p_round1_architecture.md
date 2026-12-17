# Architecture lens: stage 1c step 5's panel page (2b8df1a on 7c8ba37)

Read: the whole of `panel.diff`; in my export `closed.py`, `panelpage.py`, `runsets.py::load`/`expected_draw`,
`runset.py::draw`, `scorer.py::read_label_sets`/`close`, the plan's step 5, brief §7 and O187/O189.
Counts: 1 BLOCKER, 1 SHOULD-FIX, 4 NIT.

## BLOCKER

**A1. `spikes/specgen1c/scorer.py::close` (with `scorer.py::draw`, `scorer.py::score`): the record holds the
guarantee only at the runner. A batch run before the close can still be drawn, labelled and scored after the panel
has been seen.**
O189 (1) says the scorer closes a step "only when every batch run of it is complete", and that the record makes the
rule hold "at both ends: no batch after the panel was seen, no panel before the labels". The code doesn't check
every batch run of the step. It checks the runs passed on the command line (`every` is built from `rs.outcomes`).
The record is then consulted in only two places: when the runner starts (`runset.py::_start`, `check_open`) and when
the page admits columns (`panelpage.py::columns`). `scorer --draw` and plain scoring never read it.
Failure scenario: the owner runs P's batches 1 and 2, labels b01, and runs `scorer --close P` passing only the b01
runs. The close succeeds with `P: [P-b01]`. The panel page now admits P's arms, and the owner looks at it. Then
`scorer --draw` on the b02 runs writes a "blind" label set for a closed step, and scoring b01 and b02 together
counts those post-panel labels in P's yes rate, which is the keep/drop judgement. That is exactly the bias brief §7
and O189 exist to prevent. It is also the gap O189 named when it rejected the alternatives ("can't stop a later
batch", "procedure alone enforces nothing"): here, procedure is what stops it.
**Reproduced:** `spikes/specgen1c/tests/test_zz_arch_repro.py` in my export. It closes P on b01 while b02's runs
exist, then `scorer.main --draw` on b02 returns 0 and writes a key, and scoring b01+b02 returns 0. One test, passed
in 38.7 s.
Root cause: the record says which sets a step closed on, but nothing downstream treats it as the definition of the
step's batches. So the "closed" invariant is enforced at one entry point (starting a run) instead of at the act that
can be biased (drawing and labelling). Unverified direction, not a design: the scorer reads the record, and for a
closed step it refuses a `--draw`, a label set or a scored batch outside the step's closed sets. Alternatively,
O189's wording is amended to say "the runs it reads", with the owner's ruling. Either way, the code and the ruling
must say the same thing (see A2).

## SHOULD-FIX

**A2. The close contract is restated in six places, and the restatements disagree:** O189 (1);
`closed.py` module docstring; `closed.yaml`'s header (`closed.py::_HEAD`); `scorer.py` module docstring;
`scorer.py::close` docstring; `panelpage.py` module docstring (plus the plan's step 5 line, which only names it,
which is fine).
- O189: "every batch run of it is complete".
- `scorer.py` docstring: "when the runs are every batch of it, complete". That claims a check the code doesn't
  make (A1).
- `closed.py` docstring: "the step's runs it reads are complete … (closing before a batch runs ends the step
  there)". This matches the code, but it narrows the owner's ruling in a code comment, which is a decision made
  outside the decision record.
- `scorer.close` docstring: "its complete runs, every batch with the owner's set".
Failure scenario: a reader (the owner deciding when to close, or the next session) trusts the scorer's docstring
or O189 and believes that leaving a batch out is refused. It isn't. Under "one owner per contract", O189 is the
owner. The code docstrings should point to it and state only what the code does, without paraphrasing the rule in
three different strengths. Reproduced by reading. Fixing A1 settles which wording is true. Then cut the rest down
to a pointer to O189.

## NIT

**A3. `runsets.py::RunSet.shows` has `default_factory=dict`.** There is one constructor (`runsets.load`, which I
grepped: no other `RunSet(` in `spikes/`), so the default serves no caller. It only lets a panel `RunSet` exist
without `shows`. In that case `panelpage.columns` returns no columns, and `build` refuses with the misleading "no
panel sample here has an object to show" instead of naming the missing field. Push it into the type: make it a
required field, or validate it in `__post_init__` (`kind == PANEL` iff `shows` is non-empty). Unverified.

**A4. `panelpage.py::build` recomputes the panel draw as `runset.draw(draws.R_AND_D[0], None, panel=True).rows`.**
The `R_AND_D[0]` step is a dummy argument (the rows don't depend on it), and this is the third place the panel's
draw is derived (the runner, `runsets.expected_draw`, and here). `runsets.load` has already checked each run
against its draw, so the `RunSet` could carry those rows. As written, if `draw()` ever made the rows depend on
`for_step`, the page would silently lay out P's rows for every column, and `page_data` would raise a bare `KeyError`
(not `FileRefused`), giving a traceback. Not reproduced: no such change exists today.

**A5. `closed.py` reads the module global `CLOSED` at call time (`read_closed`, `write_closed`, `check_open`).**
The runner and the scorer don't pass the record. The autouse fixture in `tests/conftest.py`, which monkeypatches
that global for every test in the package, is the symptom: the collaborator is hidden rather than required. It
works and is acceptable in spike code, but `check_open(step, c=None)` has a `c` parameter that no caller or test
uses (I grepped). Drop it, or have the runner pass the record. Reproduced by grep.

**A6. `panelpage.py::page_data`/`build` use `page_1b._stage1_page` and `page_1b._gone`** (private, `noqa:
SLF001`). Stage 1's page and overlap rule are now consumed by two pages (5b's `labelpage` and this one), so they are
a de facto interface of `specgen1b.labelpage`, without a public name. Low risk, because `build` refuses loudly on
any substitution count other than 1, and `test_every_substitution_matches_stage_1s_page_once` pins that.

## Nothing found

- **Separation of `closed.py`**: one job (the record: read, render, close, check). `scorer.close` decides, and
  `closed.close` is a pure transition. `panelpage.columns` / `page_data` / `substitutions` / `build` each have one
  job. Stage-order and one-time-close invariants are held both in `close` and in `read_closed`, so a hand-edited
  record can't bypass them.
- **No band-aids**: no swallowed exceptions. `main` maps only `FileRefused` to exit 2. The one-pass `re.sub` fill
  is a real fix for hole re-injection, and the test reproduces it.

I did not check the author's mutation and test-count claims: that is the Executor lens.
