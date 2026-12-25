---
version: 1
id: B92
slug: agent-data-tags-have-no-owner-or-registration
title: agent_data's verification tags have no design owner and no contract registration (5b PR (3b), 2026-12-24)
date: '2026-12-24'
rule: One owner per contract
lands_with: 'the next agents PR that touches data/agents'
status: open
---
`simcore.core.agent_data.TAGS` (`verified`, `to_verify`, `engineering`) closes the vocabulary a worker's data file
tags its numbers with. No design section owns it, and `docs/design/contracts.md` has no row for it, so
`scripts/lint_contracts.py` checks no copy of it. It is a different axis from the provenance vocabulary O281 made one
(`world_model.md` §1.1: where a value came from); these tags say whether a worker's number has been checked.

- **Seen.** While O281 moved fire's and the bodies' provenance tags onto one module (`simcore.core.provenance`), the
  agents' tags were left apart by the owner's ruling (O281), with this row as their tracking.
- **Lands with** the next agents PR that touches `data/agents`: it gives the tags an owner section, a marker and a
  registry row, or folds them into the provenance vocabulary if that session finds the axes are one.
