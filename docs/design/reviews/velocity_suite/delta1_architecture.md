# Velocity suite, delta round 1: Architecture

Reviewer: Architecture lens. Diff: `087ef4f..85d79c2` (1bf1493, 85d79c2). Read-only. Mutations ran in an export
(`git archive HEAD`) under `PYTHONDONTWRITEBYTECODE=1` with the worktree's venv.

Baseline in the export: `tests/test_remote_gate.py` plus the Godot-group guard, 55 passed (`-n 4`, 75 s).

## 1. Fold statuses (round 1, Architecture rows)

| Finding | Status | Evidence from the tree |
|---|---|---|
| A-S1: one shared serial `godot` group | **fixed** | `tests/test_godot_gate_fixtures.py` and `tests/test_godot_net.py` each carry `xdist_group("<own stem>")`. The guard requires the group named after the module: a planted single-mark module with no group turns it red (M3 below). The measurement asked for (the two modules together take 32 s on the mini, against the 82 s corpus test) is in 1bf1493's message and the fold table. It is not in plan §1, which is acceptable because the finding asked for it in the hand-off. |
| A-S2: V2's lint_standards profile neither done nor deferred | **fixed** | The `docs/plans/dev_velocity.md` V2 bullet now records the profile (home-path scan 25 s over 146 MB, Markdown parse 11 s) and the decision not to touch the lint here, because a faster scan changes a privacy guard. The bullet asked only for a profile, and that is now done. |
| A-N1: control lines parsed from the whole log | **fixed** | `remote_gate.py::ssh` takes PRIVATE lines only until the first HEAD line. `verdict` takes the first HEAD line and requires PASS on the last non-blank line. Removing the `prelude and` guard turns `test_control_lines_inside_the_gates_output_are_not_taken` red. The GATE_SCRIPT prints its HEAD line before pip and prepush run, so the prelude holds no test output. |
| A-N2: the guard finds Godot modules only by a list `pytestmark` | **fixed**, for the scenario the finding named | `_reads_the_godot_switch` walks the whole module for an `environ.get`/`getenv` call on the switch, so a per-test `skipif` decorator is now caught. `_module_marks` reads a single mark, a list, a tuple and an annotated assignment. The proposed key (calls to `import_step`/`run_godot`) was not taken. Two spellings and a path collision still escape; they are carried as D-N1 below, a new NIT. |
| A-N3: shuffle mechanism, seed and CI's after-number unrecorded | **fixed** for the shuffle; **deferred** for the CI number | `round1_fold.md` names the mechanism (a seeded `pytest_collection_modifyitems` plugin outside the repo), the seed (20261216) and that nothing was installed in the gate's venv. The plan's V1 line now reads "Measured: the mini in §1, CI with the PR". Trigger for the CI number: the PR's first CI run, whose figure must then go into §1. |

## 2. New findings in the fold diff

### D-N1 NIT: `tests/test_tooling_config.py::test_the_gate_runs_the_tests_on_every_core_with_each_godot_module_on_one_worker`, how it keys and spots modules

**Defect.** `trees = {p.stem: ...}` keys modules by stem. The fold widened the scan to `spikes/*/tests/`, which
makes stems collide: `tests/test_wire.py` and a spike's `test_wire.py` share one. The spike is globbed second, so it
overwrites the core module, and the guard never sees `tests/test_wire.py`. The switch check also recognises only an
`environ.get`/`getenv` call. `"MAXIM_OVERDRIVE_GODOT" in os.environ`, `os.environ[...]`, a named constant and a
conftest fixture gate each escape it.

**Failure scenario.** `tests/test_wire.py` (or any later core module whose stem a spike shares) gains Godot tests
gated on the switch and has no group. Its tests spread over workers, each worker re-imports the client, and the
guard stays green. This costs time, not correctness.

**Evidence (verified).** In the export:
- M1: `tests/test_wire.py` given `os.environ.get("MAXIM_OVERDRIVE_GODOT")` and no group: the guard **passed**.
- M2: a new module with `pytestmark = pytest.mark.skipif("MAXIM_OVERDRIVE_GODOT" not in os.environ, ...)` and no
  group: the guard **passed**.
- M3 (control): the same module with `not os.environ.get(...)`: the guard **failed**, as intended.

**Proposed fix (unverified).** Key `trees` by path relative to the root, and keep the stem only as the expected
group name. Recognising every spelling of the switch is optional.

### D-N2 NIT: `scripts/remote_gate.py::gate_branch`, where the old log is removed

**Defect.** `kept.unlink(missing_ok=True)` runs after `make_bundle`, `check_bundle` and `copy`. A refusal in any of
those steps (a failed scp, a bundle check that fails) still leaves the previous run's log, possibly a PASS, in
`.remote_gate/<branch>.log`. The fold's comment says a refusal before the gate leaves no older log. That is true only
for refusals inside the GATE_SCRIPT.

**Failure scenario.** The copy fails. The operator opens the log that CLAUDE.md names and reads the last run's PASS
as this run's. The refusal message does not point at the log, so this needs a person to open the file by hand.

**Proposed fix (unverified).** Unlink at the top of `gate_branch`, before `make_bundle`.

### D-N3 NIT: `scripts/remote_gate.py::Config.workers`, a string with an empty-string sentinel

**Defect.** argparse parses `--workers` as an `int | None`. `config()` then turns it into a `str` with `""` meaning
"one per core", and that string travels to the shell. "Push invariants into types" argues for keeping `int | None`
and formatting only at the `ssh()` call. Nothing is wrong today: validation happens before the conversion, and the
shell's `${workers:+...}` handles `""`.

**Failure scenario.** A later caller builds a `Config` directly, for example in a test, with `workers="0"` or
`workers="auto"`. That skips `config()`'s check, and xdist receives a bad value. Low impact.

**Proposed fix (unverified).** `workers: int | None`, passed as `"" if cfg.workers is None else str(cfg.workers)` at
the call.

### Checked, no finding

- The `--workers` path: prepush.sh has no `env -i` of its own, so `PYTEST_XDIST_AUTO_NUM_WORKERS` reaches pytest.
  The test sees `workers=3` in the log and a refusal for 0.
- `local_masks`: the masks are sorted longest first, and the local home and account join `cfg.masks` before any
  remote call, so both the kept log and the shown tail are masked. Replacing a value inside a longer word was a
  stated choice, and it can only garble text, never leak it.
- Removing the unlink turns `test_a_refusal_before_the_gate_leaves_no_older_log` red.
- The pyproject comment no longer restates prepush's flags. The one owner of the flags is now prepush.sh.

## Summary

Statuses set:
- A-S1 fixed
- A-S2 fixed
- A-N1 fixed
- A-N2 fixed (for its named scenario; the residue is D-N1)
- A-N3 fixed for the shuffle, deferred for CI's after-number (trigger: the PR's first CI run)

Findings:
- BLOCKER: none.
- SHOULD-FIX: none.
- NIT D-N1: the Godot-group guard keys modules by stem, so `tests/test_wire.py` is shadowed by a spike's module of
  the same stem; switch spellings other than `environ.get`/`getenv` escape (verified by mutation, M1 and M2).
- NIT D-N2: `gate_branch` removes the old log only after bundle and copy, so a refusal there leaves an older PASS log.
- NIT D-N3: `Config.workers` is a string with a `""` sentinel instead of `int | None`.
