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
- log: boundaries
  path: AGENTS.md
  cell: Working, "CI reruns need the owner's go"
---
**AGENTS.md is every provider's one instructions file; CLAUDE.md is a one-line pointer to it (owner,
2026-12-28).** The owner asked for the repository to work the same with every coding agent (Codex, Cursor,
Copilot, Antigravity and Claude Code), and ruled: delete `CLAUDE.md` and move fully to `AGENTS.md`; encrypt
the sealed spec-gen set with a key agents can reach and clear notes on how it is read; keep agent memory in a shared
place on the local machine, outside the repository. Consequences, built on `phase1/agents-md`:
- `CLAUDE.md` moves to `AGENTS.md` whole; its commands, its map of the tree and the game's blurb move to
  `docs/agents_reference.md`. Every rule sentence stays, apart from this record's own two rules, rewritten in review,
  and the standards preface's sentence on where a guard lives. Claude Code reads `CLAUDE.md` in place of `AGENTS.md`, so
  the owner amended the ruling (2026-12-28): the root keeps a `CLAUDE.md` holding only the line `@AGENTS.md`, and
  `scripts/lint_agent_docs.py` refuses anything more.
- Codex loads 32 KiB by default and `CLAUDE.md` was 44,670 bytes, so the owner ruled (2026-12-28) that `AGENTS.md` fit
  with about 1 KiB of headroom: each rule's guard moved to `docs/standards_guards.md`, under the rule's title, which
  `lint_guards` joins; the licence sentence stays, since it tells an agent what it may write. The lint holds a 31 KiB
  ceiling, the last line `End of AGENTS.md`, and no second instructions file, by name, case-folded, tracked, untracked
  or ignored; a file inside a wholly ignored folder escapes it (B97).
- The owner ruled (2026-12-28) that CI reruns need the owner's go: any workflow, by `gh run rerun` or GitHub's site,
  even after a capacity cancel. No check can see a rerun (B96).
- The sealed set's rule, held until now by a Claude-only hook and a session's memory, is written in `AGENTS.md`.
  `check_sealed_ignore` holds only its rg-based half; its encryption is its own branch (B95), which moves stage 1b's
  frozen instrument and amends O111.
- A decision record never changes; records citing `CLAUDE.md` keep naming the pointer. Live text names `AGENTS.md`;
  history keeps the old name, and so do backlog rows' titles and `rule` (B16, B67).
- Memory moved to a shared folder outside the tree, with a symlink at its old path.
