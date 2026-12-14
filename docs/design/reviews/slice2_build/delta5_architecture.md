# Slice 2 build, delta round 5: Architecture

Reader: Architecture. Diff: the staged fold over `6a66ca5` (`git diff --cached HEAD`, delta 4's answer), with folds 3
and 4 (`git diff b0d95db 6a66ca5 -- spikes`) skimmed at the architecture level, since delta rounds 2 to 4 ran without
an Architecture reader. Against CLAUDE.md, `docs/code_review.md`, the round-1 and delta-1 Architecture reports and
O135. Probes ran from the worktree's spike directories with the worktree's interpreter and
`PYTHONDONTWRITEBYTECODE=1`, writing only under the session scratchpad; nothing tracked was edited except this file.

O135 makes this the last round: BLOCKERs fold, anything smaller becomes a backlog row or a known gap with the trigger
proposed here.

Counts: 0 BLOCKER, 3 SHOULD-FIX, 4 NIT. Open from earlier rounds: 5 NITs (DN1, DN2, DN5's second half, round-1 N1
and N4).

## What the fold does well, at the architecture level

- Folds 3 and 4 extracted `logbook.py`, one strict reader the redactor and the replay share. That fixes the root of
  delta 2's "two readers at two strictnesses" rather than patching both, and it is the right shape.
- The staged fold's `_check_meta` builds a `Sim` from the log's data, so the world's own construction checks (the
  stall in open air, the action limits, no tunnelling) define what a log may ask for, instead of a third list of rules
  in the reader. This mirrors `src/simcore/host/replay.py` ("a log against the world its documents build"). Cost
  measured: a `Sim` builds in 6 to 7 ms at 0.2 m, so the redactor and replay pay nothing noticeable.
- `metrics.read_log` lost its `except (ValueError, KeyError, TypeError)` net. That is correct under the
  no-swallow rule now that the reader is the gate, and it is backed by the fuzzer's zero crashes.
- `config.MAX_SUBSTEPS` folded into `BOUNDS`: one mechanism for every number's span, not a special case per field.
- `SPACINGS_M` has one owner per package, and the server's stop at `MAX_TICK` is a fix with its caller on the shipped
  path (`Server.run`), so the server can't write a log its own reader refuses.
- `room._share`'s two early returns are domain rules (no heat released at or below the fuel; a plume with no mass
  takes nothing), not routed-around symptoms, and the docstring's formula now matches the code.

## SHOULD-FIX

### D5-SF1. The meta record still has two checkers, and the shared reader accepts a log replay refuses

Location: `spikes/*/…/logbook.py::_check_meta`, `spikes/*/…/metrics.py::_check_meta`.

The engine cadence (`meta.engine`) is checked only in `metrics._check_meta`, after `logbook.read`; `meta.tick_s` is
checked nowhere beyond "a finite number". `_check_meta` builds `Sim(cfg, dx_m=meta["dx_m"])` with the default
`tick_s`, so the world's own tick check (`Sim.__init__` refuses any `tick_s` other than the engine's) never sees the
log's value. The redactor's input contract is `logbook.read`, so it takes what replay then refuses: exactly the shape
delta 2 SF1 removed, one field over.

Measured (slice 1, the newest committed log with its first line edited, written under the scratchpad):
- `tick_us: 50000`, `tick_s: 7.0`: `logbook.read` takes all 2,243 records; `redact.redact_log` writes the copy
  (46 texts redacted); `metrics.read_log` refuses it ("recorded at engine cadence …").
- `tick_s: 7.0` alone: `logbook.read`, the redactor and `metrics.read_log` all accept it, and replay runs at 0.1 s
  while the log says 7 s.

Failure scenario: a log written by a server run at another cadence (a cadence change between sessions, as slice 1's
two rules versions were) is redacted, hashed into `SHA256SUMS` and committed as evidence, and only the step's replay
says it can't run. The log's own `tick_s` is a field nobody holds to the truth.

Proposed fix (partly verified): in `logbook._check_meta`, build `Sim(cfg, dx_m=meta["dx_m"], tick_s=meta["tick_s"])`
and require `meta["engine"]` to equal `sim.ENGINE`'s two numbers; delete `metrics._check_meta`, whose
"doesn't start with a meta record" branch is already unreachable behind `logbook.read`. Verified: `Sim(cfg, dx_m=0.2,
tick_s=7.0)` raises `ValueError` ("the slice runs the engine's 100000 us tick, not 7.0 s"), which the existing
`except ValueError` turns into a named refusal. Not run: the fold itself and the test suite after it. This is about
four lines per slice; whether to fold it under O135 is the author's call, since it is not a BLOCKER.

