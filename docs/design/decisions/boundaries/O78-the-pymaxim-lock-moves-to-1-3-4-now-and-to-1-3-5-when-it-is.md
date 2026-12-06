---
version: 1
id: O78
slug: the-pymaxim-lock-moves-to-1-3-4-now-and-to-1-3-5-when-it-is
title: The pymaxim lock moves to 1.3.4 now, and to 1.3.5 when it is released (owner, 2026-11-23).
date: '2026-11-23'
who: owner
owner_section: []
---
**The pymaxim lock moves to 1.3.4 now, and to 1.3.5 when it is released (owner, 2026-11-23).** 1.3.4 carries OD-I7's fix and OD-I5's (private) fix. On 1.3.4 the drift run's only failures came from the drift job's own bug. Each move reruns the whole gate, whose replay goldens are the bit-identical check, in a step of its own: `phase1/drift-and-lock` now, and its repeat at 1.3.5. The upstream lane starts that repeat when it reconciles at the 1.3.5 release (O77). The red drift job, where O75's gates turn red, is the second signal, not the trigger. *Amended (owner, 2026-12-05):* no replay golden is committed before step 6c (O113, O114), so until then a move's bit-identical check is a state digest on the old and new locks (B66), not the gate's replay goldens.
