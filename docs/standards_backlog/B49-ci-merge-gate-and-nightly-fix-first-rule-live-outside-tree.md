---
version: 1
id: B49
slug: ci-merge-gate-and-nightly-fix-first-rule-live-outside-tree
title: CI's merge gate and the nightly's fix-first rule live outside the tree (O102)
date: '2026-11-30'
rule: macOS is advisory on pull requests and required nightly (O102)
lands_with: when a check can read the ruleset (a scheduled job with a token allowed to read `main-protection`) or the owner asks for one; until then each CI policy change re-reads the ruleset by hand
status: open
---
Two halves of O102 are invisible from the tree. **The required checks:** `main-protection` is a GitHub setting; O102 names its list (golden, `prepush (ubuntu-latest, 3.12)`, `prepush (ubuntu-latest, 3.14)`), and nothing goes red if the setting and the record differ, so the ruleset can drift from O102 unseen. Between this record's merge and the owner's edit they differ on purpose. **The fix-first rule:** an open "Nightly macOS gate did not pass" issue blocks no merge; review and attention hold "a leg that failed after running is fixed first". The check that would land: a scheduled job that reads the ruleset through the API and fails when its required checks differ from O102's list.
