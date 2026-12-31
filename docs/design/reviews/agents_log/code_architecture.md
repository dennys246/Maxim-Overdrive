# Code review, Architecture lens: agent line part 4 (`phase1/agents-log`), code build

Reader: Architecture. Scope: `CODE_DIFF.patch` (the code build over the design commit), with the design documents as
the contract (`npc_lanes.md`, `sem_stimuli.md` §5, `sim_core.md` §14, `boundaries.md` §6.3, O271–O273, and the S5
reviews in `docs/design/reviews/agents_log/`).

## What I checked

- **Layers and contracts:** `lint-imports` on my copy: 18 kept, 0 broken. `simcore.core.batch` joins the
  body-protected contract's importers. That is justified: it applies records against a `BodyTick`, the half
  `Simulation.step` had. `lane_names` joins `CORE_PUBLIC_SURFACE` and is kept out of the membrane surface. Nothing new
  in `core/` does IO.
- **Sizes:** `lint_sizes.check_sizes` over `src/` and `scripts/` with the pyproject limits (40/500/12) reports nothing.
  `simulation.py` is at 477 lines. The `batch.py` split follows a responsibility (A-N3), with one reservation (NIT 4).
- **Word budgets:** `sim_core.md` §14's hunk is 88 words removed and 88 added, and `boundaries.md` §6.3's is 30 and 29,
  so neither grows. `npc_lanes.md` (new this branch, 1,416 words) grows by 2.
- **Files outside the brief's list:** O271 adds `simulation.py` and `stage2.py`; O272 adds `environment.py` and
  `intents.py`. The new modules (`batch.py`, `lane_names.py`, `npc_lanes.py`, `standing.py`, `intent_log_v2.py`) and
  the edits to `lane_chains.py`, `receipts.py`, `body/world.py`, `pyproject.toml` and `boundaries.md` §6.3 all follow
  from the seam and the format bump. None is gratuitous.
- **Invariants in types:** `run_seed` is a required keyword on `header_of` and `Recorder`, and `binds` is required on
  `BodyState.start`. `Simulation.restore`'s `tables` is not (SHOULD-FIX 2).
- **Probes** (temporary tests in my copy, deleted after running; the output is quoted in each finding): restore
  without a producer, restore without tables, the host mutating `Standing`, a rejoin's chain, and a non-ASCII
  `body_key`.

## Findings

### BLOCKER

None.

### SHOULD-FIX

**A-1. `standing.py::LaneKeys` / `simulation.py::Simulation.lanes`: the core's public lane view hands the host a
mutable `Standing`, whose `commit` drops joined bodies from outside the tick's window.**

`LaneKeys` is a frozen dataclass whose public field `standing` is the simulation's own `Standing`, and
`Standing.commit` and `Standing.draft` are public. Any host code holding a `Simulation` can rewrite the standing set
between ticks. The core keeps this state outside the window and writer gate, which `test_ownership` and the field
registry don't scan.

*Failure scenario, probed:* a body joins with a table, then `sim.lanes.standing.commit({}, frozenset())` runs from
host-level test code. `sim.lanes.standing_npcs` becomes `()`, and the next `step` digests `lanes: []` while the body is
still present in `BodyState`. The body's lanes vanish from the log silently. Before this branch,
`Simulation.lanes` returned an immutable tuple of keys.

*Proposed fix (unverified):* give `Standing` the laws at construction, so `LaneKeys` has nothing to bind, and make
`Simulation.lanes` return a read-only object exposing only `rows`, `joining(...)` and `standing_npcs`, with no
`Standing` reachable from it. Alternatively, keep `LaneKeys` but make `standing` private and expose the three reads.

**A-2. `simulation.py::Simulation.restore(tables=...)`: the binding tables live outside the checkpointed state, so
restore takes them from the caller as an optional argument. It is an unmarked stand-in for part 11, and it accepts
inputs that can't step.**

`Standing.joined` duplicates `BodyState.bodies.rows`, plus each body's table. The checkpoint doesn't carry the tables,
so the caller re-supplies them. The default `MappingProxyType({})` makes forgetting them silent. Neither the tables nor
the producer is checked against the bodies.

*Probed:*
- `Simulation.restore(cp, documents=..., tables={1: TABLE})` with no producer is accepted. The first `step` then
  raises `ValueError: actor 1 has a binding table and the world no producer`, inside the window, on every tick.
