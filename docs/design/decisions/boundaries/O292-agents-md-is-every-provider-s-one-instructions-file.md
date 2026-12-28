---
version: 1
id: O292
slug: agents-md-is-every-provider-s-one-instructions-file
title: AGENTS.md is every provider's one instructions file; CLAUDE.md is deleted (owner, 2026-12-28).
date: '2026-12-28'
who: owner
owner_section:
- log: boundaries
  path: AGENTS.md
  cell: Working, "One instructions file"
moves:
- from: CLAUDE.md
  to: AGENTS.md
---
**AGENTS.md is every provider's one instructions file; CLAUDE.md is deleted (owner, 2026-12-28).** The owner asked
for the repository to work the same with every coding agent (Codex, Cursor, Copilot, Antigravity and Claude Code),
and ruled: delete `CLAUDE.md` and move fully to `AGENTS.md`; encrypt the sealed spec-gen set with a key agents can
reach and clear notes on how it is read; keep agent memory in a shared place on the local machine, outside the
repository. Consequences, built on `phase1/agents-md`:
- `CLAUDE.md` moves to `AGENTS.md` whole; its commands and its map of the tree move to `docs/agents_reference.md`,
  with the mechanics of two rules (isolation, stacked branches), so the rules keep their room. No rule moved.
- Codex loads 32 KiB by default and the file was 34,380 bytes after the move, so the file's last line is a marker,
  `End of AGENTS.md`, and its first lines tell an agent that a copy without it was cut off. `scripts/lint_agent_docs.py`
  holds the marker, a 36 KiB ceiling, and no second instructions file anywhere in the tree.
- The sealed set's rule, held until now only by a Claude-only hook and a session's memory, is in `AGENTS.md`
  ("Sealed sets stay unread"); `.ignore` keeps rg-based tools out of its two folders. Its encryption is its own branch
  (B95): it moves stage 1b's frozen instrument, which amends O111 and needs the spec-gen session's timing.
- A decision record never changes, so records citing `CLAUDE.md` (`claude-md`'s `restates`, O244's `owner_section`)
  resolve through this record's `moves` (records_layout §4). History (reviews, decisions, lessons, plans) keeps
  the old name; live text names `AGENTS.md`, except where it means Maxim's own `CLAUDE.md`.
- Memory: the Claude memory folder moved to a shared folder outside the tree, with a symlink at its old path; no
  path of it enters the repository.
