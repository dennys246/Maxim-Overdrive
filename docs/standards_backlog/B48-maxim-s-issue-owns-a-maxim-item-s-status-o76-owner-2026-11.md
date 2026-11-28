---
version: 1
id: B48
slug: maxim-s-issue-owns-a-maxim-item-s-status-o76-owner-2026-11
title: Maxim's issue owns a Maxim item's status (O76; owner, 2026-11-23)
date: unknown
rule: Maxim's issue owns a Maxim item's status (O76; owner, 2026-11-23)
lands_with: 'open: the upstream lane''s second run (O77), at the next Overdrive tag or Maxim release, reports to the owner whether a hand reconciliation missed a status change; the next planning session then assigns the build to a code step'
status: open
---
A scheduled check, kept apart from the drift job, that reads each `#n` and draft `file::symbol` the roadmap's Phase 3 and `docs/maxim_upstream/` cite, against Maxim's GitHub and `origin/main`, and fails on a row whose status disagrees: a closed issue still listed as open, a fix in a release the row says is unreleased, or a symbol gone from the file. Until then the upstream lane rereads them at each tag and each Maxim release (O77).
