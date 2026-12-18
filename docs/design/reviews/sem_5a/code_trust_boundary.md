# Code review, Trust boundary lens: phase1/sem-5a at f3c0090 (vs origin/main 6e48771)

**Summary.** The new reader paths hold up under every hostile input I sent them. I found no crash, no hang, no
unbounded allocation and no uncoded refusal. Every per-line lane rule that `Chains.placed` states (lanes off a
non-published line, lanes missing on a published line, chains off schedule or missing when due, wrong names, wrong
combined hash, uppercase or short hex, extra keys, a v1 tick line in v0 form and the reverse) is refused with
`bad_shape` or a schema code. All of them are tested. The v0 migration refuses non-null v0 slots and holds the v0
header to its own one form. Branch coverage of `intent_log.py`, `intent_log_v0.py`, `lane_chains.py`, `recorder.py`,
`replay.py` and `core/stimuli/lanes.py` is 100% under the registered test files. The real hole is one level up, in
the header's `lanes` list. The reader never checks that the list is sorted by name and holds each name once, although
sim_core §14 and boundaries §6.3 both say it does. Replay keys its comparison on that order, so a log whose lane list
is merely reordered or duplicated switches off the combined-chain comparison without reporting anything. A replay that
should come out inexact then reports `exact=True`. I reproduced this.

Counts: **BLOCKER 0, SHOULD-FIX 1, NIT 3.**

### TB1 SHOULD-FIX: src/simcore/host/intent_log.py::Header.read (and replay.py::_Lanes.__init__): the header's lanes are not held to name order or to unique names, and a reordered list silently disables replay's lane comparison

**Claim.** `LANE` and `SEM_SLOTS.lanes` (`ListOf(Nested(LANE), MAX_LANES)`) accept any order and repeated names.
`Header.read` adds no check, and the header line's one-form check (`encode_line(header.document()) == first`) cannot
catch it either, because the document keeps the order it was given. The design states the order as the contract:
sim_core §14 says "SHA-256 over every chain in header order (by name)", and boundaries §6.3 says "each row lane's key
by name". The writer (`Simulation._rows`, sorted) only ever produces the sorted, unique form, so the reader accepts a
second form that no writer emits. Replay then relies on that form. In `_Lanes.__init__`,
`self._same = (theirs == mine) and recorded.lanes == ours.lanes`. Because `_keys` turns the list into a dict by name,
a reordered or duplicated list gives `theirs == mine` and `changed == ()`, while `_same` comes out False. With `_same`
False, the combined hash is never compared and nothing is added to `sem`. The only check left is the per-lane chain on
the next `lane_chains` line, up to 100 ticks later or never.

**Failure scenario.** A bug report records a world with two rows, `a` and `b`. Someone edits it by hand, or a
non-reference tool rewrites it with the header's lanes in the order `[b, a]` (chains consistent in that order). The
log is replayed against a build in which row `b`'s reduction changed by one quantum from tick 50 while its
`derivation_version` stayed the same. This is exactly the defect lanes exist to catch (`test_a_reduction_moved_one_
quantum_makes_the_replay_inexact_naming_its_tick_and_lane`). The replay returns `exact=True`, with
`lane_difference=None`, `lanes=()` and `sem=()`. The same log with its header in sorted order returns `exact=False`
with `lane_difference=50`. A header that lists `a` twice is accepted too (`Chains.placed` then wants `a` twice in
`lane_chains`), and the same masking follows. The world digests are unaffected, so the harm is limited to the lane
verdict: it reports "bound" for an agent line where the world actually changed, the very gap O191 item 3 bounds
deliberately for honest logs.

**Evidence** (run on an archive copy at
`/private/tmp/claude-501/s/873961327337/scratchpad/review_trust/tree`, `probe1.py` and `probe2.py`):

```
unsorted lanes ACCEPTED
dup lanes ACCEPTED
honest log, b nudged from 50: (False, None, 50, (), ())        # (exact, first_difference, lane_difference, lanes, sem)
reordered log reads: ('b', 'a')
reordered log, faithful replay: (True, None, None, (), ())
reordered log, b nudged from 50: (True, None, None, (), ())    # should be inexact at 50
```

The reordered log in `probe2.py` is internally consistent: every line's `lanes` is recomputed from the recording's
own lane digests in the header's order, so it passes `Chains.placed`. No test tries a header lane list out of order
or with a repeated name. `tests/test_formats.py`'s schema walk only sends the generic `ListOf`/`Nested` bad values.

**Fix (unverified).** In `Header.read`, refuse (`bad_shape`, field `sem`) a `lanes` list whose names are not strictly
increasing. That one comparison rules out both reordering and duplicates. Add it as a parametrized rejection in
`tests/test_intent_log.py` and confirm the gate for `Header.read` still covers it. Once the reader refuses that state,
the `recorded.lanes == ours.lanes` conjunct in `_Lanes._same` is implied by `theirs == mine` for any log the reader
accepts. Consider the same strict-order check on each entry's `producers`, which are documented as "sorted (law,
version) pairs". There a reorder is at least *reported*, as `lanes.<name>`, so it is a second form rather than a
masked difference.

### TB2 NIT: src/simcore/host/intent_log.py::SEM_SLOTS: `"lanes": []` is accepted as a second form of "no lanes"

