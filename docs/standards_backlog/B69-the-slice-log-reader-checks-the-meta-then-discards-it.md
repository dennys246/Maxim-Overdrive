---
version: 1
id: B69
slug: the-slice-log-reader-checks-the-meta-then-discards-it
title: The slice log reader checks the meta, then throws the result away (slice 2's build review, delta 5, 2026-12-14)
date: '2026-12-14'
rule: Push invariants into types
lands_with: 'the next change to the meta record or to config.parse; step 10 deletes both spikes and closes this row'
status: open
---
`logbook._check_meta` parses the meta's data and builds a world from it, then drops both; `metrics.read_log` parses
the data again and reads `dx_m` under a `type: ignore`, and only a comment says the two agree (delta 5, Architecture
D5-SF2). A reader change that stopped checking something would leave metrics reading it unchecked, with every type
green. The check: the reader returns a frozen meta value that metrics takes, so the check and the use can't drift.
Recorded under O135.
