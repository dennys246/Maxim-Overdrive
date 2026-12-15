# Vital-drift upstream draft: round 1, Executor lens

**Reader:** Executor. **What was read:** `git diff origin/main...HEAD` at `7e788ff`:
`docs/maxim_upstream/vital_drift_world_owned_DRAFT.md`, `docs/lessons/72-zero-drift-is-not-no-writer.md`, the OD-C20
roadmap row and the README row. Overdrive citations were checked in this tree: lesson 62, the BF-S1 table in
`docs/design/reviews/bodies/README.md`, `sem_stimuli.md` §4.4 and O77. Maxim was read only at `5a041bf02`
(`5a041bf024a23e6bd2db093524532c8279376a42`), through `git show` and `git grep`. Maxim's issue tracker was **not**
searched, so the draft's "Issues: nothing found" is unchecked.

**What was run:** `git archive 5a041bf02` into `<scratchpad>/maxim5a/src`, with a fresh Python 3.12 venv holding
Maxim's runtime dependencies and Maxim installed `--no-deps -e` from that export. The probe was
`<scratchpad>/maxim5a/probe/probe.py`, run with `python -I`, a scrubbed environment, HOME in the scratchpad and
`OPENAI_BASE_URL`, `ANTHROPIC_BASE_URL` and `OLLAMA_HOST` pointed at `127.0.0.1:9`. It makes no model call. `body.time.time` was
patched to a step clock. Neither repository was written to, apart from this file.

**Counts:** 0 BLOCKER, 5 SHOULD-FIX, 4 NIT.

## What holds (verified)

- **The write-back** (`body.py::Embodiment.tick_vital_drift`, lines 634–683): the drive-spec branch does
  `metrics[key] = drift_step(ds, current, dt)` unconditionally, and neither branch reads `live_world_set_sensors`.
  `evaluate_failures` is its only caller (`git grep "tick_vital_drift("`).
- **`sem.py::drift_step`**: "up" returns `min(1.0, value + rate·dt)`. The YAML reference's Entropic Drive Fields table
  gives `"up"` as the default, and the probe confirms that a spec without `drift_direction` parses as `up`.
- **The drift-before-pain inference is correct, and now run.** A root sensor `water_deficit_l` (range [0, 5], entropic,
  default direction, rate 0, deprivation 2.0) was in the live set and pushed with `world_set_axis(..., 2.4,
  owner="overdrive_world")`, which stored 2.4. Results, one `evaluate_failures` per clock second: on the first call the
  value stays 2.4 and fires `drive:water_deficit_l:deprived`. On the second and third calls the value is 1.0 with no
  event. The first call never drifts (`_last_poll == 0`), so "after the first tick" is exact.
- **Option A is byte-identical on shipped live sensors** (verified for the root-scoped form; see SF-4). The live set
  is filled only from backend `world_owned_sensors` (`bootstrap.py:574–575`) and by the DoA feed (`azimuth`,
  `audio_localization.py:395`). On `minecraft_player` the live drives are `food` ("down"), `health` and `oxygen`
  (homeostatic), all at rate 0. The probe simulated A (skip live root drives, with applied drift 0.0) and compared
  it with the real `tick_vital_drift` over each range's endpoints and interior points, at dt ∈ {0, 1e-4, 1, 600}.
  It found 0 mismatches in values or in the returned `applied` map. Reachy's `head_yaw`/`body_yaw` carry no drive.
  `azimuth` is homeostatic at rate 0, which is the identity (code read). The world sensors of `minecraft_bench` and
  `bench57` carry no drives, and their `d1` is "deliberately NOT modality: world". No live sensor is a legacy-branch
  name.
- C1–C4 match the README table. `git log 20230c22..5a041bf02` touches none of the four cited files, nor
  `audio_localization.py` or `tool_bridge.py`. `_DRIVE_CORRECTIVE_NEEDS`, `_DRIVE_TOOL_AFFINITIES["thirst"]`, NAc's
  ">1 is a raw sensor" comment, the substrate_proposal "out of scope for break 1" line, the `minecraft_player`
  quotes, the `embodiment.md` #508 entry, the five "up" bodies all at [0, 1], §3.3's quote and the GL2b "not
  started" status (plan header) are all as cited. Lesson 62's quote is at line 26 as cited.

## Findings

