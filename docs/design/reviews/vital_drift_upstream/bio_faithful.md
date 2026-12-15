# OD-C20 upstream draft: Bio-faithful integration review

**Subject:** `git diff origin/main...HEAD` at `7e788ff` (branch `phase3/vital-drift-upstream`):
`docs/maxim_upstream/vital_drift_world_owned_DRAFT.md`, the OD-C20 row in `docs/roadmap.md`,
`docs/lessons/72-zero-drift-is-not-no-writer.md` and the README row. **Maxim read:** `5a041bf02` only, through
`git show` and `git grep`. No fetch and no run. Maxim's issue tracker was not searched (out of scope for this read).

**Counts:** 1 BLOCKER, 4 SHOULD-FIX, 3 NIT.

**Answers to the brief's questions, in short.** Option A removes a writer and adds none, so nothing in the proposal
lets cognition write body state. The draft argues against a real default with run evidence, but it names the wrong
thing as the default (SF2). The B22 search missed the plan that owns the code it asks to change (B1) and an
existing normaliser for rising drives (SF1). A is the minimal additive fix for the overwrite. Rising drives in
natural units are unsupported at four sites (the drift clamp, `corrective_need_intensity`, the need map and NAc's
`> 1` skip), and the draft is honest that A fixes only the first. The issue holds no private paths, hostnames or
account names. Lesson 72 is warranted and true, but lesson 62 is left uncorrected (SF4).

## BLOCKER

### VD-BF-B1. The search missed `experience_clock_decay.md` S4 (#1361), which owns `tick_vital_drift`'s caller, and the issue's "Done when" goes vacuous under it

**Anchor:** `vital_drift_world_owned_DRAFT.md::§1` ("Searched (B22)"), `§6` ("Done when"); `roadmap.md::OD-C20`.

