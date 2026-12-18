# SEM 5a half: pre-push code review, Architecture lens

Branch `phase1/sem-5a` at `f3c0090`, diff `origin/main...HEAD` (merge base `6e48771`), commit messages included.

**Summary.** The split is sound. Lane keys and per-tick lane digests sit in the sealed core (`core/stimuli/lanes.py`,
called at §4.1's step 4 inside the tick's window). The chain over ticks is the log's and sits in the host
(`host/lane_chains.py`), and one `Chains` rule is shared by the writer, the reader and replay. The v0 header goes
through `INTENT_LOG`'s migration table, `Recorder` and `replay` both take the world's SEM slots (`sem_of`), and the
import contracts now list modules rather than packages. The commits' claims I checked hold.

There is one real hole. When the two headers' lanes differ at all (an added row, which the contract calls "stays
green"), replay stops comparing the combined chain. An equal-keyed lane that diverges after the last `lane_chains`
line is then never seen, and `Replay.exact` comes back `True`. I reproduced it. O191 item 3's "counts as bound" rule
and lesson 74 assume replay detects the difference and only fails to name the lane, but here nothing is detected.

The per-tick slot is built as a cell-grid slot. With any per-tick law in the tuple, every tick copies the cells and
publishes a frame, whatever the law writes, and no design or known gap records that cost.

The version handling in `read_log` has two owners.

**Counts:** BLOCKER 0, SHOULD-FIX 3, NIT 4.

### A1 SHOULD-FIX: `src/simcore/host/replay.py::_Lanes.compare` — when the headers' lanes differ, a late divergence in an equal-keyed lane goes undetected, and `exact` is True

`_Lanes.__init__` sets `_same` only when both headers list the same lanes with equal keys. `compare` checks the
combined `lanes` hash only under `_same`. Otherwise it compares lanes only on `lane_chains` lines: a segment's first
published line, then lines at least `INTERVAL` (100) ticks apart. The log has no line after its last tick, so any
tick after the last `lane_chains` line is never compared.

**Failure scenario:**
1. The agent line adds a row, which `sem_stimuli.md` §5 says is reported and stays green. In the same change, an
   existing equal-keyed row's reduction moves at tick 120 of a 150-tick log.
2. Replay reports `sem == ("lanes.extra",)`, `lane_difference is None`, `lanes == ()` and `exact is True`.
3. O191 item 3's rule ("a difference no `lane_chains` names counts as bound when any lane in the log is") never fires,
   because no difference was found.
4. The agent line's planned refusal (checklist line 726–729, "a bound lane diverging in a log's last 99 ticks") would
   pass a bound NPC's changed stimuli as exact whenever any row was also added, dropped or re-versioned.

**Evidence.** I ran this in a copy of the tree (`scratchpad/review_architecture/tree`), with the worktree's venv and
`tests/test_sem_lanes.py`'s own helpers:

```
_replayed(_recorded((ProbeRow(),), ticks=150), (ProbeRow(nudge_from=120), ProbeRow(name="extra")))
-> exact=True  lane_difference=None  lanes=()  sem=('lanes.extra',)
same rows, nudge_from=120 -> exact=False lane_difference=120 lanes=()
added row, nudge_from=50, 105 ticks -> exact=False lane_difference=101 lanes=('probe',)
```

The last case also shows that `Replay.lane_difference` ("the first tick a compared lane chain differs") reports 101,
not 50, once the headers differ.

This is the residual of the delta round's Executor N1. That finding already named "`Replay.exact` ... is true while a
lane diverged". The owner's ruling (O191 item 3) addressed naming, not detection. Lesson 74 lists "whenever an added
row makes the combined hash differ on every tick" as a case of an unnamed difference. In the code the combined hash
isn't compared at all in that case, so the difference isn't unnamed: it is never found. The lesson and
`sem_stimuli.md` §5 overstate what replay checks.

**Fix (unverified), the owner's choice:** when `_same` is false, report the lanes as unchecked from the last
`lane_chains` tick to the log's end, as the existing `unchecked` ticks are, and make `exact` false, so the "counts as
bound" rule covers an unchecked span as well as an unnamed one. Then correct lesson 74 and §5's sentence to say so.
A shipped world has no rows, so nothing is wrong on the shipped path today. That is why this is SHOULD-FIX and not
BLOCKER, but the format and its replay rule are being frozen now.

