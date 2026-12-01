---
version: 1
id: B49
slug: ci-merge-gate-and-nightly-fix-first-rule-live-outside-tree
title: CI's merge gate and the nightly's fix-first rule live outside the tree (O102)
date: '2026-11-30'
rule: macOS is advisory on pull requests and required nightly (O102)
lands_with: the required-checks half landed after the owner's edit of `main-protection` (2026-11-30); the fix-first half waits for a way to tie an open nightly issue to merging, which nothing offers today
status: done in part
done_in: phase1/ruleset-check (the required-checks half)
---
Two halves of O102 are invisible from the tree. **The required checks:** `main-protection` is a GitHub setting; O102 rules it and `scripts/check_ruleset.py::REQUIRED` states its list, and nothing goes red if the setting and the record differ, so the ruleset can drift from O102 unseen. Between this record's merge and the owner's edit they differ on purpose. **The fix-first rule:** an open "Nightly macOS gate did not pass" issue blocks no merge; review and attention hold "a leg that failed after running is fixed first". **Checked since 2026-11-30:** the nightly's `ruleset` job reads the rules on main through the API and fails, opening one issue, when the required checks differ from that list (`tests/test_workflows.py`). It compares check names only, from rulesets only: classic branch protection (none today) and fields such as `integration_id`, the strict policy or bypass actors are not compared. The fix-first rule is still held by attention.
