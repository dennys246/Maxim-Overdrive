# Slice 2 build, delta round 2: Wire integrity

Reader: Wire integrity lens (`docs/code_review.md`). Diff: the fold commit b0d95db only (`git diff f576dac b0d95db`),
against delta 1's `delta1_wire.md`. I read every producer and consumer outside the hunks of each contract the fold
touches: `view.py`, `metrics.py`'s `Observer`, `server.py`'s log writers, `alley.py`, the Godot client's `main.gd` and
`net.gd`, the data files, the version constants and the committed fixtures. Plants and traces ran in an export of
b0d95db under `<scratchpad>` (method in `delta2_executor.md`). The slice suites: 558 passed.

**Counts: 0 BLOCKER, 0 SHOULD-FIX, 3 NIT.**

## Contracts the fold changes

| Contract | Producers, before → after | Consumers, before → after | What each consumer gets |
|---|---|---|---|
| `Sim.intake_c()` (state `room.intake_c`, `Observer.intake_max_c`) | `room.intake_c(plumes, ...)`, the point excess → `Sim._intake_c`, set once a tick in `_ventilate` from `room.draws` | `view.client_state` → `main.gd` "fan intake %.1f C"; `room.step`; `Observer` → `report`, the fixture test | One number for all three: the air the room is stepped with (the S1/DA1/DL3 gap closed; "one intake" plant red). With the fan off it is the air the fan *would* take (draws are computed either way); the room ignores it then and the HUD shows it, pinned by `test_with_the_fan_off...`'s precondition (plant red). Peak on the fixture 215.5 C, against the test's `> 150` |
| `room.draws` (call) → `Ignite(Q_c - drawn)` | capped at `Q_c` → at `Q_c · min(1, ṁ / ṁ_plume(z))` | `sim._ventilate`, `sim._apply` | `drawn ≤ share · Q_c ≤ Q_c`, and `_plume` and `_apply` use one formula for `Q_c`, so the Ignite power stays `≥ 0`. With the fan off `taken` is zeros, zipped strictly |
| `room.plume_flow_kg_s`, `room.flame_height_m` (new) | `room.py` | `room._share`, tests | No other caller |
| `room.intake_c` (function) | unchanged | `Sim.intake_c` → **none on the shipped path**; only `test_slice2_room.py` | WX1 |
| Session log, `slice2-log-4` / `slice2-rules-4` | `metrics.log_meta` unchanged | `read_log` gains `_spacing` (0.2 or 0.1 only) and a `ValueError`/`RecursionError` refusal; `serve --dx` gains the same `choices` | Every log the server can write has `dx_m` from `serve`'s choices, so `_spacing` refuses nothing it wrote. The fixture's `end` line changed in place (digest, tick 4300); its meta (data files) is byte-identical, so `room.yaml`'s comment edit reaches no log |
| Redactor's accepted shapes (`redact.py`, both slices) | key shapes → key shapes plus value checks | `python -m slice*_server redact`; the committed logs | Checked against each writer in `server.py`: intents are logged as the raw dicts that `parse` accepted at the wire, so re-parsing accepts them; `line` carries exactly `LINE ∪ {reply}` from `_send_line`, `source` from `voice.py` (`llm`, `canned`); `stats` is `Meter.report()`'s numbers; `crashed`, `end`, `client` as written; meta's keys are `log_meta`'s six. The six slice 1 logs and the slice 2 fixture re-redact byte for byte |
| `tests/test_playtest_logs.py` (gate) | key scan → allowlist of every string outside the top-level `meta` | gate | `WORDS` restates `NPC_STATES`, `SOURCES`, the intent types and the client words; a word added in code fails the scan closed. WX3 for meta |
| Wire version, data versions, client | unchanged | `net.gd::VERSION` `slice2-1`, all four data files `slice2-1`, `main.gd`'s room keys | No wire shape changed: `client_state`'s room keys are the same six; `test_the_hud_reads_exactly_the_room_keys_the_server_sends` passes |
| Old fixtures | unchanged | `OLD_FIXTURES` (`slice-log-2`, `slice2-log-1` to `-3`) | Each still refused by version (tests green) |
| Backlog B62, B63 `lands_with` | edited | generated `standards_backlog.md` | Regenerated in the same commit |