`sem_of` writes `null` when there are no rows, and the docstring says "null without any". The reader accepts `[]`,
and it survives the header's one-form check because the document keeps `[]`. Replay treats it the same as `null`
(`_keys` gives `{}`, and `_differ` excludes `lanes`), so nothing is masked. It is still a second byte form of one
header, which the one-form rule in `_decoded`'s docstring is there to prevent. Evidence: `probe1.py` prints
`lanes [] ACCEPTED`. Fix (unverified): refuse an empty list (`ListOf` with a minimum of 1, or a check in
`Header.read`), or have the TB1 check also require at least one name.

### TB3 NIT: src/simcore/host/recorder.py::Recorder.__init__ / intent_log.py::MAX_LANES: the writer doesn't bound its header line, and the MAX_LANES comment is wrong at the schema's own bounds

Since v1 the header has a variable size. The `MAX_LANES` comment says "each well under 1 KiB, so the header stays
within a line's budget", but one entry at the schema's limits (a 64-character name and 64 producers with 64-character
law names) is 6,265 bytes, and 1,024 of them come to 6.4 MB, past `MAX_LINE_BYTES` (1 MiB). `Recorder.__init__`
writes `encode_line(header.document())` without checking it against `MAX_LINE_BYTES`, although sim_core §14 says both
budgets are "also enforced by the writer". Such a log is refused whole by its own reader at line 1 (`bad_json` from
`decode(max_bytes=...)`). This is unreachable with the shipped three-law tuple (about 130 bytes per entry), so it is a
NIT, but it breaks the "a writer can't log what its reader refuses" pattern that `TickRule` and `Chains` keep
elsewhere. Evidence: `canonical(entry)` measured at 6,265 bytes. The tick-line reserve with 1,024 lanes is 154,873
bytes, so tick lines are fine. Fix (unverified): refuse the header in `Recorder.__init__` (`over_budget`) when its
line passes `MAX_LINE_BYTES`, and correct the comment.

### TB4 NIT: src/simcore/core/stimuli/lanes.py::_quanta / check_rows: a finite value can still overflow, and some row fields go unchecked

The docstring says "struct refuses a count past int64", but `round(value / quantum)` raises `OverflowError` first
when `value / quantum` overflows to `inf`. That happens with a finite value and a tiny quantum, for example 1e300 and
1e-10, and `check_rows` accepts any positive finite quantum. Inside a step this rolls the tick back, so the result is
coded as `rolled_back` and nothing is half-applied. `check_rows` also doesn't check site points (a NaN `point_m` fails
in the row's own `values`) or the types of `quantum`, `derivation_version` and the site keys (`True` passes as a
version; the header's `Whole` refuses it later, at `Recorder` construction). Rows are game code and not untrusted
input, which is why `stimuli/lanes.py` is correctly absent from `GATE_MODULES`. So this is only about accurate
messages. Fix (unverified): correct the docstring, or catch the overflow as the `ValueError` that `_quanta` already
raises for non-finite values.

## What I checked

- `read_log`, `_close`, `_lane_line`, `_hex32`, `_digest`, `TickRule.close`, `Chains.placed`/`advance`, `from_v0`,
  `to_v0`, `Header.read`, `replay`/`_Lanes`, `Recorder` (header, reserve via `tick_line_bytes`), `Simulation`'s `rows`
  path and `check_rows`, `lane_key`, `lane_digest`.
- Hostile inputs on the archive copy (`simcore` confirmed to resolve to the copy): a header lane list reordered,
  duplicated and empty (TB1, TB2); `version: false` and `version: 0.0` (both `bad_version`, and the
  `raw.get("version") == 0` v0 detection can't be fooled because `INTENT_LOG.read` refuses first); a v1 tick line
  without lane members (`missing_field`); an extra key in a `lane_chains` entry (`unknown_field`). The existing tests
  already cover uppercase or short hex, lanes on unpublished and rolled-back lines and on no-lane headers, chains off
  schedule, wrong names and a wrong combination.
- v0 migration by reading: a filled slot is refused; `binding_vocabulary` in a v0 header, or both names together, fail
  the v0 one-form check; a missing or unknown slot is refused by the v1 schema; v0's `lanes` digest slot can't be
  carried over as a list, because only null is allowed. The v0 golden and v0 replay fixture read and migrate, and the
  v0 world is refused with `content_mismatch` (tested).
- Bounds: per-line decode cap 1 MiB, before any split; header lanes ≤ 1,024; producers ≤ 64; chains ≤ 1,024; the
  chains' work is linear per line. No path reads beyond the line being parsed. No hang found.
- Hash framing: chains and the combined hash join fixed 32-byte values; the lane digest frames each key with a u64
  length. Neither is ambiguous.
- Coverage: `pytest tests/test_sem_lanes.py tests/test_intent_log.py tests/test_replay.py --cov-branch` gave 155
  passed, with 100% line and branch coverage on all six modules above. The registry rows in `scripts/gate_rows.py`
  (`from_v0` meets in `_LOG`, `Chains.placed` meets in `_LANES`, the no-input rows) point at tests that exercise those
  paths. `RuntimeError` in `Chains.advance` is the caller's own bug, not input (commit 42a694e's claim checked: both
  callers build `Chains` from the simulation whose reports they pass).
- Commit 42a694e's claims (the `hashlib` allowlist, `RuntimeError`) match the tree.
