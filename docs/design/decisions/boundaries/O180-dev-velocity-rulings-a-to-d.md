---
version: 1
id: O180
slug: dev-velocity-rulings-a-to-d
title: 'Development velocity''s decisions A–D: review scales with the diff; a merge driver after V4; review reports stay; no branch bot yet (owner, 2026-12-15).'
date: '2026-12-15'
who: owner
owner_section: []
---
**Development velocity's decisions A–D: review scales with the diff; a merge driver after V4; review reports stay; no
branch bot yet (owner, 2026-12-15).** Source: the owner accepted the coordinating session's recommendations on
`docs/plans/dev_velocity.md` §3 ("accept your A–D recommendations"). This record, not the plan, is the ruling. Each
part takes effect in the step that carries it out (the plan's §7), not before.
- **A, yes.** A documents-only plan or note gets three lenses: Executor, Architecture and its one most relevant
  situational lens. A delta round reads only the lenses whose findings folded. Lens reports are capped near 800
  words. A design that changes the architecture keeps every triggered lens, Bio-faithful integration among them.
  It lands with V5 in `docs/code_review.md`; until then the charter stands as written.
- **B, yes, after V4.** `.gitattributes` routes each generated index through `scripts/records.py index` at merge.
  `scripts/lint_ids.py` stays the id-collision detector. The step that lands B rewrites CLAUDE.md's "that conflict is
  the detector" in the same branch.
- **C, no for now.** Full review reports stay in `docs/design/reviews/`. The plan leaned yes; the owner took the
  narrower call, since the reports are the audit trail that committed reviews cite. Trigger to reopen: V3's
  structured findings exist and a measured cost of the reports (clone size, search noise) is put to the owner.
- **D, not yet.** No Action merges main into open branches. Trigger: decide again after V4 and B land, with a
  count of the manual main merges they left.
