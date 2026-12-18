# Delta round, Trust boundary lens: phase1/sem-5a, fold cd165af..078f79a

**Summary.** I sent the fold's new reader refusals every hostile header and tick line I could build. None crashed, and
each was refused with a code. Branch coverage of the six trust-relevant modules is 100% under the registered test
files. Two of the fold's own guards went red when I planted their removal. All four of my findings are fixed, except
one half of TB4, which is open as a NIT with no trust effect. The fold introduced no BLOCKER or SHOULD-FIX. I have two
NITs: one is a residue of TB1 (the `producers` order is still a second form), and one is new (the code moved into
`host/log_step.py` left the gate-module list).

Counts (new): **BLOCKER 0, SHOULD-FIX 0, NIT 2.**

## Fold status of my original findings (read from the tree at 078f79a)

| Finding | Status | Evidence |
|---|---|---|
| TB1 header lanes not in name order or not unique, which silently masked replay's lane comparison | **fixed** | `intent_log.py::_check_lanes` is called from `Header.read`. It refuses (`bad_shape`, field `sem.lanes`) any non-null list whose names are not `sorted(set(names))`. In my probe, a reordered list (`b`,`B`) was refused at line 1. Replay also no longer depends on header order: `replay._Lanes` chains over the log's kept lanes, and `lanes_unchecked_from` makes an uncheckable tail inexact (O195 item 1). The test is `test_sem_lanes.py::test_the_reader_refuses_header_lanes_in_any_form_but_the_writers` (reordered, repeated, empty). Plant: I replaced the check with `names != sorted(names)`, and the `repeated` and `empty` cases went red. The residue is N1 below. |
| TB2 `"lanes": []` accepted as a second form of null | **fixed** | The `not names` clause refuses it. Test id `empty`. The plant above went red on it. |
| TB3 the writer didn't bound its header line, and the `MAX_LANES` comment was wrong | **fixed** | `recorder.py::header_of` refuses (`over_budget`) when `encode_line(header.document())` is longer than `MAX_LINE_BYTES`. The comment now points to it. The measurement includes the newline and the reader's cap doesn't, so the writer is one byte stricter, which is the safe direction. The test is `test_intent_log.py::test_a_header_line_past_its_budget_is_refused_before_it_is_written`. Plant: `if False:` in place of the check, and the test went red. The gate row moved from "no input" to "meets", and the test module names `header_of`. |
| TB4 `_quanta` overflow, and `check_rows` leaves some fields unchecked | **overflow: fixed. Field types: open (NIT, no trust effect)** | `lanes.py::_quanta` now refuses a non-finite quotient, or a rounded count outside [-2^63, 2^63), with `ValueError`. The wrong "struct refuses" comment is gone. Tests: `1e300` and `9.3e15` (just past 2^63 quanta) in `test_a_lane_refuses_values_it_cant_digest`. The second half is not folded and not mentioned in the fold notes: `check_rows` still accepts `True` as `derivation_version` and doesn't check a site point's type. Rows are game code, not untrusted input, and the header's `Whole` refuses a bool version when the `Recorder` is built. A reviewer can mark this deferred, with the first real row (the agent line) as its trigger, or close it as accepted. |

## New findings

### N1 NIT: src/simcore/host/intent_log.py::_check_lanes (residue of TB1): a lane's `producers` may be listed in any order and repeated, and replay then reports a key change that never happened

The fold holds lane names to one form but not each entry's `producers`, which the design documents as sorted
`(law, version)` pairs and the writer always emits sorted (`lanes.lane_key`). Both reached the reader in my probe:
`producers-unsorted ACCEPTED` and `producers-dup ACCEPTED`. The header's one-form check can't see either, because
the document keeps the order it was given.

**Failure scenario.** A one-lane log is recorded over 120 ticks. Someone reverses the order of its header's
`producers`, by hand or with a non-reference tool. It is then replayed against a build whose row moved one quantum
from tick 50 (`ProbeRow(nudge_from=50)`). `_keys` compares the lists as given, so the lane counts as changed and is
dropped from `kept`. With nothing kept, no tail is marked unchecked. The replay returns `exact=True`,
`sem=('lanes.probe',)` and `lane_difference=None`. The same move on the honest log returns `exact=False` and
`lane_difference=50`. Evidence: `probe2.py` printed `True ('lanes.probe',) None () None` for both the faithful and the
nudged replay, and `honest False () 50`.

