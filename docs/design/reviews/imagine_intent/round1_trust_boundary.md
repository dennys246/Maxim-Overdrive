# Step 6b round 1: Trust boundary lens

Diff read: `git diff origin/main...74b6c75`, base (merge base) `2109aa1f94b1b3aa4e6cfa042ef5487168014582`, head
`74b6c75cb7bd89d49359f062973c7bb08b830c31` (commits 3be03d9, 74b6c75). origin/main is at `721df8cd`.

What I ran, from `<worktree>` with `PYTHONDONTWRITEBYTECODE=1`:

- `pytest --cov=simcore.core.imagination --cov-branch tests/test_imagination.py tests/test_validation.py
  tests/test_constructors.py tests/test_extremes.py`: 399 passed, 2 xfailed. Fuzz reach printed 122 / 94 / 10
  examples (constructed / valid / masked) of 400.
- `pytest tests/test_lint_gates.py`: 23 passed.
- Probe scripts in `<scratchpad>/review6b/scratch-trust/` that import the worktree's code read-only. The region-id cap
  was lowered by patching `grid._MAX_REGION_ID` in the probe process, with no file edited.

Disclosure: pytest-cov wrote the ignored `.coverage` file at the worktree root. It is a gate artifact that the next
coverage run regenerates. No tracked file, git state or source changed.

## Coverage of `src/simcore/core/imagination.py`

146 statements and 38 branches, with 0 missed statements and 0 partial branches: **100% branch coverage** from those
four modules. No branch is missed.

## Findings

### BLOCKER

None.

### SHOULD-FIX

**T1. `src/simcore/core/applier.py::Applier._imagine`: a stage-2 refusal raised by Topology aborts the whole tick, not
just the one record.**
`_imagine` catches `SpecRejected` around `judge` only. `resolve((), imagination.requests(grid, judged))` runs outside
that `try`. Inside it, `Topology` → `MaterialGrid._new_region` can still refuse with a plain `Refused`: once the
world has `_MAX_REGION_ID` (65,535) regions it raises `out_of_range`. `judge` never checks for that case. The `Refused`
propagates out of `Simulation.step`, the window rolls back, and **every** record in that tick is lost, including other
actors' records.

Failure scenario, measured with the cap patched to 1:

- One tick carries a `Strike` on `wall` (actor 1) and a valid `imagine` of `crate` (actor 2).
- `sim.step(...)` raises `Refused out_of_range`.
- `sim.tick` stays at 1, so the strike never applied.

From then on, any tick that carries an `imagine` raises, and no single record can be dropped without dropping the
batch. No test covers this path. `tests/test_ownership.py::test_a_world_out_of_region_ids_refuses_another_region`
checks the cap on `paint` only.

Before this branch, `place` raised the same uncoded `Refused`, which was already a breach of its own "never another
exception" docstring. It hurt only the caller, though. Inside `step` it now poisons the shared tick.

Reachability: it needs 65,535 regions, and each imagined object costs at least one cell, so at 0.2 m that is about
524 m³ of imagined objects plus whatever the scene authors. That is far for Phase 1 worlds and reachable for a
long-running world. The general shape is wider than the cap: any refusal that Topology can make but `judge` doesn't
make first turns into a tick abort.

Fix direction (unverified): `judge` refuses before any request is built whenever Topology would refuse, so a stage-2
refusal is always an `Outcome`. A test covers the cap through `step` with two records.

### NIT

**T2. `src/simcore/core/imagination.py::Imagine.__post_init__`: accepts subclasses of `Box` and `Cylinder`.**
The check is `isinstance(p, Box | Cylinder)`, so it accepts subclasses. `LogRecord` holds `params` to the exact type,
but the primitives inside it get no such check.

- **Behaviour overrides are neutralised.** `_offset` rebuilds plain primitives. A probe subclass whose `mask` returned
  the whole grid painted only 8 cells (0.4 m cube at 0.2 m), and `placed` held plain `Box`.
- **A subclass that skips its `__post_init__` crashes uncoded.** With `min_m=("a", 0, 0)`, `Imagine(...)` raises
  `TypeError: can only concatenate str (not "float") to str` from `_offset` instead of a coded `SpecRejected`.
  `_malformed` catches `Refused` only. The same subclass with a `nan` corner is caught (`not_finite`).
- **The subclass instance stays in `Imagine.primitives`.** From there it reaches `Outcome.params` through `asdict`, and
  later 6c's log, which serialises the typed spec.

Only in-process code can build such a subclass, so this is not reachable from LLM output. Fix (unverified): check
`type(p) in (Box, Cylinder)`.

**T3. `src/simcore/core/imagination.py::judge`: trusts `Imagine`'s construction-time invariants.**
`judge` does not re-check that the name obeys `REGION_NAME` or that the primitives are primitives. Probes with an
`Imagine` mutated through `object.__setattr__` after construction:

- **Name set to `"self"`:** `LogRecord` accepts it, since `"self"` passes `identity_key`. `step` then raises
  `Refused bad_name` from Topology and rolls back the tick.
- **Primitives set to `("junk",)`:** `step` raises `AttributeError: 'str' object has no attribute 'center_xy_m'`.
- **Primitives set to 5,000 boxes:** refused `over_budget` as it should be, because `judge` re-runs `_within_budget`.

