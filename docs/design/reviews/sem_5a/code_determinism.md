# Code review, SEM 5a half (phase1/sem-5a at f3c0090): Determinism and replay

**Summary.** The lane digest, the chains and the v0 migration are deterministic, and the code matches the stated byte
encoding. One recorded run with a probe row gives the same log bytes under `PYTHONHASHSEED` 0, 1 and 12345 and
unset. A restore with rows gives lane digests equal to the live run's, and a replay of the restored segment is exact.
An unpublished tick advances no chain in either the writer or replay. Replay has one real hole, though. Whenever the
two headers list different lane sets (an added row, which the version rules call non-breaking, or a dropped row), it
stops comparing the combined chain. A real difference in an equal-keyed lane after the last `lane_chains` line then
comes back `exact=True` with no `lane_difference`, so O191 item 3's "counts as bound" rule never fires. A second gap:
the `producers` closure misses laws that reach a row through Topology's destroys. The v1 golden can't be reproduced
here, because it was recorded on Linux and this Mac's bit entries differ. **Counts: BLOCKER 0, SHOULD-FIX 2, NIT 4.**

### D1 SHOULD-FIX: src/simcore/host/replay.py::_Lanes — a differing equal-keyed lane is missed, and its tick misattributed, when the lane sets differ

`_Lanes.__init__` sets `_same = (theirs == mine) and recorded.lanes == ours.lanes`. `compare` checks the combined
`lanes` only when `_same` holds. With one row added on the replay side (`test_an_added_row_is_reported_and_stays_green`'s
case), the only comparisons left are each equal-keyed lane's chain on `lane_chains` lines, which come at least 100
ticks apart.

**Failure scenario.** A log is recorded with row `probe`. It is replayed after a later build adds row `extra`, a
non-breaking change under §5's version rules, and `probe`'s reduction has drifted by one quantum from tick 103. Over
105 ticks the result is `exact=True, lane_difference=None, lanes=()`. The replay certifies a lane whose chain differs
under an equal key. That breaks §5 ("differing chains under an equal key make the replay inexact") and O191 item 3.
Because no difference is recorded at all, "a difference it names no lane for counts as bound" can never apply. Once
`phase1/agents` binds lanes, an agent would be re-run as exact on stimuli it never lived. Lesson 74 says an added row
"makes the combined hash differ on every tick"; the code doesn't compare it at all, so the lesson describes behaviour
the code doesn't have. With the drift starting at tick 50, the difference is reported at tick 101 instead of 50, which
misattributes the tick.

**Evidence.** I ran this on an exported copy (`scratchpad/review_determinism/exp1.py`). Record with `(ProbeRow(),)`
for 105 ticks, then replay:

| replay rows | exact | lane_difference | lanes |
|---|---|---|---|
| probe nudged from 103 | False | 103 | () |
| probe nudged from 103, plus `extra` | **True** | **None** | () |
| probe nudged from 50, plus `extra` | False | **101** | (probe,) |
| probe nudged from 50 | False | 50 | (probe,) |

**Proposed fix (verified for the added-row case).** When every lane in the log's header is in ours with an equal key,
build replay's `Chains` over the *log's* lane names. Advance it with our digests filtered to those names, and compare
the combined hash on every tick. I patched `_Lanes` this way in a mutant copy: the four rows above become False/103,
False/103, False/50 and False/50, and `tests/test_sem_lanes.py` passes (32 tests). For a dropped row or a changed key,
the combined hash can't be computed. That case is *unverified*: replay should report the tail after the last
`lane_chains` line as unchecked, so `exact` is False or the tail is surfaced as unchecked like `unchecked` ticks,
rather than staying silent. §5's "(when both list the same lanes)" should then read "when ours lists every lane the log
does, with equal keys".

### D2 SHOULD-FIX: src/simcore/core/stimuli/lanes.py::lane_key — `producers` misses laws upstream through Topology

The closure follows only the laws' declared `reads`/`writes`. `heat` reads `material`, and no law declares writing
`material`: Topology writes it (`docs/generated/fields.md`: writers topology, construction, loader) when
`damage.loads` or `damage.thermal` drive `integrity` to zero. Destroyed cells change `material`, which changes heat
conduction and therefore `temperature`. So both damage laws are upstream of any temperature row, but its key leaves
them out: `start(rows=(ProbeRow(),)).lanes == (LaneKey("probe", 0, (("heat", 1),)),)`, and a test pins it.

**Failure scenario.** `damage.thermal` v2 changes when cells break. The temperature lane's key doesn't move, so
§5/D13's "`producers` say which lanes it reaches" reports that the lane is unaffected. After `phase1/agents`, an agent
home's bound lane keys ("refused on a change the load doesn't name", §5 version rules) load silently across a change
that alters the stimuli it learned on. A replay is protected only because the world part's `laws` refuses first.
Contract round N2 called excluding non-law writers harmless because their behaviour is versioned in the world part.
That reasoning holds for the applier and construction, but not for Topology acting on a *law's* integrity output,
whose behaviour is versioned by that law's version.

**Proposed fix (verified that it changes the key; not run against the suite).** Give the closure Topology's edge:
`material` (and `original_material`) wanted implies `integrity` wanted. In a mutant copy the probe key becomes
`(("damage.loads", 1), ("damage.thermal", 1), ("heat", 1))`. A cleaner fix declares Topology's read-to-write edge in
the field registry so the closure doesn't special-case it. State it in §5.

### D3 NIT: src/simcore/core/stimuli/lanes.py (module docstring, `_quanta`) — "never depend on which library computed it below its quantum" is overstated, and the count's arithmetic isn't specified

