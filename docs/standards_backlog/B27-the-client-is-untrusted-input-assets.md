---
version: 1
id: B27
slug: the-client-is-untrusted-input-assets
title: The client is untrusted input; assets
date: unknown
rule: The client is untrusted input; assets
lands_with: the step that adds the first export preset
status: open
---
The first export preset must keep tests and probes out of player builds: `export_presets.cfg` sets `exclude_filter` to cover `tests/*`, and `tests/test_client_project.py` asserts every preset does. Godot's default exports every file under `res://`, which would ship the runner, the golden scene (it writes a PNG to a path from argv) and test-only global classes (S2W-S4).
