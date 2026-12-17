# Round 1, Wire integrity: phase1/velocity-suite (c74e5aa..087ef4f)

Reader: Wire integrity. Read-only in the worktree. I ran things in an export at
`<scratchpad>/rev-wire/tree` (`git archive HEAD`), with the worktree's venv and `PYTHONDONTWRITEBYTECODE=1`.

## What I ran

- `pytest -q -p no:cacheprovider -n 4 --dist loadgroup --durations=3` on `test_remote_gate.py`,
  `test_tooling_config.py`, `test_client_project.py`, `test_check_lock.py` and `test_prepush.py`, once with
  `--cov=scripts` and once without. Result: 148 passed, 3 failed. The three failures are
  `test_tooling_config.py::test_the_gate_runs_every_tests_directory_in_the_tree`, `::test_ruff_lints_every_tracked_python_file`
  and `::test_no_nested_ruff_config_can_override_the_root_one`. All three fail on `git ls-files` with exit 128,
  because the export is not a git repository. The branch didn't cause them. The new guard test and both new
  remote_gate tests passed under xdist, and pytest-cov printed one combined report across the workers.
- `scripts/check_lock.py` in the worktree venv: `PASS (py3.12.txt, 0 difference(s))`. The installed versions are
  xdist 3.9.0 and execnet 2.1.2.
- A probe in `<scratchpad>/rev-wire/probe`: a failing test that prints `remote-gate: HEAD <40 hex>` to stderr, run
  under `-n 2`. pytest echoes the line at column 0 in its "Captured stderr" section. Then
  `remote_gate.verdict` on a `Remote` that holds two HEAD lines. It refuses with "the remote gated [real, other],
  not real". Both feed NIT-1.
- I did not run the whole suite or `prepush.sh`. I did not reproduce the mini timings. The claim that the full suite
  passes under xdist rests on the author's run.

