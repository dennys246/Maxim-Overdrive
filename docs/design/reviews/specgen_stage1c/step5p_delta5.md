# Review 5p, delta 5 (Executor, Trust boundary): fold 5, fdb96cd

**Counts: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT (new). Delta 4's SF-1 partly fixed (the new SHOULD-FIX is its remainder), N-1 and N-2 fixed.**

Scope: `git diff a90c203 fdb96cd`, without `step5p_delta4.md`. Read in a `git archive` export of fdb96cd, with the author's venv read-only; every mutation was made in the export under PYTHONDONTWRITEBYTECODE=1 and restored (`git status` clean at the end).

## What I ran

| Run | Result |
|---|---|
| Spike suite (`MAXIM_OVERDRIVE_ALL_TIERS=1 -n 6 specgen1c/tests`), tree record open | 807 passed |
| `tests/test_isolation.py` from the export root | 74 passed |
| `sys.exit(main())` replaced by `pass` in `scorer.py`, check test | red (FileNotFoundError: `--draw` wrote nothing) |
| A valid record that closes P (`closed.close(Closed({}), "P", …)`, `read_closed` accepts it) written to `spikes/specgen1c/state/closed.yaml`, whole suite | 807 passed |
| Same record, with the sitecustomize's `closed.CLOSED = …` line removed | red: the `--draw` run exits 2 |
| Same record, with `check()` keeping every variable except `SPECGEN1C_TEST_CLOSED_RECORD` for its children | red: "Error in sitecustomize … KeyError", then "step P closed without it (O189)" |
| **Same `check()` mutation, tree record open (the state the gate runs in today)** | **passes** |
| `read_closed()` removed from `closed.record_digest`, the N-1 test | red (FileNotFoundError) |
| `python -c "import sitecustomize"` from the venv, without PYTHONPATH and then with a directory holding a sitecustomize | Homebrew's `lib/python3.12/sitecustomize.py`, then the one on PYTHONPATH: it is shadowed |
| grep of the tree for `SPECGEN1C_TEST_CLOSED_RECORD` and `sitecustomize` | only `test_specgen1c_scorer_check.py` |

The author's three proofs reproduce. The fold table says 806 of 806 with P closed; I count 807, the 806 plus fold 5's N-1 test. That is a count, not a defect.

## Status of delta 4's findings

| Finding | Status | Evidence |
|---|---|---|
| SF-1 SHOULD-FIX: the exit test no longer ran the shipped `-m` entry or a real `--check` | **fixed in part**: the shipped entry and the real `--check` are run again (red when the entry is emptied). The claim that every process reads the test's record holds only while the tree's record closes P. Today it can't fail: see SF-A | the runs above |
| N-1 NIT: a missing record met as a traceback when scoring panel runs | fixed | `record_digest` calls `read_closed()` first; `test_a_score_refuses_a_missing_record_rather_than_crash` goes red with that call removed |
| N-2 NIT: a close's output names the record from before the close, and nothing says so | fixed | the comment at `scorer.py::main`. It is true: `record_digest()` runs before `close()` writes |

## Trust-boundary checks on the sitecustomize

- **Shipped code never reads `SPECGEN1C_TEST_CLOSED_RECORD`.** Only the test's generated file reads it. If an operator sets it, nothing happens. The record moves only when a file named `sitecustomize.py` on the operator's own PYTHONPATH sets `closed.CLOSED`, and that is arbitrary code execution already, outside the spike's trust boundary. No new path in.
- **`check()` passes the environment to its children** (`env={**os.environ, …}`), so they get the same PYTHONPATH and the same variable. Confirmed by mutation: drop only the variable and the children fall back to the tree's record.
- **It shadows the interpreter's sitecustomize.** See N-A.
- **A failing sitecustomize is swallowed.** `site` catches any exception from sitecustomize, prints "Error in sitecustomize", and the process carries on with the default `CLOSED`, which is the tree's record. See SF-A.

## New findings

### SF-A SHOULD-FIX: `test_specgen1c_scorer_check.py::test_a_run_set_scores_and_draws_alike_under_two_hash_seeds` can't fail on record isolation while P is open

How it fails: CPython's `site.execsitecustomize` turns any exception in the test's sitecustomize into a warning on stderr. It might be a renamed variable, a `check()` that stops forwarding the environment, a rename of `closed.CLOSED`, or an import error in the bootstrap. In each case every process quietly reads the tree's `state/closed.yaml`. The test's record is `closed.text(Closed({}))`, which is byte-identical to the tree's committed record. Nothing asserts which record a process read, and the draw step's stderr isn't inspected. So while P is open, a broken bootstrap is green.

Reproduced: with `check()` dropping `SPECGEN1C_TEST_CLOSED_RECORD` for its children and the tree open, the test passes. The same mutation with P closed is red.

The harm comes when the owner closes P: from that commit, every gate goes red until someone finds the bootstrap regression. That is the S-2 outcome this machinery exists to prevent. The fold's evidence only shows the guard working in a tree state the gate never runs in.

Fix, **verified** in my export: make the test's record differ in bytes from the tree's (`closed.text(closed.Closed({})) + "# the test's own\n"`). Then assert that `d1.json`, `d2.json` and `r.json` each carry `closed_record == closed.labels_digest(record)`. With the tree open, that test passes (1 passed). With the `check()` mutation above, it goes red (1 failed). The `--check` output is the checked children's own (`check` copies `out*.json`), so this covers the children too. Optionally, also assert that "Error in sitecustomize" is absent from stderr.

### N-A NIT: the test's sitecustomize shadows the interpreter's own

On this machine the venv's base Python is Homebrew's, which ships `lib/python3.12/sitecustomize.py`. With the test's PYTHONPATH it no longer runs (shown above). In this venv (no system site-packages) that file only rewrites `sys.prefix` and the path spelling, and moves `/Library` site-packages to the end of `sys.path`. Nothing the spike outputs reads any of that, so the scores are unaffected today. But the test's comment ("Python imports a sitecustomize from PYTHONPATH") doesn't say it replaces one, and an interpreter whose sitecustomize does matter (a distro build, or a coverage hook placed there rather than in a `.pth`) would behave differently under this test than in use. A one-line note in the comment is enough. Alternatively, the bootstrap could chain to the shadowed module, but that is unverified and I don't recommend it.

### N-B NIT: `test_…_two_hash_seeds`: the draw step lost its diagnostic

The draw step changed from `assert done.returncode == 0, done.stderr` to `check=True, capture_output=True`. On failure, pytest shows `CalledProcessError … returned non-zero exit status 2` without the scorer's refusal text (seen in the run where the record line was removed). The `--check` step keeps `stdout + stderr`. Failure scenario: a red gate on CI whose cause can't be read without rerunning locally. Keep the stderr assertion.

## Not found

- No other module binds `CLOSED` by value; all go through `closed.CLOSED`, so the assignment in the sitecustomize reaches every reader.
- The `test_isolation.py` `ALLOWED_SPAWNS` row edit is a comment only, and the scan passes.
- `record_digest` reads the file twice (once to validate, once to hash). That is a non-issue for a committed, single-writer record.
