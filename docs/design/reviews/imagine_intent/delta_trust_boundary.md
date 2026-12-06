# Step 6b delta round: Trust boundary lens

Diff read: `git diff 6e9d2d9 691af95` (the round-1 reports commit to the fold). Context read: round 1's Trust boundary
report, the README's fold notes, and the unchanged code the fold leans on: `applier.py::Applier._imagine`,
`topology.py::apply`, `grid.py::MaterialGrid.paint`, `name_region` and `_new_region`, `checks.py::identity_key`.

What I ran, from `<worktree>` with `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider` and `COVERAGE_FILE` in my scratch
directory:

- `pytest --cov=simcore.core.imagination --cov-branch --cov-report= tests/test_imagination.py tests/test_validation.py
  tests/test_constructors.py tests/test_extremes.py`: 404 passed, 2 xfailed. Coverage of `imagination.py` is
  **150 statements and 40 branches, 0 missed, 0 partial: 100% branch**. No branch is missed.
- Mutation runs on a copy of `src/` in my scratch directory (`PYTHONPATH=<copy> pytest -o pythonpath=`, so the
  worktree's `src` doesn't shadow the copy; `data/` symlinked). Nothing in the worktree was edited.
- Probes that import the worktree's code and `tests/test_ownership.py::applier_outcome_writes`, read-only.

The worktree holds an ignored `.coverage` dated 09:00, from round 1's run (it said so then). This round wrote none.

