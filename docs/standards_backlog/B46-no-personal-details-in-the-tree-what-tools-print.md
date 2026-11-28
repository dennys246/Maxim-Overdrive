---
version: 1
id: B46
slug: no-personal-details-in-the-tree-what-tools-print
title: No personal details in the tree (what tools print)
date: unknown
rule: No personal details in the tree (what tools print)
lands_with: 'open; trigger: the next change to `scripts/remote_gate.py`'
status: open
---
`scripts/remote_gate.py::masked` replaces each private value as a substring, so when the remote account name is a prefix of the local one it replaces only that prefix inside a local path. scp's error then printed `/Users/<user>` followed by the rest of the local account name (2026-11-23, a failed bundle copy). The output reaches only the session's terminal, but a session that pastes it into a review report or PR would publish a partial name, and the mangled path may slip past `scripts/lint_paths.py`. The check: a test where the remote user is a prefix of the local user, asserting the local home is masked whole. Proposed fix (unverified): mask the local home too, and match values only at name boundaries.