### A2 SHOULD-FIX: `src/simcore/core/simulation.py::Simulation._adopt` / `_run` (`self._ticking`) and `src/simcore/core/physics.py::Physics.run_tick` — the per-tick slot is a cell-grid slot that ends quiet ticks and copies every cell each tick, whatever its laws write

`_ticking = any(law.cadence is PER_TICK ...)` feeds `runs` and `cells = physics or self._ticking or ...`. One
per-tick law in the tuple therefore makes every tick:
- open a cell-copying window (`World.writing(cells=True)` → `grid.writing`);
- publish a frame;
- digest that frame.

This holds even for a law with `writes=()`, like the test's `_Logged`. `run_tick` runs per-tick laws with `run_law`
on the grid and an empty `LawInputs()`.

The contract this slot serves points elsewhere:
- `sem_stimuli.md` §7.1: contact writes skin "through the store's window", and the object through an exchange field.
- §4.1 step 3: substeps run "against held fields".
- `BodyFrame.fields_sequence`: "the published Frame its held fields came from".

5b's body laws, the slot's first real occupants, write the body store, not cells. As built, 5b's first per-tick law
will cost a full cell copy plus a frame publish on every tick of shipped play. It will also break the checklist's
standing bar "a quiet tick opens no cell window (`windows opened == 0`; Perf S4, P6)" (`checklists.md` line 179).
Today that cost and that break are stated only in commit `d879992`'s message.

The test `test_a_per_tick_law_runs_after_the_records_and_before_physics` also pins the per-tick law to read the live,
post-record grid. "Against held fields" may mean the published frame. I raise that as a question for the author, not
as a claim.

**Failure scenario:** 5b registers its tissue law as `PER_TICK`. Every idle tick at T3 copies the grid and publishes.
The quiet-tick bar goes red, or, worse, someone narrows it to "without a per-tick law".

**Fix (unverified):**
1. Decide `cells` from the per-tick group's declared `writes` against `fields.cell_fields()` (the registry already
   knows which fields are cells).
2. State at `sem_stimuli.md` §4.1 (or `sim_core.md` §4) whether a tick that ran only per-tick laws publishes a frame.
3. Until then, record the cost as a known gap whose trigger is 5b's first per-tick law.

This is narrow today, because no shipped law is per-tick, but it is a decision made for 5b without being written into
the contract.

### A3 SHOULD-FIX: `src/simcore/host/intent_log.py::read_log` and `_TICK` — the version of a log's lines has two owners, and v1's tick vocabulary is owned by the frozen v0 module

`INTENT_LOG` owns header versions and their migration (`migrations={0: from_v0}`). `read_log` then decides the same
thing again by peeking at the raw document:
- `v0 = isinstance(raw, dict) and raw.get("version") == 0` picks the header's re-encoding form (`to_v0`);
- the same flag picks the tick schema (`TICK_V0` against `_TICK`).

The current `_TICK` is built as `(*TICK_V0.fields, ...)`, so v1's `status` vocabulary is the literal frozen in
`intent_log_v0.TICK_V0`. `intent_log.STATUSES` is now exported and used nowhere (I grepped `src`, `tests` and
`scripts`).

**Failure scenario:** 5b's v2 is already scheduled (`bodies.md` §12; sim_core §14: "v2 ... migrates v1 alike").
1. A v1 log under v2 needs its own header form and tick schema, and a boolean `v0` can't express that. The next author
   adds a second ad hoc branch in `read_log`.
2. Separately, a status added to `STATUSES` is never accepted by the reader unless someone edits the "frozen" v0
   schema, which would also change what a v0 log may say.

**Fix (unverified):**
1. Keep per-version line forms in one table keyed by the header's original version: header back-form plus tick
   schema, e.g. a mapping beside `INTENT_LOG.migrations`.
2. Build `_TICK` from `STATUSES` and `TICK_MAX` in `intent_log.py`, leaving `TICK_V0` as an independent frozen copy.

### A4 NIT: `src/simcore/host/intent_log_v0.py` (module docstring) — cites `header_line`, which doesn't exist

The docstring says a v0 header line "is the line the migrated header writes, migrated back (`header_line`)". The
function is `to_v0`, and the round trip lives in `intent_log.read_log`.

