---
version: 1
id: 41
slug: a-gate-waiting-on-an-upstream-fix-must-flip-on-the-fix-s
title: A gate waiting on an upstream fix must flip on the fix's source and stay red with only the defect put back
date: '2026-11-24'
section: Working with Maxim
amended: []
---
**A strict red gate for a Maxim fix is worth something only if it tracks the defect itself, and passing on the fix
doesn't show that.** *Evidence:* `tests/test_maxim_fixes_pending.py` holds OD-I1, OD-I3 and OD-I6 red on pymaxim
1.3.4. The first OD-I3 gate wrote a version 1 file of pickled arrays and asserted that `load` returned 0. It went
`XPASS(strict)` on #1773's source (`1b2e60a9`, overlaid on the installed package), which looked like proof. Review
then put `allow_pickle=True` back into #1773's loader, and the gate still passed: #1773 refuses a version 1 file by
its number before it reads a pickled array, and `load` returns 0 for every refusal, so the gate tracked the format,
not the pickle (E2, W2). The second gate put a value whose unpickling makes a directory in `version`, which 1.3.4's and
#1773's loaders read first, and asserted the directory never appeared. The delta round broke that too: a loader that
reads with pickle on but refuses before touching `version` flipped it (Executor N1, Wire N2). The gate now also
records every `allow_pickle` the loader asks `numpy.load` for, and judges both records after `load` returns, outside
its `except Exception`. It is red on 1.3.4, on 1.3.4 with only a version bump or an early return, on #1773 with pickle
back on or its version read from another key, and flips on #1773. OD-I1's gate went through the same three setups: it
flips on #1773 and stays red with only `get_totals`'s `or time.time()` put back. A metadata gate is provable the same way: OD-I6 flips with
a copy of `pymaxim-1.3.4.dist-info` whose `Requires-Dist: rich` line is #1773's. The first version of this lesson said
only a stand-in could show that, and it was wrong (E4). Two more defects the review found are of the same kind: a
module-level `importorskip` would have turned a module Maxim moved into a quiet skip of every gate (E3, W3, A2), and
the drift job's skip, once moved out of the process environment, reached `main` through one untested line (E1, W1).
The same step found lesson 40's root: `check_lock.main` read the process environment, so every test of it inherited
the drift job's skip. It now takes `env` as a required keyword.

*Consequence:* for each gate on an unreleased fix, run it in three setups before trusting it: the installed release
(red), the fix's source overlaid on it (flips), and the fix with only the defect restored (red). Assert the defect's
own effect (code ran, pickle was asked for, a clock was read), never a return value that every failure shares,
and judge it after the call, never inside a handler that swallows. A gate that can disappear,
by a skip or an untested entry point, is no gate.
