# Step 6c: the intent log and replay (`phase1/intent-log`)

Step 6 is step 5a's PR 4b, cut into 6a, 6b and 6c (O113). You are 6c, the last. **Start only when 6a, 6b, fire's
6.0a and the content-identity review have all merged** (O113, O114, O118): the log's header names the material files
6.0a splits (the content-identity review adds no header slot), and the first replay golden digests ticks with
6a's digest and logs `imagine` as 6b made it. If any of them hasn't merged, stop and tell
the owner. Follow [`rules.md`](rules.md).

**Your one job:** the intent log, its header and a host-side writer and replay reader, so that a session's log plus
its scene and grid spacing reproduce the world bit for bit (CLAUDE.md, "Replays are first-class"), with the first
replay golden committed.

## First, a contract question for the owner

`boundaries.md` §6.3's header lists digests of things that don't exist yet: body archetypes, items, spawns, the
navigation constants, `latency_policy`, the log's root id and segment, and the rerun manifest. Before code, list
which entries v0 carries, which it reserves (a named slot with a version and no value) and which wait for a version
bump, and ask the owner to rule. A reserved slot avoids a header migration later; an entry left out costs a bump.
Record the ruling as one of your ids and write it into §6.3 in place.

## Scope

1. **The `intent_log` Format, version 0** (`sim_core.md` §14): one c14n-1 record per line after a header record,
   and one `tick_digest` line per tick carrying 6a's digest. Its reader refuses an unknown version or digest scheme.
   It gets a gate-registry row and golden fixtures for a record, a header and a digest line, under
   `tests/fixtures/formats/`.
2. **The record:** `LogRecord` gains `boundaries.md` §6.2's fields (`schema_version`, `observed_tick`,
   `issued_tick`, `target`, `invocation`). A non-null `invocation` is refused with a typed code, tested with a uuid
   string, an executor-style `invocation_id` and another value. That is checklist "Step 5b"'s `invocation` item, built
   here because the field arrives here: mark it done there. `kind_rank` gains host commands at 40. Vocabulary v0
   (`ignite`, `strike`, `douse`) and `imagine`.
3. **The header** (`boundaries.md` §6.3, as the owner rules above): `SimConfig`, the law tuple with each law's version
   and cadence (a log recorded under the reversed tuple is refused: checklist §5), the digest scheme, each material
   data file from 6.0a by logical name, version and digest plus one digest over the sorted recipe set, and
   `sem_stimuli.md` §5's slots. The content-identity review adds no slot and no `imagine` field (O137,
   `ip_and_licensing.md` §6 item 4): spec ids and provenance are derived within a segment, and whatever your ruling
   uses to identify a restored state must cover every checkpoint member, so the store joins it later unchanged.
4. **Identities** (checklist, "Deferred from PR 1's review"): `(actor_id, seq)` unique across ticks, a receipt id on
   each outcome, and a validated `TickBatch` built by the log reader.
5. **The writer and replay reader in `simcore/host`** (`sim_core.md` §2: `Simulation` writes no log). The host logs
   each batch before `step` and each digest line from the `TickReport`. **A publication that raises** leaves its tick
   committed with no report (checklist, PR 4a deferrals): the log's rule for that tick is yours to state in §14, with
   a test that plants the raise. Reading and writing a log file is file input: the reader joins the file gates
   (`scripts/lint_inputs.py::INPUT_GATES`, the import contract's ignore list in `pyproject.toml`, and
   `scripts/lint_gates.py`) in this change, or the file IO lives in `adapters/loaders.py` and the host takes its API.
6. **Bar 4** (`sim_core.md` §11): replay with `maxim` blocked from import gives an equal digest on every tick, from
   construction and from a 6a checkpoint. Then commit **the first replay golden** (§12), naming each digest break in
   the commit.
7. **The refusal classes** (checklist §14; O118): the whole class table (each code's stage, reply and logging class)
   moves into `refusals.py` beside the codes, with a generated artifact under `docs/generated/` checked byte for byte,
   as `fields.py` and `docs/generated/fields.md` are. Every code produced today gets its class, the 13 without one
   included. `tile_and_client.md` §3.4's table is replaced by a link to the artifact. The contracts registry has no
   form for a code-primary owner yet (the field registry, the precedent, isn't in `docs/design/contracts.md`), so
   settle how `refusal.codes` is registered with `scripts/lint_contracts.py`, and say so in the review.
8. **The checklist's remaining PR 4b items**, as state.

**Not yours:** the SEM 5a half, as checklist "Step 5a" lists it, apart from the header slots (O113 gives it its own
step after you and before 5b's code); the save's file format (step 9). Your reviewers set the statuses of the SEM fold
rows that are header slots you build (DP3-N3, DP-F-S3).

## Files you may touch

`src/simcore/core/` (`intents.py`, `refusals.py`, `simulation.py`, `applier.py`), `src/simcore/host/` (a new log
module), `src/simcore/adapters/loaders.py`, `scripts/lint_gates.py`, `scripts/lint_inputs.py`, `scripts/lint_contracts.py`, `pyproject.toml` (the
import contract's ignore list), `tests/`, `tests/fixtures/formats/`, `docs/generated/` (the refusal artifact),
`docs/design/contracts.md`, `docs/design/sim_core.md` §12 and §14,
`docs/design/boundaries.md` §6.2 and §6.3, `docs/design/tile_and_client.md` §3.4 (in place), `CLAUDE.md`'s replay
sentence and its Layout line for the new module (scoped to the world, `boundaries.md` §6.2), `docs/plans/checklists.md` ("Step 5a", and "Step 5b"'s
`invocation` item, as state),
`docs/roadmap.md` (step 6c's row and the 5a row), and `docs/design/reviews/intent_log/`.

## Review

Executor, Architecture, Wire integrity, Trust boundary (the log's reader is a gate), Determinism and replay, and
Bio-faithful integration (the SEM header slots). One round, one delta, then stop ([`rules.md`](rules.md)).

## Reserved ids

O123 and O124, lesson number 54, B56 and B57 (O116).

## Exit test

```bash
set -e
grep -rqiE '"intent.log"' src/simcore/            # the Format's name, however the declaration wraps
ls tests/fixtures/formats/v0/ | grep -qi 'log'     # the record, header and digest-line goldens
.venv/bin/pytest -q tests/test_intent_log.py tests/test_replay.py
.venv/bin/python scripts/lint_standards.py >/dev/null
```

`tests/test_replay.py` holds bar 4 with `maxim` blocked, and the committed golden's replay. Prove it can fail by
planting a one-quantum change in a law and naming the first differing tick. Then `prepush: PASS <sha>`, and all five
CI jobs read.
