# Code review, Architecture lens, delta round: agent line part 4 (`phase1/agents-log`)

Reader: Architecture. Scope: `FOLD_DIFF.patch` (the fold only) in `<export>`, read against my round-1 report
(`code_architecture.md`) and the author's fold table (README, "The code round, and the author's fold"). O295 and O297
are decided contract; I reviewed their implementation only.

## What I ran

- `lint-imports`: 18 kept, 0 broken.
- `lint_sizes.check_sizes` over `src/` and `scripts/` with the pyproject limits: nothing. `lint_markers.check_markers`
  over src, scripts, tests and docs against `docs/roadmap.md`: nothing. So `TEMPORARY(phase4/agent-save)` is well
  formed and its file is listed under Phase 4 (roadmap line 435). Phase 4 is where the roadmap's Agents row puts
  part 11 ("part 11 (restore) in Phase 4"), so the phase is the right one.
- ruff over src, scripts and tests: clean. mypy over `simcore.host`, `simcore.core.stimuli`, `simulation.py` and
  `lines.py`: clean.
- pytest on `test_agents_log`, `test_intent_log`, `test_replay`, `test_sem_lanes`, `test_stimuli_wire`,
  `test_checkpoint`, `test_formats`, `test_ownership`, `test_tooling_config` and `test_isolation` (`-n 4`): 4,920
  passed, 6 failed. All six are export artefacts. Five run `git ls-files` (the export isn't a repository), and one
  opens `spikes/specgen1b/scorer.py`, which the export excludes. None touches the fold.
- Word counts (`wc -w`): `boundaries.md` 10,633 (main 10,638), `sem_stimuli.md` 5,866 (main 5,872), `sim_core.md`
  3,737 (main 3,737, per the README). None grew. `npc_lanes.md` is new on this branch, at 1,484 words, under 6,000.
- Probes, run in the export and then deleted. `recorder.py` was restored and checked byte-equal with `diff`.
  - A-1 and A-5 re-run.
  - A plant removing each of the three `saw` call sites (A-6).
  - A restored segment whose standing body leaves on the segment's first tick and is replaced on the next (DA-1).
  - A verification of DA-1's fix.

## Status of round-1 findings

| Finding | Status | Read from the tree |
|---|---|---|
| A-1 mutable `Standing` reachable through `Simulation.lanes` | **fixed** | `LaneKeys` holds `_standing` and `_laws` privately and exposes `rows`, `joining`, `standing_npcs` and `owners` (a `MappingProxyType`). Probe: `hasattr(sim.lanes, "standing")` is False. Python privacy is by convention, which is enough for this lens. |
| A-2 `restore(tables=...)` an unmarked stand-in that accepts unsteppable input | **fixed** | `tables` is a required keyword (no default). `_check_tables` refuses tables for absent actors, tables with no producer, and a table the archetype can't hold (`validate_bindings`). The marker is listed under Phase 4 and lints clean. `test_a_restore_refuses_tables_its_world_would_have_refused_at_their_joins` passes. A forgotten table (`tables={}` for a bound body) is still undetectable, because the checkpoint doesn't know it. That is exactly what the marker schedules away, so it is accepted. |
| A-3 rejoin continues the old chain | **fixed for a run from construction; a residual case is new finding DA-1** | `Chains.advance` takes `owners` and restarts a lane whose body's `actor_id` changed. `test_a_body_that_rejoins_the_tick_after_its_leave_restarts_its_lanes_and_replays_exactly` passes. My round-1 scenario (leave at 2, a new body at 3) now restarts. A restored segment's standing lanes start with no owner and can miss the restart: see DA-1. |
| A-4 per-site values discarded | **deferred** (accepted) | Non-finite sites are refused (`_check_produced`). Known gap `per-npc-site-values-are-not-digested` records the rest, including the unchecked length, honestly. `checklists.md` lines 1165–1169 carry the pooling test and name the gap's close. Trigger: the stimulus-laws step's real producer. |
| A-5 `body_key` WireName rule inside the window | **fixed** | `Join.__post_init__` applies `WireName` (O297). A pre-v3 log's key is refused at the reader `bad_identity_key` by name (`_named_before_v3`). Probe: `join(1, tick=1, key="café")` raises `Refused: body_key must be printable ASCII` at construction. Tests at `test_intent_log.py:1228` and `test_agents_log.py::test_a_join_whose_body_key_no_lane_can_name_is_refused_at_stage_1` pass. |
| A-6 three call sites each feed the placement rule | **fixed** | `Chains.saw(records)` is one call, and `moved` is private to the rule's module in use. A missed call is still not a `TypeError`, but tests guard every site. I planted each removal: removing replay's `lanes.saw` gives 8 failed; `TickRule.end`'s gives 75 failed and 4 errors; `Recorder.step`'s gives 14 failed and 4 errors. That is enough. |
| N-1 two per-version tables; `written: int = 3` | **deferred** (accepted) | The author's distinction holds: `Forms` is the record-line form, and `FORMS` is the header-line migration. The literals and the default `written = 3` remain. No caller constructs `Header(...)` directly (grep), so the default is unused today. Trigger: log v4 or record v3. |
| N-2 `NpcLanes` both stored set and calculator; `keys` unused | **`keys` fixed; the dual role deferred** | `NpcLanes.keys` is removed. `Standing` still stores an `NpcLanes` and builds a throwaway one in `digests`. That is harmless. Trigger: the next change to `standing.py` or `npc_lanes.py`. |
| N-3 `apply_batch` mutates `joined` | **deferred** (accepted) | Trigger: the next change to `batch.py`. |
| N-4 `lifecycle` / `edits_cells` in `batch.py` | **deferred** (accepted) | Trigger: the next change to `batch.py`. |
| N-5 back-migrations' `written` argument | **deferred** (accepted) | Trigger: log v4. |
| N-6 `unidata_version` not a bit entry; stale `_imports.py` comment | **comment fixed; bit entry rejected** (accepted) | Under O297, `body_key` is printable ASCII, so `isprintable()` no longer depends on the Unicode tables for keys. The reason (3.12's job would stop comparing every digest) stands. `environment.py:65`'s comment, "NFC and identity keys rest on its tables", is now broader than the rule needs. That is a NIT at most, and the trigger the author gave covers it. |
| N-7 v2 join with a table read | **fixed** | `_join_fields` refuses it `bad_shape` before v3. `test_intent_log.py:1224` passes. |

## New findings (fold only)

### BLOCKER

None.

### SHOULD-FIX

**DA-1. `lane_chains.py::Chains.__init__` / `Chains._last_of`: a restored segment's standing per-NPC lanes start with
owner `None`, and `None` matches any body. A standing body that leaves on the segment's first published tick and is
replaced under the same `body_key` on the next tick continues the old body's chain. That breaks the restart-at-entry
rule (`npc_lanes.md` §5) that the fold's `owners` mechanism was built to keep.**

Mechanism:
- `Chains.__init__` seeds `self._owners = dict.fromkeys(self._chains)`, which is None for every standing lane.
- `advance` sets `_owners[name] = owners.get(name, self._owners.get(name))`. On the leave tick, the body is already
  out of `Simulation.lanes.owners` (`Standing.commit` drops it) while its lanes are still in the digests, so the owner
  stays None.
- On the next tick, `_last_of` sees `self._owners[name] in (None, owner)` and extends the old chain.

The writer (`Recorder`) and replay (`_Lanes`) both seed this way, so they agree with each other. Replays pass, but the
log encodes a chain the design says restarts, which is A-3's original defect in a narrower case.

*Probed:*
1. Record ticks 1–3 with `runner_a` (actor 1) bound, take a checkpoint, and restore it with `tables={1: TABLE}`.
2. Record segment 1 with ticks 4 and 5: `Leave(actor 1)` at 4, `join(2, key="runner_a")` at 5.
3. Tick 5's `lane_chains` differ from `sha256(32 zero bytes ‖ tick-5 digest)` for both `runner_a:bound` and
   `runner_a:events` (assertion failed, both entries differ).

*Proposed fix (verified, writer side only):* seed the owners of standing lanes from the restored world at
construction. Temporarily adding `self._chains._owners.update(simulation.lanes.owners)` after `Recorder.__init__`
builds its `Chains` made the probe pass. The real fix passes them into `Chains` itself, for example `standing:
Mapping[str, int]` (name to `actor_id`) in place of `Sequence[str]`. That covers the writer and replay together, since
fixing only one side would make the restored replay differ. The probe should be added as a test, with a plant that
drops the seeding.

### NIT

**DA-N1. `lane_chains.py::Chains.__init__(joins_carry_lanes: bool = True)`: a defaulted keyword where the forms decide
the rule.** `TickRule` and `_Lanes` pass it from the header's forms. `Recorder.__init__` (line 91) relies on the
default. That is correct today, because the recorder always writes `INTENT_LOG.version`. But it is the shape the
"push invariants into types" rule names: a future caller reading an older header that forgets the argument silently
gets v3's chain rule. Making it required and passing `header.forms.joins_carry_lanes` in `Recorder` costs one line.
Unverified.

**DA-N2. `replay.py::_Lanes.joined`, the `report is None` branch: "its joins applied are those whose bodies stand now"
treats a refused join as applied when its `actor_id` belongs to a standing body.** Stage 2 refuses a join whose
`actor_id` is not above `last_actor_id` (`stage2.join`). So on a committed tick whose publication raised, a duplicate
join for an already-standing actor passes the filter. Its stamped keys equal `joining(...)` by construction, so it is
never refused. But `self.bound` gains its lane names and its table's rows, which can turn a later row-lane difference
from reported into refused. This contradicts D-5 ("a refused join opens none, compared with none"). Low reach:
publication must raise, and the batch must hold a duplicate join. The stricter predicate is "an actor standing now
that was not standing before the tick", which needs the pre-tick owners. Unverified (I didn't build a
publication-raising probe).

**DA-N3. `simulation.py` is at 491 of 500 lines** (477 at round 1). `_check_tables` is a restore-time stand-in that
goes with the `TEMPORARY(phase4/agent-save)` marker, so the room comes back when part 11 lands. Until then, the next
addition to `Simulation` hits the tripwire. Noted so it isn't a surprise. No action asked.

### Checked and clean

- **`LaneKeys.owners`:** read-only, built from the committed joined set, and used for the writer's reserve
  (`_lanes_after`) and for chain identity. Both are correct reads of committed state.
- **`Recorder._check_budget`:** one concern (a batch's worst-case lane count and bytes) and refused before anything is
  written. Counting `self._sim.lanes.owners` closes the unpublished-join gap. Its size is within the limits.
- **`MAX_PID_BYTES` in `checks.py`:** one definition now, beside `IDENTITY_KEY_CHARS` and `RUN_SEED_LIMIT`. It is
  imported by `intents.py`, `stimuli/wire.py` and the tests, and the core layer is unchanged. `RUN_SEED_MAX` now
  derives from `RUN_SEED_LIMIT`.
- **`MAX_TABLE_BYTES` (O295):** a core constant derived from a host budget the core can't import.
  `test_the_table_cap_is_what_the_longest_join_line_leaves` re-derives it exactly, so a host budget change goes red.
  Acceptable layering.
- **`ROW_NAMES` and `bound_rows`' intersection:** the writer can stamp an invalid table's keys and stage 2 refuses it
  `bindings_invalid`. Single owner (`schema.py`).
- **`LaneKey.document()` replacing `_pairs`:** one builder for the key rows.
- **`TickRule`'s removed lanes check:** `read_line`'s required keys enforce it at the reader, and `Recorder._line`'s
  read-back enforces it for the writer.
- **`_check_sem_versions`' `>`:** a reasoned contract change (Wire S-5), with the earlier-version path reported by
  replay.
- **`check_bound(whole=...)`:** removes the skip without a flag that routes around behaviour. The bound refusal runs
  always, and only the "unchecked" rules depend on a whole replay.

## Counts

Round-1 findings:
- fixed 7: A-1, A-2, A-5, A-6, N-7, N-2's `keys`, and N-6's comment;
- fixed for the probed case with a residual (DA-1): A-3;
- deferred 6: A-4, N-1, N-2's dual role, N-3, N-4, N-5;
- rejected (accepted): N-6's bit entry;
- open: 0.

New findings: BLOCKER 0, SHOULD-FIX 1 (DA-1), NIT 3 (DA-N1, DA-N2, DA-N3).
