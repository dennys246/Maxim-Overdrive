# Slice 2 build, delta round 1: Architecture

Reader: Architecture. Diff: `git diff fc818ac f576dac` (the fold of round 1 and the owner's rulings O133, O134).
Against CLAUDE.md, `docs/code_review.md`, `docs/plans/slice2.md`, its brief `docs/plans/next_steps/slice2.md` and
`round1_architecture.md`. Experiments ran in an export of `f576dac` under the scratchpad (`git archive | tar -x`),
with the worktree's interpreter and `PYTHONDONTWRITEBYTECODE=1`. Nothing in the worktree was edited except this file.

Counts: 0 BLOCKER, 2 SHOULD-FIX, 5 NIT.

## SHOULD-FIX

### DA1. The fold gives the intake's temperature two owners, and what the HUD and metrics show is not what the room took

Location: `spikes/slice2/slice2_server/sim.py::Sim.intake_c`, `sim.py::Sim._ventilate`.

PH5's fold computes the air the room is stepped with inside `_ventilate`: `outdoor + sum(draws) / (ṁ c_p)`, where
`room.draws` caps each fire's draw at its convective power. `Sim.intake_c()`, which `view.client_state` (the HUD's
"fan intake") and `metrics.Observer` (`intake_max_c`, a verdict number) read, still computes the uncapped plume
excess through `room.intake_c`. They agree only while no draw is capped. The cap bites whenever the fan's 0.5 kg/s
would take more heat than a small fire has, which is the whole of the dumpster's growth.

Measured (export, `Sim` with the brief's no-douse config, dumpster lit at tick 0, fan on, comparing `sim.intake_c()`
with the `_ventilate` formula each tick): capped from tick 20 to past tick 300; tick 120, 40.3 °C shown against
30.6 °C used; worst at tick 268, 87.5 °C shown against 72.9 °C used (14.7 K). At peak (tick 900) both read 588.8 °C,
so `intake_max_c` survives a full burn, but not a fire doused while young, which is week 2's sprinkler case.

Failure scenario: a player watches the HUD's intake climb to 87 °C while the room warms as if it drew 73 °C, or a
doused fire's session reports an intake maximum the room never saw. `test_slice2_room_readers.py` pins the state's
`intake_c` to `sim.intake_c()`, so it holds the wrong one in place. The commit's "every joule lands once" is true of
the books but not of the number shown beside them.

Fix (unverified): one owner. `room` returns the draws and the intake air from one call (draws computed whether the
fan runs or not, so the intake is "what the fan draws"), `Sim` stores it once per tick, `intake_c()` returns the stored
value, and only the debit in `_apply` depends on `fan_on`. That also lets `_ventilate`'s `zip(..., strict=False)`
become `strict=True` (it is non-strict today only so the fan-off empty tuple passes; with the fan on a length mismatch
would drop a fire's debit silently).

### DA2. The new privacy scan fails open on any free text it wasn't told about

Location: `tests/test_playtest_logs.py::_texts`.

A4 asked for the O140 check on every gate run, and the test does run it on every run. But it reads a fixed list of
fields (say texts, a line's `text` and `why_canned`, a client's `why`), while the redactor it backs fails closed on
any shape it doesn't know. The two lists are maintained apart, in three files (both slices' `redact.py` and this
test). Plan §3.1 gives the room "a camera with a speaker", and §3.5 gives the AI lines for week 2. Those lines are new
free text in slice 2's logs, which "follow the same rule" (the brief).

Failure scenario: week 2 adds an AI-line record. Its author adds the shape to `redact.RECORDS` without blanking its
text, or blanks it under a key the scan doesn't read. The scan doesn't know the field, passes the log, and the gate
stays green while the player's words, quoted by the AI's prompt, go into the public repository. That is A4's
scenario again, one field later.

Fix (checked against the data, not run as a test): invert the scan to an allowlist of strings that aren't free text,
and require every other string outside `meta` to be the placeholder. Across the six committed logs the only string
leaves outside `meta` are `end.digest`, `intents[].type`, `intents[].text`, `line.{type,state,source,text}`
(enumerated with a walk over every record), so the allowlist is five paths and today's logs pass it.

## NIT

### DN1. The brief's exit script keeps a second, weaker copy of the scan

`docs/plans/next_steps/slice2.md` (Exit test) still holds its own inline scan, over `spikes/slice/` only and without
`why_canned` or `why`. Round 1's A4 fix said the exit script should call the gate test. The brief is outside this
branch's file list, so this is the owner's call; name it in the hand-off so the exit script runs
`pytest tests/test_playtest_logs.py` instead of its copy.

### DN2. The intake now hangs on a duct that nothing in the world or the client shows

