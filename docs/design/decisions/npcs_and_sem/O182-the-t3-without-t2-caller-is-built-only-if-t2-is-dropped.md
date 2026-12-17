---
version: 1
id: O182
slug: the-t3-without-t2-caller-is-built-only-if-t2-is-dropped
title: The caller that runs T3 on B3 without T2 is built in step 5 only if T2's R&D step drops T2 (owner, 2026-12-16).
date: '2026-12-16'
who: owner
owner_section: []
---
**The caller that runs T3 on B3 without T2 is built in step 5 only if T2's R&D step drops T2 (owner, 2026-12-16).** Brief §2 states T3's view and round "whether or not T2 was kept". The step 4 fold made the round derive T2 from whether the object has a list, so the round code covers both cases. No shipped caller runs T3 without T2, though: that caller would wrap stage 1b's frozen B3 loop and then run the rounds, and the step 4 review (SF2) found that no plan step owns it. The owner deferred it with a trigger: step 5 builds that caller, with its tests and with the mechanisms O181 records (`t2: false`), only when T2's step ends with T2 dropped. If T2 is kept, it is never built.
