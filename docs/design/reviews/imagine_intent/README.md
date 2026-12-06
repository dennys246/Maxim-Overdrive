# Step 6b's review: `imagine` as an intent kind

The step's brief is `docs/plans/next_steps/6b_imagine_intent.md`; the rules every step follows are
`docs/plans/next_steps/rules.md`. The diff reviewed is `phase1/imagine-intent` against `origin/main`.

## Lenses

Executor, Architecture, Wire integrity and Trust boundary (imagined geometry is untrusted input). Each reads
independently; their reports are kept here verbatim, one file per lens and round.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## What the author flags for the reviewers

- **One judgement, two callers.** `imagination.judge` is stage 2 (the applier calls it inside the tick's window) and,
  after `parse`, the spike's validator (`validate`, at rest). It writes nothing; `requests` turns a judged object into
  Topology requests and judges nothing. `place` is gone.
- **Check order moved for one case.** Stage 1 now refuses a malformed origin or primitive, or an empty listing,
  before stage 2's name clash; `place` judged the clash first. On a world with regions, a spec with both faults now
  gets the malformed code, not `name_taken`. On the spike's empty scene the order can't differ, and every check
  after the clash kept `place`'s order (materials and air interleaved per primitive, then extent, ownership, mass,
  occupancy, too small), so the corpus verdicts are unchanged.
- **The corpus test** (`tests/test_imagination_corpus.py`, slow tier, about 75 s) replays the 26,041
  (spec, offset, spacing) calls the two stages' committed pipelines made (`tests/_spec_corpus.py`, which reruns the
  spikes' own conversion) and compares a digest of the sorted verdicts with what `place` gave at 2109aa1, recorded
  from an untouched checkout. The fixture holds the digest and the counts, not the 4.4 MB list. The collector's call
  set was cross-checked against the real `classify` and `check_attempt` with `place_verdict` instrumented (10,145 and
  4,770 calls, no difference); its M3 half-cell and 0.2 m calls are a superset. The corpus never reaches an occupied
  grid or a name clash (every call is an empty scene).
- **`place_verdict` shares one empty grid per spacing** (`protocol._judging_grid`), safe because `validate` writes
  nothing; replaying the corpus fell from 339 s to 40 s.
- **The per-record batch.** `Physics.resolve_loads` runs the per-record laws on the state the record found, then
  applies the record's stage-2 requests and every law's edits as one Topology batch. With one per-record law and no
  action that has both, nothing shipped changes; the destroyed-cell cross-check now sums over the batch.
- **One budget.** Stage 2 judges against `imagination.DEFAULT_BUDGET`; stage 1 takes the caller's budget but holds
  only its primitive count and name length (stricter there is possible, looser is refused at stage 2), while extent
  and mass are always the default's (delta DA2). No per-actor budget and no header digest yet (6c's header,
  `boundaries.md` §6.3).