## Findings

### WX1 NIT: `spikes/slice2/slice2_server/alley.py::INTAKE_M`'s comment now says the wrong thing, and `room.intake_c` has no shipped caller

`alley.py` (outside the hunks): "What the fan draws is the plume's air at this point (``room.intake_c``)." Since the
fold the fan's air is `outdoor + Σ draws / (ṁ c_p)`, a mix of the plume's share and clean air, and `room.intake_c` is
reached only from `test_slice2_room.py` (`git grep` over `spikes/slice2`). The function's docstring ("The air at the
intake") and `room.py`'s "**The plume at the intake.**" section still read as if the fan were fed the point's
temperature. Failure scenario: the next session tunes `INTAKE_M` or the plume against `room.intake_c`, which is what
the comment points to, and the HUD and room don't move the way it expects (on the fixture the point peaks at 588.8 C, tick
992, when the fan's air is 215.5 C). Fix (unverified): point the comment at `room.draws` and `Sim.intake_c`, and either delete
`room.intake_c` with its test or say in its docstring that it is the point's air, not the fan's.

### WX2 NIT: `spikes/slice2/slice2_server/__init__.py::RULES_VERSION`: rules 4 changed again without a word in its history

The fold changes the rules (the mass cap changes the cells' fire power and the room's input; the committed fixture's
`end` digest was rebuilt in place), but `RULES_VERSION` stays `slice2-rules-4` and its comment lists 4 as "the fan's draw debited from
the fire" without the plume's mass share. The pushed branch (`origin/phase1/slice2`, 23f0bd1) is at `slice2-rules-3`
and no slice 2 playtest log exists, so no recorded log is mis-explained: no defect today. But a local log recorded on
f576dac would replay MISMATCH and `_why_not` would not say the rules changed. Fix (unverified): add the mass share to
rule 4's line in the comment; bump only if a log was recorded on f576dac.

### WX3 NIT: `tests/test_playtest_logs.py::_strings` skips the meta record whole, while the redactor holds meta's keys

The scan exempts every string under the top-level `meta` (its data files are authored). The redactor refuses a meta
key outside `META`, but the gate scan does not: `_unredacted('{"meta": {"note": "hello there"}}')` returns `[]`.
Failure scenario: a later server version logs something about the player in meta (a name, a chosen handle), the redactor is
edited to allow the key and copy it, and a committed log passes the gate; the hash test only proves the file is the one
committed. Fix (unverified): in the scan, require meta's keys to be `log`, `rules`, `dx_m`, `tick_s`, `engine`,
`data`, and exempt only `meta.data` (and `meta.engine`'s numbers), so meta's own strings (`log`, `rules`) are held to
the version vocabulary.

## Commit message as claims (my lens)

- "one intake ... the room, the HUD and the metrics read one value; the books test pins intake_c() to the draw":
  verified (the `twointakes` plant is red at "one intake").
- "the redactor checks values in both slices": verified against every writer in `server.py`; four of the checks are
  untested (Executor DX1).
- "The six committed logs re-redact byte for byte": reproduced (`cmp`), and the slice 2 fixture too.
- "replay refuses a grid spacing the slice doesn't run ... serve's --dx takes only those spacings": verified; the
  producer (`serve`) and the reader (`_spacing`) share `SPACINGS_M`.
- "the rack trips 414 s after the dumpster is lit (tick 4236)": reproduced on the fixture.
- "Wire N3: slice 2's README title": verified.

## Fold status of delta 1's Wire findings (read from the tree at b0d95db)

| Finding | Status | Evidence |
|---|---|---|
| S1 SHOULD-FIX, reported intake not the room's | fixed | `Sim._intake_c` is the one value; `view`, `Observer`, `room.step` read it; plant red |
| N1 NIT, the log never blocks a ray | fixed (the finding's alternative) | `FIXTURE`'s comment says line of sight isn't reached and names the tests that hold it |
| N2 NIT, `zip(strict=False)` | fixed | zeros with the fan off, `strict=True` |
| N3 NIT, README title | fixed | "# Slice 2: the dumpster fire, a stall and a mind (throwaway)", pointing at `docs/plans/slice2.md` |
