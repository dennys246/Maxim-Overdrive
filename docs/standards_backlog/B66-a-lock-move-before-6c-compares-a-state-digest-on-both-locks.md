---
version: 1
id: B66
slug: a-lock-move-before-6c-compares-a-state-digest-on-both-locks
title: A lock move before 6c compares a state digest on both locks (owner, 2026-12-05)
date: '2026-12-05'
rule: Dependencies are locked
lands_with: step 6c's first committed replay golden (O113, O114), which makes the gate's own run the check
status: open
---
O142 (owner) amends O78, which says each lock move "reruns the whole gate, whose replay goldens are the bit-identical check", but no replay golden is committed before step 6c (`tests/test_determinism.py` says so), and the gate's determinism tests compare two runs on one lock. So a lock move that changed the physics' numbers (a numpy or scipy bump) would pass the gate. Until 6c, a lock move builds a venv from the old lock and one from the new, runs `tests/test_determinism.py::run` and `::digest` at 0.2 m and 0.1 m in each, and the PR records both digests; a difference stops the move for the owner. The 1.3.5 move (`phase1/lock-135`) was checked this way by its Determinism reviewer: identical at both spacings, with `maxim` imported. Held by review until a check compares a digest committed with the lock.
