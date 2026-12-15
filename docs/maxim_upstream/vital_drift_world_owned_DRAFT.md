# The body tick overwrites a drive the world owns: a question to #1361's S4 (DRAFT)

**Overdrive id:** OD-C20 (`docs/roadmap.md`, Phase 3, tier C). **Venue:** a comment on Maxim #1361, a question to
`docs/plans/experience_clock_decay.md` §(d), S4, which owns `tick_vital_drift`'s caller (§6). Two questions to
`autonomic_layer.md` §3.3 (GL2b(i)) ride separately (§4). Related: OD-A1, OD-I8. **Maxim tree read:** `origin/main`
`5a041bf02` (2026-12-14); re-checked before posting (Maxim `main` 4 commits ahead, none in the cited files). **Filed** 2026-12-14: §6 on #1361, §4's questions as #1977. **Source:** the bodies review's BF-S1, verified by a Maxim run
(`docs/design/reviews/bodies/README.md`); this draft's review is `docs/design/reviews/vital_drift_upstream/`.

## 1. What is argued against

The rule **"a world-set sensor takes `drift_rate: 0`"**: Maxim expresses world ownership of a drive through a drift
rate of zero, and trusts the body tick to leave it alone. Its sources at `5a041bf02`: `reachy_mini.yaml` (azimuth,
"drift_rate MUST be 0: a world-set sensor must not auto-return"), `docs/embodiment/porting_orient_loop.md`,
`docs/experiments/rationale/exp60-drowning/wiring.md` ("the drift loop must not fight it"), `autonomic_layer.md`
§3.1.3, `minecraft_player.yaml` ("the drift loop must never fight the writer") and S4 itself ("every drive in
`minecraft_player.yaml` has `drift_rate: 0.0` (world-owned)"). Its recorded workaround is
`deferred/perception_pipeline_placement.md`: the feed "MUST overwrite `vital_metrics[azimuth]` each tick before
evaluation".

The rule fails for a rising drive. `embodiment/body.py::Embodiment.tick_vital_drift` stores
`sem.drift_step(spec, value, dt)` into every drive-spec sensor, and never reads `live_world_set_sensors`.
`drift_step` returns `min(1.0, value + drift_rate·dt)` for an entropic "up" drive (the YAML default), so at rate 0 it
is the identity only for values of 1 or less. Homeostatic drives are the identity everywhere; "down" drives for values
of 0 or more. The workaround fails too: drift runs inside `evaluate_failures`, after any pre-evaluation write.

**Searched (B22) at `5a041bf02`:** `DECISIONS.md`, `docs/plans/` (active, `deferred/`, `archive/`),
`docs/bugs/README.md`, `docs/agents/` and `src/` for `tick_vital_drift`, `drift_step`, `drive_pressure`,
`corrective_need_intensity`, `_DRIVE_CORRECTIVE_NEEDS`, `recommend_action`, world-set, world-owned,
`live_world_set_sensors`, `drift_direction`, thirst, interoception. Maxim's issues (with `gh`) for tick_vital_drift,
drift_step, world-set, world owned, vital drift, live_world_set_sensors, drive clamp and S4. Found:

- **S4 owns the caller.** `experience_clock_decay.md` §(d) (PROPOSED, #1361) makes `Embodiment.advance(dt_s)` "the
  single caller of `tick_vital_drift`", keeps `_note_drift`, and leaves `evaluate_failures` evaluate-only. S4 moves
  the tick; it keeps the write-back. Overdrive tracks #1361 as OD-A1 and the wall-clock drift as OD-I8, placed in S4.
- **No decision mentions the clamp.** G14 asks for a pure helper factored from `tick_vital_drift`'s arithmetic;
  GL2a's `tests/unit/test_drift_step_byte_identical.py` pins it. The clamp is in docstrings and in
  `autonomic_layer.md` §5.2's GL2a test plan ("clamped to the sensor's range"); §3.1.4 says "clamped at 1.0". Both
  describe a [0, 1] cold drive: the plan never considered a wider range.
- **The [0, 1] premise** is at `decisions/nac.py::NAc.recommend_action` ("Drives are [0,1] by contract; a value >1 is
  a raw sensor").
- **The world-owned marker exists.** `Embodiment.live_world_set_sensors` is created empty in `__init__` and filled by
  `build_executor` from a backend's `world_owned_sensors` and by the DoA feed. It holds bare names of root sensors.
  `ModulatorAffordanceTool.execute` keeps modeled writes and credit off them, and `world_set_axis` refuses anonymous
  writes (#508). Root-versus-child name scoping is #1156's ground (one Entity sensor resolver).
- **A normaliser for rising drives exists.** `sem.drive_pressure` and `drive_span` give an entropic drive a [0, 1]
  pressure from its satisfaction toward its deprivation threshold, either direction, kept off the selection path.
  `corrective_need_intensity` returns `None` for "up"; §3.3 makes the need map two-sided for `temp`/`thermal` only.
- **Issues:** no duplicate. #1361 is S4's issue; #1156 is related.

So the write-back is a question to S4, not a new item, and the corrective-need half is questions to §3.3.

## 2. Evidence

Run (2026-12-12) on pymaxim 1.3.5 and `origin/main` `20230c22`, own venvs, endpoints at a closed port, calling
Maxim's own functions; same output:

| Claim | Result |
|---|---|
| C1 | `drift_step(spec, 2.4, 1.0)` gives 1.0 at rate 0. Through `tick_vital_drift`, an `Entity`'s `water_deficit_l` of 2.4 becomes 1.0 |
| C2 | `corrective_need_intensity` gives `None` for a rising drive at 0.3, 0.9 and 2.4; controls: "down" 0.8, homeostatic 1.0 |
| C3 | `_DRIVE_CORRECTIVE_NEEDS` holds `temp`, `thermal`, `food`, `health`; nothing maps to `thirst` |
| C4 | `NAc.recommend_action` with a drive named `thirst` at 0.9 and 1.0 picks `drink_thirst`; at 1.01 and 2.4, nothing |

`git log 20230c22..5a041bf02` touches none of the cited files. The executor review re-ran at `5a041bf02` on a step
clock: a root `water_deficit_l` (range [0, 5], rate 0, deprivation 2.0) pushed to 2.4 by `world_set_axis` keeps 2.4
and fires pain on the first `evaluate_failures` (which never drifts), then reads 1.0 with no event on the second
and third. The overwrite needs a declared range above 1: on [0, 1], `world_set_axis` itself stores 1.0.

## 3. The failing scenario

Overdrive's world pushes each NPC's water deficit in litres, `world_set_axis(emb, "water_deficit_l", 2.4,
owner="overdrive_world")`, on a root sensor declared [0, 5] and in `live_world_set_sensors` (`sem_stimuli.md` §4.4).
The next drift tick writes 1.0 over 2.4. Then:

1. Overdrive's one-writer check sees the stored value differ from the push and ends the NPC as
   `agent_failed(protocol)`. Without it, every deficit above 1 L reads as 1 L, and pain above a threshold of 1 never
   fires.
2. `water_deficit_l` never steers NAc: it steers a raw drive only if the drive's name is exactly an affinity key or
   appears in a tool's name. For a drive named exactly `thirst` (C4), steering depends on whether NAc reads before or
   after the tick.
3. No corrective need is derived, at any value.

## 4. The question and the options

**To S4:** should `advance`, as the single drift caller, skip drive specs on the root entity whose name is in
`live_world_set_sensors`, both branches, reporting applied drift 0.0 (key kept for `_note_drift`)?

- **A (recommended).** That skip. No type change; byte-identical with an empty set, and on every shipped live sensor
  (probe at `5a041bf02`: 0 mismatches in values or the `applied` map on `minecraft_player`, dt ∈ {0, 1e-4, 1, 600}).
  Root scoping matters: a child's same-named drive (a held item's `health`) must keep drifting. `drift_step` and its
  pin are untouched.
- **B.** `drift_step` returns the value at rate 0: edits the pinned helper, keeps ownership-by-zero-rate.
- **C.** Clamp to the declared range: still writes a world value.
- **D.** Normalise only at the read site. Needed (Q1), but leaves the overwrite.

**Why A is bio-faithful: one body, one integrator.** `tick_vital_drift` is Maxim's model of the plant. When the host
simulates the tissue, Maxim integrating the same state is a second plant, and two integrators of one state disagree.
Maxim already accepts this for tool writes and credit; A extends it to drift.

**Questions to §3.3 (GL2b(i)), posted separately:**

- **Q1.** May the direction-aware `corrective_need` reuse `drive_span`'s band, as `drive_pressure` does, to grade a
  rising entropic drive in the spec's units, with `corrective_need_intensity` byte-identical? That is the read-site
  saturation: a receptor saturates in its firing range, never in the tissue. NAc's >1 skip then stays correct.
- **Q2.** May the need map gain `water` → `thirst`? `NAc._DRIVE_TOOL_AFFINITIES` maps `thirst` to `drink`, `water`,
  `consume`.

## 5. What Overdrive does meanwhile

No workaround (no renamed sensor, pre-normalised value or re-push). Step 5b's water need stays unbound to a Maxim
drive. A test that needs the behaviour first becomes a strict red gate naming OD-C20, with a
passing test that the bridge's push carries the deficit.

## 6. The comment for #1361, ready to post

```markdown
A question for S4 (§(d), "Body drift on the same clock"): should `Embodiment.advance`, as the single caller of
`tick_vital_drift`, skip sensors the world owns?

Today `tick_vital_drift` stores `sem.drift_step(spec, value, dt)` into every drive-spec sensor and never reads
`Embodiment.live_world_set_sensors`. For an entropic "up" drive (the YAML default), `drift_step` returns
`min(1.0, value + drift_rate*dt)`, so `drift_rate: 0` is the identity only for values of 1 or less. A world-owned
rising drive in natural units is overwritten. S4 moves this call into `advance`; it doesn't change it.

Repro at origin/main 5a041bf02 (also pymaxim 1.3.5): an entropic drive `water_deficit_l`, default direction, range
[0, 5], `drift_rate: 0`, deprivation 2.0, on the root entity and in `live_world_set_sensors`;
`world_set_axis(emb, "water_deficit_l", 2.4, owner="host")`. On a step clock, the first `evaluate_failures()` keeps
2.4 and fires pain (it doesn't drift yet); the second, 1 s later, reads 1.0 and fires nothing.

The rule "a world-set sensor takes `drift_rate: 0`" (`reachy_mini.yaml`, `minecraft_player.yaml`, exp60's wiring,
S4's own note on the survival rigs) holds only because every world-owned drive shipped today is homeostatic or "down".
Re-writing before evaluation (`perception_pipeline_placement.md`) doesn't help: drift runs after the write.

Proposed for S4: `advance` skips drive specs on the root entity whose bare name is in `live_world_set_sensors`, in
both branches, reporting applied drift 0.0 so `_note_drift` keeps its key. Root only, since the set holds root names
and a child's same-named drive should still drift (#1156's ground). No type change; byte-identical with an empty set
and on every shipped live sensor (checked on `minecraft_player`). One body, one integrator: when the host simulates
the tissue, a second integration of the same state disagrees with it.

Done when: a test drifts through `advance` (or whatever S4 makes the single drift path), on a step clock, with at least
two calls, and the world's 2.4 survives both; red with the skip removed. It must not pass merely because S4 moved the
call out of `evaluate_failures`.

From Maxim Overdrive (OD-C20).
```
