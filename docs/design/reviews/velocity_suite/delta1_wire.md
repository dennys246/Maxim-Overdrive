# Delta round 1, Wire integrity: phase1/velocity-suite (087ef4f..85d79c2)

Reader: Wire integrity, delta round. I stayed read-only in the worktree. I ran everything in a clone at
`<scratchpad>/drev-wire/tree` (HEAD 85d79c2), using the worktree's venv with `PYTHONDONTWRITEBYTECODE=1`. The tests
load `scripts/remote_gate.py` from the clone by file path, so my mutations reached them.

## What I ran

- `pytest -n 4 --dist loadgroup` on `test_remote_gate.py`, `test_tooling_config.py`, `test_client_project.py` and
  `test_check_lock.py`: 145 passed.
- `scripts/lint_standards.py --base origin/main`: PASS with 0 findings, including the records lint over B46 and B70.
- `git check-ignore -v .coverage.gw0.123`: matched by `.gitignore:16`.
- Mutations on `remote_gate.py`, each restored after its run:
  - drop `local_masks` from `config`: the B46 test goes red, with the unmasked local path in the assertion.
  - read PRIVATE lines after HEAD: 1 failed.
  - take every HEAD line, the old rule: 1 failed.
  - PASS anywhere / no `unlink` / `--workers` dropped from `env -i`: results in the last section.
- A plant in `tests/test_zz_plant.py`: it reads the switch as `"MAXIM_OVERDRIVE_GODOT" not in os.environ` and
  `os.environ["MAXIM_OVERDRIVE_GODOT"]` and has no group. The guard stays green (2 passed). See D-N2.
- xdist 3.9.0's `plugin.py` reads `PYTEST_XDIST_AUTO_NUM_WORKERS` for `-n auto`. `prepush.sh` doesn't rebuild the
  environment before pytest, so the variable `env -i` passes reaches pytest.

## Contracts table (contracts the fold changed)

| Contract | Producer, before → after | Consumers | What each consumer gets |
|---|---|---|---|
| `remote_gate.py` CLI | `--workers N` added (int, ≥1, else GateRefused); `""` when absent | operators, CLAUDE.md Commands | `--workers 0` refused, tested. No upper bound, so an operator typo like 300 forks 300 workers on the mini (operator error, not a finding). CLAUDE.md names the flag. OK |
| GATE_SCRIPT positional args | `$1..$5` → `$6 workers`; `shlex.join` sends `''` when empty | GATE_SCRIPT under `set -u` | `$6` is always passed, so `set -u` can't trip. `${workers:+…}` expands to nothing when empty and to one word when set (an int, so no splitting). OK |
| `env -i` allowlist | + `PYTEST_XDIST_AUTO_NUM_WORKERS` only when given | prepush.sh → pytest `-n auto` | Tested through the stub (`workers=3`, `workers=auto`). The only new name reaching the gate. OK |
| `masked` / `local_masks` | masks = ssh masks → + local home `<home>` and account `<user>` | `copy()` (scp errors), `Remote.tail/keep/shown` (every log and message) | Longest first: the home is replaced whole before either account. Proved red without it. A short local account garbles text and never leaks it, which the docstring records as the trade-off. OK |
| Control lines (`ssh`, `verdict`) | PRIVATE anywhere → only before the first HEAD; HEAD list → first HEAD; PASS any line → last non-blank stdout line | `verdict`, the HEAD presence check in `ssh()` | prepush's last stdout line is its PASS printf, and nothing in GATE_SCRIPT prints after it (the EXIT trap is silent; stderr is a separate stream). The `ssh()` refusal check still uses `any(HEAD)` over the whole log, but it only decides between "refused" and "go on to the verdict", and the verdict takes the first HEAD. OK |
| Kept log `<work>/<name>.log` | written after ssh → unlinked before the gate's ssh, written after | operators | Stale after a refusal at the ssh step: fixed. Stale after a refusal at bundle, copy or prepare: still there (D-N1) |
| Godot xdist groups | one shared `"godot"` → one per module, named after the stem | xdist loadgroup; the session fixture of `test_godot_gate_fixtures`, the module fixture of `test_godot_net` | Each fixture imports once on its own worker. Neither module shares a fixture with the other, so the split adds no second import. Nothing parses the `@group` node-id suffix (grep: no `@godot` anywhere). OK |
| Guard `test_the_gate_runs_…_one_worker` | list-only pytestmark, `tests/` → any shape, `tests/` + `spikes/*/tests`, flags read from code lines | the gate | Takes one mark, a list, a tuple or an annotated assignment, and skips comments. It detects a Godot module only by an `environ.get` or `getenv` call (D-N2) |
| B46, B70 records + index | B46 `open` → `done` (`done_in`); B70 new | `records.py index`, lint_ids | Lint passes. The index hash is regenerated. B70's trigger is concrete. OK |
| Docs | rules.md, CLAUDE.md, pyproject comment, plan V2 | sessions | rules.md exempts the ignored log. The pyproject comment points at prepush.sh. CLAUDE.md's testmon claim matches `check_lock.py:58-59`, which refuses unlocked extras. OK |

