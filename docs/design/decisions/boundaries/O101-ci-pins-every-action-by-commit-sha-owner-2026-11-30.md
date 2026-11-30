---
version: 1
id: O101
slug: ci-pins-every-action-by-commit-sha-owner-2026-11-30
title: CI pins every action by commit SHA (owner, 2026-11-30); this extends O32 to the workflows.
date: '2026-11-30'
who: owner
owner_section: []
---
**CI pins every action by commit SHA (owner, 2026-11-30); this extends O32 to the workflows.** Every `uses:` in `.github/workflows/` names a full 40-hex commit and, in a comment, the release it is (`actions/checkout@<sha>  # v7.0.1`), at a major whose default runtime is Node 24. A tag such as `@v7` floats: its maintainer can move it, and CI changes with no commit here, while O32 locks everything else CI rests on (the lockfiles, the base image by digest, Godot by SHA-256). An update is a deliberate bump, reviewed like any other: the reviewer checks against GitHub that the comment names the commit's own release. This folds step 2's S2W-N2, left unfolded as a repo-wide change. The rejected alternative was major tags as an exception for GitHub's own `actions/*`. `tests/test_client_project.py::test_every_action_is_pinned_by_sha_at_a_release_that_runs_on_node_24` holds it.
