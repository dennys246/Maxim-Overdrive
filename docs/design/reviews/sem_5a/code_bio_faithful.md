# Code review, Bio-faithful integration: `phase1/sem-5a` at f3c0090 (diff `origin/main...HEAD`, base 6e48771)

**Summary.** The core half is sound in its shape. Lanes are digested at §4.1's step 4, after the per-tick slot (step 3)
and before physics (step 6). Lane digests stay host-side: `TickReport.lanes` reaches the recorder and replay only, so no
NPC is handed a value it couldn't sense. Producers are the closure over the laws' declared reads and writes. The code
makes no Maxim change and needs none, so no Phase 3 row is missing. The problems are in what replay can report about
the lanes an NPC will later bind. That report is the evidence O191's "refuse if bound" rule will read. In two cases,
both run here, replay loses a lane divergence. With an added or dropped row, a divergence after the last `lane_chains`
line is invisible and replay reports `exact == True`. Lesson 74 says that case is "unnamed" and so counted bound; it is
not. And replay keeps only the first set of named lanes, so a bound lane that diverges after an unbound one is never
named. Separately, the registry reserves `contact_exchange` as not saved, which contradicts its owner section.
**Counts: 0 BLOCKER, 3 SHOULD-FIX, 2 NIT.**

### BF-1 SHOULD-FIX: `src/simcore/host/replay.py::_Lanes.compare` — with differing lane sets, a stimulus divergence after the last `lane_chains` line goes undetected and replay calls itself exact; lesson 74 says that case is caught

**Failure scenario.** This happens after `phase1/agents`. A log records an NPC with bound lane `skin_warm`. The
replaying build adds a new row, `noci_heat`, which is the change §5 promises "keeps goldens green". In that build, a
rounding fix moves `skin_warm` by one quantum from tick 103 without a `derivation_version` bump, which is BIO-1's case.
Because the lane sets differ, `_Lanes._same` is False and the combined `lanes` hash is never compared. The next
`lane_chains` line would be at tick 201, so in a 105-tick log nothing records a difference. Replay returns
`lane_difference=None`, `lanes=()`, `exact=True`. O191 item 3 says an unnamed difference counts as bound, but that rule
can't fire, because no difference exists in the result. The NPC's tier-2 rerun is then built on stimuli it never lived,
and replay certifies it as exact.

**Evidence (run).** Copied from `git archive HEAD` to `<scratchpad>/review_bio/tree`. I ran
`review_bio/probe_added_row.py` against the tree's own helpers (`tests/test_sem_lanes.py::_recorded`, `_replayed`):

```
same lanes, nudge@103:  exact=False lane_difference=103  lanes=()         sem=()
added row,  nudge@103:  exact=True  lane_difference=None lanes=()         sem=('lanes.extra',)
added row,  nudge@50:   exact=False lane_difference=101  lanes=('probe',) sem=('lanes.extra',)
```

The commit message of ae196b2 claims that replay "holds `exact` to no lane difference". That is false whenever the
lane sets differ. Lesson 74 (`docs/lessons/74-unnamed-lane-differences-count-as-bound.md`) lists "whenever an added row
makes the combined hash differ on every tick" among the cases left *unnamed*, and so counted bound. In the code that
case is undetected, not unnamed. `sem_stimuli.md` §5 ("Replay names the first tick the combined chain differs (when both
list the same lanes)") states the gap without saying how it is decided. `test_an_added_row_is_reported_and_stays_green`
covers only an unchanged lane.

**Fix (unverified).** The replaying world digests every lane the log lists whenever the log's lanes are a subset of its
own with equal keys, which covers an added row. So replay can build `Chains` over the *log's* header lanes, fed only
those digests, and compare the combined hash on every published tick. Do the same over the intersection when a row was
dropped, which needs the recorded per-lane chains. Where a set can't be compared, mark the unchecked tail as a
difference no lane names, so O191's bound rule applies, and never return `exact`. Then correct lesson 74's third case.
Plant: the added-row, nudge-at-103 case above must be inexact.

