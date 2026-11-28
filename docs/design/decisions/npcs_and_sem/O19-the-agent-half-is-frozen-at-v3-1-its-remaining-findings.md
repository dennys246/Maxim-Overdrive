---
version: 1
id: O19
slug: the-agent-half-is-frozen-at-v3-1-its-remaining-findings
title: The agent half is frozen at v3.1; its remaining findings become tests (owner, 2026-11-17).
date: '2026-11-17'
legacy:
  rows:
  - log: npcs_and_sem
    position: 22
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6, §12
---
**The agent half is frozen at v3.1; its remaining findings become tests (owner, 2026-11-17).** Three rounds found blockers of new kinds at ever finer implementation grain (the pipe unpickles, `-I` ignores `PYTHONHASHSEED`, an unset `HOME` falls back to the real home, a resume test that can't fail): divergence, which paper can describe and only code can prove. No more design rounds on the agent half. The delta findings (`reviews/npcs_v3_1/`) are its known-issues list, and each open BLOCKER becomes a red-first test in the `phase1/agents` PR against the scripted double behind the real worker channel: a hash probe in the worker's first frame, the worker's home and `XDG_*` set with no read of the host's home, the codec refusing pickles, an agent-state digest so the resume test can fail. The world half proceeds to `phase1/boundaries` and `phase1/gates`.
