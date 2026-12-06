# lock-135 review, round 1: Wire integrity

**Reviewed:** `git diff d12627c..HEAD` on `phase1/lock-135` (b490905, c5541cf, 9fd6d01). `origin/main` is still
`d12627c`. The checks ran read-only in the worktree's `.venv` (Python 3.12.12, pymaxim 1.3.5, import-linter 2.17,
grimp 3.20, rich 15.0.0). Mutations ran on an archive copy under `<scratchpad>/review-wire/tree`.

**Summary:** 0 BLOCKER, 2 SHOULD-FIX, 3 NIT. The lock and pin moves are sound on every consumer I could reach. The
defects are in what the records claim, and in the brief's exit test, which fails on this branch as written.

## Findings

### W1: SHOULD-FIX, `docs/lessons/61-a-fix-that-arrives-as-a-deprecation-keeps-a-strict-gate-red.md` (title and body), and `O141` (the gate's failure site)

**Defect.** The lesson's central claim is false when measured. Its title says the gate "can't tell that from the
defect", and its body says the failure "looks the same as the defect still being there". With the defect present
(1.3.4), the OD-I1 gate reports `XFAIL` and the suite passes; that is the commit's own baseline, "124 passed, 3
xfailed". On 1.3.5 it reports `FAILED`, with a `DeprecationWarning` traceback. Those are different outcomes, and
the difference is exactly what CLAUDE.md's narrow `raises=` rule exists to produce ("a precondition the gate needs
raises something other than its `raises=` type"). The title's "red, not XPASS" is also off: `XPASS(strict)` is
reported as `FAILED` too. Both flips are red, and only the reason differs.

