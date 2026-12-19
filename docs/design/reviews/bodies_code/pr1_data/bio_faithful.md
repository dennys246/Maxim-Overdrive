# Bio-faithful integration: step 5b PR (1), data and loaders

**Diff read:** `pr1.diff` (phase1/bodies-data against dc460e1), with `commit_messages.txt`; contracts read in
`tree/`: `bodies.md` §1–§4, §6.1–§6.4, §8, §11; `sem_stimuli.md` §3.1, §4.5, §7.1–§7.4; O201; checklist "Step 5b"
and the Phase 2 "core and thermoregulation" rows. Maxim read at `origin/main` a4c69274b (no fetch): `git grep` for
thermoreg, vasomot, sweat, shiver over `src`, `docs`, `DECISIONS.md` finds no thermoregulatory controller or
effector outputs; `docs/plans/autonomic_layer.md` has only the one-sided `temp`/`thermal` need (its R-2), which is
what OD-C12 / M20 already ask about. No finding below needs a Maxim change.

**Count:** BLOCKER 0, SHOULD-FIX 3, NIT 3.

## What holds (checked, no finding)

- **The world owns stores, the agent owns feeling.** `NEED_FILE`'s stores carry a unit, a site set, physical bounds,
  per-archetype initial values and a wire scale; nothing in the format is a drive, urgency, valence or comfort
  number. Bounds are documented as physical impossibility only (`spec.py::_STORE`), matching §8.1.
- **Couplings write plant inputs only:** `COUPLING_FILE` carries a law and params, no write target; the write is
  the module's declaration and the effector-write refusal is PR 3's registration test (checklist §8.2). Nothing in
  PR 1 lets a coupling file name an effector.
- **Body data never reaches the membrane.** `pyproject.toml` adds `simcore.core.body`, `body.spec` and `items` to
  `membrane-reads-frames`' forbidden list, and `tests/test_tooling_config.py::MEMBRANE_SURFACE` subtracts both with
  the right reasons ("a body reaches an NPC as stimuli, never as its data"; items "through the held-thing rows").
  Ran: `pytest tests/test_needs.py tests/test_body_spec.py tests/test_tooling_config.py -k 'membrane or surface or
  need or body or reserved'` in my copy, 47 passed.
- **Scars reserved** (O94) and **regulation reserved** (sem_stimuli §3.1) in `BODY_INSTANCE`, each with a test
  (`test_an_authored_scar_and_agent_regulation_are_refused_as_reserved`).
- **No need name in engine code:** `spec.py` names no need, store or effector; the names live in data and fixtures,
  and the registering module checks them (§8.2's "no central switch").
- **Joints stay out of world state:** the archetype carries site points per posture only, no joint angles (R2 of
  the body standard). The coarse shape model and the crouch's leg fold are labelled ANALOG in
  `scripts/human_archetype.py`, with sources (ANSUR II male medians, Lund and Browder, DuBois) and
  `[engineering]` marks.

## Findings

### SF-1 (SHOULD-FIX) `spec.py::NEED_FILE` (`_EFFECTOR`) and `spec.py::BODY_INSTANCE` (`regulation` reserved): the hand-off between the stand-in and an agent controller has no defined driver, and the formats can't carry one without a second shape change

`_EFFECTOR` holds unit, range and wire scale only: no value an effector has before anyone commands it. Plant inputs
have a contract default (1); effectors have none, because today the stand-in always drives them. The switch that
turns the stand-in off is reserved on the **body instance**, which a `join` carries inline and which is fixed for the
body's life. Under M20 that leaves two states with no driver:

1. **Join, before the first `regulate` lands.** An agent's cadence is far slower than the 0.1 s tick, so for one or
   more agent steps a body that declares regulation has effectors set by nobody. If they read 0, `metabolic_rate` is
   0 W: no basal heat (the 80 W the core depends on), and the core drifts at the checklist's measured 3.5–4.7 K/h
   unregulated rate or faster, from the body's first tick.
2. **`agent_failed`** (sem_stimuli §4.5: "tissue goes on"). The body instance still declares regulation, so the
   stand-in stays off and the effectors hold the last command (or nothing) until a restart. A worker crash, an
   engineering event, becomes a physiological one: the NPC's body stops thermoregulating.

Either answer the design picks needs data or a rule PR 1 doesn't have: per-archetype effector initial values in
the need file (a field `_EFFECTOR` refuses today, verified below), or a rule that the stand-in drives whenever no
live agent command holds (which makes "agent regulation" a property of the bound agent, `agent_ready`, rather than of
the immutable body instance). O201 R4 makes PR 3 "values only" and PR 2 "every format's shape", so if the answer is a
need-file field it must land in PR 1 or 2, not with M20. The reserved key also fixes the switch's location (body
instance) before its shape is known; whether it is per body or per need matters as soon as a second need (air's
"breathe overrides a default rhythm", §8.3) has a controller Maxim doesn't yet drive.

Verified the format refuses the field today: adding `effectors.draw.initial` to `tests/fixtures/needs/probe.yaml`
gives `Refused: probe.effectors draw: unknown key(s) ['initial']` (script `bio_probe.py` in the review folder, run in
my copy with `PYTHONPATH` pointed at it). Fix: not proposed; the choice is the contract owner's (sem_stimuli §3.1,
bodies §8.2).

