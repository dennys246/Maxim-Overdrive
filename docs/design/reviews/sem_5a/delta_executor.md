# Executor, contract round delta

Diff read: `git diff 551a243~1 551a243 -- . ':!docs/design/reviews/sem_5a/contract_*'`, against the code at 551a243
(`src/simcore/host/intent_log.py`, `replay.py`, `recorder.py`, `tests/test_replay.py`, `tests/test_intent_log.py`,
`src/simcore/core/schema.py`) and the O191 record. `scripts/lint_standards.py --base cc227aa` (the merge base) passes at
551a243: `PASS (0 finding(s))`. Word counts (`wc -w`, cc227aa → 551a243): `sem_stimuli.md` 5887 → 5887,
`boundaries.md` 10645 → 10644, `sim_core.md` 3756 → 3755, `bodies.md` 5390 → 5384, as the README says.

The files the checklist names exist: `src/simcore/host/intent_log.py` (`read_log`, `SEM_SLOTS`, `EMPTY_SEM`,
`WORLD_KEYS`, `INTENT_LOG` at version 0), `replay.py` (`Replay.sem`, `replay(log, simulation, *, environment)`),
`recorder.py` (`_TICK_LINE_BYTES`, `header_of`), `tests/test_replay.py` (`GOLDEN` = `replay/v0/alley.log`, 21 lines, 14
ticks), `src/simcore/core/fields.py`; `Format` has a `migrations` registry for held-by-others formats (`schema.py`).

## Round-1 statuses

