---
version: 1
id: B1
slug: pre-push-review
title: Pre-push review
date: unknown
rule: Pre-push review
lands_with: open
status: open
---
The hand-off note and PR description carry a round summary (lenses, severity counts, deferrals), and no `src/` commit after the last round goes unreviewed. Process today; a check could compare the reviewed commit with the pushed head.
