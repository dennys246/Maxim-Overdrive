# Delta round 1, Executor lens: phase1/velocity-suite (087ef4f..85d79c2)

Reader: Executor. Method: read 1bf1493 and 85d79c2 and their diff; exported HEAD with `git archive` to
`<scratchpad>/drev-executor/tree`; ran `tests/test_remote_gate.py` (54 passed) and the guard
(`tests/test_tooling_config.py -k every_core`, 2 passed) there with the worktree venv, `-n 4`,
`PYTHONDONTWRITEBYTECODE=1`; then planted each defect below in the export only, restoring each (diffed against the
backup after).

## 1. Fold statuses (Executor rows)

| Finding | Status | Evidence from the tree |
|---|---|---|
| Executor S1: guard misses other `pytestmark` shapes | fixed | `_reads_the_godot_switch` classifies by the `environ.get`/`getenv` call anywhere in the module; planted `pytestmark = pytest.mark.skipif(not os.environ.get("MAXIM_OVERDRIVE_GODOT"), ...)` with no group: guard red (1 failed). Residual shapes it still misses are new finding SF-1 below, not this row. |
| Executor S2: testmon note contradicts check_lock | fixed | CLAUDE.md now says the gate refuses a venv holding testmon (`scripts/check_lock.py`) and to use a venv of its own; matches `check_lock.py` (unlocked installed package fails). |
| Executor N3: `--lf` wording | fixed | CLAUDE.md: "only its last failures". |
| Executor N4: stderr in the log untested | fixed | `test_a_failed_install_shows_its_log_and_is_rebuilt_next_time` asserts `pip broke` in `<WT>.log`; planting `keep` writing `self.lines` only: red (1 failed). |
| Executor N5 (with Wire N2): refusal leaves an older log | fixed | `gate_branch` unlinks `<name>.log` before `ssh()`; removing the unlink turns `test_a_refusal_before_the_gate_leaves_no_older_log` red (1 failed). |
| Executor N6: "imports the client once" overstated | fixed | each module has its own `xdist_group` named after it; the prepush and mark comments now say each module's fixture imports the client once, which matches the session/module fixtures. |
| Executor N7: flags matched in a comment | open | Full-line comments are now dropped, but a trailing comment on a code line still counts: removed `-n auto --dist loadgroup` from the pytest command and appended `  # was: -n auto --dist loadgroup` to its last line (`--cov-report=xml:coverage.xml`): guard green (2 passed). The commit's "reads the flags only from code lines" is true only for whole-line comments. |

Also checked, for the rows the commit says it proved: reverting the prelude-only PRIVATE rule, and reverting `verdict`
to "any PASS line", each turn `test_control_lines_inside_the_gates_output_are_not_taken` red; dropping
`local_masks()` from `config` turns the B46 test red; dropping `${workers:+...}` turns
`test_workers_reach_the_gate_and_none_is_refused` red. All four claims hold.

## 2. New findings in the fold diff

### SHOULD-FIX 1: `tests/test_tooling_config.py::test_the_gate_runs_the_tests_on_every_core_with_each_godot_module_on_one_worker` keys modules by stem, so `spikes/slice/tests/test_wire.py` hides `tests/test_wire.py`
The fold widened the glob to `spikes/*/tests/test_*.py` and built `trees = {p.stem: ...}`. `tests/test_wire.py` and
`spikes/slice/tests/test_wire.py` share the stem `test_wire`; the spike comes later in the list, so its tree replaces
the real module's and the real one is never checked.
Failure scenario: `tests/test_wire.py` (the wire decoders' module, a natural place for a Godot decode check) gains a
Godot-gated test without its own group; the guard stays green and xdist spreads its client imports over every worker.
Verified: appended `_G = os.environ.get("MAXIM_OVERDRIVE_GODOT")` to `tests/test_wire.py`: guard green (2 passed);
the same plant in `tests/test_formats.py` goes red (1 failed), so the shadowing is the cause.
Proposed fix (unverified): key `trees` by path (relative to `ROOT`) and derive the expected group from the stem, or
assert the stems are unique. Severity: a guard the commit claims to cover every module has a blind module today;
SHOULD-FIX rather than NIT because it is a one-line hole the fold itself added.

### NIT 2: `tests/test_tooling_config.py::_reads_the_godot_switch` misses other ways of reading the switch
It only matches a call ending in `environ.get`/`getenv` with the literal as an argument. Verified green (2 passed)
with a planted module and no group for each of: `skipif("MAXIM_OVERDRIVE_GODOT" not in os.environ, ...)` and
`SWITCH = "MAXIM_OVERDRIVE_GODOT"; skipif(not os.environ.get(SWITCH), ...)`. `os.environ["..."]` would escape too
(read, not run). Low likelihood: both current modules use the matched form. Fix (unverified): also match any
`ast.Constant` equal to the switch inside a `Compare`/`Subscript` on `environ`, or a module-level name bound to it.

### NIT 3: `tests/test_tooling_config.py` (same guard): flags in a trailing comment still pass
See N7 above (verified green). Fix (unverified): strip `\s#.*$` from each line, or match the flags on the pytest
command's own continuation lines.

### NIT 4: `scripts/prepush.sh` comment line runs to about 165 columns
The fold's rewrap left "Godot module has its own, so its fixture imports the client once. pytest-cov combines ..."
on one line, past the 120 the rest of the file keeps. Cosmetic; no lint covers shell line length.

### NIT 5: `scripts/remote_gate.py::local_masks` masks the account name as a bare substring everywhere in the log
Acknowledged in `masked`'s docstring as "only garbles". With a short or common account name (say `dev`, `test`,
`runner`), every occurrence in the whole kept log (`device`, `tests/test_x.py`) becomes `<user>`, which can make a
failing test's path unreadable in the very log the fold now keeps whole. Read, not run. The verdict reads the raw
lines, so HEAD/PASS parsing is unaffected. Acceptable trade per the docstring; noting the cost.

## Checked, nothing found
- `verdict`'s "PASS must be the last non-blank line": prepush.sh's last output is the PASS `printf`; the remote
  script's EXIT trap prints nothing; the gate's stderr goes to `Remote.errors`, not `lines`, so a late stderr write
  cannot displace the PASS line.
- `ssh()` still refuses on nonzero exit with no HEAD line anywhere in `lines`; with the prelude rule a spelled
  PRIVATE line after HEAD is kept as output (the test asserts it reaches the log).
- `--workers`: `""` is passed as `$6` via `shlex.join` (quoted, so positional order holds); `${workers:+...}` omits
  the variable when empty; `--workers 0` refused before any ssh call.

## Summary
Statuses: S1 fixed, S2 fixed, N3 fixed, N4 fixed, N5 fixed, N6 fixed, N7 open (trailing comment still passes).
- SHOULD-FIX 1 `tests/test_tooling_config.py::test_the_gate_runs_..._on_one_worker`: stem-keyed `trees` lets `spikes/slice/tests/test_wire.py` hide `tests/test_wire.py` (planted, green).
- NIT 2 `tests/test_tooling_config.py::_reads_the_godot_switch`: `in os.environ` and a named constant escape (planted, green).
- NIT 3 same guard: flags only in a trailing comment pass (planted, green; N7's residue).
- NIT 4 `scripts/prepush.sh`: one comment line about 165 columns.
- NIT 5 `scripts/remote_gate.py::local_masks`: a short account name garbles the kept log.