- `Simulation.restore(cp, documents=..., producer=Stub())` with the tables left out silently changes the standing
  keys (`standing_npcs` differs from the live run's). The restored segment's header then records "no table" for a body
  that was bound. A host that forgets `tables` produces a segment that doesn't match its predecessor, and nothing
  refuses at the point of the mistake.
- The tables passed in are not re-validated against the body's archetype (`validate_bindings`), as stage 2 validated
  them at the join.

The root cause is that a body's table is world state kept beside the body store, not in it. The docstring says "part
11 makes it (W8/D6)". That makes this a scheduled band-aid without a `TEMPORARY(phase4/...)` marker or a roadmap
listing, which the band-aid rule requires.

*Proposed fix (unverified):* either keep the table on the body's row in `BodyState`, so the checkpoint carries it and
`Standing.joined` stops being a second copy of who is joined (the real fix, possibly part 11's scope), or, now:
1. mark the parameter `TEMPORARY(phase4/...)` and list it;
2. refuse, at restore, tables without a producer;
3. re-run `validate_bindings` on each table;
4. make `tables` a required keyword whenever the checkpoint has bodies.

**A-3. `lane_chains.py::Chains.advance`: lane identity is the name alone, so a body rejoining under the same key
continues the old body's chain. This contradicts `sim_core.md` §14 ("from 32 zero bytes at … the lane's entry") and
`npc_lanes.md` §5 ("its chain restarts at its entry … replay pairs the two by `actor_id`").**

`advance` rebuilds `_chains` from `self._chains.get(name, _START)`. A lane retires only when a published tick's
digests stop naming it. A leave's lane stands through its tick, and the next published tick may already carry the
rejoined body's lane of the same name. In that case the chain is never reset.

*Probed:* actor 1 `runner_a` joins at tick 1 and leaves at tick 2, and actor 2 `runner_a` joins at tick 3. At tick 3,
`lane_chains["runner_a:bound"]` is not equal to `sha256(32 zero bytes ‖ tick-3 digest)` ("restarted at entry:
False"). The same happens across any run of unpublished ticks between the leave and the rejoin. Writer and replay
share `Chains`, so replays still agree. But the log format the docs define, and a golden recorded on it, encode a
different rule from the one written down. `actor_id`, which the design says identifies the lane (fold A-N2), is never
consulted. The S5 delta's "a same-tick rejoin can't happen" covers the same tick only, not tick + 1.

*Proposed fix (unverified):* have the step report the per-NPC lanes that entered this tick (`Applied.joined`'s new
actors, or the lane digests keyed by `(name, actor_id)`). Then `Chains` restarts those lanes at `_START`, whatever the
name's history. Add the rejoin-at-T+1 test with a plant that removes the reset.

**A-4. `npc_lanes.py::Produced.sites` and `_check_produced`: the per-site values the producer returns are checked by
key and then discarded. No lane digests them, which leaves the S5 delta's D-3 fold unbuilt and untracked.**

`npc_lanes.md` §4 (D-3's fold) says the producer returns "the body's per-site values of each bound row, the
`BodyFrame` values its row lanes digest", and the delta asked for a checklist test: "a bound value equals the pooling
of the same tick's digested site values". In the code:
- the row lanes digest `lanes.Row.values(grid)`, a different source;
- `Produced.sites` is only checked for its key set (not its length against the site set, not finiteness);
- `grep` finds no checklist row for the pooling test.

*Failure scenario:* the stimulus-laws step plugs `reduce.py` in behind the seam and returns pooled values computed by
another path than its `sites`. That is D-3's failure scenario: perception gates certify `BodyFrame` values the NPC
never receives, and replay can't see it because one producer runs on both sides. Nothing in the tree records that
this wiring is owed. The module docstring defers "how it pools" to `reduce.py`'s test, but that test doesn't exist
and has no row.

*Proposed fix (unverified):* add the checklist row under "The SEM stimulus laws" (wire `Produced.sites` into the body
row lanes; the test that a bound value equals its binding's pooling of the same tick's digested sites), and either
check `sites`' lengths and finiteness now or say in `_check_produced`'s docstring that they are unchecked until then.

**A-5. `lines.py::Join` and `npc_lanes.py::NpcLanes.digests`: `npc_lanes.md` §2 requires a per-NPC lane's `body_key`
to be a `WireName` "at stage 1", but `Join` checks only `identity_key` (which admits non-ASCII). The WireName rule fires
inside the step's window, so a join the type accepts rolls the tick back.**

*Probed:* `sim.step((join(1, tick=1, key="café"),))` raises `Refused: a joined body's key must be printable ASCII`
from `lane_names` during step 4's digests. The tick rolls back. A Join stamped by `Recorder._stamped` is refused
earlier, but any other path (step 7's host loop, a test, or replaying a v2 log, whose joins carry no lanes and could
legally hold such a key) reaches the step. For an old log, replay then ends `rolled_back` where the log says
`published`, so a valid v2 log becomes unreplayable. The rule is enforced where it is used, not where the input
enters.

*Proposed fix (unverified):* apply `WireName` to `body_key` in `Join.__post_init__` for v3 joins and in stage 1. For
pre-v3 joins, either refuse a non-ASCII key at the v2 migration with a named code or open no per-NPC lanes for
unlaned bodies, which is what §2 says ("nor does a join read from a log before v3" open lanes). Today `Standing` opens
lanes for every joined body, including v2's unlaned ones, and replay filters them afterwards (`_Lanes._unlaned`).

**A-6. `lane_chains.py::moved` / `Chains.saw`: the placement rule keyed on join and leave lines has to be fed
separately at three call sites (`TickRule.end`, `Recorder.step`, `replay`), each remembering to call
`saw(**moved(batch))` before `advance` or `placed`.**

This is the "fix repeated at each call site" shape AGENTS.md names. If one caller forgets, its rule diverges from the
other two: chains are listed on a different line from the one the reader expects. That surfaces as a `bad_shape`
refusal of a log the writer wrote, or as replay comparing on different lines. The reason given (the reader can't know
stage 2's outcome, so it keys on lines) is sound. The weakness is only the API.

*Proposed fix (unverified):* take the batch's records in the one per-tick entry each side already calls, for example
`Chains.tick(tick, records, status)` and then `advance` or `placed`, or a required `records=` keyword on `placed` and
on a writer-side `end_tick`, so forgetting it is a `TypeError`.

### NIT

**N-1. `log_header.py::Header.written` / `Header.forms` / `Forms`: two per-version tables in two modules.**
`intent_log.FORMS` maps a version to its header writer and tick schema. `Header.forms` hard-codes the record forms
(`0 if vocabulary == 0 else 1 if written < 3 else 2`, `written >= 3`), and `written` defaults to the literal `3`
rather than `INTENT_LOG.version`. Log v4 has to edit both, and if it brings a record v3 the hard-coded `2` makes the
writer's own `TickRule` refuse its records. Put the record forms in `FORMS`' rows, or derive them from
`INTENT_LOG.version` and `RECORD_VERSION`, and drop the default on `written` (step 7 brings a `Header(doc)` call site,
which would silently get v3).

**N-2. `npc_lanes.py::NpcLanes`: it is both the stored joined set (`Standing._npc`, whose `joined` field `Standing`
reassigns directly) and a throwaway calculator (`Standing.digests` builds a new one per call).** `NpcLanes.keys` has
no caller in `src/` or `tests/`. Keep one owner: let `Standing` own the joined map and pass it to a stateless
`npc_digests(producer, joined, store, receipts, present)`, and delete `keys`.

**N-3. `batch.py::apply_batch` mutates its `joined` argument in place and returns the same dict as
`Applied.joined`.** That is harmless today. Copying it, or documenting that it mutates, would keep "a function decides
or does" honest.

**N-4. `batch.py::lifecycle` and `edits_cells`** moved verbatim from `simulation.py`. They classify records for the
tick digest (member 5) and for the window's cell copy, not for applying a batch. `lifecycle` belongs beside
`tick_digest.outcome_row`. This is a mild sign that part of the split was made to get under the line count, not along
the batch responsibility.

**N-5. `intent_log.py::FORMS`:** every back-migration now takes a `written` argument that only v2's `to_v2` uses.
`to_v2` reads `hash_seed` back from the very line it is checking, so the one-form check on that member only proves the
value is a wire name or null. That is acceptable, but say so in `intent_log_v2`'s docstring.

**N-6. `host/environment.py::capture` adds `unidata_version` and says "NFC and identity keys rest on its tables", but
`log_header.BIT_ENTRIES` leaves it out.** `identity_key`'s `isprintable()` depends on those tables, so two Pythons with
different tables can accept and refuse the same `body_key`. If that can change a run, it is a bit entry; if not, the
comment overstates it. The Determinism lens should rule. A stale comment remains: `tests/_imports.py`'s
`_NAMES_HOST_ENVIRONMENT` header still says "and the hash seed".

**N-7. `lines.py::read_line` / `_join_fields`:** a join's non-null `bindings` is now read at every log version. A v2
log line with a table, which v2 refused `bad_shape`, now reads, and fails only later, at stage 2 in replay. Refusing
it at the reader by version keeps "each line at its own version's one form". This is mostly the Wire lens's call.

## Summary

The layering is clean: contracts kept, sizes met, no design document grew, and the extra files are justified. The
weak points are where per-NPC lane state lives and how its identity is carried:
- the joined set and tables sit beside the body store, so restore needs an unmarked stand-in that accepts inputs
  that can't step (A-2), and the host gets a mutator through `Simulation.lanes` (A-1);
- chain identity is the name alone, against the documented restart-at-entry rule (A-3);
- the WireName rule fires inside the window rather than at stage 1 (A-5);
- the producer's per-site values, which D-3's fold said lanes digest, are discarded and the owed work is untracked
  (A-4).

Counts: BLOCKER 0, SHOULD-FIX 6, NIT 7.