## Fold statuses (reviewer-set, from the tree)

| Finding | Status | Evidence |
|---|---|---|
| Wire SF-1 (B46) | **fixed** | `local_masks` sits in `config`'s masks. `test_a_remote_account_that_prefixes_…` goes red when it is removed (my mutation). B46 is `done` and lint passes |
| Wire SF-2 | **fixed** | `docs/plans/next_steps/rules.md:68` exempts the remote gate's ignored log. That agrees with CLAUDE.md |
| Wire N1 | **fixed** | `verdict` takes the first HEAD and the last line. `ssh` takes PRIVATE lines only in the prelude. Reverting the prelude rule or the HEAD rule turns `test_control_lines_inside_the_gates_output_are_not_taken` red (my mutations). The PASS-last mutation is in the last section |
| Wire N2 | **fixed** (the scenario named: refusal inside `ssh()`) | `gate_branch` unlinks before the gate's ssh call. `test_a_refusal_before_the_gate_leaves_no_older_log` covers it. Earlier refusals remain: D-N1 |
| Wire N3 | **fixed** | `.gitignore:16` `.coverage.*`, checked with `git check-ignore` |
| Wire N4 | **fixed** | the pyproject comment no longer restates flags, only names prepush.sh |
| Determinism N1 | **fixed** (recorded) | The margins (2–3× at load 48) and the rule against raising a limit quietly are in the tree, in `round1_determinism.md` and the fold row. The hand-off note isn't in the tree, so I can't read it |
| Determinism N2 | **fixed** (recorded) | The fold row names the method (a seeded `pytest_collection_modifyitems` plugin under `-n auto --dist loadgroup`) and the seed, 20261216. Residual NIT: it doesn't say how the plugin was loaded (`-p` or `PYTEST_PLUGINS`), and the plugin isn't committed, so the run can't be repeated exactly. The hand-off note should carry the loading line |

## New findings

### D-N1 (NIT): `scripts/remote_gate.py::gate_branch`, a refusal at bundle or copy still leaves the older log

`kept.unlink` runs after `make_bundle`, `check_bundle` and `copy`, and `prepare()` runs earlier still, in `main`. If
any of those refuses (for example, scp fails twice), the previous run's `<name>.log` survives in `--work`. The code
comment says "a refusal before the gate leaves no older run's log", and that is false for these paths. The
operator's scenario is the one in round 1's N2: someone opens `.remote_gate/<branch>.log` and reads the last run's
verdict as this run's. The failure is mild because these refusal messages don't name the log.

Fix (unverified): unlink at the top of `gate_branch`, before `make_bundle`. Better still, unlink every branch's log
in `main` before `prepare`.

### D-N2 (NIT): `tests/test_tooling_config.py::_reads_the_godot_switch`, other ways of reading the switch escape the guard

The guard detects a Godot module only by a call to `environ.get` or `getenv` with the constant. A module gated by
`"MAXIM_OVERDRIVE_GODOT" in os.environ` or `os.environ["MAXIM_OVERDRIVE_GODOT"]`, or by a conftest fixture that reads
the switch, is never counted as gated. My plant of the first two shapes with no group left the guard green. The
cost is speed only (Concurrency round 1: correctness doesn't depend on the group), hence NIT.

Two smaller gaps in the same guard:
- `trees` is keyed by stem, so two spike modules with the same name shadow each other.
- The fold row says "four plants", but none of them plants a switch-read shape other than `environ.get`.

Fix (unverified): also match `ast.Compare` and `ast.Subscript` on the constant, and key `trees` by path.

## Remaining mutation results

Each mutation was restored after its run, and the clone was clean afterwards. Every one turns exactly one test in
`test_remote_gate.py` red:

| Mutation | Result |
|---|---|
| PASS taken from any line | 1 failed, 53 passed |
| no `kept.unlink` | 1 failed, 53 passed |
| `${workers:+…}` dropped from `env -i` | 1 failed, 53 passed |

So each fold in `remote_gate.py` has a guard that can fail.

## Summary

**Statuses set:**

| Finding | Status |
|---|---|
| Wire SF-1 | fixed |
| Wire SF-2 | fixed |
| Wire N1 | fixed |
| Wire N2 | fixed (the ssh-refusal scenario; earlier refusals are D-N1) |
| Wire N3 | fixed |
| Wire N4 | fixed |
| Determinism N1 | fixed (recorded in the tree) |
| Determinism N2 | fixed (recorded; the line that loads the plugin isn't named) |

**Findings:** 0 BLOCKER, 0 SHOULD-FIX, 2 NIT.
- D-N1 `scripts/remote_gate.py::gate_branch`: a refusal at bundle, copy or prepare still leaves the older log, and
  the code comment claims otherwise.
- D-N2 `tests/test_tooling_config.py::_reads_the_godot_switch`: switch reads written as `in os.environ` or
  `os.environ[...]`, or done in a fixture, escape the guard (a plant stays green). The trees are keyed by stem.
