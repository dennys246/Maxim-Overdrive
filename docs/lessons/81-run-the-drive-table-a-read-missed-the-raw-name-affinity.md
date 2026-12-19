---
version: 1
id: 81
slug: run-the-drive-table-a-read-missed-the-raw-name-affinity
title: A read of Maxim's drive tables called heat inert; running them showed heat steers toward the fire
date: '2026-12-19'
section: Perception and the body
amended: []
---
**Reading Maxim's drive code line by line gave a true statement and a wrong conclusion. Running it showed the
behaviour the lines produce together.** *Evidence:* slice 3's plan (§9) and its bio-faithful review
(`docs/design/reviews/slice3/bio_faithful.md`, lines 34–36) read at Maxim `1bdae2467` that `thermal` maps to a `cold`
need and that heat yields no need (`runtime/substrate_proposal.py`, `_DRIVE_CORRECTIVE_NEEDS`;
`embodiment/sem.py::corrective_need_intensity`). Both are still true at `2f6aeb16d` (pymaxim 1.3.6). In the slice 3
entry re-check, a probe built a body the way Maxim's `scripts/orient_substrate/3_operant_feed_probe.py` does. The
body had a homeostatic root drive `thermal` (set point 0, range [-1, 1], `drift_rate: 0`) and the tools `eat_food`,
`drink_water`, `warm_by_fire`, `cool_off_in_shade` and `wander`. The probe set values through `world_set_axis` and
asked `NAc.recommend_action` and `propose_via_substrate`. At `thermal` −0.8 both picked `warm_by_fire` (0.56), and at
+0.8 they picked `warm_by_fire` again (0.56). `_read_drive_states` also passes each drive's raw value under its own
name, and `decisions/nac.py:682` maps `"thermal"` to `warm`, `fire`, `blanket` and `huddle`. Control: renaming the
drive to `body_temp` gave `warm_by_fire` at −0.8 and nothing at +0.8. Maxim's own tests for these paths passed (145 in
eight files); none covers a hot body. Probes: `.worktrees/_durable/slice3_recheck/drive_probe.py` and
`drive_probe_bodytemp.py`, run from an export of `2f6aeb16d` in its own venv, every endpoint set to a closed local
port. *Consequence:* a body whose drive is named `thermal` would walk an overheating NPC toward the fire. Maxim's
shipped bodies avoid this only because they name the drive `arms.thermal`, which matches no key. The upstream lane
records it beside OD-C12 (R-2). The rule for this repo: a claim about what Maxim *does* is run before it is written
(CLAUDE.md, "Run Maxim when integration needs it"), even when every line it cites checks out.
