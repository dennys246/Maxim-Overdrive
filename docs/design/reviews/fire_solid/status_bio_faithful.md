## Bio-faithful: fold status of round 1 at a1b591d (read from the tree, not from fold.md)

Read: the round-1 report (`bio_faithful.md`) and the BF rows of `fold.md`; `fire_solid.md` §0, §1.3, §2, §5.6, §6, §7;
`fire_model.md` §2.2 and §9.2; `subcell_solids.md` §1, §2.3, §4.3, §7, §9, §12, §13; `torch_pilot.md` §3;
`sem_stimuli.md` §6.1 (D10); the plans `6_0b_fuel_objects.md`, `6_1b_torch_pilot.md`, `5b_code.md`, `sem_5a_half.md`,
`checklists.md` ("Sub-cell solids" S3) and `roadmap.md`; the code `core/frames.py` (`QUANTITIES`, `Frame.reading`),
`core/reductions.py`, `core/applier.py::_check_region`, `core/imagination.py`, `adapters/sem/bridge.py`
(`region_parts`, `StructureModulator.affordances`, `to_maxim_entity`); O125, O179, and O208 (CS-S6, a660b28; the text read as a draft, unchanged:
its text may still change). Draft PR #175 (`origin/phase1/validity-floor`, 291f337) changes none of `frames.py`,
`reductions.py`, `adapters/`, `fire_solid.md`, `subcell_solids.md` or the 6.0b plan (`git diff --stat` empty), so every
status below holds on both a1b591d and 291f337; none depends on chemistry code. Ran, in the worktree's `.venv`:
`reductions.region_integrity` and `region_breached` on a region whose cell mask is empty, which print `integrity 0.0`
and `breached False`; and greps for a `QUANTITIES` pin in `tests/` (none exists; only `test_frames.py:40` iterates it).

### Status table