## Contracts table

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after |
|---|---|---|---|
| **Gate**: the gate's pytest command line (`scripts/prepush.sh`) | prepush.sh: serial → `-n auto --dist loadgroup --durations=30` | CI `test.yml`, `nightly.yml`, `drift.yml` (all run prepush.sh); `remote_gate.py` GATE_SCRIPT; `test_client_project.py:398-400` (env switches; `step "tests, every tier` order); new guard in `test_tooling_config.py` | The workflows install `.[dev,maxim]`, so all of them now get xdist (drift gets it unpinned, which is correct). The step label still begins `tests, every tier`, so the `index()` check at test_client_project:400 still finds it. Nothing parses the old label further. Owner: prepush.sh itself, with the plan V1 as its scope. OK. |
| **Gate**: coverage data files | prepush.sh: `rm .coverage coverage.xml` → also `.coverage.*`; pytest-cov now combines per-worker files | `pyproject` `fail_under = 100`; diff-cover reads `coverage.xml`; `lint_coverage.py` reads only pyproject | Consumers still get one combined `.coverage` and one `coverage.xml`. Clearing `.coverage.*` stops a killed run's leftovers from being combined in. `.gitignore` lists `.coverage` and `coverage.xml`, but **not** `.coverage.*`. A run killed mid-way could leave `.coverage.<host>.<pid>` files that make the tree dirty for `git status`. Unverified; see NIT-3. |
| **Gate**: `xdist_group("godot")` mark | 2 modules (`test_godot_gate_fixtures.py`, `test_godot_net.py`) | xdist loadgroup scheduler; `--strict-markers` (xdist registers the mark); new guard `_module_marks` | Both modules run on one worker. The `imported` session fixture (`test_godot_gate_fixtures.py:49`) builds into `tmp_path_factory`, so it is safe even if split. Nothing else in `tests/` or `spikes/*/tests` calls `run_godot`, and `godot_check.py` runs before pytest. The guard scans only `tests/`, but no spike test runs Godot, so this is OK today. |
| **Persisted state**: lockfiles `constraints/py3.12.txt`, `py3.14.txt` | uv compile → +execnet, +pytest-xdist, two `# via` comments | `check_lock.py`; CI install `-c`; remote_gate venv stamp (hashes lock+pyproject); `golden.yml` (`.[dev]` with -c) | Only additions moved, which I checked in the diff, in both files. The remote venv rebuilds once because the stamp changes. golden.yml now installs xdist, which does nothing there because it passes no `-n`. OK. |
| **Operator surface**: `remote_gate.py` output and `--work` | GATE_SCRIPT: `\| tail -n 40` + PIPESTATUS → whole output, `exit $?`; `Remote.keep` writes `<work>/<flat_name>.log` | `ssh()` (HEAD-line presence), `verdict()` (HEAD uniqueness, PASS match), `Remote.tail()` (20+20 lines to stderr), `gate_branch` | The exit code is unchanged: there is no pipe now, so `$?` is prepush's. `verdict` now scans **every** line of the gate's output for HEAD and PASS, not just the last 40. PASS still needs `code == 0`, so it cannot pass wrongly. A HEAD line inside pytest's failure output can change the diagnosis (NIT-1). The log is written only after `ssh()` returns. When `ssh()` refuses first, no log is written, and an older `<branch>.log` survives without being named (NIT-2). |
| **Persisted state**: the kept log `.remote_gate/<branch>.log` | new | the operator; `.gitignore:23` (`.remote_gate/`) | Ignored, so it never dirties the tree or the gate. It holds the whole masked output, so the B46 partial-mask defect now lands in a file (SF-1). |
| **Claims**: CLAUDE.md Commands | +inner-loop line, +testmon/log note | sessions | `--lf` needs the cache plugin. pyproject `addopts` doesn't disable it (only the gate does), so the command works. `(/ as +)` matches `flat_name`. The default `--work` is `ROOT/.remote_gate`, which matches. But `docs/plans/next_steps/rules.md` says logs never go in the worktree (SF-2). |
| **Claims**: `docs/plans/dev_velocity.md` §1 | "a stale figure" → "546 s / 121 s / 150 s" | readers of the plan | This is a measured claim. I can't reproduce it, and the method is described in commit 087ef4f. Other lines of §1 ("in one process", 780 s) are dated CI facts about main and are still true as history. No other doc restates the 2-min figure: I grepped `docs/`, CLAUDE.md and `scripts/`. OK. |
| **Claims**: pyproject `dev` comment | new | readers | It restates the flags that prepush.sh owns ("`-n auto --dist loadgroup` in scripts/prepush.sh"). That is a second copy of the gate's flags (NIT-4). |
| **Mirror / Lifecycle / Wire format / Vocabulary** | untouched | – | There is no wire, protocol, save or vocabulary change. Lifecycle: the remote gatelock `trap` is unchanged, and removing the pipe doesn't change who owns the EXIT trap. |

## Findings

### SF-1 (SHOULD-FIX): `scripts/remote_gate.py::Remote.keep`, B46's trigger fired and the leak surface grew

B46 is a backlog row (`docs/standards_backlog/B46-...md`, status open, `lands_with: 'trigger: the next change to
scripts/remote_gate.py'`). It records that `masked` replaces private values as substrings: when the remote account
name is a prefix of the local one, it masks only that prefix inside a local path. This branch is the next change to
`remote_gate.py`, so the trigger has fired, and the diff neither fixes the row nor updates it.

The branch also widens the leak. Before, at most 40 lines reached only the terminal. Now the whole gate output
persists in `.remote_gate/<branch>.log`. That file is exactly what a session copies into a review report or a PR
when it quotes a failure, and pasting it is what the new "the full log: … in --work" message invites.

Failure scenario: the remote user is `al` and the local user is `alice`. A test failure prints a local path. The
log then holds `/Users/<user>ice/...`. That passes `lint_paths` (it doesn't match `/Users/<name>` cleanly) and gets
pasted.

Fix: either fold B46's own proposed fix (mask the local home, match at name boundaries, add a test with a prefix
user), or update B46 in this branch with a new trigger and a note that the log file now carries the risk.
Unverified.

### SF-2 (SHOULD-FIX): `docs/plans/next_steps/rules.md` (Gate section) and `CLAUDE.md` Commands contradict each other

`rules.md:63-66` (and the same sentence in `next_steps/1a,2,3,4,5_*.md`) says: "Logs go to your scratchpad, never the
worktree." The branch's new default writes the gate log into the worktree (`ROOT/.remote_gate/<branch>.log`), and
CLAUDE.md now tells sessions that this is where the log lives.

