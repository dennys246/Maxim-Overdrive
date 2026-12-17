# Round 1, Trust boundary lens

Reviewer: an independent Trust boundary reader. Diff: `git diff origin/main...phase1/imagine-budget` at `748baf9`.

**Verdict: no BLOCKER. One SHOULD-FIX (the data can raise the primitive cap 128 times above the measured shipped value, which makes one imagine record cost about a minute of tick time) and three NITs (gaps in the rejection tests, no assert on refusal codes, extent and mass have no upper bound).**

## What I ran

- `.venv/bin/pytest -p no:randomly -q tests/test_act_validation.py tests/test_imagination.py tests/test_constructors.py`:
  340 passed, 1 skipped, 5 xfailed.
- `.venv/bin/python scripts/lint_standards.py --base origin/main`: `PASS (0 finding(s))`.
- A probe that loads 30 hostile `actions.yaml` files through `load_action_limits`, built from scratch files under
  `/private/tmp/claude-501/tb_review/`. Results:
  - Refused with the right code: `.inf`/`-.inf` (`not_finite`), `5.0e5`, a YAML 1.1 string (`not_finite`), `true`,
    `'500'`, `null` for a real (`not_finite`), `0` for extent (`out_of_range`), `true` and `32.0` for a count
    (`not_int`), `-1` and a 400-digit integer for a count (`out_of_range`, echoed as "an integer of about 400 digits"),
    `0o40` (`not_int`), `[64]` (`not_int`), `imagine:` null or a string (`bad_shape`), `{}` (`missing_field`), a
    repeated key (`duplicate_key`), a non-scalar key (`bad_shape`), a merge-key anchor (the anchor's key is unknown,
    `unknown_field`).
  - Accepted: `5.0e+5`, `1.0e+300` for both `max_mass_kg` and `max_extent_m`, `1.0e-320` for extent, `max_primitives:
    4096`, `0x20` (32), `3_2` (32) and `1:00` (60, YAML 1.1 sexagesimal).
- `ActionLimits(..., imagine=<dict>)`, `imagine=None` and `imagine=<a Budget subclass>` all raise `TypeError("imagine
  must be a Budget, ...")`. The dict case is tested (`tests/test_imagination.py:429`).
