---
version: 1
id: B46
slug: no-personal-details-in-the-tree-what-tools-print
title: No personal details in the tree (what tools print)
date: unknown
rule: No personal details in the tree (what tools print)
lands_with: 'trigger: the next change to `scripts/remote_gate.py`'
status: done
done_in: phase1/velocity-suite
---
`scripts/remote_gate.py::masked` replaces each private value as a substring, so when the remote account name is a prefix of the local one it replaces only that prefix inside a local path. scp's error then printed `/Users/<user>` followed by the rest of the local account name (2026-11-23, a failed bundle copy). The output reaches only the session's terminal, but a session that pastes it into a review report or PR would publish a partial name, and the mangled path may slip past `scripts/lint_paths.py`. The check: a test where the remote user is a prefix of the local user, asserting the local home is masked whole. Proposed fix (unverified): mask the local home too, and match values only at name boundaries. Done (phase1/velocity-suite): `scripts/remote_gate.py::local_masks` masks this machine's home and account, longest
first, so the local path is replaced whole; tested by
`tests/test_remote_gate.py::test_a_remote_account_that_prefixes_the_local_one_never_leaves_the_rest_of_the_local_name`.
Matching only at name boundaries was not taken: it would let a private host show inside a longer name.
