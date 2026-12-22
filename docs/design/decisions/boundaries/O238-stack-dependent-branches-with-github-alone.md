---
version: 1
id: O238
slug: stack-dependent-branches-with-github-alone
title: 'Dependent branches stack with GitHub''s own PR bases, merged in, never rebased (owner, 2026-12-19).'
date: '2026-12-19'
who: owner
owner_section: []
---
**Dependent branches stack with GitHub's own PR bases, merged in, never rebased (owner, 2026-12-19).** Source: the
owner asked whether to stack PRs and agreed to the coordinator's recommendation ("perfect, agreed"). CLAUDE.md's
"Stack dependent branches with GitHub alone" states the rule.
- **Why.** Several branches build on unmerged parents (the mass ledger on `phase1/destroy-mass`, the inference fold on
  `phase1/inference-status`). With `main` as their base their PRs show the parent's diff too.
- **No stacking tool.** Graphite, git-town and `gh stack` restack by rebase and force-push, which CLAUDE.md forbids
  and the ruleset refuses, and each rebase re-signs every commit.
- **Cost kept in view.** Each move of a parent costs each child a signed merge. Stacks do not reduce the generated
  index conflicts that cost most re-merges on 2026-12-19; that is a separate question for the owner.
- **Not checked by code.** B74.