- **An imagine record's target is the object's name**, so an imagined name must also be an identity key. (Corrected
  by round 1 T4: `REGION_NAME` already refused `:`; the real narrowing was names of 65 to 128 characters under a
  name budget above 64, and the fold caps `Budget.max_name_chars` at 64, so stage 1 can't accept one.)
- **Fuzz reach is counted per example now** (`tests/test_extremes.py`): the old counts were calls, several per example.
  Main at 2109aa1 measured 24% / 18.5% / 3.5% per example (constructed, valid, masked); this branch 30.5% / 23.5% /
  2.5% on its own examples. The floors are 20% / 15% / 2%; masked sits at 2.5% against 2%.
- **Guards proved by planting** (each red, then restored): the batch split in two (bumps twice), a refused imagine
  that leaves a primitive painted, the record's target check removed, stage 2 on a 50 kg budget, occupancy skipped,
  and a mass off by one part in 10¹⁵ (the corpus digest). The first versions of two tests stayed green under their
  plants (the leftover paint, the budget) and were strengthened.
- **The brief is wrong about `m5_golden_recorder.py`:** it runs only inside a `git archive c6d4f10` (its header),
  where `place` and `World.advance` exist, and never steps; it is left unchanged. `burn.py` moved to records and still
  matches its committed golden (`burn.check_engine`).
- **Files beyond the brief's list:** `src/simcore/core/grid.py` (round 1's E2 fold, on the owner's ruling: the
  region cap made public), `tests/_spec_corpus.py` and `tests/fixtures/imagination/` (under `tests/`),
  `tests/_imports.py` (an unused name the core's list no longer needs), and CLAUDE.md's line on imagined objects
  entering through `place`, rewritten on the owner's ruling (2026-12-06), beside the sentence the brief names.

## Round 1: the author's fold notes

The four reports are `round1_*.md`, committed verbatim before the fold (6e9d2d9). Each finding's status is the delta
round's reviewers' (O25); this table is the author's account of what the fold did.

| Finding | Fold |
|---|---|
| E1 | `test_stage_2_holds_a_hand_built_imagine_to_the_worlds_count_and_name_budget`: a hand-built `Imagine` of 33 primitives through `step` is refused `over_budget`; red with `judge`'s count check deleted. |
| E2, T1 | The owner's ruling (2026-12-06): `grid._MAX_REGION_ID` becomes the public `grid.MAX_REGION_ID` (a file beyond the brief), and `judge` refuses a full region table with `out_of_range` before any request, so the tick and its other records stand: `test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` (red with the check removed). |
| A1 | The owner's ruling (2026-12-06): an open item below, owned by the third planning session. `parse`'s docstring now says stage 1 holds only the count and the name's length, and `validate`'s that its verdict is a record's only at the default budget. |
| A2 | `tests/test_ownership.py::applier_outcome_writes` now counts `apply` calls and any reach of `topology`, `damage` or `heat` through another module's attribute or import; four plants (`imagination.topology.apply`, `.Paint`, `from simcore.core.imagination import topology`, `self.t.apply`) join `test_the_applier_scan_catches`. |
| A3 | An open item below (the per-record batch's semantics, `sim_core.md` §5.1). |
| W1 | Recorded here: stage 1b's 41 committed run and score headers carry `spike_tree.stage1` `ea0447…01f7` (2109aa1's tree); this branch's tree is `a84803…5573`, and `src_tree` moves too. Stage 1b scores from its recorded commit; the stage 1b session and the owner are told before the first push. |
| E3 | The test's docstring says what holds the work counters (each tick's warm), and it holds the cells and the topology version. |
| E5 | `test_the_origin_is_judged_before_the_primitives` (red with the leading origin check deleted). |
| E7 | The `SPEC_KEYS` comment names `parse`; `Imagine.check`'s docstring says it exists for the `Action` union and never runs. |
| T2 | `Imagine` takes exactly a `Box` or a `Cylinder`: `test_a_primitive_subclass_is_refused`. |
| W3, T4 | `Budget.max_name_chars` is at most 64 (`IDENTITY_KEY_CHARS`): `test_a_name_budget_longer_than_a_record_target_is_refused`. The README's narrowing claim is corrected above. |
| W5 | `checklists.md`'s fold item is marked done. |
| E4, E6, A4, A5, A6, A7, W2, W4, T3, T5 | Left, each with its reviewer's trigger below. |

NITs left, each with its reviewer's trigger: E4 (the order of stage 2's and the laws' requests in one batch is
untested: the first action with both halves), E6 (the fuzz test's thin stage-2 reach and unchecked success: recorded,
not a stage-2 coverage claim), A4 (`intents` imports `imagination`; three maps name actions: `phase1/agents`, which
retypes the port), A5 (`Applier.apply` ignores `region` for an `Imagine`; `LogRecord` holds it: 6c's `TickBatch` or
the next applier edit), A6 and A7 (stale `place` text: the open items below), W2 (`Outcome.params` for an `Imagine`
holds nested dicts and primitive names the world drops: the first serializer of outcome params, 6c's log or
`intent_result`), W4 (more live documents naming `place`: below), T3 (`judge` trusts `Imagine`'s construction
invariants against `object.__setattr__`: recorded), T5 (`LogRecord`'s and `Applier.apply`'s registry rows name other
test modules than the new paths'; a forged `Judged` skips the world's rules but nothing shipped builds one: the next
registry edit).

## Delta round: statuses (the reviewers') and the author's fold notes

The delta reports are `delta_*.md`, committed verbatim before their fold (a8114c4); each reviewer read only the
fold's diff (`6e9d2d9..691af95`) and set its round-1 findings' statuses from the tree:

- Executor: E1, E2, E3, E5, E7 fixed; E4 deferred (the first action with both a stage 2 and a load, or the next
  per-record law); E6 deferred (the next change to `judge`'s world rules).
- Architecture: A2 fixed; A1, A6 deferred (the owner's rulings); A3, A4, A5, A7 deferred with their triggers.
- Wire integrity: W1, W5 fixed; W2, W4 deferred; W3 open, as DW1.
- Trust boundary: T1, T2, T4 fixed; T3 deferred (the first code that makes an `Imagine` without its constructor, or
  an `object.__setattr__` on an action outside its `__post_init__`); T5 deferred.

No delta finding is a BLOCKER. The stop rule ends the rounds here; the delta's SHOULD-FIXes fold without a further
round:

| Finding | Fold (the author's) |
|---|---|
| DE1, DA3, DT2 | The applier scan counts a plain `import` of an outcome module (`import simcore.core.topology as t`), with two plants; the reviewer's fix, verified by them. |
| DW1 (closes W3) | Stage 1 holds an imagined name to the identity-key rule as well as the region name rule (`_named`), so a name with a zero-width joiner is refused `bad_identity_key` at stage 1, not by the record: `test_a_name_the_record_would_refuse_is_refused_at_stage_1` (red with the key check removed). The corpus test still matches all 26,041 verdicts. |
| DA1 | The owner's ruling: the budget item's trigger is "before any host passes an actor's budget", and 6c asks the owner before freezing its header (open items, roadmap row). |
| DA2 | The "One budget." flag above. |
| DA4 | `checklists.md`'s "Step 5a" names the per-record batch item where the next per-record law's session looks. |
| DE2 | The hand-built test is named for the count it tests (the name's length can't reach stage 2 through a record: the record's target refuses past 64 first). |
| DE3 | The full-table test accepts one region below the cap first (red with the cap checked one early). |

NITs left, each with its reviewer's trigger: DA5 and DT1 (the region cap's rule, count plus one is the next id, is
written in `judge` and `grid._new_region`: one grid query both call, at the next change to how region ids are
assigned).

## Open items this step leaves, each with an owner and a trigger

- The known gap `place-accepts-an-object-that-loses-most-of-its-geometry-or` says its bounds refusal closes at step
  5a's stage 2, which 6b built without it (owner's ruling, 2026-12-06: leave it). Its gate stays red and its
  `closes_at` is stale: the third planning session assigns it (O118).
- **The imagination budget's home** (round 1 A1, the owner's ruling, 2026-12-06): stage 2 judges against
  `imagination.DEFAULT_BUDGET`, a code constant, where O23 makes per-actor budget values game data loaded through a
  gate (as `ActionLimits` is), and no 6c header member names it. Owner: the third planning session (O118); trigger:
  before any host passes an actor's budget to `parse`. 6c asks the owner before freezing its log header whether the
  budget is a member, since adding it later is a format bump (the owner's ruling on delta DA1, 2026-12-06; 6c's
  brief doesn't say so yet, and the owner was told).
- **The per-record batch's semantics** (round 1 A3): every per-record law now steps on the state its record found,
  and Topology applies the record's stage-2 requests and then every law's edits as one batch, so a second per-record
  law no longer sees the first's edits in the same record, and a load's destroy mask is judged before a same-record
  paint. `sim_core.md` §5.1 doesn't say which; nothing exercises it today. Owner: a step allowed to edit §5.1, with
  the owner's ruling; trigger: the next per-record law, or the first action with both a stage 2 and a load.
- Design documents outside 6b's list still name `place` for imagine's validation: `generation_harness.md`,
  `fire_solid.md`, `kinematics.md`, `subcell_solids.md`, `boundaries.md` §2–§5, `sim_core.md` §13, `fire_model.md`,
  `docs/code_review.md`'s Call row and the roadmap's Phase 6 IP gate line; and (round 1 W4) the known gaps
  `overlap-is-judged-on-bounding-boxes-and-it-has-an-authoring` and
  `whether-an-imagined-object-fits-in-the-world-can-depend-on`, `ip_and_licensing.md` (lines 36 and 94, the spec
  store's hook) and `checklists.md`'s later sections. Owner: the next edit of each, or the third
  planning session.
