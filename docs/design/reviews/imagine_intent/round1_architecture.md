# Step 6b round 1: Architecture lens

Diff read: `git diff origin/main...74b6c75`, base `2109aa1` (merge base with `origin/main`), head `74b6c75` (commits
`3be03d9` and `74b6c75`), in `<worktree>`.

What I ran, read-only: `lint-imports` (11 contracts kept), `scripts/lint_standards.py` (PASS), the exit test's greps
(marker gone, no `place(` in `tests/`, no `place` in `src/` apart from docstrings), and
`pytest tests/test_imagination.py tests/test_ownership.py tests/test_simulation.py` (253 passed, 2 xfailed). I ran two
probes in a Python process. Neither wrote to the tree: one fed the applier scan planted source, the other called
`imagination.parse`. I did not plant any mutation, so I needed no scratch copy.

Overall: the main goal holds. In `src/`, the only code that opens a window is `Simulation._run`, construction and
`World` (`world.py:81`). An imagined object goes through `parse`, then a record, then `Applier._imagine`, then
`judge`, then `requests`, and lands as one Topology batch inside the step's window. There is one judgement
(`judge`), shared by stage 2 and `validate`. The marker and its roadmap bullet are gone. The findings below concern
the budget, the ownership scan, an undocumented semantic choice in the per-record batch, and a few smaller seams.

## BLOCKER

None.

## SHOULD-FIX

### A1. `src/simcore/core/imagination.py::DEFAULT_BUDGET` (and `applier.py::Applier._imagine`): stage 2's budget is a code constant no host can set, and the budget stage 1 takes enforces only half of itself

**Defect.** Stage 2 always judges against the module constant `imagination.DEFAULT_BUDGET = Budget()`.
`Applier._imagine` hard-codes it. The world, the simulation and the record carry no budget. Three problems follow:

1. **It contradicts a recorded owner ruling.** `boundaries.md` §12 item 4 (answered by O23) says: "the mechanism
   is engine; per-actor budget values are game data, loaded through a gate". CLAUDE.md also says "tunables live in
   `data/` YAML, not code". `ActionLimits`, the analogous ceiling for the other actions, is loaded from
   `data/world/actions.yaml` and held by the `World` (`action.check(self._world.limits)`). This step makes the
   imagination budget the first simulation-wide tunable the applier reads from a module global instead.
   - There is no `TEMPORARY(...)` marker, known gap, backlog row or roadmap line for it.
   - The README's line "6c's log header digests it (§6.3)" is a hand-off that 6c's brief doesn't carry.
     `6c_intent_log.md` §3 lists the header's members (`SimConfig`, the law tuple, the digest scheme, the material
     files, slots), and neither the action limits nor the imagination budget is among them.
   - A header can only digest a value the run was handed. A code constant isn't handed to the run, so a replay
     can't be checked against it.
2. **Stage 1's `budget` parameter promises more than it does.** `parse(spec, origin_m, budget)` applies only
   `_within_budget` (primitive count, name length). Mass and extent are judged only at stage 2, against
   `DEFAULT_BUDGET`. Probe: `parse(<a 0.6 m wood cube>, (1, 1, 0), Budget(max_mass_kg=1.0, max_extent_m=0.1))`
   returns an `Imagine`, and stage 2 then accepts it (about 130 kg, under 500 kg).
   - The README's "stage 1 takes the caller's budget, so a stricter door is possible" is true only for counts and
     name length.
   - A host that follows `boundaries.md` §6.1 rule 3 ("within the actor's budget") by passing the actor's
     `Budget` to `parse` silently gets the default mass and extent ceilings.
   - `tests/_sim.py::imagine(budget=...)` has the same trap.
3. **Wrong owner.** The value lives in the validator's module rather than with the world state the applier
   consults for every other ceiling.

**Failure scenario.** A host gives an NPC `Budget(max_mass_kg=50)` and passes it to `parse`. The NPC imagines a
400 kg block. Stage 1 accepts it, stage 2 judges it against 500 kg, and the block is placed. Nothing in the code,
the docs or 6c's brief flags this as unfinished.