- Cost probe (`/private/tmp/claude-501/tb_review/cost.py`): a 200×200×40 grid (20 m × 20 m × 4 m at 0.1 m), one
  imagine of n small concrete boxes, `judge` then `requests` as stage 2 runs them:
  - n = 32 (shipped): judge 0.27 s, judge and requests 0.34 s;
  - n = 4096 (the schema's ceiling): judge 24.0 s, judge and requests 58.9 s.

## Findings

### T1: SHOULD-FIX: the data can raise the primitive cap to 4096, and one record then costs about a minute inside the tick window

`src/simcore/core/imagination.py::BUDGET` (`Field("max_primitives", Whole(1, 4096))`), now read from data by
`src/simcore/core/limits.py::ACTION_LIMITS`.

Before this branch the shipped path always judged against `DEFAULT_BUDGET` (32). A `Budget(max_primitives=4096)` was
constructible, but no world could use it. Now `data/world/actions.yaml` sets it, and the schema accepts up to 4096.
The ceiling is borrowed from `scene.MAX_PRIMITIVES`, a construction-time bound that runs once per world. A budget's
cap applies to every `imagine` record, every tick, inside the step's write window. Each primitive makes a full-grid
mask twice (`_occupies` in `judge`, then `requests`).

Failure scenario: a world whose actions file says `max_primitives: 4096` (an authoring slip, or creator content once
O159–O162's creator path loads world data) passes the gate. One LLM spec with 4096 primitives then holds the tick
for about 59 s on a 1.6 M-cell grid (measured above), and the whole call stays under the 32-primitive budget the
author had in mind. Memory stays bounded (one mask plus the union at a time), so this is a stall, not an allocation
blow-up. The file is shipped data today, not client input, so this is not a BLOCKER. But the loader is a trust
boundary (CLAUDE.md), and "before this branch these values were code constants" is exactly the change that opens it.

Fix (unverified): give the budget a ceiling derived from a measured per-record cost rather than the scene's bound,
or record the cost as a Known gap with these numbers until the performance budget (B5) sets the ceiling. A per-tick
total across records is out of this step's scope; note it in the same gap.

### T2: NIT: rejection paths the new section lacks a test for

`tests/test_act_validation.py::test_bad_limits_files_are_refused_loudly`.

The new rows cover an unknown key, a missing key, not a mapping, NaN, zero, a negative, 0 and 4097 primitives, 3.5,
65 name characters and a quoted `'64'`. There is no case for:
- `imagine:` with no value (`None`, the most likely authoring slip);
- infinity;
- a bool;
- a whole-valued float (`32.0`, the case `Whole` exists for, distinct from 3.5);
- a huge integer (the bounded echo);
- `max_name_chars: 0`;
- a YAML 1.1 exponent string (`5.0e5`), which the file's own header warns about;
- an empty `imagine: {}`.

Every one is refused correctly today (probe above), so this is coverage, not behaviour. The shared schema readers are
covered by other formats' tests, so branch coverage doesn't drop. The charter asks for every rejection path of a new
gate path, though. Fix (unverified): add these eight rows.

### T3: NIT: the new rows match on the field name alone and never check the refusal code

Same test. Five of the new rows match only `"max_primitives"` or `"max_name_chars"`, so a refusal for a different
reason (`not_int` where `out_of_range` was meant) still passes. No row asserts `exc.code`, a pattern this test already
had before the branch. A mutation that changes `Whole(1, 4096)` to `Real(...)` would turn the 3.5 row from a `not_int`
refusal into acceptance. That mutation goes red, so the guard holds, but a regression from `out_of_range` to `not_int`
would not. Fix (unverified): match the message's rule text ("must be from 1 to 4096", "must be a whole number") or
assert the code.

### T4: NIT: `max_extent_m` and `max_mass_kg` have no upper bound, so data can switch them off

`src/simcore/core/imagination.py::BUDGET`. `1.0e+300` loads for both. Neither is a safety hole: placed coordinates
are bounded by `scene.MAX_EXTENT_M` before any arithmetic, and masks are full-grid whatever the extent. But a world
can disable the extent and mass rules entirely, and `1.0e-320` (subnormal) loads too, though the `+ 1e-9` slack in
`_within_world_rules` makes it act as 1 nm. Fix (unverified): bound extent by `scene.MAX_EXTENT_M` (one geometry
bound) and give mass a validity ceiling, or record why none is needed.

## Not findings

- **Pre-existing, not this branch's.** YAML 1.1 integers `0x20`, `3_2` and `1:00` (60) load as whole numbers here as
  in every format read by the strict YAML gate. The value is surprising, but it comes from the shared gate, not this
  section. It is worth a backlog row if none exists.
- **Pre-existing.** Schema value refusals carry `field=None` (the ignite section's NaN does too).
- **`ActionLimits(imagine=<mapping>)` is refused,** as `TypeError`, not `Refused`. It is a programming contract, not
  an untrusted path: `from_document` always builds a `Budget`, which checks itself. A subclass is refused as well.
  Mutating a frozen `Budget` with `object.__setattr__` after construction gets past the check, but that is not a
  trust boundary.
- **`scripts/gate_rows.py` is still right.** `load_action_limits` and `ActionLimits` name
  `tests/test_act_validation.py`, `ActionLimits.from_document` names `tests/test_formats.py`, and `Budget` names
  `tests/test_constructors.py`, which constructs it with bad kwargs. The lint passes.
- **v0 refusal.** `version: 0` is refused by version with the O178 reason, and tested.
- **Stage 1 and stage 2.** Stage 1 (`parse`) has no `src/` caller that takes a budget from untrusted input. Stage 2
  judges against `self._world.limits.imagine` only (`applier.py:105`).
