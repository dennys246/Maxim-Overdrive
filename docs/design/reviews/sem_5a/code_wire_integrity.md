# SEM 5a half, code round: Wire integrity

Reviewed `origin/main...HEAD` (6e48771..f3c0090) on `phase1/sem-5a`, commit messages included. I traced every reader and
writer of the contracts the diff touches across src, scripts, tests, client/ and docs. Experiments ran on an exported
copy (`<scratchpad>/review_wire/tree`, with `PYTHONPATH` pointing at the copy). The five touched test modules pass
there (2716 passed). Shipped worlds build no rows, so no shipped path writes a non-null lane today, and the v1 golden
carries null lanes. The defects below are in the lane comparison's contract: the replay consumer gets less than the
contract promises. Three can be shown on a test-only probe row. **Counts: 0 BLOCKER, 3 SHOULD-FIX, 5 NIT.**

## Contract table

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after | Owner |
|---|---|---|---|---|
| `TickReport.lanes` (new, default `()`) | — → `Simulation.step`: `_run` at step 4 (after the per-tick laws, before physics); a quiet tick at rest | — → `Recorder.step` (`Chains.advance`), `replay` (`_Lanes.compare`), tests. The other readers (`tests/_sim.py`, `test_checkpoint.py`, scripts) ignore it | `()` for every shipped world; `(name, sha256)` in name order with rows | sem_stimuli §5 |
| `Simulation(..., rows=)` on `__init__`, `restore`, `from_scene`, `from_documents` | — → keyword, default `()`; `check_rows` runs before `adopt()` | Only `tests/_log.start` passes rows. `scripts/golden_run.py`, `client_fixtures.py`, `wire_fixtures.py` and the host server pass none. `Checkpoint` doesn't carry rows (W8) | No change unless rows are passed | sem_stimuli §5 |
| `Simulation.lanes` (`LaneKey`s) | new | `intent_log.sem_of` → `header_of`, `replay` | keys, by name | sem_stimuli §5 |
| Header `sem.vocabulary` → `sem.binding_vocabulary` | `header_of` wrote `EMPTY_SEM` → `sem_of` | `Header.read` (v1 refuses `vocabulary`), `from_v0` renames it, `test_formats`, `schemas.txt` | Always null, before and after | boundaries §6.3 |
| Header `sem.lanes`: `Digest` → `ListOf(LANE, 1024)` | null → keys or null | `Header.lanes`, `TickRule`→`Chains`, `Recorder`, `replay._Lanes`, the v1 fixtures | One canonical form is promised; the reader accepts others (W2) | boundaries §6.3 (slot); key sem_stimuli §5 |
| Tick line `lanes`, `lane_chains` | `tick_line` 5 members → 7 | `read_log`/`_close`/`_lane_line`/`Chains.placed`, `replay`, `tick_line_bytes` (writer budget), fixtures `v1/intent_log_tick.json`, `lane_chains.json` | null on every v0 line after migration | sim_core §14 |
| `INTENT_LOG` v0 → v1, `migrations={0: from_v0}`; `TICK_V0`, `to_v0` | — | `read_log` (each line checked in its own version's form), `test_formats`, `schemas.txt` | A v0 log reads. Its **world is refused** (`registry`), because the reserved fields moved the registry digest; the test and commits name this | sim_core §14 |
| `Replay.lane_difference`, `Replay.lanes`; `exact` and `sem` re-meant | `sem` was compared with `EMPTY_SEM`; now with the replaying world's slots, plus `lanes.<name>` | tests only (no production caller of `replay`/`Recorder` yet) | `exact` is supposed to include lane chains (W1, W3) | sem_stimuli §5 |
| `TickRule.close(records, ending, lanes)` | was `(records, status, digest, raised)` | recorder `_end`, reader `_close`, `test_intent_log` | All callers updated | sim_core §14 |
| `fields.FIELDS` + `contact_exchange`, `radiant_emitters` (`reserved=True`, container not `cells`) | — | `cell_fields()` (excluded), `writers.py`/`physics.py` (no writers), `Simulation.identity["registry"]` (**digest moves**), `fields.md` (regenerated), `check_rows` (known names) | Grid and frames unchanged; the world part's registry changed | sim_core §6, sem_stimuli §7.1 |
| `SimConfig.tick_seconds` (property) | new | `Physics.run_tick` only; not part of `asdict`, so the identity is unchanged | — | sim_core |
| `Cadence.PER_TICK` runs (`_RUN`), `Physics.run_tick`, `Simulation._ticking` | refused → runs at step 3; with a per-tick law no tick is quiet | Header `laws[].cadence` can now say `per_tick`; `test_ownership` shipped-path test (shipped tuple has none) | No change in shipped play | sem_stimuli §4.1 |
| import-linter `skip-layer`, `membrane-reads-frames` (`as_packages=false`, `**` sources, `stimuli` forbidden) | — | `test_tooling_config` equality tests over `_core_modules()` | Stricter | boundaries §2.2, §4.4 |
| `host-reaches-no-maxim` | unchanged | The new `intent_log_v0` and `lane_chains` aren't listed (W7) | Covered indirectly | boundaries §6.2 |
| Gate rows and the host allowlist (`hashlib.sha256`) | — → rows for `from_v0`, `to_v0`, `Chains*`, `LaneLine`, `tick_line_bytes`; `sem_of` and `Header.lanes` exempt | `lint_gates`, `test_input_allowlist` | — | gate registry, `tests/_imports.py` |
| `schemas.txt`, `v1/` fixtures, `replay/v1/alley.log` | regenerated / new | `test_formats`, `test_intent_log`, `test_replay` | The snapshot's `old={}` hides the migration (W4) | — |

## Findings

### W1 SHOULD-FIX: `src/simcore/host/replay.py::_Lanes.compare`: a lane with an unchanged key whose chain differs goes unseen, and the replay says `exact`

**Claim.** When any lane's key differs between the log and the replaying world, `_same` is False, so the per-tick
combined hash is never compared. Lanes whose keys still match are then compared only on `lane_chains` lines: the first
published line, then one 100 or more ticks later. A difference after the last such line in a segment is never
detected, and `Replay.exact` stays True.

**Failure scenario.** Record a 50-tick log with rows `a` and `b`. Replay it with `b` at `derivation_version=1` (a
changed key, reported) and `a` nudged by one quantum from tick 5. Result: `lane_difference=None, lanes=(),
sem=('lanes.b',), exact=True`. A divergence in an unchanged-key lane is called exact, which contradicts three claims:

- O191 item 3: "an equal key with differing chains makes the replay inexact, naming the lane and tick";
- sem_stimuli §5: "differing chains under an equal key make the replay inexact";
- commit ae196b2: "holds `exact` to no lane difference".

Once `phase1/agents` lands, a bound lane in this state is neither refused nor reported. The same hole opens on any
segment that ends, crashes included, between interval lines.

**Evidence.** `<scratchpad>/review_wire/exp/e1_kept.py`, case 2. Fix, unverified: either report the lane comparison as
incomplete (`exact` False, or a "lanes uncompared from tick N" field) whenever `_same` is False, or state the hole in
§5 and the gap ledger with its trigger.

### W2 SHOULD-FIX: `src/simcore/host/intent_log.py::LANE`/`Header.lanes` and `lane_chains.py::Chains`: the reader accepts lane lists the writer never produces, and one form silently switches off the per-tick check

**Claim.** sim_core §14 and `Simulation` put lanes in header order "(by name)", each named once. The reader enforces
neither. A header listing `b, a` reads, as do duplicate names and `lanes: []` (a second encoding of "no lanes"
alongside null). On replay, `_keys()` builds a dict, so the reordered keys compare equal: `changed` is empty and `sem`
reports nothing. But `recorded.lanes != ours.lanes`, so `_same` is False and the combined hash is never compared.

**Failure scenario.** Take a recorded log, reverse its header's lanes, and rewrite `lane_chains` and `lanes` to match
(the result is c14n-valid and `placed` accepts it). Replay it on a world where `a` is nudged from tick 2: `Replay(sem=(),
lane_difference=None, exact=True)`. Nothing is reported, and the difference is detected only if a later interval line
exists. A log is input "held by others" (O123), so the reader must refuse non-canonical lane lists rather than let them
change what replay checks. Duplicates collapse the same way in `Chains.__init__` (`dict.fromkeys`) while `names` keeps
both.

**Evidence.** `e1_kept.py`, cases 3, 3b and 4: the reader accepted `('b', 'a')` and `[]`. Fix: refuse unsorted or
repeated lane names and `[]` (`bad_shape`) in `Header.read`, with gate tests.

### W3 SHOULD-FIX: `src/simcore/host/replay.py::_Lanes._differs`: only the first lanes found differing are named, so O191's refuse-when-bound rule can't be applied

**Claim.** `self.named = self.named or names` keeps the first non-empty set and never adds to it. A lane that starts
differing later is never named. The `Replay` docstring says `lanes` are "the lanes named as differing there or later".

**Failure scenario.** Rows `a` and `b` are recorded over 210 ticks. `a` drifts from tick 3 and `b` from tick 150.
Result: `lane_difference=3, lanes=('a',)`. The difference in `b` at the tick-101 interval line is never named either.
Under O191 item 3, the agent line refuses when a bound lane differs. With `a` unbound and `b` bound, the consumer sees
only `a` and reports where it should refuse.

sem_stimuli §5 itself says "the lane whose `lane_chains` first differ", so this is the contract, not just the code. It
can't serve the rule it exists for. Chains are cumulative, so the union over every interval line costs nothing extra.

**Evidence.** `e1_kept.py`, case 1. Trigger if deferred: `phase1/agents` (the refuse side), recorded as a deferral.

### W4 NIT: `tests/test_formats.py` (the `schemas.txt` renderer): `old=` lists refusals only, so the first migration is shown as `old={}`

`intent log v1 held_by_others=True content=False old={}`, while `INTENT_LOG.migrations == {0: from_v0}`. The committed
snapshot of what each format does with old versions is now wrong for the one format that migrates. Render the
migrations too.

### W5 NIT: `src/simcore/host/intent_log.py::MAX_LANES` and `recorder.py::Recorder.__init__`: the header line's size is unbounded on the writer's side

The comment "each well under 1 KiB" is false at the schema's own bound: 64 producers come to about 2.5 KiB an entry,
so 1024 lanes are about 2.6 MiB, over `MAX_LINE_BYTES`. `Recorder` checks record lines and reserves room for tick
lines, but writes the header with no size check. The reader decodes with `max_bytes`, so a writer could log a header
its own reader refuses. This can't happen with today's 3 laws. Check the header line's size in `Recorder`, or derive
`MAX_LANES` from the line budget.

### W6 NIT: commit ae196b2's message and `intent_log.py::VOCABULARY`'s comment are wrong about origins

ae196b2 says the v0 golden is refused "because the reserved per_tick fields moved the registry digest (d879992)".
`contact_exchange` and `radiant_emitters` were added in ae196b2 itself (`git log -S contact_exchange`); d879992
touches no registry. They are sem_stimuli §7.1's seams (O177), not per-tick fields. d879992's "goldens are untouched"
is true for that commit. Separately, `VOCABULARY = 0  # the record kinds log v0 carries` is now v1's too. Commit
messages can't be amended without a force-push, so the correction belongs in the hand-off note.

### W7 NIT: `pyproject.toml` `host-reaches-no-maxim`: the new log modules aren't listed, though its comment says each is

`simcore.host.intent_log_v0` and `simcore.host.lane_chains` are covered only because `intent_log`, `recorder` and
`replay` import them. That is the "covered by accident" the comment (delta round BF D1) rules out. Add both.

### W8 NIT: `src/simcore/core/simulation.py::Simulation.restore(rows=)`: rows aren't part of the checkpoint

A host that restores without passing the same rows silently drops every lane from the next segment's header. Nothing
refuses or reports it at restore time, and the gap is only seen as `lanes.<name>` one-sided in a later replay. There is
no caller yet. When `phase1/agents` supplies site sets, tie rows to the checkpoint or refuse a restore whose rows
differ from the run's.

## Checked and fine

- `step_tick` raises `TickRaised` for both unpublished and rolled-back ticks, so neither the recorder nor replay
  advances chains on them, and `placed` uses the same due-schedule as the writer.
- `Header.document()` always writes version 1, so replay's `Header.read` never re-migrates a v0 log.
- `Replay(...)` is built with positional fields in declaration order.
- `TickRule.close` has no stale caller.
- `TickReport`'s new field defaults to `()`, and nothing outside the diff constructs it.
- `cell_fields()` excludes the reserved fields, and grid, frames, snapshot and client fixtures are unchanged.
- The only committed artifacts carrying the old registry digest are the v0 fixtures, which are deliberately kept.
- `tick_seconds` stays out of `SimConfig`'s `asdict`.
- `check_rows` runs before `adopt()`.
- The client and protocol read none of these contracts (grep of client/ and `simcore.protocol`).
