---
version: 1
id: O296
slug: digest-member-5-numbers-are-held-by-a-generated-table
title: 'Digest member 5''s numbers are held by a generated, versioned table, frozen once on main (owner, 2026-12-30).'
date: '2026-12-30'
who: owner
owner_section:
- log: world_model
  path: docs/design/sim_core.md
  cell: §9
---
**Digest member 5's numbers are held by a generated, versioned table, frozen once on main (owner, 2026-12-30).**
Source: the owner, relayed by the coordinating session. Review As1, on the merge of #198 into #200, showed that a
published refusal code could change its number in member 5 with every test green. The first ratchet on
`phase1/refusal-ratchet` read the enum's spelling, a stand-in, and its round-1 review found it missed both a renumbered
`tick_digest.REFUSAL_NUMBER` and the agent failure reasons, which member 5 also numbers by place.
- On the shape of the fix, "also agreed with b": `scripts/digest_numbers.py` renders `docs/generated/digest_numbers.md`
  from the numbers the code writes, refusal codes by `REFUSAL_NUMBER` and failure reasons by
  `AgentFailed.reason_number`; `tests/test_digest_numbers.py` holds the file byte for byte; and
  `scripts/lint_digest_numbers.py` holds every row the base has to its number, at each merge base with main.
- On whether an unmerged stack parent's values are frozen (review Dt2), "agreed stack codes stay unfrozen": a value is
  frozen only once it is on main, so the lint never holds `MERGE_HEAD`'s own table.
- On the delta round's four questions, "agreed with your recommendations on all four": the table carries a format
  version, v1, and the lint refuses a version it doesn't know; a base table it can't read is a finding, never a pass.
  A deliberate renumbering under a new digest `SCHEME` is not yet expressible: the table learns the scheme at the next
  `SCHEME` change. Item type numbers (member 9, O176) stay out of the table and wait on B101.