**Fix (unverified).** Not designing it here. At minimum, the deferral needs an owner and a trigger: a marked
band-aid or a known gap, and an item in 6c's or a later brief. `parse`'s docstring and the README should also say
that stage 1 enforces counts and names only. The root option is a budget handed to the world or simulation, like
`ActionLimits`.

### A2. `tests/test_ownership.py::applier_outcome_writes` (with `imagination.py::Requests`, `applier.py`): routing the type through `imagination` leaves the scan's letter intact but opens a path to Topology it cannot see

**Defect.** Commit `74b6c75` removed `from simcore.core import topology` from the applier because the scan refuses
that import. It typed `Resolve`'s requests with `imagination.Requests` instead.

The applier now imports `imagination`, a module that binds `topology`. Before this branch the applier imported
neither. The scan looks for two things: calls named in `OUTCOME_CALLS` (`destroy`, `paint`, `name_region`,
`substep`, `as_writer`) and imports of the outcome modules. `apply` is not in that list, and attribute chains are
not checked.

I appended these three plants to the applier's source and ran `applier_outcome_writes`. It returned `[]` for each:
- `imagination.topology.apply(g, r)`
- `imagination.topology.Paint(m, 'steel')`
- `from simcore.core.imagination import topology`

At runtime nothing stops this. The applier runs inside the tick's window, and `topology.apply` claims its own token.

On the contract: the alias doesn't violate one. `boundaries.md` §6.4 lets the applier's `imagine` produce topology
requests, and the applier still hands them to `resolve` rather than applying them. So `Requests` is not a dodge of
the design. It is a dodge of the guard's letter. The scan was keeping the applier away from Topology, and the alias
lets the applier hold Topology indirectly while the scan stays green.

**Failure scenario.** A later edit calls `imagination.topology.apply(self._world.grid, ...)` in the applier to
"fix" something, for example to paint a refused object's preview. The edit bypasses the record's batch, and
`test_the_applier_writes_no_outcome_field` stays green.

**Fix (unverified).** Make the scan see the indirect path. Either add `apply` to `OUTCOME_CALLS` (the applier
source has no `.apply(` call today; checked with grep), or refuse any `.topology` attribute access in the applier.
Add a plant for each to `test_the_applier_scan_catches`. Alternatively, decide in the open whether the scan's
blanket ban on importing `topology` should give way to §6.4, which allows the applier to make requests.

### A3. `src/simcore/core/physics.py::Physics.resolve_loads`: a contract choice (per-record laws judge the pre-batch state, and no longer see one another's edits) lives only in a docstring and the checklist

**Defect.** Before this branch, each per-record law stepped and had its edits applied before the next law stepped,
so law *n+1* saw law *n*'s edits. Now every per-record law steps on the state the record found. After that, Topology
applies the stage-2 requests first and the laws' requests after them, as one batch.

That changes three behaviours that `sim_core.md` §5.1 governs:
- **Whether a per-record law sees stage 2's edits.** §5.1's cadence reads "`per_record`: … right after each
  record's stage 2", and "Strikes resolve on their own tick … right after its record's stage 2". Both read naturally
  as "after stage 2's edits".
- **Whether later laws in the tuple see earlier ones' edits.** "A law's tuple position orders it within its group."
- **Ordering when the edits overlap.** A law's destroy mask is computed on the pre-paint state but applied after
  the paints.

Today nothing exercises any of this. There is one per-record law (`damage.loads`), and no action carries both a
stage 2 with requests and a load. The new test builds the two halves by hand, with the crate and the strike
disjoint, so the overlap case is never reached. Still, the semantics are now fixed in code, and §5.1, the owner,
doesn't state them. §5.1 is outside the brief's file list, so the deviation needs to be recorded as an open item.
The README mentions it only as "runs the per-record laws on the state the record found" under "nothing shipped
changes".

**Failure scenario.** A second per-record law lands, for example a contact law or an ignition-on-impact law. It
reads `material` and expects to see the crater `damage.loads` just made in the same record, as tuple order implied
before. It silently reads the pre-crater cells. Or a future action that both paints and loads finds its load's
destroy mask covering cells it painted in the same batch. The masks were judged against air, then applied after
the paint, and `destroyed != predicted` raises inside the tick.

