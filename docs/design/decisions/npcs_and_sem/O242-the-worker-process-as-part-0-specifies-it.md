---
version: 1
id: O242
slug: the-worker-process-as-part-0-specifies-it
title: The worker process as agent line part 0 specifies it (author, 2026-12-19).
date: '2026-12-19'
who: author
owner_section:
- log: npcs_and_sem
  path: docs/design/agent_channel.md
  cell: §1-§3, §12
corrects:
- O13
---
**The worker process as agent line part 0 specifies it (author, 2026-12-19).** O13's decision stands: one worker
process per real agent, its boundary the trust boundary. Its mechanism is corrected where part 0's review found it
unsafe or unbuildable (Exec B1, TB3-B1, ATR-B1, ATR-B2). The worker starts with `subprocess.Popen` of a fresh
interpreter run `-s -P`, never `multiprocessing` (whose `spawn` would unpickle across the channel) and never `-I`
(which ignores `PYTHONHASHSEED`). It talks to the host over a `socket.socketpair()`, not a pipe. Its environment is an
allowlist, not a scrub. It sets hard resource limits and engages the offline latch before it processes its first
frame, and its stderr goes to a bounded host-side ring. Its modules are `simcore.host.agent_channel` and
`simcore.host.agent_worker`. "Windows needs an OS sandbox" becomes: no platform has one yet, so guest sessions with
real NPCs are refused everywhere until O30's sandbox lands, and macOS can't cap a worker's memory
(`known_gaps/real-npcs-run-on-macos-and-linux-only.md`).
