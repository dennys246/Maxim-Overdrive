---
version: 1
id: 15
slug: read-the-partner-s-existing-utilities-before-proposing-a
title: Read the partner's existing utilities before proposing a mechanism
date: '2026-11-19'
section: Working with Maxim
amended: []
---
**Lesson 13 again, at a finer grain: the duplicates are now helpers and recent fixes, not whole plans.** *Evidence:*
in one review Maxim pointed to three: `utils/seeding.py::make_agent_rng` already derived per-agent seeds with
SHA-256, so our `stable_hash_64_signed` formula would have been a second derivation; the short-question shortcut we
argued about had already been deleted for everyone (#1689, PR #1694; candidates A4, decided 2026-11-17); and `MaximHandle` already embeds an
agent, so our entry point is a separate constructor beside it, and its `stop()` runs blocking consolidation, which a
`save()` must not inherit. Our "machinery side" lean for OD-A20 was wrong for the same reason: SCN features already
reach the model through `temporal_patterns` and `[TEMPORAL]`. *Consequence:* before a draft goes out, grep the
partner's `origin/main` for each mechanism it names (seeding, the shortcut's symbols, the handle, every reader of a
clock it classifies), and re-read the issue tracker for the past week (O40; the draft v4).