**Defect.** At `5a041bf02`, `docs/plans/experience_clock_decay.md` §(d) "Body drift on the same clock" (S4,
PROPOSED, #1361) makes `Embodiment.advance(dt_s)` "the single caller of `tick_vital_drift`" and leaves
`evaluate_failures` evaluate-only, with `_last_poll` deleted. That plan owns the function A edits and the cadence
it runs on. Overdrive already tracks it as OD-A1 (#1361 S3–S6, in Phase 4's first-NPC subset) and OD-I8 (wall-clock
drift, placed in S4). The draft's search lists `tick_vital_drift` as a term but cites neither the plan nor the two
rows. CLAUDE.md's B22 rule requires that an ask touching a plan's scope cite it and go to that plan as a question.

**Failure scenario.** The issue is filed as written. S4 lands first, so `evaluate_failures` no longer drifts. The
issue's acceptance test ("keeps 2.4 across `evaluate_failures`, red with the skip removed") passes with the skip
removed, because the overwrite has moved into `advance()`. The test guards nothing. Or A lands first and S4's
rewrite drops the skip, because S4's plan never heard of it. Either way the world's 2.4 is overwritten again, and
the only thing that catches it is Overdrive's one-writer check ending the NPC as `agent_failed(protocol)`.

**Fix (unverified).** Cite §(d)/S4 and #1361 in §1. Route the change as a question or comment to #1361 S4 ("the
single drift caller skips `live_world_set_sensors`"), or file it as an issue that names S4 as the place it lands.
Phrase "Done when" against whatever applies drift (`tick_vital_drift`, called directly), not against
`evaluate_failures`. Link OD-A1 and OD-I8 in the OD-C20 row.

## SHOULD-FIX

### VD-BF-S1. Q1 asks for a rising-drive normaliser that Maxim already has as `sem.drive_pressure`

**Anchor:** `vital_drift_world_owned_DRAFT.md::§4` (Q1), `§1` ("No plan covers a rising drive's need").

**Defect.** `embodiment/sem.py::drive_pressure` (memory-strength Phase 2b-ii) and `drive_span` already give an
entropic drive a [0, 1] pressure "from the satisfaction threshold toward the deprivation threshold, either
direction", in the spec's units. The docstring contrasts it with `corrective_need_intensity`, which "returns `None`
for entropic 'up' drives". `docs/agents/bio-memory.md` describes it. The search terms didn't include it.

**Failure scenario.** Q1 reaches §3.3's owner as a request for a new grading. The owner answers that the grading
exists, and asks why the draft didn't say so. The useful question goes unasked: may the direction-aware
`corrective_need` reuse `drive_span`'s band for "up", given that `drive_pressure` is deliberately kept off the
selection path.

**Fix (verified by reading `sem.py` at `5a041bf02`, lines around `drive_span` and `drive_pressure`).** Cite
`drive_pressure` and `drive_span` in §1. Rewrite Q1 as a question about reusing them.

### VD-BF-S2. The decision argued against is the "world-set sensor means `drift_rate: 0`" convention, recorded in several places, and its one workaround

**Anchor:** `vital_drift_world_owned_DRAFT.md::§1` ("What is argued against", "No decision records…").

**Defect.** "No decision records the write-back" is true of `DECISIONS.md`. But Maxim records the ownership rule
repeatedly as a design rationale:
- `reachy_mini.yaml` (azimuth): "drift_rate MUST be 0: a world-set sensor must not auto-return… or
  tick_vital_drift fabricates 'centered'". This comes from a three-lens review of 2026-07-17.
- `docs/embodiment/porting_orient_loop.md`: "world-set sensors must not auto-return".
- `exp60-drowning/wiring.md`: "the drift loop must not fight it".
- `autonomic_layer.md` §3.1.3.
- `deferred/perception_pipeline_placement.md`: the sensor read "MUST overwrite `vital_metrics[azimuth]` each tick
  before evaluation". That is the re-push workaround the draft's §5 refuses.

The draft cites only `minecraft_player.yaml`. CLAUDE.md asks the pushback to name what it argues against. Here that
is the convention that ownership is expressed through a rate of zero, plus that recorded workaround.

**Failure scenario.** A Maxim reviewer answers "world-set sensors declare `drift_rate: 0` and the feed re-writes
before evaluation; working as designed". The draft hasn't addressed that answer: a re-write before
`evaluate_failures` is still overwritten inside it, and rate 0 is the identity only for homeostatic drives, for
"down" drives at values of 0 or more, and for "up" drives at values of 1 or less.

**Fix (verified: each quotation was read at `5a041bf02`).** Name the convention and its sources in §1. Add one
sentence on why the "overwrite before evaluation" workaround fails, because drift runs inside `evaluate_failures`.

### VD-BF-S3. The bio argument is aimed at interoception, but the drift tick is Maxim's model of the plant

**Anchor:** `vital_drift_world_owned_DRAFT.md::§4` ("Why A is bio-faithful"); `§6` (the issue's last line of the
proposal).

**Defect.** `tick_vital_drift` isn't a reading path. It is Maxim's own simulated physiology (stamina falls, cold
rises). "Interoception reads a body state; it doesn't set it" argues against something A doesn't remove. The
accurate argument is that a body has one physiology. When the host simulates the tissue, Maxim's integration of the
same state is a second plant, and two integrators of one state disagree. Maxim already accepts this for tool
writes (`ModulatorAffordanceTool.execute`) and for `world_set_axis`. The osmoreceptor and saturation point holds,
but it supports Q1 (normalise at the read site), not A.

**Failure scenario.** Maxim's bio lens replies that drift is the body, not interoception, and dismisses the
rationale. The proposal then stands only on its engineering half.

**Fix (unverified as to wording).** Restate as one plant, one integrator. Keep the receptor-saturation sentence
under Q1.

### VD-BF-S4. Lesson 62's false line stays unamended where it is read

**Anchor:** `docs/lessons/62-…::body` ("a need the world owns is a drive with `drift_rate: 0.0` that the world
sets"), `amended: []`; `72-zero-drift-is-not-no-writer.md`.

**Defect.** `records_layout.md` §"Lessons" says a correction "stays visible where the lesson is read", through a
body edit and an `amended` entry. Lesson 72 corrects lesson 62 only from the outside. The bodies review had
already flagged lesson 62 (BF-B1, and BF-S1's "steers needs [0, 1] intensities"), and left it out of that brief's
files. This branch is the lesson-correction branch, so leaving it again has no reason behind it.

**Failure scenario.** Slice 3's author reads lesson 62, the one its `slice3.md` §9 cites, and binds
`water_deficit_l` in litres as "a drive with `drift_rate: 0`". The overwrite appears only at run time, as
`agent_failed(protocol)`.

**Fix (unverified).** Amend lesson 62 with one `amended` entry pointing to lesson 72. Lesson 72 is still warranted
on its own: its general rule (list every writer of a slot) is new.

## NIT

### VD-BF-N1. §3.1.4 is cited for wording that is in §5.2

**Anchor:** draft `§1` (G14 bullet), `§6` (issue).

The words "clamped to the sensor's range" are at `autonomic_layer.md` line ~1069, in §5.2 GL2a's test plan. They
describe an `infant_humanoid_chilled` sensor on [0, 1]. They are not in §3.1.4, and they aren't a stated contract.
"Says drift clamps to the sensor's range, which the code doesn't do" overstates it. **Fix (verified by grep):** cite
§5.2, and call it test-plan wording.

### VD-BF-N2. Lesson 72's identity claim needs its value bounds

**Anchor:** `72-…::body` ("homeostatic or draining, where rate 0 is the identity").

`drift_step` at rate 0 is the identity for "down" only when the value is 0 or more (`max(0.0, …)`). The draft's §1
has the same wording. It is true for `minecraft_player`'s [0, 40], but a signed draining store would be clamped.
**Fix (verified against `sem.py::drift_step`):** add "for values of 0 or more".

### VD-BF-N3. The issue is not reproducible from its own text, and A's matching scope is unstated

**Anchor:** draft `§6`.

The probe isn't committed (`bodies/README.md`), and the issue gives no snippet. `live_world_set_sensors` holds bare
root sensor names. `world_set_axis` and `tool_bridge` match those names on the root only, but `tick_vital_drift`
walks every entity. The issue should say "root entity, bare name". **Fix (unverified):** a short repro using
`drift_step` and a one-sensor `Entity`, plus the scope phrase.

## Claims checked and found true (verified at `5a041bf02`)

The four run claims, the "up" default (`spec.py:308`), the legacy branch's write, and NAc's and §3.3's quoted text
all hold. A's byte-identical claim holds: every world-owned drive sensor has rate 0 and is homeostatic or "down",
the bench bodies' rising `d1` is modelled, and `interoceptive_outcome` reads an omitted `applied` key as 0.0.