### SF-1. The clamp sentence is mis-cited to §3.1.4, and the same plan states the code's behaviour
`vital_drift_world_owned_DRAFT.md::§1` (the G14 bullet) and `::§6` (the issue: "`autonomic_layer.md` §3.1.4 says drift
clamps 'to the sensor's range'"). The phrase "clamped to the sensor's range" is in §5.2, the GL2a gate (line 1069),
not §3.1.4. §3.1.4 (line 537) says "clamped at 1.0", which is what the code does. Both passages describe the [0, 1]
`infant_humanoid_chilled` cold drive. **Failure:** a Maxim reader opens §3.1.4, finds "clamped at 1.0", and dismisses
the "doc says one thing, code another" argument, the one piece of the issue meant to show the clamp is unintended.
**Fix (unverified as wording):** cite §5.2, and say both passages describe a [0, 1] sensor, so the plan never
considered a wider range. Don't call it a contradiction.

### SF-2. G14 neither records the clamp nor owns the byte-identical pin
`::§1` ("G14 … factored … and pinned it byte-identical … It records that drift is clamped, not why"), `::§4` A ("its
G14 pin") and `::§6` ("G14 pins the arithmetic"). `DECISIONS.md` G14 (lines 679–687) says only that the record is
"reported net of the declared drift … (a pure helper factored from `Embodiment.tick_vital_drift`'s arithmetic)". Its
byte-identical pin is the trio and `encoding_tag` golden. G14 says nothing of a clamp (no "clamp" in the entry).
The `drift_step` pin, `tests/unit/test_drift_step_byte_identical.py`, is GL2a's build test. The clamp is recorded
only in docstrings (`drift_step`; `tick_vital_drift`'s "clamp included") and in autonomic §5.2. **Failure:** the
issue misstates a Maxim decision to Maxim's owner. **Fix (verified by the reads above):** "G14 asks for a pure helper
from the arithmetic. GL2a's `test_drift_step_byte_identical.py` pins it. No decision mentions the clamp."

### SF-3. The NAc steering condition is wrong, and §3's step 2 doesn't apply to the scenario's sensor
`::§3` item 2 ("only if the sensor's name contains `thirst`") and the issue's "whether NAc steers depends on whether it
reads before or after the tick". `nac.py` (lines ~2375–2399) steers a raw drive in (0.5, 1] in two ways. The first
is `drive_lower in tool_lower`: the *drive name* is a substring of the *tool name*. The second is
`_DRIVE_TOOL_AFFINITIES.get(drive_lower)`: an **exact** key. A drive named `thirst_level` contains "thirst" yet
misses the affinity table. The scenario's `water_deficit_l` steers only toward a tool whose name contains
`water_deficit_l`, so with any realistic tool set it steers at neither value. Read order then changes nothing. C4 holds
only because its drive is named exactly `thirst` and its tool `drink_thirst`. **Failure:** Maxim checks §3.2 against
the code, finds it false for the very sensor the scenario names, and discounts the rest. **Fix (unverified as
wording):** "NAc steers a raw drive only if its name is an affinity key or appears in a tool's name. For a drive
named `thirst` (C4), that depends on read order. For `water_deficit_l` it never steers."

### SF-4. Option A's byte-identity claim needs A scoped to the root entity
`::§4` A and `::§6` ("skips sensors in `live_world_set_sensors`"). The set holds bare names of **root** sensors
(`world_set_axis` writes only `root.vital_metrics`). `tick_vital_drift` walks every entity, and acquired or imagined
entities are reparented under the root. Implemented literally as `ds_name in live`, A would also freeze the drift of
a same-named drive on a child entity (a held item's `health`, say). That breaks "byte-identical for every shipped live
sensor" on a live Minecraft body whenever such a child exists. No shipped item declares a drive (`git grep drift_mode`
outside `bodies/`), but runtime-built specs (`normalize_llm_entity_spec`) can. **Fix (verified on `minecraft_player`
only):** state "drive specs on the root entity whose name is in the set". The probe's A was written that way.

### SF-5. The "Done when" test can pass with the fix absent
`::§6` ("a test with a world-owned rising drive at 2.4 keeps 2.4 across `evaluate_failures`, red with the skip
removed"). The first `evaluate_failures` call never drifts (`_last_poll == 0`). In the probe, with no fix at all, a
single call kept 2.4 and fired pain. So a test with one call stays green when the skip is deleted: a test that cannot
fail. Drift also uses `time.time()`, so the test needs Maxim's `_StepClock` (or a patched clock) and at least two
calls. **Fix (verified by the probe):** "on a step clock, two `evaluate_failures` calls 1 s apart keep 2.4 and the
deprivation latch holds; red with the skip removed (it reads 1.0 on the second call)".

### N-1. The scenario never states the sensor's declared range
`::§3`, `::§6`. `world_set_axis` clamps to the declared range itself (`audio_localization.py`, the `lo_hi` clamp). With
range [0, 1] the push stores 1.0, `sem_stimuli.md` §4.4's expected value is 1.0, and no overwrite occurs. The
overwrite needs a declared range above 1 (the probe used [0, 5]). Say so in the scenario and the issue.

### N-2. "Down at rate 0 is the identity" holds only for non-negative values
`::§1` (last bullet), `::§6`, lesson 72 ("holds only for those directions and for values in [0, 1]"). `drift_step`
"down" is `max(0.0, value − 0)`, which turns a negative world value to 0. Homeostatic is the identity everywhere;
"up" is the identity for values ≤ 1, not only in [0, 1]. No shipped live drive has a negative range, so A's claim
stands. The lesson's condition is misstated.

### N-3. "Set in `__init__`" misdescribes the live set
`::§1` (third bullet). `Embodiment.__init__` creates it **empty** ("Empty (the default) = sim semantics"). It is filled
by `build_executor` (`bootstrap.py:574–575`) and by the DoA feed. Say "created empty in `__init__`, filled by
`build_executor` from a backend's `world_owned_sensors`".

### N-4. "Applied drift 0" should say the key is kept
`::§4` A. `tick_vital_drift`'s returned map feeds GL2a's drift netting (`_note_drift`). Byte-identity holds only if a
skipped sensor still reports `0.0` rather than dropping its key. The probe kept the key and matched. Say "reports 0.0".

## Not checked

Maxim's GitHub issues. `docs/bugs/README.md` exists, but its contents weren't searched. Physiology: another lens.
