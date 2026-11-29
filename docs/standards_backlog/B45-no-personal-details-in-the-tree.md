---
version: 1
id: B45
slug: no-personal-details-in-the-tree
title: No personal details in the tree
date: unknown
rule: No personal details in the tree
lands_with: 'No step yet: review holds it; a leak found in review gets a pattern here if one can see it'
status: done in part
done_in: 'PR #58'
---
`scripts/lint_paths.py` refuses a path under a home directory in the spellings its docstring lists, in file contents and file paths, including the dash-encoded scratchpad paths the go-public scrub's search for `/Users/` missed (21 paths in 16 review files, 2026-11-22). Review holds what it can't see: an account name outside a path (two were found by hand that day in `ci_cost/round1_trust.md`, an `ls -l` owner and the Mac mini's login), a hostname, a tailnet name, a private address, text that isn't UTF-8 (a UTF-16 log reads as binary), a symlink's target, a name starting with a character names rarely start with (`.`, `@`, `+`, an emoji), a dash-encoded home after an encoded prefix (`-Volumes-Data-Users-<name>-`), and a home glued onto a Godot path with no separator the check can tell from the project's own (`res://game/x.gd/Users/<name>`, `--path=client/x/Users/<name>`), which reads as a game directory named `Users` or `home`; a file path holding a home the check can't see is printed as it stands on its lines' findings. The mini's login is also the local part of the commit author's address, public in every commit, so redacting it keeps the tree consistent rather than secret. The scrub changes the tree, not the past: git history, the refs GitHub keeps for merged pull requests, forks, and commit and PR text still hold what was published. Rewriting `main` doesn't reach the pull request refs or forks (removing those goes through GitHub Support, per GitHub's documentation; not verified here). Whether to rewrite is the owner's call.
