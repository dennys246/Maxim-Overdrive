---
version: 1
id: B37
slug: going-public-restores-the-checks-it-relaxed
title: Going public restores the checks it relaxed
date: unknown
rule: Going public restores the checks it relaxed
lands_with: '**done in part** (`phase1/go-public`): macOS runs on every PR again, pinned by `tests/test_check_lock.py::test_linux_and_macos_run_on_githubs_runners_for_every_pull_request_and_the_weekly_drift`; the visibility check stays open'
status: done in part
done_in: '`phase1/go-public`'
---
`docs/roadmap.md`, "Before the repository goes public", lists the steps; nothing can see repository visibility from the tree, so review holds it. A check could be a workflow step on push to main that fails when the repository is public and `test.yml` still skips macOS on pull requests (owner, 2026-11-21)
