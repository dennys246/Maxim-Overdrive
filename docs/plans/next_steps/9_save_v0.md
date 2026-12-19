# Step 9: save v0 (`phase1/save-v0`)

Save format v0 is the world grid plus the scene spec (the roadmap's Phase 1 list); agent homes join in Phase 4 (O43).
6a built the in-memory checkpoint and `Simulation.restore` and left the file format to this step (O113); 6c's
segments open from a checkpoint at a log's budget. The items are `checklists.md`'s "Step 9" and its "Content
identity" save half. **Start when step 8 has merged;** if it hasn't, stop and tell the owner. Follow
[`rules.md`](rules.md).

**Your one job:** a session can be saved and loaded on the recording environment and continue bit for bit; a log at
its budget opens its next segment from a save; the save's reader is the strictest gate (world_model F14).

## Scope

1. **The format, `save` v0,** held by others (so it migrates, `schema.py`): the checkpoint serialized, every member
   `sim_core.md` §9 lists at your base (6.1b retired `sources` and `source_exposure` and added the pilots), the scene
   spec, every grid carrying its cell size, the document `Identity` a checkpoint carries (O153 (1)). A gate-registry
   row, a round trip and committed golden fixtures (CLAUDE.md, wire and save formats).
2. **The load rule** is world_model §8's (F5, F14): loading never replays the log; counts and references checked
   before allocation; all or nothing; nothing unpickles.
3. **Names, not positions:** every index column (`archetype`, `posture`, `material`, as `tile_and_client.md` §2.2
   stands when you start) carries a name list in the header, and loading remaps by name. A hold is saved as the item
   table's `holder` (`bodies.md` §5.2), never as the actor table's derived `held`.
4. **The actor and pilots tables and `body_key`** (BF-N3); **the pilot records** (`torch_pilot.md` §2) with load
   refusals, a round trip at a mid-pilot tick, at a cut, and between a record's end tick and its removal, and a golden.
   **The fuel store** as `fire_solid.md` §5.5 says: its tables and counter, `contact` rebuilt and never read, name maps
   for `recipe_id` and `region_id`, the offset, node-count and node-rule checks, and conservation (never "sums to the
   recipe's mass"), each refusal tested (WT-B2, FS-S8, FS-N1).
5. **Content identity's save half:** rows, references and records, never a `SpecId`; the reader checks row, part and
   parent counts before allocating, every reference names an existing row and region, no row is orphaned, each row
   is read through the spec reader, an unknown origin or licence and `licensed` are refused, and a record's
   `body_key` needs no live body.
6. **Heavy mode:** save, load and continue matches an uninterrupted run bit for bit (`world_v2.md` §8).
7. **Log segments:** a log that reaches its budget opens the next segment from a save (`sim_core.md` §14), replacing
   step 7's stated stop-gap, with a replay across the segment boundary. State at §14 whether a segment's header names
   the save it opens from; if it does, that is an `intent_log` version bump with its migration.
8. **6c's Determinism N1, N4, N5,** first met by a checkpoint taken from a replay: a raise matched by more than its
   class name; a raise between the window's commit and the clock's advance logged by what happened, not
   `rolled_back`; frames after an unpublished tick.
9. **6a's A6:** split `tick_digest.py`'s byte scheme from the state's members if the save's reader is the second
   caller that needs the scheme alone.
10. **The memory budget** (`world_v2.md` row 3; Perf P7) before this step merges, as B5's memory item.

**Not yours:** agent state (save v1, Phase 4, O43); zero-valued `energy` or `dose` columns (Phase 4).

## Files you may touch

`src/simcore/core/` (`checkpoint.py`, `tick_digest.py`, `simulation.py`, `inputs.py`, `schema.py`), a save module and
its reader in `src/simcore/host/` or `adapters/loaders.py` (a file gate: `scripts/lint_inputs.py::INPUT_GATES`, the
import contract's ignore list, `scripts/lint_gates.py` and `scripts/gate_rows.py`), `src/simcore/host/recorder.py`,
`replay.py` and `intent_log.py`, `pyproject.toml`, `tests/`, `tests/fixtures/formats/`, `docs/design/world_model.md` §8,
`sim_core.md` §14 and `boundaries.md` §6.3 (in place), `docs/known_gaps/`, `docs/plans/checklists.md` ("Step 9",
"Content identity", as state), `docs/roadmap.md` (the step 9 row and the save bullet), and
`docs/design/reviews/save_v0/`.

## Review

Executor, Architecture, Wire integrity, Trust boundary (strangers' files), Determinism and replay, Performance (the
memory budget). One round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

For each id you need, mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
ls tests/fixtures/formats/v0/ | grep -qi 'save'
.venv/bin/pytest -q tests/test_checkpoint.py tests/test_replay.py tests/test_formats.py tests/test_intent_log.py
.venv/bin/pytest -q -k 'save and (round_trip or heavy or segment or refus)' tests/
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Heavy mode is proved red by a plant that drops one member from the save. Then `prepush: PASS <sha>` and every CI job
read as `rules.md` says (six jobs since O169).
