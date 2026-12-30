# Pre-push review, Bio-faithful integration lens

- Branch `phase1/agents-stimuli`, commit `126efab0`, date 2026-12-28. Round 1.
- **Read:** the commit message; `src/simcore/core/stimuli/schema.py`, `lanes.py`; `src/simcore/core/body/needs/warmth.py`
  (constants, `perceivable`, the stand-in docstring), `needs/module.py`, `needs/registry.py::field_name`;
  `scripts/lint_need_names.py`; `tests/test_stimuli_rows.py`; `docs/design/sem_stimuli.md` §2, §3, §7.4;
  `docs/design/bodies.md` §8.2; decisions O268, O270, O277, O278, O289; known gaps
  `tissue-temperature-s-quantum-is-unchecked-against-perception`, `tissue-temperature-reads-a-slow-skin-node`,
  `body-rows-quanta-are-set-by-unsurvivable-states`; `docs/plans/next_steps/agents_1_stimuli.md`; `docs/plans/checklists.md`
  (the 3b and A2 rows). I did not read `fire_model.md` beyond what §2.1 now says of it (it no longer defines the tags).
- **Ran** (in `<scratchpad>/mut_biofaithful`, `simcore.__file__` confirmed there): `tests/test_stimuli_rows.py` and
  `tests/test_sem_lanes.py`, 125 passed. Plants, each restored and diffed against EXPORT:
  1. `core_temperature`'s tag to OPEN: `test_the_rows_vocabularies_are_closed_as_section_2_1_states` red. Guarded.
  2. `thermo_core`'s pooling to AREA_MEAN: 2 tests red (the vocabularies test and the single-site test). Guarded.
  3. `core_temperature` reads `tissue.skin` instead of `warmth.core`: `test_stimuli_rows`, `test_sem_lanes`,
     `test_warmth` all green (192 passed, 8 xfailed). Not guarded (BF-1).
  4. `core_temperature` reads `warmth.sweat_rate`, an effector (never perceivable, O278, §7.4): the same three files plus
     `test_stimuli_wire` green (245 passed). Not guarded (BF-1).

## The required confirmations

**Both tags ANALOG, against §2.1: confirmed.** §2.1 now defines ANALOG as "a simplification standing in for a real
mechanism", EARN as "a stopgap until a named upstream item", OPEN as "unanswered".
- `tissue_temperature`: the real mechanism is cutaneous warm, cold and heat-nociceptive endings reading local tissue
  temperature a fraction of a millimetre deep; the row stands one column-mean node 6.05 mm deep in for it. That is a
  simplification of a known mechanism, so ANALOG, not OPEN. It is not EARN either: its fix, the three-layer column, is
  this repo's, not an upstream item. The tag's comment cites `tissue-temperature-reads-a-slow-skin-node`, which carries
  the 20x transient under-read with its numbers. Honest.
- `core_temperature`: the real mechanism is central thermoreceptors (preoptic hypothalamus, spinal cord, abdominal
  viscera, great veins) reading a deep-body temperature that differs by region by a few tenths of a degree. One lumped
  core node in its place is the standard two-node simplification (the same Gagge model the stand-in uses), so ANALOG.
  OPEN would be wrong: nothing about what is sensed or where is unanswered; the lumping is our choice. Agree with O270.

**`thermo_core` single-site, no pooling (O270): confirmed.** The core is one node per body (`sem_stimuli.md` §3.1, "the
core node, sole producer of `core_temperature`"), so there is nothing to pool; any pooling class would invent a spatial
structure the plant does not have. `Pooling.SINGLE` with validation refusing more than one site is the faithful choice.
Plant 2 shows it guarded. Note that central thermoreceptors are physiologically several sites integrated with skin input;
that integration is the controller's (Maxim's, M20), not a row's, so a single-site row is right at this layer.

