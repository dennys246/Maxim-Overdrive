---
version: 1
id: O6a
slug: o6-s-mechanism-corrected-after-maxim-s-answers-2026-11-17
title: O6's mechanism, corrected after Maxim's answers (2026-11-17, O7a).
date: '2026-11-17'
legacy:
  rows:
  - log: npcs_and_sem
    position: 5
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6
amends:
- O6
---
**O6's mechanism, corrected after Maxim's answers (2026-11-17, O7a).** Maxim has no inner tool loop, so the gateway is not a backend Maxim calls: `think` is a host-called, resumable function that returns each model request as a value, the host executes it, and cancel is resuming with a `cancelled(prefix)` reply. The intent of O6 holds; "a host-supplied LLM gateway with streaming and cancellation" is replaced by this request/reply cut.