| Id | Status | Evidence |
|---|---|---|
| BF-B1 | fixed | `fire_solid.md` §2 (opening paragraph): `temperature_*` and all of `QUANTITIES` keep cell-only meaning, pinned by a test; an object quantity gets a new name (F1) as a lab instrument under `tests/`, never in `QUANTITIES` or an NPC builder. The consumer-table row for `Frame.reading` no longer adds object reductions. The 6.0b plan's file list omits `frames.py` and `adapters/sem/`, and its item 7 carries "`QUANTITIES` and affordances exactly today's", so the widening can't land in 6.0b as planned. §7 names the SEM read path of segment temperature as the NPC fire note's question. Residual, carried and not a defect of 6.0b: `fire_model.md:70-71` still says segments are what "glow, SEM and the client read"; `fire_solid.md` §7 assigns its correction to fire_model's next revision (O208's trigger for that revision: the 6.2 design). The pin test itself is unwritten (BF-N3). |
| BF-S1 | open | The design answers it on paper (§2: "`region_parts` refuses an object-only region; affordances pinned"; `_check_region` rule stated by `subcell_solids.md` §4.3, "a region with a live object isn't gone"). The `ignite` outcome-text half closes before 6.0b if 5b's code lands as planned (`5b_code.md:93` and its check at line 133 remove `ignite` and `extinguish` from the bridge; 6.0b starts after 5b). **What stands:** no step builds the refusal before object-only regions exist. `fire_solid.md` §1.3 makes every fuel object its own new region from 6.0b; an imagined one gets `solid=True` (`imagination.py:276`; §2 keeps `Region.solid` "unchanged"). The 6.0b plan may not touch `adapters/sem/bridge.py` or `frames.py`, and its item 7 lists the `QUANTITIES` pin but drops §6's "object-only regions refused". `checklists.md:1012-1013` puts "object-only refusals in `Frame.reading` and `region_parts`" in sub-cell S3, which follows 6.0b on the Phase 2 line (`subcell_solids.md` §1). **Failure:** after 6.0b, `region_parts(port, frames, "kindling")` on an imagined stick reads `is_solid` True (`bridge.py:229-230`) and returns a `structure` modulator; its `strike` is accepted (the region isn't gone) and reaches no cell part, reporting success on a region it cannot affect, until S3. |
| BF-S2 | open | Same as S1: §2 says `Frame.reading` "refuses an object-only region, never 0.0", but no 6.0b or 6.1 plan item builds or tests it, 6.0b may not edit `frames.py`, and the checklist schedules it in S3. **Failure, ran:** `reductions.region_integrity` on a region with no original solid cells returns `0.0` (`reductions.py:17`; reproduced above), and `Frame.reading` passes it straight through (`frames.py:159-160`); temperatures return NaN (`frames.py:164-165`). From 6.0b until S3, an intact fuel object's region reads `integrity 0.0`, `breached 0.0`, `temperature_* NaN` on the shipped `RegionInstrument` path, the default round 1 warned the NPC note would inherit. |
| BF-S3 | open | §7 now lists the owned delta-1 ids (S2, S7, N3, NB1, NB2, NS1–NS5, NN1–NN4) and states the bridge-untouched premise, and `subcell_solids.md` §9 adds a second trigger (before S3). **What stands:** the main trigger, "ruled before step 5 ships vocabulary v1", names a step that doesn't ship it: step 5 closed (#103) without it, and vocabulary v1 ships in step 5b's code (`5b_code.md:50`; `roadmap.md:131`, four PRs, none merged, the first in progress). Neither `5b_code.md`, `roadmap.md` nor `checklists.md` names the NPC fire note or holds 5b on it (grep "fire note" over `docs/plans/` finds only `long_term_features.md:27`, listing it as open). There is no roadmap row for the note. **Failure:** 5b's code merges vocabulary v1 with no check that the note was ruled; the trigger passes silently, the exact "never scheduled" scenario of round 1. The premise "bridge untouched" also fails for 6.0b by BF-S1 and BF-S2 (object-only regions reach the unchanged bridge with readings 0.0 and NaN). NS3 has since a design answer (`sem_stimuli.md` §6.1, D10: the instrument builder becomes a lab builder, owned by `phase1/agents`), but `to_maxim_entity` stays in `src/` (`bridge.py:234`) until then. |
| BF-S4 | fixed | No object reduction joins `QUANTITIES` in 6.0–6.1 (§2), which removes the pooled count mean. The one object reduction 6.0–6.1 defines, §5.6's fuel view, is area-weighted in metres ((Σ a_p T_p⁴ / Σ a_p)^¼ per segment), presentation-only: "not on `Observation`, not a perceivable field, unread by `adapters.sem`". Lab object readings reduce by key with `bincount` (`subcell_solids.md` §7.3). The NPC reduction is the NPC note's (§7). |
| BF-N1 | fixed | `fire_solid.md` §2's last row: "`kindle`'s target: 6.1b, `torch_pilot.md` §3". `torch_pilot.md` §3 states the rule (nearest authored surface within 50 mm, `ambiguous_point` under 1 mm, faces of objects resolved, lines 94-108), and `6_1b_torch_pilot.md` item 1 builds "the target (§3)" with tests of ties and faces. |
| BF-N2 | fixed | `fire_model.md:388-389` (§9.2): "`fire_solid.md` §5.6 and `client_objects.md` §3, whose names supersede v2's `segment_glow` and `burning`". |
| BF-N3 | deferred | A test to write, not contract. Owner: step 6.0b. `fire_solid.md` §6 row ("`QUANTITIES` and affordances exactly today's ... proven by adding a quantity") and `6_0b_fuel_objects.md` item 7 both carry it. Reason: nothing to pin until 6.0b adds the first code that could widen the surface. Trigger: 6.0b's code; no test pins `QUANTITIES` today (grep). Note: after 5b, "today's" affordances are 5b's (no `ignite`, `extinguish`), so the pin must be written against the tree 6.0b starts from. The object-only half of that §6 row is BF-S1/S2's gap, not this row. |

### New findings

**NF1. SHOULD-FIX. `docs/plans/next_steps/6_0b_fuel_objects.md::Scope item 7` and `::Files you may touch`.** The plan
drops half of `fire_solid.md` §6's instrument-pin row ("object-only regions refused") and forbids the two files the
refusal lives in (`core/frames.py`, `adapters/sem/bridge.py`), while §1.3 makes 6.0b the step that first creates
object-only regions. `checklists.md:1012-1013` schedules the refusal in sub-cell S3 instead. The design and its build
plan disagree on when a contract lands. **Failure:** a 6.0b builder follows the plan, ships fuel regions, and the
shipped region instruments read an intact stick as `integrity 0.0` (run above) with NaN temperatures until S3. The
owner rules which step owns the refusal; either the 6.0b plan or `fire_solid.md` §2's "6.0–6.1" column is wrong today.

**NF2. NIT. `docs/design/subcell_solids.md::§12` (the S0 row for `fire_solid.md` §2 and §7).** It says "readings and
`region_parts` keep refusing object-only regions". They have never refused: `region_parts` has no refusal
(`bridge.py:222-231`) and `Frame.reading` returns 0.0 and NaN. "Keep" makes a reader believe the guard exists.
**Failure:** a reviewer of 6.0b reads the guard as already built and doesn't ask for it.

**NF3. SHOULD-FIX. `docs/design/fire_solid.md::§7` (the NPC fire note's trigger).** "Before step 5 ships vocabulary
v1" names the wrong step (vocabulary v1 is 5b's code) and is carried by no plan; see BF-S3. **Failure:** as BF-S3.