### SF-2 (SHOULD-FIX) `spec.py::NEED_FILE` (`PARAMS`): the ANALOG controller's parameters can't be told apart from the plant's

The checklist says warmth's stand-in follows Gagge's two-node model with **set points** and proportional gains, and
that it "moves into Maxim unchanged (M20)". The need file has one `params` map for everything: the plant's physics
(basal watts, capacities, conductance per L/min) and the controller's set points and gains sit side by side, with
nothing in the schema, the docstring or the data marking which numbers are the world's and which are the agent's
stand-in. Failure scenarios:

- PR 3 writes `setpoint_core: {value: 310.0, unit: K}` beside `basal: {value: 80, unit: W}`. Warmth's law (the plant)
  reads `setpoint_core` to cap shivering "physically"; every check passes, because nothing distinguishes a
  controller parameter from a plant one. A threshold that belongs to the NPC's controller (Maxim's, by §8.2 and
  sem_stimuli §1) is now world physics, and survives M20.
- At M20, removing the stand-in means picking numbers out of one map by name and memory, with no record in the data
  of which ones move.

`CLAUDE.md` asks that ANALOG be said plainly; here the data file can't say it. Separating them later is a shape
change to `NEED_FILE` (verified: a top-level `stand_in` key is refused `unknown key(s) ['stand_in']`), which O201 R4
puts in PR 1 or 2. Fix (unverified): an optional, default-empty `stand_in` params map in `NEED_FILE`, documented
ANALOG, to move into Maxim at M20, read only by the module's stand-in; plus a checklist test that the plant law reads
none of it (plant: read one, and a recording reader goes red).

### SF-3 (SHOULD-FIX) `spec.py::NEED_FILE` (`_BAND`) and `NeedFile`: "bands are the player's cues only" is stated nowhere in the code, and nothing stops the stand-in reading them

§8.2: bands are "for the player's cues only ... an NPC gets none, its thresholds being Maxim's". `spec.py`'s module
docstring, `NEED_FILE`, `_BAND`, `_band` and `NeedFile` describe bands as ranges with a hysteresis margin and never
say who may read them; `grep -i 'cue\|player'` over `src/simcore/core/body/`, `test_needs.py` and the need fixtures
finds nothing. The stimulus models can't reach them (the models allowlist excludes `body.spec`, and the membrane is
forbidden it), but the stand-in controller lives in the need's own module, beside the `NeedFile` it is handed.
Scenario: PR 3's stand-in starts sweating when the core enters band `hot` (convenient: the band and its hysteresis
are already there). An NPC's physiology now switches on the player's display threshold, a designer's cue tweak
changes how every NPC sweats, and at M20 that threshold is what "moves into Maxim unchanged". No checklist item tests
against it. Fix (unverified): say it in `NEED_FILE`'s and `NeedFile.bands`' docstrings, and add a checklist test that
the stand-in and every need law read no band (plant: read one; with SF-2's split, the same recording reader serves).

### N-1 (NIT) `spec.py::_EFFECTOR`: whole-body effectors are an unnamed divergence

`_EFFECTOR` has no site set, so `skin_blood_flow` and `sweat_rate` are one value per body, as sem_stimuli §3.1's
contract says ("per body"). Real vasomotor and sudomotor control is regional (acral arteriovenous anastomoses in the
hands and feet respond quite differently from trunk skin), and a Maxim controller at M20 that emits regional commands
needs a site set on the effector: a need-file shape change. The contract chose per body; the divergence is not named
ANALOG in `sem_stimuli.md` §3.1, the checklist or `docs/known_gaps/`. Name it when PR 3 lands warmth's data
(a Known gap, or the ANALOG label beside the contract).

### N-2 (NIT) `spec.py::_EFFECTOR` (`range`): `metabolic_rate`'s floor and basal metabolism

The contract makes `metabolic_rate` (W) the controller's command, total metabolism including the basal 80 W. A
range per need file means one floor for every archetype; if PR 3 sets it below basal, a controller (the stand-in, or
Maxim at M20) can command a living body to produce no heat, which no hypothalamus can. Basal metabolism is a plant
term (it scales with the body), and only the regulatory increment (shivering) is a command. §6.4's "intersected with
the body's capability" could hold a per-archetype floor, but no field names where that capability lives
(`ARCHETYPE`'s generic `params` is the only candidate). Trigger: PR 3's warmth data; check the floor is basal there,
or route the question to the contract's owner.

### N-3 (NIT) reach's ANALOG Known gap and the reserved reason's wording

- `bodies.md` §3.2: reach is "a fixed envelope, not a moving arm: ANALOG, a Known gap entered with 5b's code". PR 1
  ships `reach_m` in `content/bodies/human.yaml` and its loader checks, and no file in `docs/known_gaps/` covers it
  (`ls docs/known_gaps | grep -i reach` finds none). Acceptable to enter it with reach's first consumer (PR 2's
  `out_of_reach`), but say so in the checklist so it isn't lost across the cut. `human.yaml`'s own header doesn't say
  ANALOG either; it points at the script, which does.
- `BODY_INSTANCE`'s reserved reason for `regulation`, "agent regulation is reserved until a body declares it", is
  circular and is the text an author sees on refusal. Something like "agent regulation arrives with M20; until then
  the need's stand-in controller drives the effectors (sem_stimuli.md §3.1)" says why.
