# Velocity cuts, round 1: folds

Round 1 read f6c23cb with five lenses: Executor, Architecture, Wire integrity, Determinism and replay, and Concurrency
and lanes. No reader was touched, so there was no Trust boundary lens. Four reviewers could not write files, so the
author saved their reports as returned. This table records what the author did for each finding. The delta reviewers
set each status (O25); until they do, the status column reads `unreviewed`.

| Finding | Author's fold | Status |
|---|---|---|
| Executor B1: no test reaches the gate's coverage branches | `tests/test_prepush.py`: a logging fake Python drives every step; four cases assert `--cov`, diff coverage and the PASS suffix. Proven red on `on` becoming `off`, on dropping `--cov`, and on a diff-cover step that never runs | unreviewed |
| Executor SF1, Architecture S1: O188 lacks `amends: O102` | O188 no longer amends O102: the owner withdrew point 2 (ubuntu 3.12 stays required) | unreviewed |
| Executor SF2, Wire SF2, Concurrency N1: `remote_gate.py` says 3.12 | The docstring and the `--python` default say 3.14 | unreviewed |
| Architecture S2, Wire N3: no merge-blocking 3.12 run | Owner ruling: ubuntu 3.12 stays required, without coverage; `REQUIRED` and its tests are as on main | unreviewed |
| Architecture S3, Determinism D1: one numerical stack has no merge-blocking guard | `tests/test_check_lock.py::test_every_lockfile_pins_one_numerical_stack`, cited in CLAUDE.md; red when only `py3.12.txt` moves numpy | unreviewed |
| Architecture S4: O188 reverses plan §6 silently | O188 says it reverses §6 for CI's 3.12 jobs alone | unreviewed |
| Architecture S5: "no code branches on the version" unchecked | `tests/test_workflows.py::test_no_code_branches_on_the_python_version_outside_its_named_sites`; red on a `sys.version_info` read and on `from sys import version_info` | unreviewed |
| Concurrency SF1: a hand-set `GITHUB_ACTIONS` skips coverage, even on 3.14 | `off` is honoured only on a 3.12 interpreter; `test_a_314_actions_job_may_not_skip_coverage`. The forge itself stays possible on 3.12, as before for isolation | unreviewed |
| Wire SF1: the off path never ran on CI | To check in the PR's 3.12 job logs before hand-off | unreviewed |
| Architecture N1: messages name O102 alone | Not changed: the list is O102's again | unreviewed |
| Architecture N2: the reason restated four times | Comments in `prepush.sh`, both workflows and CLAUDE.md now cite O188 | unreviewed |
| Architecture N3: plan §1 cites the required 3.12 job | No change, as the finding proposes | unreviewed |
| Architecture N4: B71's trigger names two Pythons | B71 names CI's ubuntu 3.14 job | unreviewed |
| Executor NIT-1: the dirty PASS line drops `$SKIPPED` | It prints `$SKIPPED` | unreviewed |
| Executor NIT-2: the fetch-depth comment is stale | It names the lint's ratchets too, in both workflows | unreviewed |
| Concurrency N2: the mini rebuilds venvs after merge | To say in the hand-off note | unreviewed |
| Concurrency N3: `verdict` accepts a PASS with a skip suffix | Not changed: `env -i` keeps both variables off the mini | unreviewed |
| Determinism D2: the 3.14 leg's golden comparison measured on arm64 only | Moot for the merge since ubuntu 3.12 stays required; not measured on x86_64 | unreviewed |
| Wire N1: the drift issue nothing closes | Moot: the ruleset doesn't change | unreviewed |
| Wire N2: `drift.yml`'s 3.12 legs still measure | Intended: O188 names `test.yml` and `nightly.yml` only | unreviewed |
