# phase1/windows-ci: delta 3, Client and rendering and Wire integrity

Read `914d10a..44b4c38`. Copied by the author from the reviewer's returned report (subagents could not write files);
statuses are in `round1_fold.md`.

**What ran** (an export of `44b4c38` under `<scratchpad>`, `PYTHONDONTWRITEBYTECODE=1`,
`PYTHONPATH=<export>/scripts:<export>/src`, the worktree's venv read-only, checked to import the export's
`golden_compare.py`): `pytest tests/test_golden_compare.py tests/test_golden_run.py`, 47 passed.

## Status of the Delta 2 rows

| Finding | Status | What was checked |
|---|---|---|
| N1: the refusal matched only logs `RENDERER_LINE` parses | fixed | The condition is `"llvmpipe" in line`. The test's `git_mesa` log differs from `LOG`, no line of it matches `RENDERER_LINE`, and its renderer line names llvmpipe. Plants: delta 1's condition back fails the test with `DID NOT RAISE` on `git_mesa` (1 failed, 25 passed); `if False:` fails it too; restored, 26 passed. `ANGLE_LOG` is still accepted |
| N2: O169 never names the part of O155 it amends | fixed | O169 amends "O155 (5) only where it left the Direct3D 11 shader compile waiting for the owner's PC", matching O155 (5)'s "its shader compile on D3D11 waits for the owner's PC (B40 item 4)"; (5)'s Windows NPC hosts are untouched; the index row matches the record |

## Could `"llvmpipe" in line` refuse a real ANGLE log?

Not on the tree's evidence. `cross_renderer_key` reads only `golden_run`'s Godot output, never golden paths or
keys. The committed `ANGLE_LOG` (windows-2025's renderer line) names no llvmpipe. The only `llvmpipe` under
`client/` is a `##` doc comment in `cutaway_check.gd`, never printed, and Godot prints the device name only in the
renderer line. ANGLE on Vulkan over Mesa's lavapipe would name llvmpipe, on Linux only; only the Windows job passes
`--cross-renderer`, and refusing it is arguably right. A misfire is loud: `judge` turns the `ValueError` into a
finding, so the job goes red. Not yet measured on a real log: the `windows-shaders` run for `44b4c38` was in
progress when read.

**O169's budget:** 345 words after the frontmatter (`wc -w`, the bold title included), under the family's 400.

## Findings on the diff

0 BLOCKER, 0 SHOULD-FIX, 1 NIT.

**N1 (NIT), O169's record, line 29: one line is 145 characters**, the inserted sentence unwrapped; every other
line wraps at 120. No lint catches it and the generated index is unaffected; the cost is a noisier diff at the
record's next edit. Fix: rewrap at 120.

Nothing else is a defect: the test's `re.sub(..., count=1)` changes only the renderer line, the docstring says what
the check does, `delta2.md` matches delta 2's report, and the delta 1 rows carry delta 2's statuses with what was
checked.