Only trusted code can do this, and a frozen dataclass can't defend against it. It is recorded only because the brief
asks about it. The counts are re-checked, but the name and the primitive types are not. With T1, any such slip aborts
the whole tick instead of yielding a refused outcome.

**T4. `docs/design/reviews/imagine_intent/README.md` (flag "An imagine record's target is the object's name") and
`src/simcore/core/imagination.py::validate` (docstring).**

- **The README's narrowing claim is wrong.** It says an imagined name must also be an identity key, "a narrowing for
  names with `:`". `REGION_NAME` already refuses `:` (its IDNA word rule). `validate(g, {..., "name": "a:b"}, ...)`
  refuses `bad_name` at stage 1, and `grid.py` is unchanged by this diff, so main refused it too. The real narrowing
  is names of 65 to 128 characters (`REGION_NAME`'s limit is 128, `identity_key`'s is 64). Only a stage-1 budget with
  `max_name_chars > 64` reaches it, and `Budget` allows up to 1024.
- **`validate` can disagree with the shipped path.** Measured: `validate(g, {..., "name": "x"*100}, origin,
  Budget(max_name_chars=200))` returns 129.6 kg as accepted. A `LogRecord` carrying the same parsed `Imagine` is
  refused `bad_identity_key`. So `validate` with a non-default budget doesn't give "the code and field stage 2 would
  refuse it with", as its docstring claims, because stage 2 always judges at `DEFAULT_BUDGET`.
- **The rejection-path table runs at a budget stage 2 never uses.** `tests/test_imagination.py::test_the_world_refuses_impossible_objects`
  runs under `Budget(max_extent_m=1.5)`. The spike calls `validate` with the default budget, so stage 1b's verdicts
  are unaffected.

Every refusal here is coded, and nothing crashes.

**T5. `scripts/lint_gates.py::GATES`: two rows' test modules and one "no input" status are looser than the tree.**

- **The registry points at the wrong test module for two new paths.** `LogRecord`'s new rejection path (an imagine
  record whose target isn't its name) and `Applier.apply`'s new `imagine` branch are both tested in
  `tests/test_imagination.py`. Their rows name `tests/test_simulation.py` and `tests/test_constructors.py`, so a reader
  of the registry looks in the wrong module.
- **`imagination.py::Judged` is listed as "no input", but nothing stops a forged one.** It is a public, unvalidated
  frozen dataclass, and `requests` trusts it as proof that `judge` ran. A hand-built
  `Judged("x", (whole-world box,), fp, 0.0)` passed to `requests` skips every world rule. The applier is the only
  shipped caller and always builds it through `judge`, so this is not reachable from input, but the type doesn't
  carry the invariant.

The registry is otherwise complete. Every public callable in `imagination.py` has a row (`Budget`, `parse`, `Imagine`,
`Imagine.placed`, `Imagine.check`, `judge`, `Judged`, `requests`, `validate`), and `test_lint_gates.py` passes.

## Checked and clean

- **Stage 1's rejection paths are all coded and reachable.** Each one raises `SpecRejected` with a code: not a mapping
  (`bad_shape`), unknown keys (`known_keys`' code), name length and primitive count over budget (`over_budget`), a bad
  name (`bad_name`), a malformed origin or primitive (the schema's or constructor's code), and an empty listing
  (`missing_field`). Each one is hit, and coverage is 100%.
- **Stage 1's work is bounded before the budget counts.** Only `known_keys`, which was already there, reads before
  `_within_budget`. The list length is counted before `primitives_from_data` builds anything.
- **The echo is bounded.** Every message that quotes input goes through `shown()`, and material and name strings are
  bounded by `Text`. A 10,000-character material was refused `bad_name` with a 258-character message.
- **A host-built `LogRecord` can't skip stage 1.** `params` must be exactly `Imagine`, whose constructor re-runs the
  name rule, finite origin, non-empty primitives and re-validating offsets. The counts, extent and mass are re-checked
  at stage 2 against `DEFAULT_BUDGET`.
- **Hand-built over-budget actions are refused.** A hand-built `Imagine` with 100 boxes, or a looser stage-1 budget,
  is refused `over_budget` at stage 2.
- **Numpy inputs are handled.** Numpy scalar origins are converted to floats. A numpy array origin is refused
  `bad_shape`, since it is not a `Sequence`. A `np.str_` name is refused `bad_name`, because `Text` requires exactly
  `str`.
- **A refused imagine changes nothing.** `judge` writes nothing. A refusal returns before any request is made, so
  nothing is half-applied and nothing reaches the grid. The fuzz test asserts an unchanged grid on every stage-2
  refusal.
- **Two imagines in one tick.** The second record's `judge` sees the first one's region and cells, so a duplicate
  name or overlapping space is refused `name_taken` or `space_taken`.
- **The check-order change gives an attacker nothing.** Stage 1 now refuses a malformed origin or primitive before
  stage 2's name clash. Stage 1 reads no world state, so a malformed spec can no longer probe whether a name exists.
  Before, `place` answered `name_taken`, echoing the existing name, before validating the shape. The extra work before
  the clash is at most `max_primitives` constructor calls with no masks. If anything the change narrows an oracle.
