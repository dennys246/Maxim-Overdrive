---
version: 1
id: O142
slug: before-6c-a-lock-move-is-checked-by-a-digest-on-both-locks
title: Before step 6c, a lock move's bit-identical check is a state digest on both locks, not replay goldens (owner, 2026-12-05).
date: '2026-12-05'
who: owner
owner_section: []
---
**Before step 6c, a lock move's bit-identical check is a state digest on both locks, not replay goldens (owner, 2026-12-05).** O78 says each lock move "reruns the whole gate, whose replay goldens are the bit-identical check". No replay golden is committed before step 6c (O113, O114), and the gate's determinism tests compare two runs on one lock, so a move that changed the physics' numbers would pass it. Step 6a's `GOLDEN_TICK_1` (`tests/test_tick_digest.py`) doesn't close that: it holds tick 1, before any law has computed a float. Until 6c's golden lands, a lock move builds a venv from the old lock and one from the new, compares a state digest at 0.2 m and 0.1 m, and stops for the owner on any difference; B66 holds that rule until a check does. This amends O78's wording and nothing else in it. The 1.3.5 move (`phase1/lock-135`, review D1 and delta DE1) was checked this way: identical at both spacings, with `maxim` imported.
