---
version: 1
id: O141
slug: od-i1-closes-as-moot-at-pymaxim-1-3-5
title: OD-I1 closes as moot at pymaxim 1.3.5, and its gate comes out (owner, 2026-12-05).
date: '2026-12-05'
who: owner
owner_section: []
---
**OD-I1 closes as moot at pymaxim 1.3.5, and its gate comes out (owner, 2026-12-05).** OD-I1 named five sites where `x or time.time()` turned a world time of 0.0 into the wall clock. In 1.3.5 the two salience sites (`attention/salience_map.py`, `salience/salience_network.py`) test `is not None`, so 0.0 is honoured. The three `CostTracker` sites (`record`, `get_totals`, `get_per_provider_totals`) no longer take a caller time at all: they warn and use the wall clock by design (D-WC5, Maxim #1769). O75's gate measured `get_totals(now=0.0)`, but on 1.3.5 it never got there: its setup's `record(timestamp=1.0)` raised the `DeprecationWarning`, which warnings-as-errors turns into a failure outside the gate's `raises=AssertionError`, so the gate failed rather than staying XFAIL or going `XPASS(strict)`. Its bar is moot, not met. Overdrive's `src/` calls no `CostTracker`, so nothing here reads a cost tracker's time. The owner chose to close the row as moot and delete the gate and its stand-in with the other two (`phase1/lock-135`), over keeping a plain regression test on the salience sites or opening a Phase 3 item against D-WC5.
