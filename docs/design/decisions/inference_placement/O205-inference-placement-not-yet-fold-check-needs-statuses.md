---
version: 1
id: O205
slug: inference-placement-not-yet-fold-check-needs-statuses
title: "`inference_placement.md` is not yet accepted: a reviewer first sets `fold_check.md`'s statuses (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: inference_placement
  path: docs/design/inference_placement.md
  cell: "header"
---
**`inference_placement.md` is not yet accepted: a reviewer first sets `fold_check.md`'s statuses (owner, 2026-12-18).** Source: the author's CS-S6 survey (`reviews/design_acceptance/survey.md`), item 4; the owner: "accept the proposals as written" (2026-12-18, relayed by the coordinating session). This record is the ruling. Later the same day, on the review round's questions, the owner: "yes, accept the amended §1.1 and the no-open-BLOCKER rule". - **Why not yet.** Its own check (`reviews/inference_placement/check_other_lenses.md`) reads "not ready to hand off": B2/D7 open and a new contract BLOCKER, taint's transitive leg. `fold_check.md` answers it with the author's claims only. - **What moves it:** a reviewer sets each `fold_check.md` row's status (O25), before `phase1/agents`' code. - **Then accepted, if that pass leaves no BLOCKER open (an open BLOCKER goes to the owner), with named open items:** N4 (`refused` and `cancelled` against `tile_and_client.md` §3.3); §6.2's OPEN divergences; the known gap `npc-inference`, which has no gate; Maxim citations re-read at the locked pymaxim; §0's "11 rulings" against the records its log holds, one with no id.
