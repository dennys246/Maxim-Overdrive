---
version: 1
id: B24
slug: word-budgets-for-documents
title: Word budgets for documents
date: unknown
legacy:
  three_cells: true
rule: Word budgets for documents
lands_with: unknown
status: done in part
done_in: 'PR #4'
---
Checked for the plan only, by `scripts/check_plan.py` on `phase1/design-v2`. Missing: a check over `docs/design/` (no existing document grows past its size at the merge; a new one at most 6,000 words) and over review reports (3,000). The roadmap (O41) and `docs/plans/checklists.md` (O42; each step's section deleted when its PR merges) are exempt. Whether owner-decision rows and errata count against an existing design document's budget is still for the owner to confirm.
