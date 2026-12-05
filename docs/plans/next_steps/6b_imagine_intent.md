# Step 6b: `imagine` as an intent kind (`phase1/imagine-intent`)

Step 6 is step 5a's PR 4b, cut into 6a, 6b and 6c (O113). You are 6b, and you may run beside 6a (the digest and a
loaded state). Step 6c (the intent log) starts when you, 6a, fire's 6.0a and the content-identity review have merged
(O118). Follow
[`rules.md`](rules.md).

**Your one job:** an imagined object enters the world as a record through `Simulation.step`, like every other
input, so the write window has no owner outside the step.

## Scope

1. **`imagine` as an intent kind** (`sim_core.md` §13; `boundaries.md` §6.1–§6.2):
   - an `Imagine` action whose stage 1 parses the typed spec without the world (split today's
     `imagination._read`), with names bounded and validated there;
   - stage 2 in the applier, which produces `Topology` requests. `imagination.place` remains the one validator
     (CLAUDE.md: imagined objects enter only through it), now called as stage 2. The stage-1 parser is a new
     trust-boundary gate with its row in `scripts/lint_gates.py`;
   - `kind_rank` 30 (`boundaries.md` §6.2) in `intents.py`;
   - removal of the `TEMPORARY(phase1/sim-clock)` marker in `src/simcore/core/imagination.py`, and its bullet under
     Phase 1 in `docs/roadmap.md`.
2. **The per-record batch boundary** (`sim_core.md` §5.1; checklist "Deferred from PR 2's review"): a record's
   stage 2 and its loads are one `Topology` batch. Test: one record whose stage 2 and load both edit cells bumps
   `topology_version` once.
3. **The refused-`place` counter item** (checklist, PR 4a deferrals): a `place` refused inside its own window no
   longer moves the next physics tick's work counters. Test it.
4. **The callers, and the validator the spec generator reads.** The `place(` calls in `tests/` (about 29 at the
   audit) move to records through `step`. The four in `spikes/specgen/` (`protocol.py::place_verdict`, `score.py`,
   `burn.py`, `m5_golden_recorder.py`) use `place` as a validator on a fresh grid, and stage 1b's scorer
   re-derives its verdicts through `place_verdict`. So `imagination` keeps a write-free validation path whose
   verdicts (accepted or `SpecRejected` with its code, and the mass) are identical to today's on every spec in stage
   1's and stage 1b's committed corpora, held by a test. It and stage 2 share one validation function, so there is
   one validator, not two held equal. `protocol.py::place_verdict` and `score.py` move to it, keeping
   `place_verdict(spec)`'s signature, which the frozen `spikes/specgen1b/check.py` calls. `burn.py` and
   `m5_golden_recorder.py` place into a world they then step, so they move to records through `step`, not to the
   validator. Editing `spikes/specgen/` also moves stage 1b's recorded `spike_tree.stage1`. Stage 1b's frozen run is
   scored from its recorded commit (`spikes/specgen1b/provenance.py` refuses a moved `src_tree`), so before your
   first push that touches `src/`, tell the stage 1b session and the owner. Each slice replay still MATCHES; if one
   breaks, stop and ask, because the slice's golden changes only on a recorded change
   (`tests/test_metrics.py::FIXTURE`'s comment).
5. **The contract edits, in place:**
   - fold `boundaries.md` §6.1's separate `imagine` record kind into `intent` (its `record.kinds` contract line, and
     `docs/design/contracts.md`'s registration and its restates-at note, if they change);
   - CLAUDE.md's "and imagined objects through `place`, until step 5a makes `imagine` an intent kind" becomes the
     rule as built;
   - `boundaries.md` §6.4's writer row for `place`.

**Not yours:** the log and its fixtures (6c, which logs `imagine` with its typed spec); a wire message for `imagine`
(none in protocol v0, T16); `region_id` and `simulation.py`'s marker (6a); the content-identity items
(`ip_and_licensing.md` §6, a spec store keyed by `SpecId`), which the content-identity review assigns (O118). You
overlap 6a in `simulation.py`, `topology.py`, `fields.py`, the roadmap's Phase 1 bullets and the checklist's "Step
5a": whichever merges second merges `main` and adapts.

## Files you may touch

`src/simcore/core/` (`imagination.py`, `applier.py`, `intents.py`, `physics.py`, `topology.py`, `simulation.py`),
`fields.py`, `docs/generated/fields.md`, `src/simcore/adapters/sem/bridge.py` only if a caller moves,
`scripts/lint_gates.py`, `docs/design/contracts.md`, `tests/`,
`spikes/specgen/` and `spikes/slice/` (caller moves only), `CLAUDE.md` (the one sentence), `docs/design/boundaries.md` §6.1, §6.4 (in place),
`docs/plans/checklists.md` ("Step 5a", the items you close, as state), `docs/roadmap.md` (the band-aid bullet and
step 6b's row), and `docs/design/reviews/imagine_intent/`.

## Review

Executor, Architecture, Wire integrity and Trust boundary (imagined geometry is untrusted input). One round, one
delta, then stop ([`rules.md`](rules.md)).

## Reserved ids

O121 and O122, lesson number 53, B54 and B55 (O116).

## Exit test

```bash
set -e
! grep -q 'TEMPORARY(phase1/sim-clock)' src/simcore/core/imagination.py || exit 1   # `set -e` ignores a bare `!`
! grep -q 'contract: record.kinds:.* imagine ' docs/design/boundaries.md || exit 1
! grep -rqE '(^|[^_a-z])place\(' tests/ || exit 1   # tests reach imagine through step, or the shared validator
.venv/bin/pytest -q tests/test_imagination.py tests/test_simulation.py tests/test_ownership.py
.venv/bin/python scripts/lint_standards.py >/dev/null
```

Then `prepush: PASS <sha>` and all five CI jobs read. The slice's replays MATCH in the gate.
