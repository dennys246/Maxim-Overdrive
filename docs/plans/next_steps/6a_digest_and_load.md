# Step 6a: the per-tick digest and a loaded state (`phase1/sim-digest`)

Step 6 is step 5a's PR 4b, cut into 6a, 6b and 6c (O113), because the whole of it measured about 2,000 to 2,500 lines
and 80 tests (`docs/design/reviews/planning_step6/audit.md`). You are 6a. Step 6b (`imagine` as an intent kind) may run
beside you. Step 6c (the intent log) starts when you, 6b, fire's 6.0a and the content-identity review have all merged
(O118). Follow
[`rules.md`](rules.md).

**Your one job:** every tick has a digest that a replay can check, and a world loaded mid-run starts at its own tick,
not at frame 0.

## Scope

1. **The per-tick digest, `sim_core.md` §9, as written:** scheme `sha256/raw-1`, two-level, with its six members in
   order. `source_exposure` is member 3. Pilots (member 6) is an empty member until `torch_pilot.md` lands. A member
   is rehashed only on a tick whose window wrote it, using `CellStore.field_version`. Member digests are seeded at
   construction and on load. The digest rides on `TickReport`, and the "digest bytes hashed" counter joins
   `WorkCounters` (§10).
2. **`region_id`, `sim_core.md` §7:** one u16 array in the field registry, with id 0 unowned. Construction and
   `Topology` are its writers. Digest member 4 reads it. `fire_solid.md` §0 and the Known gap "a destroyed region
   still claims its space" both wait on it. Say in that gap's file whether this closes it; if it doesn't, give it a
   step.
3. **A loaded state** (`sim_core.md` §2, the constructors; the roadmap's frame-0 band-aid):
   - an in-memory checkpoint: a frozen value holding everything §9's digest and §7's caches read: the cells, the
     sources, `source_exposure`, the region table and `topology_version`, the tick and the member digests. It has no file format: step 9's save serializes it (O113);
   - a constructor that adopts a checkpoint at its own tick. Frame 0 is the authored world, and a loaded state
     publishes its first frame at its own tick;
   - the save's loader as a declared writer in the registry (checklist §6);
   - removal of the `TEMPORARY(phase1/sim-clock)` marker in `src/simcore/core/simulation.py`, and its bullet under
     Phase 1 in `docs/roadmap.md`.
4. **The registry's readers** (`fields.py:7–9` defers them to PR 4b): the snapshot (`protocol/encoding.py::snapshot`)
   and the digest read the registry, so a planted field appears in storage, the snapshot and the digest (checklist
   §6). The save's column waits for step 9.
5. **The checklist items this closes** (`docs/plans/checklists.md`, "Step 5a"): §2's replay of a loaded state with
   the same `WorkCounters`; §3's save and restore mid-interval matching the live run; §7's re-ignite, checkpoint and
   replay with equal `rebuilds`; §9 entire, including golden bytes for one tick; checklist line 236
   (`source_exposure` as member 3); and the last PR 4b item in the PR 4a deferrals (a loaded world's tick and frame 0).
6. **The contract edits:** `sim_core.md` §2 replaces "(the loader's tick is PR 4b's)" with the rule you build, and §9
   names the checkpoint's members. These are edits in place: the document doesn't grow.

**Not yours:** the log, its header and the replay reader (6c); `imagine` and the batch boundary (6b); the save's file
format (step 9); the SEM header slots (6c).

**Stage 1b:** its scorer refuses a moved `src_tree` (`spikes/specgen1b/provenance.py`), so once your `src/` change
merges, stage 1b is scored from its recorded commit. Tell the stage 1b session and the owner before your first push.

**Where you overlap:** 6b also edits `simulation.py`, `topology.py`, `fields.py`, the roadmap's Phase 1 bullets and the
checklist's "Step 5a"; 6.0a also edits `fields.py` and `docs/generated/fields.md`. Whichever merges second merges
`main` and adapts: a region that `imagine` makes takes its id through `Topology`.

## Files you may touch

`src/simcore/core/` (`digest.py` or a new tick-digest module beside it; `simulation.py`, `exposure.py`, `work.py`,
`fields.py`, `grid.py`, `world.py`, `topology.py`), `src/simcore/protocol/encoding.py`, CLAUDE.md's Layout line for a
new module, `tests/`, `docs/generated/fields.md` (regenerated), `docs/design/sim_core.md` §2, §7
and §9 (in place), `docs/plans/checklists.md` ("Step 5a", the items you close, as state), `docs/roadmap.md` (the
Phase 1 band-aid bullet and step 6a's row), the Known gap named in item 2, and `docs/design/reviews/sim_digest/`.

## Review

Executor, Architecture, Wire integrity, Determinism and replay, and Performance (§9's cost is a contract number).
One round, one delta, then stop ([`rules.md`](rules.md)).

## Reserved ids

O119 and O120, lesson number 52, B52 and B53 (O116).

## Exit test

```bash
set -e
! grep -q 'TEMPORARY(phase1/sim-clock)' src/simcore/core/simulation.py || exit 1   # `set -e` ignores a bare `!`
grep -rqn 'sha256/raw-1' src/simcore/core/
grep -qn 'region_id' src/simcore/core/fields.py
.venv/bin/pytest -q tests/test_tick_digest.py tests/test_checkpoint.py
.venv/bin/python scripts/lint_standards.py >/dev/null
```

`tests/test_tick_digest.py` holds §9's tests, golden bytes included. `tests/test_checkpoint.py` holds the loaded
state's tests: a mid-interval restore whose digests and `WorkCounters` equal the live run's on every tick after it.
Prove each test can fail by planting the defect it names (CLAUDE.md, "Prove a guard"). Then `prepush: PASS <sha>`,
and all five CI jobs read.