| Finding | Status | Where checked |
|---|---|---|
| E1 BLOCKER (no lane can exist in 5a) | **fixed** | `sem_stimuli.md` §5's row-lane bullet (a row per row the world is built with, a test-only row's probe points); checklist "Digest plants 5a can build" (a test row passed at construction to both worlds); O191 item 4. Buildable: `replay` takes a caller-built `Simulation`, so the replaying world can carry the same row. |
| E2 (unbound law swap stays green) | **fixed** | §5: "A law change is refused by the world part first"; the checklist's two-hop producer plant is now a key test. |
| E3 (lane mismatch's effect on `Replay`) | **fixed** | §5's replay bullet: inexact, names lane and tick, goes on; changed-key lanes reported, not compared. A residual hole is N1 below. |
| E4 (v0 log with non-null `lanes`) | **fixed** | `sim_core.md` §14 "Versions" (`bad_shape`); checklist 5a's migration item, with a gate row. |
| E5 (registry reservation breaks `v0/`) | **fixed** | checklist 5a's migration item: `v0/` stays as the reading fixture, refused `content_mismatch: registry`, `v1/` recorded on ubuntu-26.04 (O153 (2) names that image). A residual is N6. |
| E6 (stale "§5's slot" in `sim_core.md` §5) | **fixed**, but the fix dropped a contract: N3 | `sim_core.md` §5. |
| E7 (tick-line cost) | **fixed** | O191 item 2: one combined hash per published line, per-lane chains at ≥100-tick intervals; the per-NPC measurement is an item in "The agent line's PR". A 5a-side residual is N5. |
| E8 (`constants` filling step) | **fixed** | `boundaries.md` §6.3 links checklist "The SEM stimulus laws". |
| E9 (two meanings of v0) | **fixed** | `bodies.md` §6.1: "A vocabulary-v0 log". |
| E10 (v1→v2 only outside the owner) | **fixed** | `sim_core.md` §14: "v2 … migrates v1 alike". |
| E11 (empty `owner_section`) | **fixed** | O191 front matter names `boundaries.md` §6.3; the index regenerates clean (lint pass). |
| E12 (line over 120) | **fixed** | the `constants` item is reflowed; its lines are 97–117 characters. |

## New findings in the fold

### N1. SHOULD-FIX: an equal-key lane's divergence goes undetected whenever any key differs, or in a log's last <100 ticks
**Where:** `sem_stimuli.md::§5` ("replay names the first tick the combined chain differs, when every key matches, and
the lane, and goes on"); `sim_core.md::§14` (`lanes`, `lane_chains`).

**The defect:**
- A published line's `lanes` is one hash over all chains in header order. If any lane's key differs or is on one side
  only (a row added: "keeps goldens green"), the recorded `lanes` can never equal the replay's, and replay can't take
  out the changed lane's chain. Equal-key lanes are then compared only at `lane_chains` lines: a segment's first
  published line, and then lines at least 100 ticks apart.
- The log has no `lane_chains` on its last line, so a divergence in the trailing window (up to 99 ticks) is never
  compared lane by lane. With two or more lanes, replay also can't name *which* lane differs there, though §5 and
  O191 item 3 promise it names the lane.
- The golden is 14 ticks. After any row is added, an equal-key lane in it is checked at tick 1 only.

**Failure scenario:** the agent line adds a row (reported, green by contract), and in the same change an equal-key
lane's reduction moves at tick 5. The combined chains already differ from tick 1 because of the added row, and
`lane_chains` exists only on tick 1. Replay reports the added row and nothing else. `Replay.exact` is decided by the
world digests alone, so it is true while a lane diverged. 5a's own plant doesn't hit this, because it has one lane
and equal keys.

**Why not BLOCKER:** no shipped world has a lane until the agent line, and the interval is the owner's ruling (O191
item 2). But this is the format being frozen now, so the owner should see it. Possible fixes (unverified): a
`lane_chains` on the segment's last published line, or a combined hash over equal-key lanes only, which needs the
header's keys at write time and is known there. That choice is the owner's.

### N2. SHOULD-FIX: per-NPC lanes "keyed on `join` … logged from then" contradicts the header-order chain rule
**Where:** `sem_stimuli.md::§5` ("Per-NPC lanes are keyed on `join` by the step that builds them, and logged from
then"); `sim_core.md::§14` ("`lanes` hashes all chains in header order"); `checklists.md::Step 5a` ("the reader
refuses a lane chain the header doesn't list").

**The defect:** a lane keyed at a mid-segment `join` isn't in the header, which was written at the segment's start.
The v1 reader that 5a builds will refuse its chain, and `lanes` has no header order to hash it in.

**Failure scenario:** the agent line's first NPC joins at tick 40. Either the recorder writes a line its own reader
refuses, or the step bumps a format that 5a has just frozen, without the contract saying a bump is the plan.

**Fix (unverified):** state at §14 that per-NPC lanes need a later version (or a `join` line that extends the lane
list). Otherwise, drop "logged from then" until the step that builds per-NPC lanes defines it.

### N3. SHOULD-FIX: the fold of E6 drops the physics law tuple's header contract
**Where:** `sim_core.md::§5` (now "The header records the tuple in its world part (`boundaries.md` §6.3)") and
`boundaries.md::§6.3` ("Every version").

**The defect:** the removed sentence stated that the tuple is recorded in order, with each law's `name`, `version`
and cadence, and that "A log recorded under another order is refused". §6.3 states that only for "each body, need and
coupling law". Heat, damage and the toy producers of the 5a plants aren't any of these. After the fold, no design
section owns the physics tuple's header entry or its order refusal. The code still enforces both: `intent_log._LAW`,
`HEADER.laws` ("the law tuple, in order"), and `tests/test_intent_log.py::test_the_header_carries_the_law_tuple_in_order_and_each_data_file_by_logical_name`.
`sem_stimuli.md` §5's "A law change is refused by the world part first" now leans on an unstated rule.

**Failure scenario:** a later edit to §6.3's "Every version" (5b's or K1's `kinematics`, which `kinematics.md` §10
says joins the tuple) reads the list as complete and treats a physics law reorder as non-breaking.

**Fix (unverified):** in `boundaries.md` §6.3, say "each law in the tuple (`sim_core.md` §5), body, need and coupling
laws included", or restore the sentence at `sim_core.md` §5 without the "slot" wording.

### N4. SHOULD-FIX: the `derivation_version` plant can't go red as written
**Where:** `checklists.md::Digest plants 5a can build` ("its `derivation_version` bumped is reported in `Replay.sem`
(plant: restore `EMPTY_SEM` in `replay.py`)").

**The defect:** `replay.py` computes `found["sem"] = _differ(log.header.sem, EMPTY_SEM)`. In a v1 log with a test row,
`sem.lanes` is filled, so comparing against `EMPTY_SEM`'s nulls always reports `lanes`, bump or no bump. Under the
plant, a test that asserts "`lanes` is reported" stays green. Verified by reading `replay.py::replay` and
`_differ`; I didn't run it, because there is no v1 code yet.

**Failure scenario:** the session writes the test, applies the plant, sees it still green, and either loosens the
plant or ships a guard that can't fail.

**Fix (unverified):** pair the bump with a control, the same row unchanged gives `Replay.sem == ()`, which goes red
under the plant. Or have `Replay.sem` name the lane, and assert the name.

### N5. SHOULD-FIX: 5a's tick line outgrows the writer's reserved bound, and the checklist puts the measurement at the agent line
**Where:** `checklists.md::Step 5a` (row lanes; `lanes` and `lane_chains`) against `checklists.md::The agent line's PR`
("the tick line's bytes with per-NPC lanes, measured against `_TICK_LINE_BYTES`"); `recorder.py::_TICK_LINE_BYTES`.

**The defect:** `_TICK_LINE_BYTES` is a module constant, the longer of two lane-less `tick_line`s. 5a adds a 64-hex
`lanes` to every published line and a named `lane_chains` list to some lines. Any world with a lane (the test row)
then writes tick lines past the bound that `Recorder.step` reserves against `MAX_LOG_BYTES`. That is the bound the
step 6c delta round's Wire D1 fixed. `test_a_crashed_ticks_line_fits_the_writers_bound_on_a_tick_line` builds a
lane-less line, so it stays green.

**Failure scenario:** a test-row log near 64 MiB ends past its budget. The 6c guard keeps passing.

**Fix (unverified):** a 5a checklist item: the bound is computed from the header's lane names (the longest
`lane_chains` line), with a test on a line that carries lanes.

### N6. SHOULD-FIX: the cross-environment known gap now describes a golden that doesn't exist, with v0's numbers
**Where:** `docs/known_gaps/replay-across-environments-checks-no-outcome-class.md`.

**The defect:** the gap now says the golden is "`v1/alley.log` from 5a, recorded in ubuntu:26.04". At 551a243,
`tests/fixtures/replay/` holds only `v0/`. "Measured so far: the golden's 14 digests … an arm64 recording differs …
in tick 3's digest alone" are v0's measurements, now attributed to v1. No checklist item re-measures them on `v1/`.
The rule is that a known gap carries its true numbers.

**Failure scenario:** the gap's numbers stay stale after 5a records a `v1/` of different length or content, and the
generated `known_gaps.md` states them as measured.

**Fix (unverified):** keep the v0 wording until 5a's code commit. Add the re-measurement on `v1/` to the 5a migration
item, beside "the replay known gap names it".

### N7. NIT: the briefs' "`v1/` from 5a" assumes 5a merges first
**Where:** `next_steps/imagination_budget.md` (items 5 and the file list), `chemistry_v1.md`, `6_1b_torch_pilot.md`.

"Its newest directory" is the right rule. The parenthetical "`v1/` from 5a" is false for any of these that merges
before 5a (imagination budget is gating now), and a reader may try to re-record a `v1/` that doesn't exist.

### N8. NIT: the published-only chaining rule left the contract text
**Where:** `sim_core.md::§14`, `sem_stimuli.md::§5`.

The old texts said "per published tick" and "null unless published". The new ones say "Each tick" and "A published
line's `lanes`", and don't say whether a chain advances on an `unpublished` tick or what an unpublished line carries.
The README states the rule ("an unpublished or rolled-back tick's line carries `lanes: null`"), but the README isn't
an owner. The format fixture will freeze whichever choice the builder makes.

### N9. NIT: "100 or more ticks after the last" doesn't fix which line carries `lane_chains`
**Where:** `sim_core.md::§14`.

As written, the writer may put `lane_chains` on any published line 100 or more ticks after the last one, so two
writers can produce different bytes for one run. "The first published line at least 100 ticks after" pins it.

### N10. NIT: the inverted plant wording
**Where:** `checklists.md::Digest plants 5a can build` ("plant: compare no lanes, and it goes green").

Elsewhere in the repo, "it goes red" means the test goes red. Here "goes green" means the replay goes exact, so the
test goes red. Say "and the test goes red".

### N11. NIT: "the NPCs' site sets from 5b"
**Where:** `sem_stimuli.md::§5`.

§11.1 gives `schema.py`'s rows and site sets to `phase1/agents`, and 5b builds no row, so no NPC row lane exists at
5b. "From the agent line" matches §11.1.

### N12. NIT: two pieces of evidence were deleted, not moved
**Where:** `sem_stimuli.md::§7` (contact's "rebuilt each tick, painless 90 °C wood hurts at 0.4–2.35 s, **D**") and
`sim_core.md::§8` ("A re-ignite at a new radius misses").

`grep -rn` finds neither anywhere outside `reviews/`. The first is derived evidence for a design choice (the carried
sub-mesh). The README calls these cuts "rationale clauses", but the derived number now exists nowhere.

### N13. NIT: BD3's strict red gate has no step that writes it
**Where:** `checklists.md::The SEM stimulus laws` ("held by a strict red gate until then").

"Until then" means the gate exists before the first body, but the item sits in the laws' list, which is built with
the first body. No step is named to write the gate now.

### N14. NIT: receipts are "each versioned" in §11.1 but ride `BoundFrame`'s version in §5
**Where:** `sem_stimuli.md::§11.1` (the `phase1/agents` row) against `§5` ("`BoundFrame` (a receipt's format rides its
version)").

## Counts

Round 1: 12 findings, all **fixed** (E6 with a new defect, N3). New: 0 BLOCKER, 6 SHOULD-FIX (N1–N6), 8 NIT
(N7–N14). N1 and N2 are format consequences of the owner's O191 item 2 and the per-NPC lane wording. Under the stop
rule they fold without another round. I flag N1 for the owner because it touches a ruling.