This is not silent the way TB1 was, because the lane is named in `sem`. Under O191 and O195 a changed key is reported
rather than counted as inexact, so the verdict follows the documented rule. But it rests on a key change no writer
made, so a hand-edited log still switches off a lane's comparison while replay stays green. It is a NIT because the
lane is named, and I raised it in round one only as "consider".

**Fix (unverified).** In `_check_lanes`, also refuse an entry whose `producers` `(law, version)` pairs are not
strictly increasing. Add `producers-reordered` and `producers-repeated` cases to the parametrized test.

### N2 NIT: scripts/gate_rows.py::GATE_MODULES: `host/log_step.py` is not a gate module, so its rows are decorative

`step_tick`, `Ending` and `raised_name` used to be in `intent_log.py`, a gate module. There, every public callable
needed a row, and the module was held to the gate-module coverage contract. The fold moved them whole to
`host/log_step.py` and moved their rows (`"no input"`) with them, but did not add the file to `GATE_MODULES`.
`lint_gates.check_gates` only requires rows for gate modules, so it is satisfied either way.

**Failure scenario.** A later step adds a public helper to `log_step.py` that takes a logged record or a tick line's
`raised` value. The check passes without a row, and the gate registry no longer lists every log-reading entry point.

**Fix (verified).** I added `"src/simcore/host/log_step.py"` to `GATE_MODULES` in my copy, and
`check_gates(files)` returned `[]`. The exception class `TickRaised` needs no row, and the three existing rows
satisfy the check. The module's branch coverage is already 100%.

## What I checked

- **Diff read:** `intent_log.py` (`_check_lanes`, `Header.read`, `_TICK` as v1's own schema, `FORMS`, `read_log`'s
  header-form check through `FORMS[raw["version"]]`), `recorder.py::header_of`, `replay.py::_Lanes` and `Replay.exact`,
  `lanes.py::_quanta` and `_writes`, `log_step.py`, `gate_rows.py`, and the new tests in `test_intent_log.py` and
  `test_sem_lanes.py`.
- **Hostile headers** (`probe.py` on an archive copy of 078f79a):
  - The version as `True`, `1.0`, `"1"`, `2`, `-1` or `null` is always `bad_version`, refused before the `FORMS`
    lookup, so `FORMS[True]` (which equals `FORMS[1]`) can't be reached.
  - Lane lists that are reordered, repeated, empty, a dict, a string, or hold a null entry are refused, and so are
    lanes with a non-string name or a missing name, and a `sem` that is null or has no `lanes`.
  - For the case mix `["B","a"]`, the writer's sort (`Simulation._rows` sorted by `row.name`, which is codepoint
    order) agrees with the reader's `sorted`.
- **Hostile tick lines:** an extra key, a missing `lanes`, and a tick of 2^53 are each refused with a code.
  `_TICK`'s new fields match `TICK_V0`'s apart from the shared `STATUSES` constant, so v1 neither accepts nor refuses
  anything new.
- **Replay** under the new `_Lanes`:
  - One of two lanes dropped: inexact, `unchecked_from=2`.
  - Every lane's key changed: exact, with the lanes named in `sem` (O191's rule).
  - A kept lane moving after the last `lane_chains` line: inexact, `unchecked_from=102`.
  - `Chains.advance`'s `RuntimeError` can't be reached from a log the reader accepts. The kept names are in header
    order, which is now name order, and our report's digests are filtered to the same names in the same order.
- **Coverage:** `coverage run --branch` over `test_sem_lanes.py`, `test_intent_log.py` and `test_replay.py`: 169
  passed, and line and branch coverage is 100% for `intent_log.py`, `intent_log_v0.py`, `lane_chains.py`,
  `log_step.py`, `recorder.py`, `replay.py` and `stimuli/lanes.py`.
- **Plants**, run with `PYTHONDONTWRITEBYTECODE=1` on a separate copy:
  - The weakened `_check_lanes` made 2 of the 3 cases red. The `reordered` case is still caught by the weakened
    check, as expected.
  - Removing `header_of`'s size check made its test red.
  - Both were restored afterwards.
- **`check_gates`** on the tree: `[]`.
