---
version: 1
id: O292
slug: agents-md-is-every-provider-s-one-instructions-file
title: AGENTS.md is every provider's one instructions file; CLAUDE.md is a one-line pointer to it (owner, 2026-12-28).
date: '2026-12-28'
who: owner
owner_section:
- log: boundaries
  path: AGENTS.md
  cell: Working, "One instructions file"
---
**AGENTS.md is every provider's one instructions file; CLAUDE.md is a one-line pointer to it (owner,
2026-12-28).** The owner asked for the repository to work the same with every coding agent (Codex, Cursor,
Copilot, Antigravity and Claude Code), and ruled: delete `CLAUDE.md` and move fully to `AGENTS.md`; encrypt
the sealed spec-gen set with a key agents can reach and clear notes on how it is read; keep agent memory in a shared
place on the local machine, outside the repository. Consequences, built on `phase1/agents-md`:
- `CLAUDE.md` moves to `AGENTS.md` whole, every rule sentence included; only its commands and its map of the tree move
  to `docs/agents_reference.md`. Claude Code reads `CLAUDE.md` in place of `AGENTS.md`, from its folder or any above, so
  the owner amended the ruling (2026-12-28): the root keeps a `CLAUDE.md` holding only the line `@AGENTS.md`, which
  imports it, and `scripts/lint_agent_docs.py` refuses anything more.
- Codex loads 32 KiB by default and `CLAUDE.md` was 44,670 bytes, so the owner ruled (2026-12-28) that `AGENTS.md` fit
  with about 1 KiB of headroom, moving only non-rule text. Each rule's `Guard:` moved to `docs/standards_guards.md`,
  under the rule's title, which `lint_guards` joins; the one sentence reworded is the standards preface's, to say where
  a guard lives. The game's blurb and the licence moved to `docs/agents_reference.md`. `scripts/lint_agent_docs.py`
  holds a 31 KiB ceiling, a last line `End of AGENTS.md`, and no second instructions file anywhere in the tree, by name,
  case-folded, tracked or not.
- The sealed set's rule, held until now only by a Claude-only hook and a session's memory, is written in `AGENTS.md`
  ("Sealed sets stay unread"). Review alone holds it: `.ignore` keeps only rg-based tools out of its two folders, and
  git, plain grep, other providers' indexes and history still reach it. Its encryption is its own branch (B95): it
  moves stage 1b's frozen instrument, which amends O111 and needs the spec-gen session's timing.
- A decision record never changes; records citing `CLAUDE.md` (`claude-md`'s `restates`, O244's `owner_section`)
  keep naming the pointer, which imports this file. Live text names `AGENTS.md`; history keeps the old name
  (reviews, decisions, lessons, plans, the closed slice spikes), and so do a backlog row's title and `rule`, which
  records_layout §4 never lets change (B16, B67), and Maxim's own `CLAUDE.md`.
- Memory: the Claude memory folder moved to a shared folder outside the tree, with a symlink at its old path; no
  path of it enters the repository.