`alley.py::INTAKE_M`, plan §3.1. Before the fold the intake was a point on the wall, also undrawn, but the wall was
there to read it from. Now it is a point in mid-air over the dumpster at the end of a duct kept out of the grid (a
thin feature, rightly). The player sees a dumpster a metre from a blank wall and nothing joining its fire to the
room except the HUD line. That is the same gap as open question 5 (nothing behind the glass to draw); add the duct to
it, so the answer covers both.

### DN3. The convective share is still computed twice in `sim.py`

`sim.py::_plume` computes `(1 - radiant_fraction) * power_w` and `sim.py::Sim._apply` computes it again before
subtracting the draw. The value has one owner (`fuel.yaml`), as the commit says, but the identity
"cells + draw == convective" holds only because two formulas agree; the test checks it at one tick. Pass the plume's
`convective_w` into `_apply` so the identity is structural.

### DN4. B63's trigger names events the plan rules out

`docs/standards_backlog/B63-…md`. The count is right: strict mypy with the repo's config reports 31 errors in 8
files (19 in 6 with bare `--strict` from the spike's directory). But `lands_with` is "the first spike code that moves
into `src/`" or "a spike that outlives its verdict", and S2-1 and plan §6 say neither happens: spike code is rebuilt
through its step, and both spikes are deleted at step 10. Say that the row closes by deletion, so it doesn't read as
scheduled. B62 is honest (slice 3's client is a real trigger), but its interim procedure ("each spike branch loads
its own project by hand and reads the output") lives only in the row; one line in plan §5 would make it a step a
session sees.

### DN5. Record and file-list bookkeeping

- `tests/test_playtest_logs.py` is in the right place: top-level `tests/` outlives the spikes, and its pinned folder
  list turns red at step 10's deletion, which is what guards A5 until the owner answers question 6. It is outside the
  brief's file list, though, and the commit doesn't say so. Its pinned count of six logs will also turn red at slice
  2's first committed log, which the docstring ("every spike's") doesn't warn of.
- O134 (1) says the old trip "locked the rack down for good once the room passed 80 °C". Round 1's A1 measured that
  only with the plan's `envelope_w_k: 0`; the shipped 50 W/K brought the rack back in 36.4 min. A record should say
  "for good under the plan's rule, 36 min as built".

## Rulings and plan edits against the code

- O134 (1): `rack.py` no longer reads the fan; `Sim.fan_on` is untouched by a trip. Measured (export, `rack.step` and
  `room.step` chained at 0.1 s, room and rack at 105 °C, fire out, fan on): the rack is back after 8.1 min (round 1:
  36.4 min with the leak, never without it).
- O134 (2): `envelope_w_k` is gone from `room.yaml`, `RoomParams` and `room.step`; `test_slice2_config.py` refuses it
  as unknown. Plan §3.3 now reads "nothing else ventilates the room" and drops the "heat field's" conduction claim.
- O134 (3), (4): the dumpster's bounds and `INTAKE_M` match the record; the debit is in `_apply` (but see DA1, DN3).
- O133: the record matches plan §6 and §10.2. Both records follow the O117 and O139 precedent of filing slice rulings
  in `boundaries`' log, and the ids are the block O116 reserved for this step.
- One owner per contract: the virtual origin now takes total power from `Plume` (N2), and the cap is one constant with
  its citation. The two owners left are DA1's intake and DA2's free-text list.

## Fold status, round 1 Architecture

| Finding | Status | Read from the tree |
|---|---|---|
| A1 | fixed | `rack.py`, `sim.py` per O134 (1); recovery measured above; E4's test holds a hot rack down |
| A2 | fixed | leak removed in code, data and config, refused as unknown; plan §3.3 agrees |
| A3 | deferred | plan §10 item 5 puts the window's content to the owner; trigger: before the window (S2-8) is built; §3.3's C1 wording fixed |
| A4 | fixed | runs every gate over `spikes/*/playtest_logs`, with `SHA256SUMS`; DA2 and DN1 are new findings on the fix |
| A5 | deferred | plan §10 item 6; trigger: step 10's close; guarded meanwhile by `test_there_are_committed_logs_to_check` |
| N1 | open | `los.PASSING` still a name list; not folded, no reason given |
| N2 | fixed | `room.Plume.power_w` feeds the virtual origin |
| N3 | rejected | author kept `_plume` in `sim.py`; accepted, since E1's test now reaches it |
| N4 | open | `Sim` at 378 lines and gained `_plumes`; still a growth risk for week 2 |
| N5 | fixed | `WIRE_VERSION` `slice2-1`, `LOG_VERSION` `slice2-log-4`, `RULES_VERSION` `slice2-rules-4` |
| N6 | open (one of three) | citation fixed (CFAST TR in plan §5 and `room.py`); copy ruling filed (O133); S2-6's time-box still "open", the owner's |
