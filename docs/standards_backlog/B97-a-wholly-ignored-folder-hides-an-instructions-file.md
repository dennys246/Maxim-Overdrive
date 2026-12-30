---
version: 1
id: B97
slug: a-wholly-ignored-folder-hides-an-instructions-file
title: A wholly ignored folder hides an instructions file from the lint
date: '2026-12-28'
rule: One instructions file
lands_with: an instructions file found inside an ignored or symlinked folder, or the next change to lint_agent_docs' name list
status: open
---
`scripts/lint_agent_docs.py::check_agent_docs` reads every name git sees, ignored ones included, but git, asked as
the lint asks it (`--directory`), reports a folder ignored as a whole by its name alone, so a file inside it is never
named: with `.claude/` ignored, by the repository or a user's global ignore file, `.claude/CLAUDE.md` and
`.claude/rules/*.md` pass, though Claude Code loads them (agents_md delta 2, Trust T2-5 and Wire W2-3). A tracked
symlink to a folder is one name to git: `.cursor` linked to a folder outside the repository holding `rules/a.mdc` is
never named inside, and linked to one inside it is named by its real path, which is no tool's folder; a link inside a
real tool folder (`.cursor/rules` to `../docs`) is the same hole (delta 3, T3-5; delta 4, N7). Listing inside such
folders would walk `.venv/` and `.worktrees/`, where other sessions' own instruction files live, and refuse them. A
check that walks only the folders a tool reads instructions from (`.claude/`, `.cursor/`, `.github/`, the tree's own
folders) would close it; until then review holds the rest of the rule.
