---
version: 1
id: O13
slug: each-real-maxim-agent-runs-in-its-own-worker-process-the
title: Each real Maxim agent runs in its own worker process; the process boundary is the trust boundary (TBR-3).
date: '2026-11-16'
legacy:
  rows:
  - log: npcs_and_sem
    position: 15
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6
---
**Each real Maxim agent runs in its own worker process; the process boundary is the trust boundary (TBR-3).** The worker gets a scrubbed environment, its home set to the agent's home under the save, no API keys and the offline latch engaged; it talks to the host over a pipe opened before the latch. Workers start with `spawn`, since the latch refuses `fork` and `forkserver`. The worker's working directory is its empty agent home and prefetch is off structurally: the latch stops prefetch's `find` but not its file reads under the working directory (Maxim's second response). The LLM gateway stays in the host. Pipe latency and memory per worker are measured (B5) before Phase 4 commits to them; Windows needs an OS sandbox.
