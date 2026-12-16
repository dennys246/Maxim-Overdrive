---
version: 1
id: B62
slug: a-spike-s-godot-project-sits-outside-the-godot-check
title: A spike's Godot project sits outside the gate's Godot check (slice 2's build review, 2026-12-14)
date: '2026-12-14'
rule: Client standards (Godot)
lands_with: 'step 10, which deletes both spikes and closes this row, or slice 3''s client if it starts as a spike; until then each spike branch loads its own project by hand and reads the output (slice 2''s did, 2026-12-14)'
status: open
---
`scripts/godot_check.py` and `tests/test_godot_gate_fixtures.py` load `client/` only, so nothing in the gate loads `spikes/slice/godot` or `spikes/slice2/godot` (slice 2's build review, round 1, Client SF2, `docs/design/reviews/slice2_build/round1_client.md`). Godot 4.7.2's `--check-only` also exits 0 on a parse error: a planted type error in `main.gd` printed three `Parse Error` lines and exited 0, so a spike author who reads the exit code is told nothing. Slice 2's commits dc9f7a4 and 8a34f1c said a planted error "fails" the check: true only of the printed output. The check: a gate step that runs each `spikes/*/godot` project through `godot_check.run_godot` and scans its output for `godot_check.ERROR_LINE`, as the client's step does.
