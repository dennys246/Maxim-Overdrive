---
version: 1
id: B96
slug: ci-reruns-need-the-owner-s-go
title: CI reruns need the owner's go, and nothing in the tree can see one
date: '2026-12-28'
rule: CI reruns need the owner's go
lands_with: a check that can see who reran a workflow (GitHub's run attempts and their actor), if one is ever built
status: open
---
A rerun happens on GitHub, by `gh run rerun` or from the site, so no check in the repository or the gate can see it;
review and each session's attention hold the rule. A check could read a workflow run's attempts through the GitHub
API and flag an attempt after the first whose actor isn't the owner, but a bot or the owner's own account reruns as
the same actor a session uses, so it would not tell them apart. Until a check can, the rule is review-only (O292).
