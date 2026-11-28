---
version: 1
id: B26
slug: client-standards-an-upgrade-is-its-own-branch
title: Client standards (an upgrade is its own branch)
date: unknown
rule: Client standards (an upgrade is its own branch)
lands_with: the first Godot upgrade
status: open
---
The Godot upgrade procedure: on the upgrade branch, bump `ci/godot.env` (version and both SHA-256s) and `EnginePin`, rerun every probe in `tools/godot_probes/` by the command in its header and compare with `docs/design/research/godot_probes.md`, refresh `tests/test_client_project.py::WARNINGS_4_7_2` from the new engine's list, and regenerate the goldens under the new key in a commit of their own. `tools/godot_probes/` is outside the gate on purpose (most probes need a window, and none is a test), so parse rot or a newly promoted warning there shows only at this rerun (S2D-N5). Review holds it until a script runs the headless half. Also re-measure whether `WebSocketPeer` holds the text packet that arrives with a close: on 4.7.2 it held none in 14 of 16 runs and 2 of 252 under load (step 7), so `tests/test_godot_net.py` accepts either, and an engine that always holds it would stay green unseen.
