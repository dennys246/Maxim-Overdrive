# The body tick overwrites a drive the world owns (DRAFT)

**Overdrive id:** OD-C20 (`docs/roadmap.md`, Phase 3, tier C). **Venue:** one Maxim issue: a change to the body
tick, and two questions to `autonomic_layer.md` §3.3 (GL2b(i)), which owns corrective needs. **Maxim tree read:**
`origin/main` `5a041bf02` (2026-12-14). Re-check against a fresh fetch before filing. **Source:** the bodies design
review's BF-S1 (`docs/design/reviews/bodies/bio_faithful.md`), verified by a Maxim run
(`docs/design/reviews/bodies/README.md`, "BF-S1, verified by a Maxim run").

## 1. What is argued against

The default that **the body tick writes every drive-spec sensor, and clamps an entropic drive to [0, 1]**:
`embodiment/body.py::Embodiment.tick_vital_drift` stores `sem.drift_step(spec, value, dt)` into the metric for every
drive spec, world-owned or not, and `embodiment/sem.py::drift_step` returns `min(1.0, value + drift_rate·dt)` for a
rising ("up") entropic drive. "Up" is the YAML default direction (`docs/embodiment_yaml_reference.md`, "Entropic
Drive Fields").

**Searched (B22) at `5a041bf02`:** `DECISIONS.md`, `docs/plans/` (active, `deferred/`, `archive/`),
`docs/bugs/README.md`, `docs/agents/embodiment.md` and `src/` for `tick_vital_drift`, `drift_step`,
`corrective_need_intensity`, `_DRIVE_CORRECTIVE_NEEDS`, `recommend_action`, world-set, world-owned,
`live_world_set_sensors`, `drift_direction`, up drives, thirst, interoception and homeostasis; Maxim's issues for
`tick_vital_drift`, `drift_step`, `corrective_need_intensity`, world-owned drive and thirst. Found:

- **No decision records the write-back or the [0, 1] clamp.** G14 (`DECISIONS.md`; `grounding.md`'s G14 row;
  `autonomic_layer.md` §3.1.4) factored `tick_vital_drift`'s arithmetic into `drift_step` and pinned it
  byte-identical (`tests/unit/test_drift_step_byte_identical.py`, every shipped body). It records that drift is
  clamped, not why. §3.1.4 says drift is "clamped to the sensor's range"; the code clamps to [0, 1] whatever range the
  sensor declares. The two agree only because every shipped "up" drive declares `[0, 1]` (five bodies).
- **The [0, 1] premise** is stated at `decisions/nac.py::NAc.recommend_action` ("Drives are [0,1] by contract; a value
  >1 is a raw sensor") and in the YAML reference ("toward 1").
- **Maxim already has a world-owned marker:** `Embodiment.live_world_set_sensors` (`body.py`, set in `__init__`).
  `ModulatorAffordanceTool.execute` (`embodiment/tool_bridge.py`) keeps modeled `self_effect` writes and credit off
  those sensors, and `audio_localization.py::world_set_axis` refuses anonymous writes to them
  (`docs/agents/embodiment.md`, #508). `tick_vital_drift` never reads the set, in either branch.
- **Maxim's own world-owned drives avoid the bug by direction.** `minecraft_player.yaml` declares `health`, `food`
  and `oxygen` in natural units on `[0, 40]`, `drift_rate: 0`, "the drift loop must never fight the writer", "units
  stay the sensor's own (the P1 rule)". They are homeostatic or entropic "down", where `drift_step` at rate 0 is
  the identity. A rising drive is the one case where it isn't.
- **Corrective needs:** `autonomic_layer.md` §3.3 and §5.3 GL2b(i) (not started, fenced) make the need map
  two-sided for `temp`/`thermal` only, "every other entry … keeps no above branch". `substrate_proposal.py` calls
  entropic "up" drives "deliberately out of scope for break 1". No plan covers a rising drive's need.
- **Issues:** nothing found.

So the write-back is a new item, and the corrective-need half becomes questions to §3.3.

## 2. Evidence

Run (maxim-overdrive-f0, 2026-12-12) on pymaxim 1.3.5 and on `origin/main` `20230c22`, each in its own venv, every
endpoint pointed at a closed port, each probe calling Maxim's own function; both printed the same output:

| Claim | Result |
|---|---|
| C1 | `drift_step(spec, 2.4, 1.0)` gives 1.0 at `drift_rate` 0. Through `tick_vital_drift`, an `Entity`'s `water_deficit_l` of 2.4 is rewritten to 1.0 (applied −1.4) |
| C2 | `sem.py::corrective_need_intensity` gives `None` for a rising drive at 0.3, 0.9 and 2.4; controls: "down" 0.8, homeostatic 1.0 |
| C3 | `runtime/substrate_proposal.py::_DRIVE_CORRECTIVE_NEEDS` holds `temp`, `thermal`, `food`, `health`; `thirst`, `water_deficit_l` and `hydration` map to nothing |
| C4 | `NAc.recommend_action` with `thirst` at 0.9 and 1.0 picks `drink_thirst`; at 1.01 and 2.4, nothing |

**Re-read at `5a041bf02`:** `git log 20230c22..5a041bf02` touches none of `embodiment/sem.py`, `embodiment/body.py`,
`runtime/substrate_proposal.py` or `decisions/nac.py`, and the code reads as the run found. All four hold.

**Read, not run:** `Embodiment.evaluate_failures` applies `tick_vital_drift` before it evaluates drive pain, so after
the first tick an "up" drive whose `deprivation_threshold` is above 1 in natural units never fires. The legacy branch
of `tick_vital_drift` raises any `fatigue`, `strain` or `exhaustion` metric without a drive spec at
`vital_drift_rate`, also ignoring the world-owned set.

## 3. The failing scenario

Overdrive's world computes each NPC's water balance and pushes it each tick with
`world_set_axis(emb, "water_deficit_l", 2.4, owner="overdrive_world")`; its backend puts the sensor in
`live_world_set_sensors` (`docs/design/sem_stimuli.md` §4.4). The NPC's next cognition tick runs
`evaluate_failures`, whose drift step writes 1.0 over the world's 2.4. Then:

1. Overdrive's one-writer check finds the stored value differs from the push and ends the NPC as
   `agent_failed(protocol)`. Without that check, every deficit above 1 L would read as 1 L.
2. Read before the tick, NAc skips 2.4 as a raw sensor; read after it, NAc sees Maxim's own 1.0. Steering
   depends on read order, and only if the sensor's name contains `thirst`.
3. No corrective `thirst` need is derived, at any value.

## 4. The proposed change

**Options for the write-back:**

- **A (recommended).** `tick_vital_drift` skips every sensor in `live_world_set_sensors`, in both branches: no write,
  applied drift 0. It reuses Maxim's own marker, changes no type (CC3), and is byte-identical where the set is empty
  (every sim and scripted body) and on every shipped live sensor (`drift_rate: 0`, homeostatic or "down", so
  `drift_step` is already the identity). `drift_step` and its G14 pin are untouched.
- **B.** `drift_step` returns the value unchanged at `drift_rate` 0. Narrower, but it edits the pinned helper,
  expresses ownership through a rate that happens to be zero, and still lets a narrator write be clamped.
- **C.** Clamp to the sensor's declared range, as §3.1.4 already says. It needs the range in a pinned helper's
  signature, and it still writes a value the world owns.
- **D.** Normalise only at the read site. Needed for steering (Q1), but leaves the overwrite.

**Questions to §3.3 (GL2b(i)):**

- **Q1.** May `sem.corrective_need`'s planned direction-aware form give a rising entropic drive an intensity graded
  from `satisfaction_threshold` to `deprivation_threshold` in the spec's own units, mirroring the "down" branch, with
  `corrective_need_intensity` byte-identical? That is the read-site normalisation; NAc's >1 skip then stays correct.
- **Q2.** May the need map gain `water` → `thirst`? `NAc._DRIVE_TOOL_AFFINITIES` already maps `thirst` to `drink`,
  `water` and `consume`.

**Why A is bio-faithful.** Interoception reads a body state; it doesn't set it. Osmoreceptors in the lamina
terminalis report plasma osmolality, and the hypothalamus acts on the report; nothing in the reading path writes the
body's water. Saturation belongs to the receptor's firing range, at the read site, never to the tissue. A host world
is the plant: Maxim already says so for tool writes and credit, and A extends it to the body tick. On the Reachy the
same holds for any measured sensor.

## 5. What Overdrive does meanwhile

No workaround in this repo: no renamed sensor, no pre-normalised value, no re-push after the tick. Step 5b's water
need stays unbound to a Maxim drive until this is answered. If a test needs the behaviour before then, it becomes a
strict red gate naming OD-C20, with a passing test that the value the bridge pushes carries the deficit.

## 6. The issue, ready to file

```markdown
Title: Body tick overwrites a world-owned drive: tick_vital_drift clamps a rising drive to [0, 1] and writes it back

`Embodiment.tick_vital_drift` stores `sem.drift_step(spec, value, dt)` into every drive-spec sensor, including
sensors in `Embodiment.live_world_set_sensors`. For an entropic "up" drive (the YAML default), `drift_step` returns
`min(1.0, value + drift_rate*dt)`, so even at `drift_rate: 0` a world-measured value above 1 is overwritten.

Run on pymaxim 1.3.5 and origin/main 20230c22 (same output; code unchanged at 5a041bf02):
- `drift_step(spec, 2.4, 1.0)` gives 1.0; through `tick_vital_drift`, an Entity's `water_deficit_l` of 2.4 becomes 1.0.
- `corrective_need_intensity` gives None for a rising drive at 0.3, 0.9 and 2.4.
- `_DRIVE_CORRECTIVE_NEEDS` maps nothing to thirst.
- `NAc.recommend_action` picks `drink_thirst` at `thirst` 0.9 and 1.0, nothing at 1.01 or 2.4.

Read, not run: `evaluate_failures` drifts before it evaluates pain, so an "up" deprivation threshold above 1 never fires.

Effect for a host that owns the body (a game world, a measured robot sensor): its value is replaced, every deficit
above 1 reads the same, and whether NAc steers depends on whether it reads before or after the tick.
`minecraft_player.yaml` avoids this only because its world-owned drives are homeostatic or "down", where
`drift_step` at rate 0 is the identity; it states the rule: "the drift loop must never fight the writer".

No decision records the write-back or the [0, 1] clamp; G14 pins the arithmetic, and `autonomic_layer.md` §3.1.4
says drift clamps "to the sensor's range", which the code doesn't do.

Proposed: `tick_vital_drift` skips sensors in `live_world_set_sensors` (both branches; applied drift 0). No type
changes; byte-identical for every body with an empty set and for every shipped live sensor; `drift_step` and its
G14 pin untouched. Interoception reads a body state; it doesn't set it.

Questions to `autonomic_layer.md` §3.3 (GL2b(i)):
1. May the direction-aware corrective need grade a rising entropic drive from `satisfaction_threshold` to
   `deprivation_threshold` in the spec's units, with `corrective_need_intensity` byte-identical?
2. May the need map gain `water` -> `thirst` (the affinity table already has `thirst`)?

Done when: a test with a world-owned rising drive at 2.4 keeps 2.4 across `evaluate_failures`, red with the skip removed.

From Maxim Overdrive (OD-C20).
```