### BF-2 SHOULD-FIX: `src/simcore/host/replay.py::_Lanes._differs` — only the first named set is kept, so a bound lane that diverges after an unbound one is never named

**Failure scenario.** Unbound lane `a` diverges at tick 50, and bound lane `b` diverges at tick 150. Tick 101's
`lane_chains` names `a`. Tick 201's names `a` and `b`, because chains are cumulative within a segment, but
`self.named = self.named or names` keeps `('a',)`. The agent line reads `Replay.lanes == ('a',)`: one named lane, and
it is unbound. So it rules "inexact, goes on" instead of refusing for `b`. The `Replay` docstring ("the lanes named as
differing there or later") promises more than the code keeps. `sem_stimuli.md` §5 ("the lane whose `lane_chains` first
differ") states it the code's way, and that is the root: deciding whether a bound lane differs needs every differing
lane, not the first.

**Evidence (run).** `review_bio/probe_later_lane.py`, 260 ticks, two probe rows:

```
A@50, B@150:  exact=False lane_difference=50  lanes=('a',)
B@150 only:   exact=False lane_difference=150 lanes=('b',)
```

**Fix (unverified).** Accumulate the union of named lanes (`self.named = tuple(sorted({*self.named, *names}))`). Reword
§5 to "every lane whose `lane_chains` differ, with each one's first named tick". Add a plant with two lanes diverging at
different intervals.

### BF-3 SHOULD-FIX: `src/simcore/core/fields.py::FIELDS` (`contact_exchange`) — reserved as neither saved nor digested, against its owner section, which says "saved"

**Failure scenario.** `sim_core.md` §5.1, which owns this contract, says `contact_exchange` is "written by contact each
tick it runs, read and reset by the solid law at its physics step, **saved**, and booked by the ledger when it lands".
With `physics_every = 5` (T3), contact writes on ticks 1 to 4, and the solid law reads at tick 5. The exchange is
therefore carried across ticks. The registry entry instead says `saved=False, digested=False`, with the reason "rebuilt
each tick from carried state", and `docs/generated/fields.md` publishes "no | no". 5b and 6.1 build the store from the
registry. If they follow it, here is what happens when an NPC's hand rests on 70 °C steel. The skin has taken its share
of the exchange (`sem_stimuli.md` §4.6's T16b world half). A save at tick 3 drops the object's pending share, so a
reload runs a different world: the energy isn't conserved, and the "a save anywhere reloads bit-identical" claim in
`sem_stimuli.md` §5 fails. Two runs that differ only in pending exchange also digest equal until the physics step.

**Evidence.** `fields.py` lines 92 to 102 (the comment, and `False, False` in the saved and digested positions,
matching the fuel tables' `saved, saved` at line 83). `sim_core.md` around line 144. `radiant_emitters`' "rebuilt each
tick" may be right: `sim_core.md` §5.1 says only that it holds rows keyed `(writer, …)` summed in key order. I didn't
settle that.

**Fix (unverified).** Mark `contact_exchange` saved and digested, as §5.1 says. Or, if the author holds it is rebuilt
each tick, take that to §5.1's owner first. The registry must not settle a contract the design states otherwise.

### BF-4 NIT: `src/simcore/core/stimuli/lanes.py::Row` — the row seam takes the cell grid, and its one implementation reads "a cell"

**Defect.** `Row.values(grid: MaterialGrid)` is read under `grid.reading(reads=...)`, which gates fields but not
location. `tests/_rows.py::ProbeRow` returns `grid.temperature[grid.cell_of(point)]`, the value of the cell under a
point. CLAUDE.md ("none of them reads 'a cell'") and `bodies.md` §289 ("`FieldReader`, never a cell") forbid that for
any consumer. Every v1 row in `sem_stimuli.md` §2.2 (`tissue_temperature`, `core_temperature`, the held-thing rows)
reads body state through the `FieldReader` (L7), not cells. O191 item 4 makes the probe test-only, and `boundaries.md`
§4.4 calls such probes lab instruments (ANALOG), so nothing reaches an NPC today. The risk is precedent: the agent line
implements `Row` as the type the core already digests, and copies point-in-cell sampling.

**Fix (unverified).** One docstring line on `Row` and `ProbeRow`. It should say the probe is a lab instrument (ANALOG,
§4.4), that a stimulus row's `values` are its model's reduction over sites in metres through the `FieldReader`, and that
`values(grid)` is replaced when `schema.py`'s rows land (`phase1/agents`).

### BF-5 NIT: `src/simcore/core/physics.py::Physics.run_tick` — a per-tick law's `stable_dt` is neither honoured nor refused

**Defect.** `run_tick` runs each per-tick law once over `tick_seconds` (0.1 s at T3) and never consults `stable_dt`,
which the `Law` protocol requires. §4.1 says step 3 holds "contact and tissue *substeps*", and §7.2 puts those
substeps inside the law ("its own termination and substeps"). Here is a tissue law that declares an honest explicit
bound and relies on the orchestrator to respect it. Its 0.1 mm layer gives dx²/2α ≈ (1e-4)²/(2 × 1.4e-7) ≈ 0.036 s
(*derived*, rough, with α for skin from memory, **M**). That law would run unstable at 0.1 s with no error. That is the
receptor-depth temperature §1 builds the whole split on. The work counter books "one substep" whatever the law does
inside. The order is "tuple order" (`sim_core.md` §5), while §4.1 says contact, tissue, needs, then couplings, "each in
name order". The two agree only if 5b's tuple is built that way, and nothing checks that.

**Fix (unverified).** Refuse at construction a per-tick law whose `stable_dt` is below `tick_seconds`, or document that a
per-tick law owns its substeps and returns `inf`. Put a checklist item on 5b for the §4.1 order of its tuple.

## What I checked

- **§4.1 order:** `Simulation._run` applies the records, runs `exposure.end_tick`, then `run_tick` (step 3), then
  `_lane_digests` (step 4), then physics (step 6). The test `test_a_lane_is_digested_every_tick_before_physics...`
  holds it. A quiet tick digests at rest, which is the same state. A per-tick law makes every tick open a window,
  consistent with "the laws run every tick, whatever an agent's cadence" (§7.1).
- **No value an NPC couldn't sense:** `TickReport.lanes` is read only by `host/recorder.py`, `host/replay.py` and
  `host/lane_chains.py`. The membrane (`adapters/sem/`) is untouched. Shipped worlds build no rows
  (`test_the_shipped_world_builds_no_lane...`).
- **Producers closure** (`lane_key`) and its two-hop test. A law aside or downstream doesn't enter the key. That's
  right for D13.
- **Reserved seams** against §7.1: the key for `radiant_emitters` matches `(writer law, object id, primitive id)`. For
  `contact_exchange`, see BF-3.
- **The prior Bio delta findings** (`reviews/sem_5a/delta_bio_faithful.md`): D-BIO-1's clause is in §5 and O191, and
  D-BIO-3 and D-BIO-4 are folded (§4.4 now says "reaches", and the checklist plants the `BoundFrame` version). For
  D-BIO-2, the known gap's `closes_at` still doesn't name the BD3 item, which is outside this lens's code scope and
  left as recorded.
- **Cut rationale:** the T4, T5 and T11 receipt gates moved to the checklist "The agent line's PR". The painless-wood
  evidence is at checklist lines 986 to 989.
- **Maxim:** no call into Maxim, no workaround, and no new Phase 3 need. Nothing in the diff asks Maxim for anything,
  so "search before proposing" doesn't apply. I didn't fetch Maxim's `origin/main`.
- **Not checked:** quiet-tick chaining (Determinism N1, already recorded), performance of opening a cell window every
  tick, and the golden's re-recording.