A session following its kickoff rules gets two instructions that conflict. Either it passes `--work <scratchpad>`,
and its bundles move there too, so nothing in CLAUDE.md applies, or it breaks a rule it was handed.

The file is ignored, so the rule's practical purpose (a clean tree for the gate) still holds. The text needs one
owner, though. Fix: amend `rules.md` to exempt `.remote_gate/`, which is ignored and is the tool's own, or name
`--work` there. The older step plans are historical briefs and can stay. Unverified.

### NIT-1: `scripts/remote_gate.py::verdict`, a HEAD line in the gate's own output now misdiagnoses a failure

Before this branch, `verdict` saw only the last 40 lines of prepush's output. Now it sees all of them.

pytest echoes a failing test's captured stderr at column 0. I confirmed that with the probe above. The
`test_remote_gate.py` tests print `Remote.tail()`, which can contain a stub `remote-gate: HEAD <sha>` line, to
stderr. If one of those tests fails on the remote before its `capsys.readouterr()`, the real gate's output gains a
second HEAD line, and `verdict` reports "the remote gated [real, stub], not real". I confirmed that message by
calling `verdict` with two HEAD lines. The result is still fail-closed, but it points the operator at a
wrong-commit problem instead of a test failure.

Fix: take only the first HEAD line, the one GATE_SCRIPT echoes before prepush runs, or stop scanning for HEAD once
it is found. Unverified.

### NIT-2: `scripts/remote_gate.py::gate_branch`, a stale log is left unnamed when the remote refuses early

`keep` runs only after `ssh()` returns. When `ssh()` raises because there is no HEAD line (a busy gatelock, no
lockfile, a fetch failure), the previous run's `<branch>.log` stays in `--work` and nothing says it is old. An
operator who opens it, following the habit the new message builds, reads the last run's failure. Unverified.

### NIT-3: `.gitignore`, `.coverage.*` is not ignored

With xdist, pytest-cov writes per-worker `.coverage.*` files and combines them. A gate killed mid-pytest can leave
them behind. The dirty-tree check does count them: `prepush.sh:60` takes `git status --porcelain`, which lists
untracked files. That check runs before the `rm -f .coverage.*` at line 92, so the cleanup never gets the chance to
run. The next gate would refuse with "the tree has uncommitted changes" until someone deletes the files by hand.
The line-107 before/after comparison would catch any leftovers too.

Fix: add `.coverage.*` to `.gitignore`. Unverified: I did not kill a gate to produce the leftovers.

### NIT-4: `pyproject.toml` `[project.optional-dependencies].dev` comment restates the gate's flags

The comment repeats prepush.sh's `-n auto --dist loadgroup`. The flags are owned by `scripts/prepush.sh` and guarded
by the new test. If the flags change, this copy is the one that goes stale (one-owner rule, B36). Fix: say "see
scripts/prepush.sh (V1)" without the flags.

## Checked, nothing found

- No workflow runs pytest directly. Every one goes through prepush.sh, so all of them get the new flags. `-n auto`
  on Windows doesn't apply: `golden.yml`'s Windows job runs no pytest.
- `test_client_project.py:400` still finds the renamed step label.
- No test or spike writes to a fixed path in the worktree, so xdist adds no races: there are no session fixtures
  writing outside `tmp_path_factory`, and `monkeypatch.chdir` only appears in tmp_path.
- No hostname or `platform.node()` output in the gate that the persisted log would add.
- The lock moved only what was claimed, in both files.

## Summary

0 BLOCKER, 2 SHOULD-FIX, 4 NIT.
- SF-1 `remote_gate.py::Remote.keep`: B46's trigger ("the next change to remote_gate.py") fired and is neither fixed
  nor updated, and the partial-mask leak now persists to a file meant to be quoted.
- SF-2 `next_steps/rules.md` vs CLAUDE.md: "logs never in the worktree" contradicts the new default log location.
- NIT-1 `remote_gate.py::verdict`: a HEAD line in pytest's failure output now reports as a wrong commit (probe
  confirmed).
- NIT-2 `remote_gate.py::gate_branch`: when the remote refuses early, a stale log is left unnamed.
- NIT-3 `.gitignore`: `.coverage.*` is not ignored.
- NIT-4 `pyproject.toml` dev comment: restates the gate's xdist flags.
