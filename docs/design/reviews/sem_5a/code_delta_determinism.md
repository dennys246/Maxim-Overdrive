# SEM 5a code round, delta 2: Determinism and replay (fold cd165af..078f79a)

**Summary.** The fold closes both of my SHOULD-FIXes. Replay now chains over the log's lanes, and an added row no
longer hides a moved lane. A changed or dropped lane leaves an unchecked tail, which `exact` holds. The producers
closure now reaches the damage laws through Topology. Quiet ticks change no tick digest, and the v1 golden's tick
lines are byte-identical to the previous ones: only the header's registry digest moved. I found no new BLOCKER or
SHOULD-FIX. **New: BLOCKER 0, SHOULD-FIX 0, NIT 2.**

## Status of my original findings

| id | status | read from the tree |
|---|---|---|
| D1 (SHOULD-FIX) | **fixed** | `replay._Lanes` builds `Chains(kept)` over the log's lanes that kept their keys, filters our digests to them, and compares the combined hash every published tick when `kept == recorded.lanes`. Otherwise `unchecked_from` marks the tail after the last `lane_chains` line, and `Replay.exact` requires it to be `None`. I reran my original table on an export (`probe_d1.py`, record `probe` for 105 ticks). Probe nudged from 103 → False/103. Nudged from 103 plus `extra` → **False/103** (was True/None). Nudged from 50 plus `extra` → **False/50, (probe,)** (was 101). Nudged from 50 → False/50. With `b` dropped and `a` moved at 103: False, `lanes_unchecked_from=102`. `named` is now a set, so every differing lane is named. |
| D2 (SHOULD-FIX) | **fixed** | `fields.REQUESTS` declares destroy for both damage laws, `physics._declared` refuses any undeclared kind on both the cell and quiet paths, and `lanes._writes` treats a requesting law as upstream of every field Topology writes. `start(rows=(ProbeRow(),)).lanes` now keys `damage.loads`, `damage.thermal` and `heat` (pinned in `test_sem_lanes.py` and the format fixture). The over-approximation also adds `region_id` and `regions`, which destroy may not write. That is conservative: a key changes on more bumps, never fewer. |
| D3 (NIT) | **open (part)** | §5 now says "int64 counts of the row's quantum, ties to even", and lesson 74 is corrected. The `lanes.py` module docstring still says a row's bits "never depend on which library computed it below its quantum", and §5 still doesn't say the count is f64 `value / quantum` (not `value * (1/quantum)`). |
| D4 (NIT) | **deferred** (author's trigger: the first real row) | The int64 half is fixed: `_quanta` raises a coded `ValueError` past int64, tested at 1e303 and 9.3e18 quanta. Still open until the trigger: a lone-surrogate site key raises `UnicodeEncodeError` inside the window, and on a quiet tick a raise in `_lane_digests` is logged `unpublished`. The reason and trigger are acceptable. |
| D5 (NIT) | **fixed** | `intent_log._check_lanes` refuses (`bad_shape`, `sem.lanes`) a reordered, repeated or empty header lanes list; there is a parametrized test. `boundaries.md` §6.3 states the one form. |
| D6 (NIT) | **deferred** (author's trigger: the agent line, the first host that restores rows) | There is still no restore-with-rows test, and the first golden with non-null `lanes` isn't named for 5b. The trigger is acceptable, but the golden half has no named owner. Add it to checklist "Step 5b" next to the v2 golden line. |

## What I checked on the fold

- **Suite on an export of 078f79a:** `test_sem_lanes`, `test_replay`, `test_intent_log`, `test_simulation`,
  `test_fields`, `test_laws` and `test_determinism`. 424 passed.
- **Hash seed:** a recorded two-lane 105-tick log (with the new producers) has sha256 `abf74909…` under
  `PYTHONHASHSEED` unset, 0, 1 and 12345. `_TOPOLOGY_FIELDS` is a frozenset used only for set intersection, and
  `found` is sorted on output.
- **Quiet ticks (O195 item 3):** I ran `_logged_sim` (per-tick `test.tick`, no cell writes) for 12 ticks twice: once as
  shipped, and once with `REQUESTS` patched so every tick opens the cell window. All 12 tick digests are equal. Only
  `windows_opened` and `cells_copied` differ, and `Work` isn't a member of the tick digest (`_tick_digest` hashes grid
  and exposure members only). No shipped law is per-tick (loads per-record, heat and thermal per-substep), so shipped
  worlds can't move.
- **v1 golden:** `git diff` shows line 1 (the header) as the only changed line. Its `registry` digest moved
  (`contact_exchange` saved/digested), and its environment is unchanged. All 14 tick lines are byte-identical, which
  fits a fold that changes no shipped world's bits. Replayed on this Mac (arm64), the first difference is tick 3 and
  nothing else differs, which matches the known gap's new v1 sentence. I couldn't confirm that it was re-recorded in
  ubuntu:26.04, but the tick bits didn't change, so the claim is immaterial.
- **Chain schedule parity:** replay's `Chains(kept)` uses the same `_due` rule as the writer's. Published-tick sets
  agree until replay stops, so our `lane_chains` land on the log's ticks. An unpublished tail after the last
  `lane_chains` line doesn't set `unchecked_from`, because those ticks are already in `unchecked`.
- **Reader forms:** `FORMS[raw["version"]]` is reached only after `Header.read` has refused an unknown version. v1's
  `_TICK` is its own schema, and v0's stays `TICK_V0`.
- **Observation, not a finding:** when *every* log lane changed key, `kept` is empty. Nothing is comparable, and replay
  is exact with `sem=("lanes.probe",)` even when the probe moved. Dropping one of two lanes makes an unmoved replay
  inexact through the tail. Both follow O195/O191 as written (a changed lane is reported, not compared). I note the
  asymmetry for the agent line, where a changed lane that was bound is refused anyway.

## New findings

### N1 NIT: src/simcore/core/physics.py::Physics.run_tick with simulation.py::_ticking_cells — the same per-tick law runs as its writer on some ticks and as no writer on others

`_ticking_cells` looks only at *cell* fields and requests. A per-tick law whose declared writes are all non-cell fields
is stepped under `grid.reading(reads=...)`, which hands out no writer token, on every tick without physics or a
cell-editing record. On physics ticks and record ticks, `run_law` steps it under `as_writer(token)`. Today no shipped
per-tick law exists, and the test law writes nothing, so the paths agree (digests equal, above).

**Failure scenario.** Checklist "Step 5b" names contact as the first per-tick law. `contact_exchange` is a non-cell
table whose writer will be contact, and the fold makes it saved and digested. Contact then writes the exchange on ticks
5, 10, … and runs read-only on ticks 1–4. Either it raises on quiet ticks, or it is tempted to keep the exchange in
`LawState`, which no window rolls back. In the second case a rolled-back tick leaves a moved exchange, and a retry
diverges from a replay. The checklist line added by the fold ("one that writes no cell field leaves a quiet tick's
cell window unopened") points 5b toward exactly this path without saying that the law loses its token there.
**Proposal (unverified):** have the quiet path refuse a per-tick law with any declared write, or have the checklist
line say that a non-cell writer needs a non-cell window. Trigger: step 5b's first per-tick law.

### N2 NIT: src/simcore/core/stimuli/lanes.py (module docstring) — D3's overstatement survives the fold

It still says "so a row's bits never depend on which library computed it below its quantum". A value within an ulp of
a half-quantum boundary rounds either way across libraries. "Rarely" is the true word. This is listed separately only
because the fold notes call D3 folded.