Trigger if deferred (backlog row): before any committed slice-2 playtest log is redacted (week 2's first session), or
step 10, whichever comes first; the row closes at step 10's deletion, where `src/simcore/host/intent_log.py` owns the
format.

### D5-SF2. The reader validates and throws its result away; replay re-derives it on a comment's word

Location: `spikes/*/…/logbook.py::_check_meta`, `spikes/*/…/metrics.py::read_log`.

`_check_meta` parses the data into a `SliceConfig` and builds a `Sim`, then discards both; `logbook.read` returns raw
dicts. `read_log` then calls `config.parse` again and reads `float(meta["dx_m"])  # type: ignore[arg-type]`, with the
comment "logbook.read has held every record …" as the only link between the two. The invariant (what replay runs on
is what the reader checked) lives in a comment, not a type.

Failure scenario: a later change passes the log's ambient (or any parse argument) in one place and not the other, or
adds a meta field the replay reads without the reader holding it. Both still type-check (the `type: ignore` hides
the second), the reader passes a log on one configuration and the replay runs another, and the committed-log tests
stay green because both parses agree on today's data. This is the "parse, don't validate" form of the same root that
produced delta 2's and delta 3's two-reader findings.

Proposed fix (unverified): `logbook.read` (or a `logbook.read_meta`) returns a frozen `Meta(cfg, dx_m, tick_s,
rules)` built once in `_check_meta`, and `read_log` takes it, so the `type: ignore` and the second `config.parse` go.

Trigger (backlog row): the first change to the meta record or to `config.parse`'s signature before step 10; closes at
step 10, whose rebuild reads logs through `src/simcore/host/intent_log.py`, which should be checked to return parsed
records (that check is the row's acceptance).

### D5-SF3. Two hand-kept copies of the reader and the data parser, with nothing holding them in step

Location: `spikes/slice/slice_server/{logbook,redact,server,config}.py` against `spikes/slice2/slice2_server/…`.

After renaming the package, `logbook.py`, `redact.py` and `server.py` are byte-identical across the slices and
`config.py` differs in 36 diff lines (slice 2's room and rack). Every trust fold since delta 2 has been applied twice
by hand, and the staged commit says so ("copied with its names"). No test compares them (searched `tests/` and both
spikes' `tests/` for a copy comparison; none). The copy is already mechanical rather than reasoned: slice 1's
`config.BOUNDS` carries `fan_flow_kg_s` and `heat_w`, fields slice 1 has no section for, with the comment "the room
and the rack".

Failure scenario: the next trust fix lands in one slice (the one whose test went red) and not the other. Slice 1's
copy is the one that reads the committed O139 evidence, so a hole fixed only in slice 2 stays open on the logs that
are actually public. Nothing goes red.

Proposed fix (verified that it would pass today): a test that reads the slice-1 and slice-2 copies of `logbook.py`,
`redact.py` and `server.py`, replaces `slice2_server` with `slice_server`, and asserts equality (the `diff` above gives
0 lines for each); for `config.py`, a test that slice 1's `BOUNDS` keys are exactly its fields. Deleting either check
was not run. The alternative, one shared module, couples two spikes S2-1 keeps apart; I don't recommend it.

Trigger (backlog row): the next fold to either copy, or a third spike that copies them; closes at step 10's deletion.

## NIT

### D5-N1. `BOUNDS` is keyed by a field's leaf name, so distinct quantities share one range

Location: `spikes/*/…/config.py::BOUNDS`, `config.py::_bounded` (`where.rsplit(".", 1)[-1]`).

Six names occur in more than one section of slice 2 (listed from the dataclasses): `capacity_j_k` (heat, room, rack),
`start_c` (heat, room, rack), `h_a_w_k`, `trip_c`, `trip_s` (heat, rack), `reach_m` (kindle, strike). Each range must
span every quantity of that name, so the body part's heat capacity is bounded only at 1e9 J/K because the room's air
needs it ("capacities span a hand-held part to a room's air"). A new field named like an existing one inherits that
range silently.

Failure scenario: someone tightens `capacity_j_k` for the body part and refuses the shipped room; or a typo of 1e8
J/K in the body's capacity, which would make Overdrive never heat the body, passes as "plausible".

Fix (unverified): key `BOUNDS` by `section.field`. Trigger (backlog row): a new field whose name another section
already uses, or a tightened range; closes at step 10, where data formats are declared in `simcore.core.schema`.

### D5-N2. The bound check is composed at each call site

Location: `config.py::_section`, `config.py::parse_npc` (`_bounded(_positive(x, where), where)` three times, the
`where` string built twice at each).

A fix that has to be repeated at each call site: a new scalar read outside `_section` can take `_positive` alone and
skip its bounds, and the test walk (`_numbers`) would catch that only if the value appears in the shipped data at a
path the test indexes. Fix (unverified): one `_number(value, where)` that does both. Trigger: same row as D5-N1.

### D5-N3. The log's tick bound lives in the reader; the format's other constants don't

Location: `logbook.py::MAX_TICK`, `server.py` (`from …logbook import MAX_TICK`).

`LOG_VERSION` and now `SPACINGS_M` are in each package's `__init__`; `MAX_TICK`, the same kind of format constant, is
in the reader, so the writer imports the reader (and, through it, `config`, `intents`, `wire` and `sim`) for one
integer. Single definition holds, so this is placement, not a second owner. Fix: move it beside `LOG_VERSION`.
Trigger: the next format constant added, or step 10.

### D5-N4. `sim._fuels` types the material table as `object` and silences the checker twice

Location: `spikes/*/…/sim.py::_fuels` (`if name not in table.by_name:  # type: ignore[attr-defined]`, then
`table[name]  # type: ignore[index]`).

`simcore.core.materials.MaterialTable` has `__contains__` and `__getitem__` (read at lines 165 to 169), so typing the
parameter `MaterialTable` and writing `name not in table` removes both ignores and lets mypy hold the new refusal.
Failure scenario: a rename of `by_name` passes type-checking and turns the named refusal back into an
`AttributeError`. Trigger: B63's row (strict mypy over the spikes), which already closes at step 10.

## Fold status of open Architecture findings (read from the tree)

| Finding | Status | Read from the tree; proposed trigger under O135 |
|---|---|---|
| DA1 two owners of the intake (delta 1) | fixed | `_ventilate` stores `_intake_c` once a tick; `intake_c()` returns it (confirmed in delta 2, unchanged since) |
| DA2 scan fails open (delta 1) | fixed | `tests/test_playtest_logs.py` is an allowlist (`_unredacted`) |
| DN1 the brief's exit script keeps its own scan | open | `docs/plans/next_steps/slice2.md` lines 90 to 101 still scan `spikes/slice/` only, without `why_canned` or `why`. Trigger: the step's close, before the exit test runs; the owner's edit (the brief is outside the branch's file list): the script runs `pytest tests/test_playtest_logs.py` |
| DN2 the intake duct is drawn nowhere | open | `docs/plans/slice2.md` §10 question 5 still names only the window. Trigger: when the owner answers question 5 (before S2-8 is built); add the duct to that question in the hand-off |
| DN3 convective share computed twice (delta 1) | rejected (author), accepted | the books test holds the two equal and the debit's plants go red; I accept the rejection |
| DN4 B63's trigger (delta 1) | fixed | B62 and B63 close at step 10 |
| DN5, first half: the pinned log count | fixed | `test_playtest_logs.py` asserts `len(LOGS) >= 6`, so slice 2's first log won't turn it red |
| DN5, second half: O134 (1)'s "for good" | open | the O134 record still says the trip "locked the rack down for good once the room passed 80 °C"; as built it was 36.4 min (round 1's A1, with the shipped leak). Trigger: the next record that cites O134, or the step's hand-off note; an amending sentence, not an edit of the ruling |
| N1 (round 1) `los.PASSING` a name list | open | `los.py` line 27, `PASSING = ("air",)`. Trigger: glass made passable (R5), when the list grows to a second material |
| N4 (round 1) `Sim` growing | open | `sim.py` is 382 lines (round 1: 378). Trigger: week 2's sprinkler or AI-line work adds to `Sim`; split before it passes 500 lines, the `src/` tripwire |
| N6 (round 1), its third part | open, the owner's | S2-6's time-box; unchanged, not an Architecture fold |

No BLOCKER is open in the Architecture lens. Of the new findings, D5-SF1 is the only one whose failure reaches
committed evidence; it is small enough that folding it now costs less than its row, but under O135 that is the
author's choice.