**Fix (unverified).** Record the choice and its consequences as an open item with an owner and a trigger: the next
per-record law, or the next action with both halves. The fix in text is to state it in §5.1, which needs an owner
ruling or a step that may edit §5.1.

## NIT

### A4. `src/simcore/core/intents.py` (`Action`, the import of `Imagine`): the public intent surface now depends on `imagination`

`intents` is on the public surface that `adapters`, `protocol` and `host` may import, and `imagination` is not.
Since `intents` now imports `imagination`, importing `intents` also loads `imagination`, which pulls in `topology`,
`grid`, `scene` and numpy. The `skip-layer` contract stays green only because it sets
`allow_indirect_imports = true`.

The membrane's `bridge.py::Port.submit(region, action: Action)` now types `Imagine` as something the membrane can
submit. The membrane can't construct one: `parse_action` has no `imagine` and `AFFORDANCE_OF` excludes it. But the
type no longer says what the membrane may do.

There are also now three maps naming actions (`AFFORDANCE_OF`, `RECORD_KIND_OF`, `applier._NAME_OF`). A new kind
must be added to all three.

Trigger: `phase1/agents`, which retypes the port.

### A5. `src/simcore/core/applier.py::Applier.apply` / `imagination.py::Imagine.check`: the `region` argument is ignored for `Imagine`, and `check` is dead

`apply` dispatches `Imagine` before `action.check(...)` and `_check_region`, so:
- `Imagine.check` is never called, yet it carries a gate-registry row (`no input`) and a docstring calling it
  "every action's stage-2 re-check".
- `region` is silently discarded. The only check that the target equals the name is in `LogRecord`. A caller of
  `Applier.apply` that doesn't go through a `LogRecord` (it is a registered gate itself, `Applier.apply`
  `authorization`) can pass any region.

Trigger: 6c's `TickBatch`, or the next applier edit.

### A6. `docs/known_gaps/place-accepts-an-object-that-loses-most-of-its-geometry-or.md`: the gap now names a function that no longer exists, and a closing step that finished

Its title and body name `place`. Its `closes_at` says "step 5a, for the bounds refusal" and its body says "the
bounds refusal lands where `place` becomes the `imagine` intent's stage 2". This branch is that point, and it
lands without the refusal. The README records the owner's ruling to leave it, and records that the third planning
session assigns it (O118). The generated `docs/known_gaps.md` will carry the stale claim until then.

Trigger: the third planning session (already named).

### A7. Stale `place` references in contract text

These sections were within the task's named contracts or the brief's reach and still describe `place`:
- `sim_core.md` §13 ("`imagine` (`imagination.place` as the intent's stage 2)")
- `boundaries.md` §5's gate table, line 314 ("`place` as stage 2")
- the roadmap's Phase 6 IP gate line ("in front of `simcore.core.imagination.place`")

The README's open items list them with an owner. That meets the bar. I note it only because §13 is the writers
contract this step implements, and it now names a function that doesn't exist.

## Checked and found sound

- **Scope.** The extra files the README lists are under `tests/`, plus CLAUDE.md's second line. The CLAUDE.md
  change is claimed as the owner's ruling of 2026-12-06. I can't verify that ruling from the tree, so I treat it as
  author-set.
- **`m5_golden_recorder.py`.** The README's case for leaving it unchanged (it runs inside `git archive c6d4f10`)
  is consistent with the brief's intent.
- **No shipped caller for stage 1.** `parse` has no caller in `src/`, only `tests/_sim.py` and `spikes/specgen/burn.py`.
  That matches the brief: no wire message (T16), and 6c logs it.
- **The empty batch.** `resolve_loads` now opens a Topology block even when there are no requests. I checked
  `grid.as_writer`: an empty block copies nothing and bumps nothing, so there is no work-counter drift.
- **Size limits.** `imagination.py` is 267 lines. `lint_standards` passed.
