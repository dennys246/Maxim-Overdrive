---
version: 1
id: B44
slug: run-maxim-when-integration-needs-it
title: Run Maxim when integration needs it
date: unknown
rule: Run Maxim when integration needs it
lands_with: open
status: open
---
Review holds it today: the Bio-faithful integration lens asks whether a claim about Maxim's behaviour cites a run, and a run's notes name its fallback endpoints. A check could hold every Phase 3 row in `docs/roadmap.md` to a citation of a run or a commit. Evidence for the rule: on 2026-11-22 a first run against pymaxim 1.3.4 sent a test prompt to api.openai.com because a blocked local endpoint fell back to the cloud (OD-I11).
