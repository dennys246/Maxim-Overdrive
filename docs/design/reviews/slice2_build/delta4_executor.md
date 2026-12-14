# Slice 2 build, delta round 4: Executor

Reader: Executor lens (`docs/code_review.md`). Diff: the fold commit 6a66ca5 only (`git diff ea40925 6a66ca5`),
against delta 3's `delta3_executor.md`.

Method: `MAXIM_OVERDRIVE_ALL_TIERS=1 .venv/bin/pytest spikes/slice spikes/slice2 tests/test_playtest_logs.py -q` in
the worktree: **670 passed** in 53 s (the fixture replay ran: 12.9 s). Plants: an export of 6a66ca5 (`git archive`)
under `<scratchpad>`, each plant one exact string replacement in a fresh slim copy (`pyproject.toml`, `src`, `data`,
both slices, `tests/test_playtest_logs.py`), run with the worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1`,
`-p no:cacheprovider`, a subprocess timeout, and `-x`; the plants that could let a huge tick reach a replay (the tick
bound) ran against the redact tests alone with a 120 s limit. Unplanted copies passed (slice 2: 357, slice 1 plus the
log scan: 313). Nothing in the worktree was edited except this file and `delta4_wire.md`.

**Counts: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT.**

## The commit's claims, reproduced

| Claim | Result |
|---|---|
| the 15 reformatted files are reverted to b0d95db's bytes | reproduced: `git diff --stat b0d95db 6a66ca5 -- spikes/physics spikes/specgen` is empty, and so is the diff against `origin/main` |
| the six committed playtest logs re-redact byte for byte | reproduced through slice 1's `redact_log` on the export: all six identical (changed counts 6, 0, 8, 6, 37, 46) |
| the fixture replays as committed | reproduced: `session_slice2-log-4.jsonl` is untouched by the diff and `test_the_committed_session_log_still_replays` passes |
| DY1's eight checks each have a reader-only case | reproduced for every one I planted: stats values, engine values (`tick_us: "SECRET"`, `0`), `tick_s`, `data`, `why_canned`, digest length, tick bound, end tick bound; the two tick-bound plants are red in 2 s against the redact tests alone, no hang |
| new checks (stats ticks ≥ 1, overruns whole, engine ≥ 1, version moved into the reader, `config.parse` in the reader, null client, order: backwards tick, second intents, record after end) each red | reproduced, in slice 2; version, second intents, after-end and the tick bound in slice 1 too |
| substeps bounded at 64 | reproduced: 64 and 64.0 accepted, 65 refused; removing the bound or raising it to 10¹⁶ is red |
| WY1: the wire's re-raise | removing it is red in slice 2 |
| DY3: the parser's bounded echo | reproduced for the keys: `shown(sorted(raw))` removed is red. `shown(raw.get('type'))` removed stays green, and can't fail: `parse` calls `_keys` only after matching the type to one of four words, so that echo is never long |
| WY4: the scan by place | flat allowlist plant and an extra meta key plant both red |
| the room fold (DS1) | replacing `taken` with the raw flow is red; see DZ2 and DZ3 for what the new code does elsewhere |

Hostile data: 1,431 single-leaf mutations of the logged data in slice 2 and 1,249 in slice 1 (each leaf set to None,
a string, a list, a dict, ±1e308, 10³⁰, 2⁶³, True, 0, −1, 1.5, or deleted) through `logbook._check_meta`: every one
either passed or was a `LogRefused`; nothing else escaped.

## New findings

### DZ1 SHOULD-FIX: `spikes/slice2/slice2_server/logbook.py::_Order.see` (and slice 1's copy): the end is forgotten after the client's leaving, so anything may follow it

`see` ends with `self.ended = "end" in record or "crashed" in record`, which sets `ended` back to `False` on the
first record after the end that the check lets through, the client's leaving. Run on the export through
`logbook.read`:

| Records after the meta | Result |
|---|---|
| end(5), left(5), `{"tick": 9, "intents": []}` | accepted |
| end(5), left(5), end(9, another digest) | accepted |
| crashed(5), left(5), crashed(7) | accepted |
| end(5), joined(5) | refused (the only after-end case the tests reach) |

`metrics._parts` takes the last `end` and every intents record, so the first log replays as a 9-tick session against
the second digest, which is the case NIT3's docstring says the order check exists to stop ("a log out of order would
replay as some other session without saying so"). Every server log with an authed client ends end, left, so this is
the shape every real log has: one appended line after it is enough. The redact case
`end, {"tick": 5, "intents": []}` and the planted `self.ended = False` go red only because the case puts the
intents directly after the end; nothing tests the path through the leaving.

Fix (verified): `self.ended = self.ended or "end" in record or "crashed" in record`. On the export, the three
accepted cases above are refused ("a record after the session's end"), and slice 2's whole suite passes with it (357
passed, the fixture replay included, which also covers the stop test's real end-then-left log). Add the case
end, left, intents to both slices' refusal list (unverified as a test). Residual, NIT: end, left, left is still
accepted; `_drop` clears the client, so the server writes one leaving at most.

### DZ2 NIT: `spikes/slice2/slice2_server/room.py::_share`: an intake at or below the fuel's top now draws a jumpy, non-monotone share

`taken` reads `plume_flow_kg_s(fire, at.z_m)` at the intake itself. At or below the fuel's top `above_base <= 0`, so
it falls through to `_entrained(fire, above_base)`, which is positive whenever the virtual origin lies below the
intake (a small fire over a wide fuel has `z0 < 0`), while `plume_excess_k` there is `MAX_EXCESS_K` within the fire's
radius. Run on the export, a 10 kW convective fire on a 0.6 m disc whose top is at 1.0 m (`z0 = −0.37 m`), fan flow
0.5 kg/s:

| Intake z (m) | 0.5 | 0.9 | 0.99 | 1.0 | 1.001 | 1.05 |
|---|---|---|---|---|---|---|
| draw at 6a66ca5 (W) | 0 | 6,817 | 8,805 | 9,050 | **268** | 10,000 |
| draw at ea40925 (W) | 10,000 | 10,000 | 10,000 | 10,000 | 10,000 | 10,000 |

A 288 kW fire draws 0 below its top and 153 W a millimetre above it. Either way a fire whose fuel is above the intake
gives up heat by a rule nothing states, and the draw jumps by a factor of 34 across the fuel's top. Not reachable
with the shipped data: every fuel's top is at 1.0 m and the intake at 2.6 m (`alley.INTAKE_M`). It is reachable by
any scene or fuel change that puts burning fuel at or above the intake within its radius. Fix (unverified): define
`taken` as zero at or below the fuel's top (no plume there yet) and test the edge, or state the region in the
docstring's "gamey" list. The Physics lens should weigh which.

### DZ3 NIT: `spikes/slice2/slice2_server/room.py::_share`: the `whole <= 0.0` branch is untested

Planting `return 1.0` → `return 7.0` leaves slice 2's whole suite green (357 passed). The branch decides a fire's
whole convective heat goes to the fan whenever the plume carries no mass at the tip, and nothing pins it. Fix
(unverified): a case that reaches it, or remove it if it can't be reached with a positive `convective_w`.

## Planted faults

| Mechanism | Plant | Result |
|---|---|---|
| `_Order`: after-end check, backwards tick, second intents, `ended` never set | each removed | red (slice 2; slice 1: second intents, `ended`) |
| `_Order`: `ended` sticky (DZ1's fix) | applied | green, 357 passed |
| `_is_stats`: ticks ≥ 1, overruns whole | loosened | red |
| `_is_meta`: engine ≥ 1 | to ≥ 0 | red |
| `_check_meta`: version, `config.parse` | removed | red (version in both slices) |
| `check`: null client | old rule back | red |
| `_tick` bound, `_is_end` tick bound | removed | red in 2 s, reader-only, both slices |
| `config.parse_body`: substeps bound | removed, or 10¹⁶ | red |
| `wire.decode` re-raise | removed | red |
| `intents._keys` `shown(sorted(raw))` / `shown(type)` | removed | red / green (the type is a known word there) |
| `test_playtest_logs`: flat keys, extra meta key | loosened | red |
| `room._share`: `taken` as the raw flow / `whole <= 0` value | changed | red / **green** (DZ3) |

## Fold status, delta 3 Executor (reviewer's, read from the tree at 6a66ca5)

| Finding | Status | Evidence |
|---|---|---|
| DY1 six value checks untested, tick bound hangs | fixed | the eight reader-only cases are in both slices' refusal lists; each plant red; the tick-bound plants red in 2 s without a replay |
| DY2 15 files reformatted outside the slice | fixed | reverted; empty diff against b0d95db and `origin/main`; the commit leads with the correction |
| DY3 `shown()` echo untested | fixed | the keys' echo is tested and its plant red; the type's echo can only be one of the four intent names, so it needs no case |
| DY4 "at the dumpster's peak" | fixed | the commit's corrections give 0.327 at the fixture's 411.6 kW peak |
