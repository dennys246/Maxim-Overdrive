# OD-C20 upstream draft: fold of round 1

**Reports:** `bio_faithful.md` (1 BLOCKER, 4 SHOULD-FIX, 3 NIT) and `executor.md` (5 SHOULD-FIX, 4 NIT), both on
`7e788ff`. **Folded by:** the author, uncommitted on `phase3/vital-drift-upstream`. Maxim read at `5a041bf02` only,
through `git show` and `git grep`. Maxim's issues were searched by the owner's session with `gh` (terms below); no
issue was opened or commented on. **Statuses:** none set here; a reviewer sets them (B23).

| Finding | What was done |
|---|---|
| VD-BF-B1 | Recast as a question to #1361's S4. Header venue, §1 (S4 bullet, quoting §(d): `advance` is "the single caller of `tick_vital_drift`"; S4 moves the tick and keeps the write-back), §4 (the question to S4) and §6 (a comment for #1361, not an issue). OD-A1 and OD-I8 cited in the header, §1 and the roadmap row. "Done when" now drifts through `advance` or S4's single drift path, on a step clock, with at least two calls, red with the skip removed, and says it must not pass merely because S4 moved the call. |
| VD-BF-S1 | §1 cites `sem.drive_pressure` and `drive_span` (read at `5a041bf02`). Q1 rewritten: may the direction-aware `corrective_need` reuse `drive_span`'s band, as `drive_pressure` does. |
| VD-BF-S2 | §1 now names the rule argued against, "a world-set sensor takes `drift_rate: 0`", with its sources: `reachy_mini.yaml`, `porting_orient_loop.md`, exp60's `wiring.md`, `autonomic_layer.md` §3.1.3, `minecraft_player.yaml` and S4's own note; and the recorded workaround (`perception_pipeline_placement.md`), with why it fails (drift runs after the write). Also in the comment. |
| VD-BF-S3 | The bio argument is now "one body, one integrator" (§4 and the comment). The receptor-saturation point moved under Q1. |
| VD-BF-S4 | Lesson 62 amended in place: one sentence after its `drift_rate: 0.0` line pointing to lesson 72, and one `amended` entry. |
| VD-BF-N1 | §1 cites §5.2's GL2a test plan for "clamped to the sensor's range" and §3.1.4's "clamped at 1.0"; both describe a [0, 1] drive. The "doc contradicts code" claim is dropped. |
| VD-BF-N2 | Value bounds added in §1, the comment and lesson 72. |
| VD-BF-N3 | The comment carries a minimal repro (sensor spec, push, two step-clock calls, observed values) and states root-entity, bare-name scope. |
| SF-1 | Same fold as VD-BF-N1. |
| SF-2 | §1: G14 asks for a pure helper; GL2a's `test_drift_step_byte_identical.py` pins it; "No decision mentions the clamp", and G14 does not. The issue's G14 sentence is gone. |
| SF-3 | §3 item 2 rewritten: `water_deficit_l` never steers; NAc steers a raw drive only if its name is exactly an affinity key or appears in a tool's name; the read-order effect holds only for a drive named exactly `thirst` (C4, whose row now says "a drive named `thirst`"). The comment drops the read-order claim. |
| SF-4 | Option A, §4's question and the comment scope the skip to drive specs on the root entity whose bare name is in the set, with the child-`health` case. #1156 (one Entity sensor resolver) is cited where scoping comes up. |
| SF-5 | "Done when" as in VD-BF-B1. §2 records the executor's step-clock run: 2.4 and pain on the first call, 1.0 and no event on the second and third. |
| N-1 | §2, §3 and the comment state the declared range [0, 5], and that on [0, 1] `world_set_axis` itself stores 1.0. |
| N-2 | As VD-BF-N2. |
| N-3 | §1: "created empty in `__init__` and filled by `build_executor` from a backend's `world_owned_sensors` and by the DoA feed". |
| N-4 | §4 and the comment: a skipped sensor reports applied drift 0.0, key kept for `_note_drift`. |
| Issues search | "Issues: nothing found" replaced with: no duplicate; #1361 is S4's issue; #1156 related. Terms: tick_vital_drift, drift_step, world-set, world owned, vital drift, live_world_set_sensors, drive clamp, S4. |

**Left open, for the owner or the next run:**

- Q1 and Q2 go to `autonomic_layer.md` §3.3 (GL2b(i)), not to #1361, so the comment leaves them out. No issue for
  GL2b(i) was searched or found; where they are posted is still to settle.
- Lesson 72 was created on this branch, so its correction is a body edit with no `amended` entry.

**Sizes:** draft 1,493 words (budget 1,500); comment 319 words (budget 400).
