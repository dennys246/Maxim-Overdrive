---
version: 1
id: B35
slug: every-rule-names-its-guard-the-counts-don-t-hide
title: Every rule names its guard (the counts don't hide)
date: unknown
rule: Every rule names its guard (the counts don't hide)
lands_with: the next PR that changes `scripts/lint_guards.py`, and before Phase 1's exit
status: done
done_in: phase1/agents-md (O292)
---
`scripts/lint_guards.py::check_guards` counts a rule as enforced if any non-`docs/` path follows `Guard:`, so a rule whose substance is held by a backlog row (the future-bar rule's issue, row and evidence; the red-gate rule's `raises=`) still counts as checked. Report a third number, partly checked: a rule citing both a check path and a B row (PR #21's Wire review, S1; 2026-11-21) Done on phase1/agents-md: `check_guards` returns `GuardCounts`, and the lint prints the partly checked number beside the other two; at landing, 20 of the 27 checked rules were partly checked.