### A5 NIT: `src/simcore/host/intent_log.py::MAX_LANES` — "each well under 1 KiB" is false at the schema's own limits, and the header line is the one line the writer doesn't budget

`LANE` allows 64 producers, each with a 64-character `WireName`. That is about 6 KiB per entry, so 1024 entries would
be about 6 MiB, against `MAX_LINE_BYTES` of 1 MiB. `Recorder.__init__` writes the header through `sink(first)`
without checking its size, while every other line is held to the reader's budget (sim_core §14: "both also enforced
by the writer").

It is unreachable today: there are three laws, so 1024 lanes would come to about 340 KB. Either bound producers by
the law registry or check the header line in the writer, and correct the comment.

### A6 NIT: `src/simcore/core/simulation.py::Simulation` — the lane concern is spread through `Simulation` rather than living in `core/stimuli`

`rows` is threaded through four constructors and `_adopt`. `Simulation` then holds `_rows`, `check_rows`,
`lane_key` per call (`lanes`), and `_lane_digests`, which opens the reading gate per row. A single collaborator in
`core/stimuli` (say a `Lanes` built from rows and laws, holding its keys and `digests(grid)`) would reduce
`Simulation`'s part to one named step at §4.1's step 4. That would keep orchestration "a short list of named steps"
before 5b and the agent line add bodies' frames at the same step.

Relatedly, `replay._keys` re-reads the `lanes` slot's shape that `Header.lanes` already reads. `Header` could expose
the entries by name.

A related observation, not a finding: rows aren't in a checkpoint or the world's identity, so `Simulation.restore`
without `rows` silently drops lanes, and the next segment's header says `lanes: null`. That is reported, not
refused, which is consistent with O191 item 4 (test-only rows).

### A7 NIT: `src/simcore/core/simulation.py::Simulation.step` — the comment "a quiet tick: no window, no frame" sits on `if runs:`

That branch is the non-quiet one, and `runs` now also covers per-tick ticks. The comment predates this branch, but
the condition it annotates changed here.

## What I checked

- The brief (`sem_5a_half.md`), O191 and the review README's fold notes, against the code. Items 1–5, 7, 8 and 10
  are built where the brief puts them.
- Layering:
  - `core/stimuli/lanes.py` imports only core modules.
  - The host reaches no lanes module directly (both `forbidden` lists name `simcore.core.stimuli` and `.lanes`, with
    `as_packages = false`).
  - Hashing chains in the host (commit `42a694e`) is the log's own concern under sim_core §14. Moving it into
    `lanes.py` would breach the skip-layer contract, as that commit says.
- Writes: lane digests are taken under `grid.reading(reads=row.reads)` inside the window (or at rest on a quiet
  tick), and no lane code writes. `run_tick` runs laws through `run_law` with their tokens.
- One owner: the chain rule is in sim_core §14 only, the replay rule in sem_stimuli §5, and the slots in boundaries
  §6.3. `lane_chains.py`'s docstring cites §14 rather than restating a different rule. `INTERVAL` is one constant.
- The design-doc cuts outside the brief's sections: sim_core §1, §3, §7, §9, §10, §12; sem_stimuli §4, §6.2, §7.1;
  boundaries §5.3, §6.2. I checked each dropped fact for another home. The receipt gates are at checklist line 774,
  the memory-budget deferral at checklist line 250, and the 0.4–2.35 s evidence in the checklist (per the delta
  reviews). OD-I1 was closed by O141. Nothing load-bearing was lost.
- Goldens: `v0/alley.log` is main's (chemistry v1), kept as the migration fixture and refused by the registry. That
  is accurate: the two reserved `FieldSpec`s move the registry digest. `v1/` was recorded on Linux per
  `f3c0090`'s message (environment not re-verified by me).
- The commit claims I checked: "Shipped worlds build no rows" (true: `rows=()` defaults everywhere and no `src`
  caller passes rows); "EMPTY_SEM" gone from both sides (true, and the brief's grep is clean); `STATUSES` now unused
  (true, A3).
- Size: `intent_log.py` is 488 lines, `simulation.py` 380. I didn't rerun `lint_sizes`; the gate does.
- The experiment for A1 is in `scratchpad/review_architecture/tree/tests/test_zz_probe.py` (a copy, not the
  worktree).
