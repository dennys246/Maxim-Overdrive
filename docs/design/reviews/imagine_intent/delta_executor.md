# Step 6b delta round: Executor lens

Diff read: `git diff 6e9d2d9 691af95` (the fold of round 1), in `<worktree>`, read at HEAD `fc4df8a` (the fold merged
with origin/main; the merge's own changes are outside this round).

## What I ran

- At HEAD in the worktree: `tests/test_imagination.py` and `tests/test_ownership.py`, 203 passed, 2 xfailed. The
  worktree stayed clean.
- Ten plants, each in a full scratch copy of `src`, `tests`, `scripts`, `spikes`, `data` and `pyproject.toml`, with
  `PYTHONPATH` at the copy and `PYTHONDONTWRITEBYTECODE=1`. Each ran against `test_imagination`, `test_ownership`,
  `test_extremes`, `test_laws`, `test_simulation` and `test_constructors` (442 tests), or `test_ownership` alone for
  the scan plants:

| Plant | Result |
|---|---|
| P1: delete `judge`'s `_within_budget` line | red: `test_stage_2_holds_a_hand_built_imagine_to_the_worlds_count_and_name_budget` |
| P2: region-cap check in `judge` disabled | red: `test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` |
| P3: cap check `>=` changed to `>` (one region too late) | red: the same test |
| P4: cap check refuses one region early (`len + 1 >= MAX`) | **green**, see DE3 |
| P5: `type(p) in {Box, Cylinder}` back to `isinstance` | red: `test_a_primitive_subclass_is_refused` |
| P6: `max_name_chars` back to `Whole(1, 1024)` | red: `test_a_name_budget_longer_than_a_record_target_is_refused` |
| P7: delete the leading `finite_vector(origin_m, …)` in `parse` | red: `test_the_origin_is_judged_before_the_primitives` |
| P8: delete the scan's new `ast.Attribute` rule | red: the `imagination.topology.Paint` plant |
| P9: delete the scan's new `ImportFrom … OUTCOME_NAMES` rule | red: the `from simcore.core.imagination import topology` plant |
| P10: drop `apply` from `OUTCOME_CALLS` | red: the `self.t.apply` plant |

- Scan probes, run against `applier_outcome_writes` with the applier's source plus one appended snippet. Results are
  under DE1.
- I read the applier's dispatch, which backs `Imagine.check`'s new docstring: `Applier.apply` returns through
  `_imagine` before `action.check`. I also read `tests/_sim.py::act`: every `act` builds a `LogRecord` through `step`.

## Statuses of my round-1 findings (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| E1 (stage 2's count budget ran under no test) | **fixed** | The new test sends a hand-built 33-primitive `Imagine` through `step` and checks code, field and message. P1 turns it red. The name half of the test's title is not exercised (DE2). |
| E2 (Topology's region cap raised out of the tick) | **fixed** | `judge` refuses `len(grid.regions) >= MAX_REGION_ID` with `out_of_range` before any request. This matches `_new_region`'s `rid = len + 1 > MAX`. The test steps an ignite plus an imagine at a lowered cap: the ignite stands, the imagine is refused with a code, and the tick advances. P2 and P3 turn it red. The monkeypatch works on both sides because `judge` reads `cells.MAX_REGION_ID` and `_new_region` reads the module global, both at call time. Remaining nit: DE3. |
| E3 (the work assertion can't fail) | **fixed** | The docstring now says each tick's warm holds the work counters, and that the cells and topology version carry the test. The test body was already holding those. This is a docstring fix, which is what I asked for. |
| E4 (order of stage-2 and law requests in one batch untested) | **deferred** | Reason: no shipped action has both halves. Trigger: the first action with both a stage 2 and a load, or the next per-record law. The README records this trigger, and its A3 open item gives §5.1's semantics an owner. |
| E5 (leading origin check untested) | **fixed** | `test_the_origin_is_judged_before_the_primitives`. P7 turns it red. |
| E6 (thin fuzz reach into stage 2, success unchecked) | **deferred** | Reason: this was a record-only note, and the README now says the 2% floor is not a stage-2 coverage claim. Trigger: the next change to `judge`'s world rules, for example the bounds refusal that the `place-accepts-an-object-that-loses-most-of-its-geometry-or` gap waits on. At that point the success path deserves assertions. |
| E7 (stale `_read` comment, `Imagine.check` dead) | **fixed** | The comment names `parse`. `check`'s docstring says it exists for the `Action` union and never runs, which matches the applier's dispatch. |

## BLOCKER

None found.

## SHOULD-FIX

### DE1. `tests/test_ownership.py::applier_outcome_writes`: a plain `import` of Topology, damage or heat is invisible to the scan, so A2's fold still leaves a direct path

The fold widens the scan to "any reach of `topology`, `damage` or `heat` through another module's attribute or
import". Every rule in the scan matches `ast.ImportFrom`, though, and none matches `ast.Import`. `import X as Y`
binds a name that is neither `topology` nor a call named `apply`/`paint`/…, so neither the attribute rule nor the
call rule sees it.

**Probe (run, at HEAD's scan):** I appended each snippet to the applier's source and ran `applier_outcome_writes`:

- `import simcore.core.topology as t` followed by `def f(self, m): t.Paint(m, "steel")` returned `[]`.
- `import simcore.core.topology` alone returned `[]`.
- For contrast, `from simcore.core.topology import Paint as P` returned `['imports from simcore.core.topology']`.

No import-linter contract covers this either. `pyproject.toml`'s only applier contract forbids the host from
importing the applier, not the applier from importing Topology.

**Failure scenario:** a later edit to `Applier._imagine` (or a new action) writes
`import simcore.core.topology as t` and hands `resolve((), [t.Paint(mask, "steel", ...)])` its own requests. Those
requests never passed through `imagination.judge`, so the applier now paints cells unjudged, and
`test_the_applier_writes_no_outcome_field` stays green. That test guards the CLAUDE.md rule that the applier writes
no outcome field, and the B43 flow rule; the fold presents it as closing exactly this class (round 1 A2). The gap
predates the fold, but the fold claims to have closed it.

**Fix (verified):** I added this to the scan's loop in a scratch copy:

```python
if isinstance(node, ast.Import):
    found += [f"imports {a.name}" for a in node.names if _under(a.name, OUTCOME_MODULES - {"simcore.core.grid"})]
```

All 103 `test_ownership` tests pass with it. `import simcore.core.topology as t` and
`import simcore.core.damage.loads as L` are now caught, and `import simcore.core.grid` is still allowed. The fold
should also add `"import simcore.core.topology as t\n"` to `test_the_applier_scan_catches`'s plants, so that deleting
the rule turns a test red. I did not run that last step.

## NIT

### DE2. `tests/test_imagination.py::test_stage_2_holds_a_hand_built_imagine_to_the_worlds_count_and_name_budget`: the title says "and name", but only the count is tested, and the name check in `judge` can't be reached on the shipped path

The test sends only the 33-primitive case. A hand-built `Imagine` with a 65-character name never reaches `judge`'s
name check through `step`. The record's target is the name, and `LogRecord` refuses a target longer than the identity
key (64) first. The fold also caps `Budget.max_name_chars` at 64, so `DEFAULT_BUDGET` can't be stricter than the
identity key unless someone lowers it.

`judge`'s name-length half is therefore defence in depth for a caller that bypasses `LogRecord`. That is harmless,
but the title claims a guard that doesn't exist. Either rename the test to "count", or add a case at a lowered budget,
which only a direct `judge` call can reach. Unverified.

### DE3. `src/simcore/core/imagination.py::judge`: only one side of the region-cap boundary is tested

P4 refuses one region early (`len(grid.regions) + 1 >= MAX_REGION_ID`) and every test stays green. The new test pins
"refuse at the cap" (P3 goes red) but not "accept just below it". The consequence is small: the world would refuse the
65,535th region that Topology would accept. A second assertion in the same test fixes it. Raise the monkeypatched cap
by one, and check that one imagine is accepted and the next is refused. Unverified.

## Fold claims checked and found true

- Each "red with X deleted" claim in the README's fold table, for E1, E2/T1, E5, T2 and W3/T4, reproduced (P1, P2,
  P5, P6, P7). The four new scan plants each depend on their rule (P8–P10).
- `grid.MAX_REGION_ID`'s rename is complete. `test_ownership`'s grid test patches the new name, and nothing else
  referenced `_MAX_REGION_ID`.
- `Budget.max_name_chars` at most `IDENTITY_KEY_CHARS` (64) breaks no caller. No `Budget(max_name_chars=…)` above 64
  exists in `src`, `spikes` or `scripts`, and `DEFAULT_BUDGET` is 64.
- `Imagine.check`'s new docstring matches the code. `Applier.apply` dispatches an `Imagine` to `_imagine` before
  `action.check`.
