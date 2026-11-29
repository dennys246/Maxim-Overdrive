---
version: 1
id: B2
slug: determinism-and-replay
title: Determinism and replay
date: unknown
rule: Determinism and replay
lands_with: Phase 1 step 5a (`phase1/sim-clock`, the intent log)
status: open
---
The server records every accepted intent with its turn. A replay test feeds a recorded log back in and gets bit-identical state. The replay's inputs are the log, the scene, the rig and the world config, which now includes `data/world/actions.yaml` (the action limits), so the log header must record them.