## Statuses of round 1's Trust boundary findings (O25, read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| T1 (Topology refusal aborts the tick) | **fixed** | `judge` refuses `out_of_range` when `len(grid.regions) >= grid.MAX_REGION_ID`, before any request is built. Same boundary as `_new_region`: `rid = len + 1 > MAX` ⇔ `len >= MAX`. `test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` steps an Ignite and an imagine in one tick and asserts the Ignite stands, the imagine is refused with its code, and the tick advances. I mutated the check to `if False:` in a copy: the test goes red with `Refused: a world holds at most 1 regions` raised out of `step`, which is the tick abort. With the check restored, it is green. |
| T2 (primitive subclasses accepted) | **fixed** | `type(p) in {Box, Cylinder}`. `test_a_primitive_subclass_is_refused` goes red when I mutated the check back to `isinstance(p, Box \| Cylinder)` in a copy, and green as shipped. |
| T3 (`judge` trusts construction invariants against `object.__setattr__`) | **deferred** (set by me: the author wrote "recorded" and gave no trigger) | Reason: only trusted in-process code can mutate a frozen `Imagine`, and every constructor path, `dataclasses.replace` included, re-runs `__post_init__`. The name rule is still not re-checked in `judge`, so a mutated name like `"self"` would still abort the tick inside Topology (`bad_name`). Trigger: the first code that makes an `Imagine` other than through its constructor (for example a 6c log decoder that bypasses `__init__`), or any `object.__setattr__` on an action outside its own `__post_init__`. |
| T4 (README narrowing claim; `validate` versus the record at a large name budget) | **fixed** | The README now says `REGION_NAME` already refused `:` and that 65 to 128 characters was the real narrowing. `Budget.max_name_chars` is now `Whole(1, IDENTITY_KEY_CHARS)`, so no budget lets stage 1 accept a name the record refuses (`test_a_name_budget_longer_than_a_record_target_is_refused`). I probed the other `identity_key` rules (outer spaces, NBSP, zero-width space, tab, `ß`, 64 characters): `REGION_NAME` and `identity_key` agree on all of them, so the name cap was the only divergence. `validate`'s docstring now limits its claim to the default budget. The remaining mass and extent divergence at a non-default budget is Architecture's A1, an open item. Nothing in the tree passes a `max_name_chars` above 64 (grep of `.py`, `.yaml` and `.json`). |
| T5 (registry rows name other test modules; forged `Judged`) | **deferred** (the author's trigger, confirmed) | The diff doesn't change `scripts/lint_gates.py`. Reason: neither is reachable from input. The only shipped caller of `requests` builds `Judged` through `judge`. Trigger: the next edit of the `intents.LogRecord`, `Applier.apply` or `imagination.Judged` rows, or the first caller of `requests` outside the applier, whichever comes first. |

## Review of the fold's diff

### Is the region cap's refusal complete? Can any other Topology or grid refusal still abort a tick?

I enumerated every raise that an imagine record's batch can reach. `requests` yields `Paint(mask, material)` with no
region, then one `NameRegion(name, union, footprint, solid=True)`.

- **`paint` with `region=None`:** the name, footprint and region-id checks are skipped. `self.materials[material_name]`
  is reached only for materials `judge._materials` already accepted. `_require_edit` can't fail, because `step` holds
  the window and Topology's token.
- **`name_region` → `_new_region`:**
  - `REGION_NAME.convert` is guaranteed by `Imagine.__post_init__`, apart from T3's mutation.
  - The `entity_key` clash is the same rule `judge` applies first, against the same live table. Two imagines in one
    tick are judged in turn because each record is its own batch.
  - The cap is now `judge`'s.
- **`destroy`** raises nothing.

So on the shipped path, every refusal Topology can make for an imagine record is made first by `judge` as a
`SpecRejected`, which the applier turns into an `Outcome`. The new refusal is reachable, coded (`out_of_range`), tested
through `step`, and placed after the name clash and before the materials. Being placed before any request is built is
what matters.

### Budget.max_name_chars

The cap is correct, and `Budget` is not a data format: no file or loader reads `_BUDGET`, so narrowing its range needs
no version bump. The wire manifest already advertises 64 (`client/tests/fixtures/wire/manifest.json`), so the wire and
stage 1 now agree. The default is the literal `64` rather than `IDENTITY_KEY_CHARS`. It holds today, and the schema
would refuse it loudly if the constant dropped, so it isn't a finding.

### Exact-type check

`type(p) in {Box, Cylinder}` closes round 1's T2 scenarios. A subclass can no longer reach `_offset` uncoded or sit in
`Imagine.primitives`. `primitives_from_data` and `_offset` build exact types, so no legitimate input is refused.

### Applier scan

The new rules catch every plant the fold added. I confirmed the scan still passes on the shipped `applier.py`
(`test_the_applier_writes_no_outcome_field` is in the run above, through the ownership module). One gap remains (DT2).

## Findings

### BLOCKER

None.

### SHOULD-FIX

None.

### NIT

**DT1. `src/simcore/core/imagination.py::judge` versus `src/simcore/core/grid.py::MaterialGrid._new_region`: the
region-cap rule is restated, not shared.**
`judge` re-derives the grid's id rule as `len(grid.regions) >= MAX_REGION_ID`, while the grid computes
`rid = len(self._regions) + 1` and refuses `rid > MAX_REGION_ID`. They agree today. The cap comment says "no region
is ever removed, so the count is the highest id", and that assumption is now encoded in two modules. The name-clash
rule was restated the same way before this fold.

Failure scenario: a later change to id assignment (reserved ids, reuse of a destroyed region's id, a second id space)
edits `_new_region` and leaves `judge` alone. `judge` then accepts what Topology refuses, and an imagine record aborts
the whole tick again, which is round 1's T1. The fold's test lowers `MAX_REGION_ID` but keeps the counting rule, so it
would not notice.

Fix direction (unverified): a single grid query, such as `MaterialGrid.has_room_for_region()` or `next_region_id`,
that both `_new_region` and `judge` call, so the rule has one owner.

**DT2. `tests/test_ownership.py::applier_outcome_writes`: a plain dotted import of Topology under an alias passes the
scan.**
The fold says the scan now counts "any reach" of `topology`, `damage` or `heat`. The `ast.Import` form is still
unchecked. Measured with `<scratchpad>/review6b/delta-trust/probe2.py`:

- `import simcore.core.topology as t` followed by `resolve((), [t.Paint(m, 'steel')])` appended to `applier.py`:
  the scan returns `[]`.
- `import simcore.core.topology` used unaliased, and `im.topology.Paint` through `imagination`: both caught.

No import-linter contract forbids `simcore.core.applier` from importing `simcore.core.topology`; the only contract
naming the applier is the server's. So an applier edit can build its own `Paint` requests and hand them to `resolve`,
skipping `judge`'s world rules, without the scan noticing. Only in-process code can do this; it is not reachable from
input. This is a guard gap, not a live defect.

Fix direction (unverified): also flag `ast.Import` nodes whose `alias.name` falls under `OUTCOME_MODULES - {grid}`,
and add the aliased plant above to `test_the_applier_scan_catches`. An import-linter forbidden contract from
`simcore.core.applier` to `simcore.core.topology`, `damage` and `heat` would be stronger, if it doesn't trip on the
applier's existing imports of `imagination`, which imports `topology` itself. Import-linter's forbidden contracts
follow indirect imports by default, so that variant needs `allow_indirect_imports`.

## Summary

- T1, T2 and T4 are fixed, each verified on the tree; T1 and T2 by a mutation that turns their test red.
- T3 and T5 are deferred. I set T3's trigger because the author gave none.
- `imagination.py` is at 100% branch coverage, with no branch missed.
- On the shipped path, no Topology or grid refusal can still abort a tick for an imagine record that `judge` accepts.
- New findings: no BLOCKER, no SHOULD-FIX, two NITs (DT1, the cap rule restated in two modules; DT2, an aliased Topology
  import that passes the applier scan).
