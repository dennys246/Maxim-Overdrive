# Delta round 2, Bio-faithful integration: `phase1/sem-5a`, fold `cd165af..078f79a`

**Summary.** The fold fixes what this lens found in the replay. An added row no longer hides a lane that moved, and
every lane that differs is now named. I reran both of my original probe scenarios on a copy of 078f79a. I also
planted each fix's removal and watched its test go red. `contact_exchange` now matches its owner section. BF-4's
docstring is in. BF-5 is deferred to a checklist line under Step 5b. The fold leaves two new problems, both in what
the agent line will build on. First, nothing states how O191's bound rule reads the new "unchecked tail". Second, the
quiet-tick path runs a per-tick law that writes no cell field as no writer at all, and that covers every per-tick law
5b will build.
**Counts: 0 BLOCKER, 2 SHOULD-FIX, 0 NIT.**

## Fold status of my findings (set from the tree at 078f79a)

| Finding | Status | Evidence |
|---|---|---|
| BF-1 added row hides a lane that moved after the last `lane_chains` line | **fixed** | `replay._Lanes` builds `Chains` over the log's lanes that kept their keys. `_whole` holds whenever every lane in the log kept its key, and an added row doesn't break that. Probe (`delta2_bio/probes/probe.py`), "added row, nudge@103": `exact=False diff=103 sem=('lanes.extra',)`. My round-1 run gave `exact=True diff=None`. Plant: the combined-hash comparison disabled made `test_an_added_row_keeps_the_combined_chain_compared_on_every_tick` go red, and restoring it made the file pass (43 passed). Lesson 74's third case and §5 are corrected. |
| BF-2 only the first named set kept | **fixed** | `_Lanes.named` is now a set, extended at each differing line. Probe, "a@50 b@150": `lanes=('a', 'b')`. Plant: keeping only the first set made `test_every_lane_that_differs_is_named_not_only_the_first` go red. §5 now reads "It names every lane whose `lane_chains` differ". |
| BF-3 `contact_exchange` neither saved nor digested | **fixed** | `fields.py::FIELDS` gives it `True, True`, and `docs/generated/fields.md` shows "yes \| yes". The comment cites `sim_core.md` §5.1, which says "saved" (line 144). `radiant_emitters` stays "rebuilt each tick", which §5.1 doesn't contradict. |
| BF-4 `Row` seam reads "a cell" | **fixed** | The `lanes.py::Row` docstring marks the probe as a lab instrument (ANALOG) and says a sense's row reads a reduction over a volume in metres, never "a cell". `tests/_rows.py`'s module docstring already said the probe is test-only. |
| BF-5 a per-tick law's `stable_dt` is neither honoured nor refused | **deferred** (reason: no per-tick law exists on the shipped path; `DEFAULT_LAWS` has none. Trigger: 5b builds the first per-tick law) | `checklists.md` "Step 5b" (line 320) asks for a stability check at `tick_seconds` and a test that §4.1's order is the law tuple's. The `Physics.run_tick` docstring states the gap and points at that line. Both halves of BF-5 are carried. |

## New findings

### D2-BF-1 SHOULD-FIX: `src/simcore/host/replay.py::Replay.lanes_unchecked_from`: an unchecked lane tail is neither a "difference" nor "named", so O191's bound rule, as written, lets an NPC rerun over stimuli no comparison reached