A second inaccuracy appears in both the lesson and O141: they say the warning came from the gate's
`get_totals(now=0.0)` call ("warns on the keyword"; "O75's gate held only `get_totals`, so on 1.3.5 it failed on the
`DeprecationWarning`"). The warning actually fires earlier, at the gate's setup line
`tracker.record(..., timestamp=1.0)`, so the gate never reached `get_totals`. Measured: I restored
`d12627c:tests/test_maxim_fixes_pending.py` into the copy and ran it on 1.3.5 with `-rA`. The result was 4 failed,
2 passed: OD-I3 and OD-I6 went `[XPASS(strict)]`, and OD-I1 and its stand-in failed with
`DeprecationWarning: CostTracker.record(timestamp=...) is deprecated and ignored ... (D-WC5, #1769)` from
`cost_tracker.py:47`.

**Failure scenario.** The lessons are the evidence base for pushbacks to Maxim. A later session reads lesson 61,
concludes that strict gates are blind to deprecations, and either builds a mechanism to fix a non-problem or argues
upstream from a wrong premise. Lesson 61's own consequence ("read the failure's exception") is right, and the record
gets its own exception site wrong.

**Fix (unverified, text).** State what happened. The gate went red rather than staying `XFAIL`. That red looked like
a flip, but for a different reason: a `DeprecationWarning` from `record(timestamp=)` in the gate's setup, not a
pass. Only reading the reason told "moot" apart from "fixed". In O141, change the site to `record` (the setup) and
`get_totals` (the bar). O141 is the author's record this round, so it is still editable before merge.

### W2: SHOULD-FIX, the brief's exit test (`docs/plans/next_steps/2r_lock_135.md`, line 73) fails on this branch

**Defect.** `! grep -rq 'test_maxim_fixes_pending' tests scripts src pyproject.toml || exit 1` exits 1 here. It
matches `tests/fixtures/records/today/docs/lessons_maxim_in_games.md:604`, the records layout's frozen "today"
snapshot (from `cd4f2a9`). That fixture quotes lesson 41's text and must not be edited to satisfy the grep. Measured:
running the exit test's lines in order stops at that grep with exit 1, and
`grep -rl test_maxim_fixes_pending tests scripts src pyproject.toml` prints only that fixture. Every other line
passes: the pins, `check_lock`, the file is gone, O141 exists, the three rows close at 1.3.5, OD-I1 cites O141, and
the three test modules give 121 passed.

**Failure scenario.** The hand-off says the exit test passed when it can't, or a fold "fixes" it by editing a frozen
fixture, which breaks the records-layout tests that compare against it.

**Fix (unverified).** Report it in the PR body and ask the owner to amend the brief's grep, for example by adding
`--exclude-dir=fixtures`, or by grepping `tests/*.py`. The brief isn't in this step's file list, so the author can't
change it.

### W3: NIT, `tests/test_tooling_config.py::_lint_imports` (consumer of lint-imports' stdout)

**Defect.** The c5541cf commit message says "prepush.sh reads only the exit code". That is true, but there is a
second consumer: `test_a_planted_violation_fails_the_gates_import_command` asserts `contract in broken.stdout`.
import-linter 2.17 renders through rich, which 2.6 did not, so it wraps the output to the width in the inherited
`COLUMNS` environment variable. Measured with `pytest tests/test_tooling_config.py -k planted`:
- With no setting, `FORCE_COLOR=1`, `COLUMNS=60` or `COLUMNS=50`: 5 passed.
- With `COLUMNS=45`: 1 failed.
- With `COLUMNS=40`: 2 failed (`encoding.py` and `data.py`; the contract name is split across lines).

At the default width of 80, a future contract whose asserted prefix runs past the line would fail the same way.

**Failure scenario.** Someone runs the suite with `COLUMNS` exported narrow (a split tmux pane, some CI setups).
Two gate-proof tests go red for a cosmetic reason, or someone later "fixes" them by loosening the assertion.

**Fix (verified).** Add `"COLUMNS": "1000"` to `_lint_imports`'s `env`. On the copy, with `COLUMNS=40 FORCE_COLOR=1`,
the result was 5 passed. The file isn't in this step's list, so this is the author's call: fold it, or record it
with the trigger "the next import-linter raise".

### W4: NIT, `docs/lessons/41-...md` (`amended: []`) and `docs/maxim_upstream/joint_plan_DRAFT.md` (row JP14) cite the deleted module as live

**Defect.**
- Lesson 41 says, in the present tense, that `tests/test_maxim_fixes_pending.py` "holds OD-I1, OD-I3 and OD-I6 red",
  and that OD-I1's gate "flips on #1773". On the release, it didn't flip (W1). Nothing points a reader from 41 to
  61.
- JP14 lists the deleted module as evidence with the status "exists; the 1.3.5 flip is intended".

**Failure scenario.** A reader follows JP14 or lesson 41 to a file that no longer exists, or takes "flips on #1773"
as having held at 1.3.5.

**Fix (unverified).** Add an `amended` entry to lesson 41 pointing to lesson 61, and update JP14's status at the
upstream lane's next run. Neither file is in this step's list, so record each with its trigger: the lane's next run
for JP14, and the owner's call for lesson 41.

### W5: NIT, open hand-off items the tree can't show

- **Stage 1b provenance (brief part 5).** `spikes/specgen1b/provenance.py::engine` hashes the whole
  `constraints/py3.12.txt`. After this branch, `scorer.py` refuses every committed run set (`runs/`) unless it is
  given `--rescore-on-this-tree`. That happens even though no package stage 1b re-derives with has moved: numpy and
  scipy are unchanged. The spike's tests use synthetic headers (`spikes/specgen1b/tests/_support.py`), so by
  reading they are unaffected. I started a run of them, but it hadn't finished when this report was written, so I
  claim no result for it. The brief requires telling the stage 1b session and the owner before the first push, and nothing in
  the tree or the commits records that this was done.
- **Unused reserved ids.** O142, B66 and B67 are unused, and the PR body must release them.

## Checked and sound

**Lockfiles**
- Both lockfiles are fresh resolutions. `uv pip compile pyproject.toml --extra dev --extra maxim --python-version
  {3.12,3.14} --no-header`, seeded from a copy of each lockfile, reproduces each file exactly apart from the three
  header lines.
- The two lockfiles are identical outside comments, so they still resolve one numerical stack.
- Only pymaxim, grimp, import-linter and rich move. numpy and scipy do not.
- `check_lock.py`: PASS (py3.12.txt, 0 differences). `pip check`: clean.

**Versions and wheels**
- import-linter 2.17, grimp 3.20 and rich 15.0.0 are the newest on PyPI, and pymaxim 1.3.5 is the newest release.
- pymaxim 1.3.5's metadata reads `rich<16.0,>=13.0.0`, with numpy and scipy bounds unchanged.
- grimp 3.20 publishes cp312 and cp314 wheels for manylinux_2_17 x86_64 and macOS arm64, so `test.yml`'s and
  `nightly.yml`'s matrices can install it. I didn't run a 3.14 venv: read `test.yml`'s 3.14 jobs after the push.

**Claims about pymaxim 1.3.5, read in the installed release**
- `attention/salience_map.py` and `salience/salience_network.py` read `is not None`.
- `CostTracker.record`, `get_totals` and `get_per_provider_totals` call `_ignore_caller_clock` and use
  `time.time()`.
- `similarity/semantic.py:682` loads with `allow_pickle=False`.
- No code inside Maxim passes a caller clock to `CostTracker`, so no Maxim-internal path raises the warning under
  warnings-as-errors.
- No code in Overdrive's `src/`, `scripts/`, `spikes/` or `tests/` calls `CostTracker`.

**Consumers of the import-linter and grimp raise**
- The gate's own command (`prepush.sh::lint_imports`, via `importlinter.cli.lint_imports_command`) still works: 11
  contracts KEPT, 0 broken, exit 0.
- `python -m importlinter.cli` still checks nothing and exits 0, so prepush.sh's comment is still true.
- `test_tooling_config.py`, `test_input_allowlist.py` and `test_check_lock.py`: 149 passed.
- Planting `import http.client` in `simcore/core/heat.py` turns the externals allowlist red on grimp 3.20's graph
  ("simcore.core.heat imports http"), so `tests/_imports.py::external_imports` is not vacuous after the raise.

**CI consumers of the lockfiles**
- `test.yml` and `nightly.yml` install with `-c constraints/py<ver>.txt`.
- `drift.yml` installs unpinned, but `pyproject.toml` pins import-linter and grimp exactly, so its contract reading
  is the same.
- The golden image installs only numpy, scipy and pillow from the 3.12 lockfile, and none of them moved.
- `remote_gate.py` reads the lockfile by name only.

**References to the deleted module**
- Nothing in `tests/`, `scripts/`, `src/` or `pyproject.toml` references `test_maxim_fixes_pending` except the
  frozen fixture (W2).
- No `ALLOWED_SPAWNS` entry, gate-registry row or lint names it.
- The review records and plans that cite it are historical.

**Roadmap rows**
- OD-I3 and OD-I6 close with **Done:** at 1.3.5. OD-I1 closes as moot, citing O141, with the five sites as they
  read in the release.
- The step's next-steps row already exists from main.
- `lint_standards.py` passes (run as part of the exit-test sequence).
