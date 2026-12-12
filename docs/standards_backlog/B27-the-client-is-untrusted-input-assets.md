---
version: 1
id: B27
slug: the-client-is-untrusted-input-assets
title: The client is untrusted input; assets
date: unknown
rule: The client is untrusted input; assets
lands_with: the step that adds the first export preset
status: done
done_in: phase1/remote-client
---
The first export preset must keep tests and probes out of player builds: `export_presets.cfg` sets `exclude_filter` to cover `tests/*`, and `tests/test_client_project.py` asserts every preset does. Godot's default exports every file under `res://`, which would ship the runner, the golden scene (it writes a PNG to a path from argv) and test-only global classes (S2W-S4). Done: `client/export_presets.cfg` (Windows Desktop) excludes `tests/*`, held by `tests/test_client_project.py::test_every_export_preset_keeps_the_tests_out_of_player_builds`; on 4.7.2 its pack holds 76 entries and none under `tests/`, and 268 with the filter emptied, 189 of them under `tests/`.
