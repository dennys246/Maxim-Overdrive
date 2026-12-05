# Step 5a's PR 4b: what the tree still owes (audit at `ff80d15`, 2026-12-04)

The second planning session's read-only audit of `docs/plans/checklists.md`, "Step 5a", against the tree, made to
size step 6 before writing its brief. One independent reader produced it. The planning session then checked its
load-bearing claims: no `tick_digest` and no `sha256/raw-1` in `src/`, no `region_id` in `src/`, `fire_solid.md:36`
against `sim_core.md:282`, and `imagine` still in `boundaries.md:380`'s `record.kinds`. All four hold. No tests
were run. Line numbers are the checklist's unless a file is named. O113 and O114 rest on this audit.

## 1. Status of each Step 5a item

**Done (with evidence):**
- Step 4's three items: `test_cross_tier.py:194`, `:274`; `test_simulation.py:404`.
- §2: `World` cut down, caches eager (`physics.py:109`).
- §3: the k-tick closed form, douse and re-ignite (`test_exposure.py:48`, `:54`, `:62`, `:68`); frame 0 and tick 1
  (`test_simulation.py:115`, `:123`); `tick: int` (`test_frames.py:59`).
- §4: the whole-batch check and the publication cases (`test_simulation.py:217`, `:228`, `:237`).
- §5: views and handles (`test_laws.py:298`), the `prepare` rerun (`test_heat.py:260`), cadence and strike
  `topology_version` (`test_simulation.py:340`, `:353`), `bound_reads` (`test_laws.py:728`, `:761`).
- §5.1: the import contract, the undeclared writer, the applier's outcome scan (`test_ownership.py:687`),
  `Topology` as the only path (`:723`), strike as a `Load`, one resolver per input kind (`test_fields.py:35`),
  `integrity`'s writers (`fields.py:56`; no planted-law test found).
- §6: the registry and its byte-identical artifact (`test_fields.py:13`).
- §7: re-ignite at a new radius, the bounding-box overlap, sorted accumulation, cache against uncached, reduction
  freshness (no cache), the quiet tick, the `arange` expression.
- §8, §10 and bars 1, 2, 2b, 3 and 5 of §11. Bar 7 is recorded, not gated.
- §13: the bridge's port, the `Applier(` call sites (3 left), the floor marker, `boundaries.md` §6.4's rows.
- The PR 2 and PR 4a deferrals (`test_simulation.py:285`, `:300`).

**Open, PR 4b's:**
- Line 110, folding the `imagine` record into `intent`.
- §2: a loaded state's replay with the same `WorkCounters`; the log writer and replay reader in `host` (the host has
  no `Simulation` and no log).
- §3: save and restore mid-interval.
- §5: the header records the law tuple, and a log under the reversed tuple is refused.
- §6: a planted field in storage, snapshot and digest (`fields.py:8–9` defers those readers to PR 4b); the save's
  loader as a declared writer (`fields.py:18` has only construction).
- §7: re-ignite, checkpoint and replay with equal `rebuilds`.
- §9 entire: no `tick_digest` and no `sha256/raw-1` anywhere in `src/`.
- §11 bar 4 and §12's first replay golden.
- §13: the two `TEMPORARY(phase1/sim-clock)` markers (`simulation.py:98`, `imagination.py:159`; the checklist
  says three) and CLAUDE.md's `place` sentence.
- §14: the `intent_log` Format, reader, gate row and goldens; `kind_rank` 40 for host commands (`intents.py:156`
  has only 30); vocabulary v0 in logs; refusal classes (13 codes produced today have none, `refusals.py:6–7`).
- Lines 228–229: `(actor_id, seq)` across ticks, receipt ids, `TickBatch` (`simulation.py:216` checks one batch).
- Lines 231–234: the per-record batch boundary (`physics.py:115–128`).
- Line 236: `source_exposure` as digest member 3 and in the save.
- Lines 260–262: a refused `place` moving counters. Lines 263–265: the publication raise (a test exists,
  `test_simulation.py:452`, but no log covers the tick). Lines 266–269: a loaded state's tick and frame 0.

**Open, elsewhere:** `radiant_emitters` (5b); `contact_exchange` (the SEM stimulus laws); keyed-table rows
(6.0b, 6.1); CLAUDE.md's B43 citation (waits on those three); 6.0a (lines 208–209); P7 (B5); incremental rebuilds
and `rho_cp` (B5's triggers).

**Unassigned:** the SEM 5a half (lines 210–217: lanes, header slots, the `join`, `leave`, `agent_ready` and
`agent_failed` kinds, the per-tick slot, `body_points`; `_core_modules` at `test_tooling_config.py:315` is one level
deep, and `as_packages` is not found) and the toy-row digest plants (218–220).

**Unclear:** the SEM fold rows (113–115): a reviewer sets their statuses, and none is recorded.

## 2. The work, in chunks

| Chunk | What | Depends on | Size (estimate) |
|---|---|---|---|
| A | per-tick digest, six members, `source_exposure` third; seeded at construction and load; the bytes counter | nothing; member 4 needs a region id | ~250 src lines, ~12 tests |
| D | loaded state: a checkpoint seam, a stated tick and frame 0; removes `simulation.py`'s marker | A, for the digest-equality tests | ~150 lines, 6–8 tests |
| C | `imagine` as an intent kind; one `Topology` batch per record; `KIND_RANK`; removes `imagination.py`'s marker; ~29 test and 4 spike `place(` callers | nothing | ~300 src lines, ~15 tests |
| E | receipt ids, `TickBatch`, cross-tick `(actor_id, seq)` | inside B's reader | ~120 lines, ~8 tests |
| B | the log: widened `LogRecord`, `intent_log` v0, header, `tick_digest` line, host writer and reader, gate row, goldens, `kind_rank` 40, refusal classes, bar 4, first golden | A, E; G's header slots | ~900 lines, ~30 tests |
| F | publication raise: log the batch before `step`; the tick with no report needs a design call | inside B | ~40 lines, 2 tests |
| G | SEM 5a half: header slots, lane keys, record kinds, recursive `_core_modules`, `as_packages`, toy-row plants | B for the header half | ~400 lines, ~10 tests |

Total about 2,000 to 2,500 lines and 80 tests: not one session.

## 3. Where the documents disagree

- **6.0a against the first golden:** `fire_solid.md:36` lands 6.0a "before its log writer records the first golden";
  `sim_core.md:282–283` and the checklist (line 191) have 6.0a regenerate it. The owner ruled (O114).
- **The roadmap's 5a row** lists only the log, `imagine` and the loaded state.
- **The save is step 9,** yet 4b needs a save and restore (line 126), a checkpoint (175) and a loaded state (120, 185,
  266): the checkpoint short of the save format was undefined. O113 makes it in-memory.
- **`region_id`:** `sim_core.md` §1 and §7 say 5a builds it; it is absent (`grid.py:55` has `Region` with no id),
  and digest member 4 needs it.
- **Tile §3.4** would need 13 new refusal rows, but an existing design can't grow (O22).
- **`boundaries.md` §6.3's header** lists digests of things that don't exist yet (body archetypes, items, spawns,
  navigation, `latency_policy`, the root id and segment, the rerun manifest). Its v0 subset needs a ruling (6c's
  brief asks for it first).
