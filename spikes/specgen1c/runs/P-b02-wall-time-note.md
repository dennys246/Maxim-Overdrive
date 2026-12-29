# P-b02: wall time on three samples overlapped another CPU job

The owner ruled to keep P-b02 whole with this note ("agreed, keep P-b02 whole with the footnote", 2026-12-28, relayed
by the coordinating session).

**What happened.** The coordinating session's sequencing let another session's CPU-bound gate run on the mini during
this timed batch. Its span on the mini lies inside 17:45:00Z to 17:52:10Z on 2026-12-28. P-b02's `p4-b3` run began at
17:42:57Z, and its first three samples ran in that window. The samples' times are rebuilt by adding up each call's
`wall_s` from the run's start. The gaps between calls total 1.6 s over the run, so the rebuilt times are good to about
2 s. `p5-b3` began at 18:29:30Z, after the gate, so none of its samples overlapped.

| `p4-b3`, batch 2 | samples | calls | wall time (s) | per call (s) |
|---|---|---|---|---|
| all | 20 | 63 | 2,791.4 | 44.3 |
| overlapped (prompts `f13`, `f15`, `f31`, seed 0) | 3 | 10 | 554.5 | 55.4 |
| without them | 17 | 53 | 2,236.9 | 42.2 |

For comparison, `p4-b3` in batch 1 averaged 51.4 s per call over 52 calls. Calls differ in length, so per-call means
compare only roughly.

**What it touches.** Only wall time, as checked. On 2026-12-28 from 19:55Z, the three overlapped samples were rerun
on the quiet mini, on the same tree (a961fda), weights and server flags, into a scratch file. Every call matched the
recorded one exactly in all fields but `wall_s`, and so did each sample's score. The reruns' wall times were 136.6 s,
219.1 s and 149.2 s, against 136.7 s, 251.9 s and 165.9 s under load. Wall time is a reported cost (brief §6), not an
input to step P's keep rule (brief §7).
