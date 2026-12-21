---
version: 1
id: B74
slug: stacked-prs-are-held-by-review
title: Stacked pull requests are held by review and by the no-force-push ruleset (stacked-prs, 2026-12-19)
date: '2026-12-19'
rule: Stack dependent branches with GitHub alone
lands_with: 'a check that a PR whose base is not main names an open parent PR, or the owner turns on delete-branch-on-merge so GitHub retargets children itself'
status: open
---
O238 lets a branch stack on an unmerged parent. Only part of the rule is checked.

- **Checked.** The ruleset "session-branches: no force-push" refuses a rebased restack.
- **Not checked.** That a child PR's base is its parent, that it retargets to `main` when the parent merges, and that a
  stacked parent merges with a merge commit (since 2026-12-19 the ruleset allows only merge commits into `main`).
  The repository has `delete_branch_on_merge` off, but on 2026-12-19 every merged branch was deleted 2–4 s after its
  merge under the owner's account (the merge tool's own option, not the setting), and GitHub retargets a child when its
  base branch is deleted. Until that is a setting, a child whose parent's branch survives the merge shows a stale diff
  and its CI runs against the wrong base.
