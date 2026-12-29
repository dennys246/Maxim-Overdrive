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
`scripts/lint_agent_docs.py::check_agent_docs` reads every name git sees, ignored ones included, but git reports a
folder ignored as a whole by its name alone (`--directory`), so a file inside it is never named: with `.claude/`
ignored, by the repository or a user's global ignore file, `.claude/CLAUDE.md` and `.claude/rules/*.md` pass, though
Claude Code loads them (agents_md delta 2, Trust T2-5 and Wire W2-3). A tracked symlink to a folder is one name to
git too, so `.cursor` linked to a folder holding `rules/a.mdc` passes the same way (delta 3, T3-5). Listing inside such folders would walk `.venv/`
and `.worktrees/`, where other sessions' own instruction files live, and refuse them. A check that walks only the
folders a tool reads instructions from (`.claude/`, `.cursor/`, `.github/`, the tree's own folders) would close it;
until then review holds the rest of the rule.
