---
version: 1
id: O192
slug: node-in-the-gate-and-step-p-after-the-panel-merges
title: Node runs stage 1c's page scripts in the gate, on its own branch; step P's batches start once the panel page merges (owner, 2026-12-17).
date: '2026-12-17'
who: owner
owner_section: []
---
**Node runs stage 1c's page scripts in the gate, on its own branch; step P's batches start once the panel page
merges (owner, 2026-12-17).** Both answers came first through the coordinator session ("yes to S6, go ahead with
step P's batches") and the owner then confirmed each in this lane's window, with the costs below in front of them.
(1) S6: the label page's and the panel page's scripts run under a gate, by node, so their guards are tested by
running, not pinned as text. It is built on its own branch from main after the panel page merges: a pinned node
version, CI's install step and a gate step that runs both pages headless, with its own review, because it adds a
tool every session's gate needs (this Mac, the mini, CI). (2) Step P: go. Its batches run locally on the mini (R,
the 27B model, under llama-server: no hosted spend, no outward call), `p4-b3` and `p5-b3` on batch 1 first. They
start once the panel page's branch merges, because it moves the run format to v2 and `pipelines.yaml` to v2: runs
made before it would be refused by its scorer. The alternative, running from the unmerged branch, would leave every
run needing `--rescore-on-this-tree` after any later fold.