**Receptors.** `tissue_temperature` feeds `thermo_skin` (area mean) and `noci_heat` (max), as §3.2 fixes them. Heat
nociceptors respond to local tissue temperature (threshold near 43 °C), so temperature is the right quantity, and max
pooling keeps a hot spot from being averaged away (§2.3's "never a mean before a non-linear law"). One `thermo_skin`
class lumps warm and cold fibres, which differ in depth, density and rate sensitivity; that is a receptor-registry
question §3.2 already marks EARN on GL3.B1 and OD-C10, not part 1's. No finding.

**Units, ranges, reads.** Both rows `celsius`, from the one vocabulary; the fields they read are kelvin, and the valid
ranges are written in kelvin (`valid_k`), matching §2.2's 0-10,000 K and the stores' physical-impossibility bounds
(`CORE_TOP_K`, `SKIN_TOP_K`, O289). Physiologically absurd tops, but §2.1's `valid` is physical validity, not
survivability; survivability is the viability law's (O289). Consistent. Reads: `tissue_temperature` reads `tissue.skin`
(tissue's own registration declares it perceivable, O278); `core_temperature` reads `warmth.core`, which warmth's module
declares perceivable (`warmth.py::Warmth.perceivable`). Both are the correct physical sources. The A2 closure puts tissue
into `core_temperature`'s lane, which matches the physics: the core exchanges with the skin by conduction (O284), so a
skin change must move the core row's lane. But the reads themselves are pinned by no test (BF-1).

**Quanta.** 0.2 °C and 0.01 °C match §2.2 and O278 amendment 3, and plant evidence in the commit shows the skin quantum
held by the lagged-bound test. Against physiology see BF-2 (skin) and BF-3 (core).

## Rulings on the brief's items

**Item 1, `Warmth.name`.** From this lens the read is right, and moving it to tissue would be less faithful, not more.
Core temperature is plant state (PH2-S2 (c): the world is the plant), and by contract that state lives in warmth's
`core` store: `sem_stimuli.md` §3.1 makes the core node "sole producer of `core_temperature`", O277 C2 puts the store
in `core/body/needs/warmth.py`, and O278 has warmth's module declare it perceivable. Tissue owns only the skin columns;
a core read "from tissue" would mean reading a field tissue does not have, or moving the core node into tissue, which
is a contract change to O277, not a lint fix. The row reads a temperature in kelvin, a physical quantity, never a
need's verdict (§2.1), which is what bio-faithfulness asks of it. The coupling the import creates (stimuli depends on
one need) is not artificial: `core_temperature` exists because warmth's core node exists, and naming it through the
module's own constants (`Warmth.name`, `CORE`) is the same route `tissue_temperature` uses for `SKIN`, and what
bodies.md §8.2 means by "the stimulus models (each declares the stores it reads, the one statement of that relation)".
It is not a way round the lint. The one thing I would note, for Architecture rather than this lens: `sem_stimuli.md`
§7.4 lists "schema" among the places a registered name may be a literal, while bodies.md §8.2 and the lint do not (BF-4).
The physiological smell that remains is the ruled one: a body whose registry lacks warmth has no core temperature at
all, though every real body has one. That is O277's design, not this branch's; I raise no finding on it.

**Item 2, `host/agent_channel.py`.** Nothing in it bears on sensing; no finding from this lens.

## Findings

### BF-1, SHOULD-FIX, `tests/test_stimuli_rows.py::test_v1s_rows_are_the_two_thermal_rows_frozen_as_section_2_2_states`
**Defect.** Part 1 "freezes" the rows and the test pins name, unit, site set, quantum, range, cadence and receptors, but
not `reads`, the one field that says what physical quantity a sensor actually gets. Nothing else pins it: `lanes.check_rows`
checks only that a read is some registered field, and §7.4's perceivable check arrives with the stimulus laws step.
**Failure scenario** (plants 3 and 4, run): change `CORE_TEMPERATURE.reads` to `(SKIN,)` and every test in
`test_stimuli_rows`, `test_sem_lanes` and `test_warmth` passes; the `thermo_core` receptor would then get skin
temperature as "core". Change it to `field_name(Warmth.name, SWEAT)`, an effector, which O278 says is never
perceivable, and those files plus `test_stimuli_wire` pass (245 passed); an agent would sense its own sweat command as a
temperature. With the lint satisfied by the imported constants, a wrong read is a one-token edit no gate sees.
**Fix, verified:** add `assert (TISSUE_TEMPERATURE.reads, CORE_TEMPERATURE.reads) == (("tissue.skin",), ("warmth.core",))`
to that test. Ran: 79 passed on the tree; plant 3 gives 1 failed; plant 4 gives 1 failed. (Tests may name the literals.)

### BF-2, SHOULD-FIX, `docs/known_gaps/tissue-temperature-s-quantum-is-unchecked-against-perception.md::closes_at`
**Defect.** The trigger, part 8, is honest: it is where the row first reaches a real NPC (O270, O289), and nothing before
it makes perception a bar. The closing criterion is not complete: it says to compare "the row's quantum at each region"
with detection thresholds. Those thresholds are measured as surface temperature changes under a thermode; the row
reads a column-mean node that the sibling gap `tissue-temperature-reads-a-slow-skin-node` measures at about 20x slower
than the surface in the first seconds. A quantum that is finer than a region's threshold in surface terms is far
coarser in surface terms while that node is the site. The two gaps don't name each other, and the slow-node gap's
trigger (before 6.1b) has no stated order relative to part 8.
**Failure scenario.** At part 8 a session reads the dataset, finds say the forearm's warm threshold above 0.2 °C,
compares it with the quantum as the gap says, and closes the gap. If 6.1b has not landed, the site is still the 6.05 mm
node: a surface warming at the threshold over a few seconds reaches the node at about a twentieth of it, under one
quantum, and the agent senses nothing where a person would. The gap closes on the wrong comparison.
**Fix (unverified, a doc edit):** make the closing comparison at the row's site as it then stands, or name the
slow-node gap's closing as a precondition. Separately, and only as an observation for the owner: the quanta are
re-derived at O288 and the viability step, both before part 8, so reading the dataset then would avoid a third identity
bump; the trigger was ruled and I do not reopen it.

### BF-3, NIT, `src/simcore/core/stimuli/schema.py::CORE_TEMPERATURE` (no gap record)
**Defect.** The skin quantum's relation to perception has a gap record; the core's has none. 0.01 °C errs the other way:
it is finer than human central sensitivity (the interthreshold range between sweating and vasoconstriction is a few
tenths of a degree, from memory, unverified, e.g. Sessler's reviews), and §3.3's first body sets `drift_rate: 0`.
**Failure scenario.** An NPC controller reading `core_temperature` in 0.01 °C steps can respond to a 0.05 °C core drift
that a person's thermoregulation would not, so learned thermoregulatory behaviour comes out finer than a human's, and
nothing in the tree says so. Whether receptor noise and threshold belong to Maxim's sensor (likely) should be written
down in the same gap or a sibling, so the asymmetry is visible.

### BF-4, NIT (outside lens, for Architecture), `docs/design/sem_stimuli.md` §7.4 vs `docs/design/bodies.md` §8.2
**Defect.** One rule, two statements that disagree: §7.4 allows a registered name as a literal in "its module, schema,
data, the generated vocabulary, the binding loader and `tests/`"; bodies.md §8.2 (citing §7.4) and
`scripts/lint_need_names.py` allow only the need's file, its module and tests.
**Failure scenario.** The next row author reads §7.4, writes `"warmth.core"` in `core/stimuli/schema.py`, and the lint
refuses it; or a session "fixes" the lint to match §7.4 and the literal route reopens. CLAUDE.md's one-owner rule says
move it to one owner in the branch that touches it; this branch touched the lint's outcome.

## Status

| id | severity | where | status |
|---|---|---|---|
| BF-1 | SHOULD-FIX | `tests/test_stimuli_rows.py::test_v1s_rows_are_the_two_thermal_rows_frozen_as_section_2_2_states` | open |
| BF-2 | SHOULD-FIX | `docs/known_gaps/tissue-temperature-s-quantum-is-unchecked-against-perception.md::closes_at` | open |
| BF-3 | NIT | `src/simcore/core/stimuli/schema.py::CORE_TEMPERATURE` | open |
| BF-4 | NIT | `docs/design/sem_stimuli.md` §7.4 vs `docs/design/bodies.md` §8.2 | open |