**Defect.** O195 item 1 makes an unchecked tail "inexact". It also says O191 item 3's rule for an *unnamed difference*
still stands. But an unchecked tail records no difference. `lane_difference` stays `None`, `lanes` stays `()`, and
only `lanes_unchecked_from` is set. Nothing in O195, `sem_stimuli.md` §5, lesson 74, the `Replay` docstring or the
checklists says how the bound rule reads `lanes_unchecked_from`. I grepped `docs/` and `src/` for `unchecked_from` and
"unchecked tail". The only hits are the code, the README fold note and O195's own text. Lesson 74's principle ("a
replay that can't name a lane must assume the NPC lived it") points to "refuse when bound", but the rule as stated
keys on a difference.

**Failure scenario (agent line).** An NPC binds lane `a`. The replaying build bumps row `b`'s `derivation_version`. A
rounding change also moves `a` by one quantum from tick 103, without bumping `a`'s version. Probe on 078f79a: a
two-lane log of 105 ticks, replayed with `b`'s key changed and `a` nudged from 103. It gives
`exact=False lane_difference=None lanes=() lanes_unchecked_from=102 sem=('lanes.b',)`, the same result as the unmoved
replay. `b` is reported because its key changed, and `b` is unbound, so that report is allowed. The agent line then
applies O191 item 3 as written. It looks for a difference no lane names, finds `lane_difference is None`, and treats
the result as "inexact, goes on", like an environment mismatch. The NPC's tier-2 rerun then runs ticks 102 to 105 on
stimuli no comparison reached, and in this case they did differ. This is BF-1's harm, moved from "exact" to
"inexact but not refused".

**Fix (unverified).** Put one sentence in the owner section, `sem_stimuli.md` §5. It should say that an unchecked tail
counts as an unnamed difference from `lanes_unchecked_from`, and so as bound whenever any lane in the log is bound.
Or have `Replay` carry that tick into a field the bound rule already reads. Add a line to the agent line's checklist
that plants this case. This is wording on one contract, so it folds now, before `phase1/agents` reads it.

### D2-BF-2 SHOULD-FIX: `src/simcore/core/physics.py::Physics.run_tick` (`cells=False` branch) with `simulation.py::Simulation._ticking_cells`: a per-tick law that writes only non-cell stores runs as no writer, and that covers every per-tick law 5b plans

**Defect.** `_ticking_cells` is true only when a per-tick law writes a *cell* field or may make Topology requests.
Otherwise `run_tick(cells=False)` runs the law under `grid.reading(reads=law.reads)`. That is the read-only narrow,
with writer `None` and no token. It also skips `_step_with`'s `reads is None` check. The comment says "the law writes
no cell field and requests nothing", but having no cell writes doesn't mean having no writes. `bodies.md` line 290
says the per-tick body laws write "its own stores, and declared exchange fields, each with one writer". Contact writes
`contact_exchange`, which is a table and not a cell field, and which this fold has just made saved and digested
(BF-3). So 5b's contact, tissue and needs laws are exactly the laws this branch sends down the read-only path. CLAUDE.md
says "Every write happens inside the write window, as a writer the field registry declares, holding its token". That
rule then holds for those laws only if 5b notices this branch and changes it.

**Failure scenario (5b).** 5b adds the contact law. It writes `contact_exchange`, with `writes=("contact_exchange",)`,
and is declared its writer in the registry. `_ticking_cells` is False, so on every tick without physics or a
cell-editing record (four of every five at T3), the law steps with no writer token. Then one of two things happens.
If the table store is gated like cells, the declared writer is refused on four ticks in five. If it isn't gated, the
exchange an NPC's skin is coupled to is written outside the ownership model, and `test_a_law_reads_and_writes_only_what_it_declares`
can't see it. Neither outcome shows today, because no per-tick law writes anything. The new checklist line under Step
5b points the wrong way here: it asks only that "one that writes no cell field leaves a quiet tick's cell window
unopened", and says nothing about that law's token.

**Fix (unverified).** Decide which writer a per-tick law that writes non-cell stores runs as on a tick without a cell
window. One option: narrow to its token in a window that holds no cells, as `writing(cells=False)` already opens one.
The other: state in `sim_core.md` §5.1 that such laws hold a store token outside the grid gate. Then make the Step 5b
checklist line test that the law's declared non-cell write lands under its token on a quiet tick. If this is deferred
rather than folded, the trigger is 5b's first per-tick law, and the checklist line must name it.

## What I checked

- Probes on `git archive 078f79a`, using the tree's own helpers (`tests/test_sem_lanes.py::_recorded`, `_replayed`):
  - added row: nudge at 103 and nudge at 50;
  - two lanes diverging at 50 and 150;
  - a dropped lane, with `a` still and with `a` moved;
  - both keys changed;
  - a single lane dropped;
  - a 101-tick log ending on a `lane_chains` line, which correctly gives `unchecked_from=None`.

  The cases where every key changed, or the only lane was dropped, give `exact=True` with the lanes in `sem`. That
  matches §5 ("a lane in one header only or with a changed key is reported"), and those lanes are refused when bound.
- Producers (O195 item 2): the probe row now lists `damage.loads` and `damage.thermal`, through Topology's
  `material`. That is right for D13. The closure's two-hop and requester tests read correctly.
- `Row`, `ProbeRow` and the membrane: nothing in the fold hands an NPC a value it couldn't sense. `TickReport.lanes`
  is still host-side only. The new `host-reaches-no-maxim` sources cover `lane_chains`, `log_step` and
  `intent_log_v0`.
- Maxim: the fold makes no call into Maxim and no proposal to it, and needs no new Phase 3 row. I didn't fetch Maxim.
- Not checked: the golden re-recording, the known gap's arm64 numbers (E5), and the `intent_log` and `log_step` split.
  Those belong to other lenses.