A value within one ulp of a half-quantum boundary rounds either way, so two libraries that agree to well below the
quantum can still give different lane bits. Quantizing makes a disagreement rare; it doesn't rule it out. Separately,
the count is `round(value / quantum)` in f64. §5 says "int64 quanta of the row's quantum", and only the docstring adds
"ties to even". An independent writer (5b's body lanes, another language) that computes `value * (1/quantum)` can
differ near ties. Say "rarely" rather than "never", and put "f64 `value / quantum`, rounded half to even" in §5's
encoding.

### D4 NIT: src/simcore/core/stimuli/lanes.py::_quanta, ::check_rows — an observer's failure kills the world's tick

A count past int64 raises `struct.error` (not `ValueError`), and so does a site key with a lone surrogate
(`UnicodeEncodeError`). Both happen inside the tick's window (`Simulation._run` → `_lane_digests`), so a row, which is
pure observation, rolls back the world's tick and ends the log. Example: quantum `1e-12` K at 1e7 K exceeds 9.2e18
quanta. On a quiet tick, `_lane_digests` runs after `clock.advance()`, so the same raise is logged as `unpublished` ("its
publication raised"), which is the wrong status. This is deterministic, but `check_rows` could refuse site keys that
aren't wire-safe up front, and `_quanta` could raise the coded `ValueError` its docstring promises.

### D5 NIT: src/simcore/host/intent_log.py::LANE / Header.read — the reader takes header lanes out of name order or repeated

§14 says the combined hash is "in header order (by name)", but nothing refuses a header whose `lanes` aren't sorted
and unique. I reversed a two-lane header (fixing its `lane_chains` line and its combined hash), and `read_log` accepted
it with `header.lanes == ("b", "a")`. Replay's `_same` is then False even though every key is equal, so `sem` is empty
and the combined chain silently goes uncompared, which is D1's hole reached by a hand edit. Refuse it at read time with
`bad_shape`.

### D6 NIT: tests — restores and the replay golden exercise no lanes

No test restores a simulation built with rows. I checked by hand (`exp2.py`): checkpoint at tick 10, restore with the
row, and segment 1's chains start fresh and its `lane_chains` ride tick 11. The lane digests equal the continuous run's
for ticks 11–20, and the segment-1 replay is exact. Add that as a test, since §5 names restores. Separately, the v1
golden has `lanes` null on every line (shipped worlds build no rows), so no committed log pins non-null `lanes` or
`lane_chains` over real world reads. `lane_chains.json` pins only the encoding, from fixed values. That is acceptable
for 5a, but name the first rows golden as 5b's.

### Outside my lens (Performance, for that reader)

Adding a row changes `WorkCounters.cells_copied`: at tick 3, 345,600 cells copied without the row against 374,400 with
it, because the row's `grid.reading` inside a cell window copies a field each tick. World digests are equal, as they
should be.

## What I checked

- **Byte encoding.** `lane_digest` matches the docstring and §5: key order by code point (the same as UTF-8 byte
  order), a u64 length and the key, a u64 original index, an i64 count, little-endian, ties to even
  (`test_a_lane_digests…` builds it by hand). The chain and combined hash match §14: a zero start per segment,
  `sha256(last‖digest)`, chains concatenated raw in header order. `due` is the same rule in the writer, the reader
  (`placed`) and replay.
- **Hash seed.** I recorded 105 ticks with a probe row under `PYTHONHASHSEED` unset, 0, 1 and 12345, and the log's
  sha256 was identical every time. `lane_key` builds a set only for its truthiness test and sorts its output, and
  `_rows` are sorted by name.
- **Chain advancement.** Chains advance only on non-raising `step_tick`s. With publication planted to raise at tick 3
  (`exp3.py`), tick 3 is logged `unpublished` with null lanes, no chain advances, and the replay agrees, with
  `unchecked=(3,)` and no lane difference. A rolled-back tick computes no lanes and ends the log.
- **Lane timing.** Step 4 runs before physics inside the window. On a quiet tick it runs at rest, which equals the
  previous tick's post-physics state, so the two paths agree. `test_a_lane_is_digested_every_tick_before_physics…`
  holds tick 5 against tick 6.
- **Adding a row leaves the world digest alone.** Per-tick digests with and without a row are equal for 29 ticks
  (`exp5.py`).
- **Restore and segments**, by hand: see D6.
- **v0 migration.** `from_v0` refuses any non-null v0 SEM slot and renames `vocabulary`. `to_v0` and the line check
  hold each v0 line to its own form. v0 tick lines are read by `TICK_V0` and gain null lanes. The v0 golden reads, and
  its world is refused with `content_mismatch`.
- **v1 golden.** Its records are the session's and its world part matches the tree, since replay isn't refused. On
  this Mac, with `machine`, `os`, `blas`, `cpu_features` and `python` differing, digests match ticks 1–2 and differ at
  tick 3 (the strike), which is expected across machines. I couldn't reproduce it bit for bit without the Linux image,
  so the claim in f3c0090 that it was re-recorded in ubuntu:26.04 is unverified by me.
- **Nothing live reaches replay.** Replay calls `step_tick` and the rows' `values()` only. The Row protocol doesn't
  require `values` to be a pure function of the grid. The test `ProbeRow` keeps a call counter, which is fine for a
  plant, but the protocol should say "pure".
- **Suite on the export.** `tests/test_replay.py`, `test_intent_log.py`, `test_sem_lanes.py` and `test_formats.py`
  all pass: 2706 tests.
