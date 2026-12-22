---
version: 1
id: B78
slug: the-receipt-owner-block-trips-refusal-codes
title: The receipt vocabulary's owner block trips refusal.codes as either vocabulary grows (agents-design, 2026-12-21)
date: '2026-12-21'
rule: One owner per contract
lands_with: 'a `scripts/lint_contracts.py` rule for a vocabulary whose members are named after another vocabulary''s, or the next growth of `receipt.kinds` or `refusal.codes` that trips it'
status: open
---
`receipt.kinds` (owner `sem_stimuli.md` §6.2) names its kinds after refusal codes, and since 5b PR (2) (#191) most
of them are refusal codes too (`hands_full`, `empty_handed`, `act_not_offered`, `item_spent`, `agent_down`). The
`refusal.codes` check counts every refusal code in a block outside `generated/refusals.md` §1, owner lines of other
contracts included, so the receipt kinds' own defining block counts as a restatement of the refusal codes.

- **Seen.** Merging main 45b3880a into `phase1/agents-design`, the block held 8 refusal codes against the row's 8, and
  `tests/test_lint_contracts.py::test_the_real_tree_passes` failed. Two spans that were prose, not members
  (`coalesced`, `no_regulation`), were reworded out to bring it to 7; the coordinator accepted that for the merge.
- **Not checked.** Nothing tells a real restatement from a vocabulary that shares names with another. The next receipt
  kind that is also a refusal code, or one more code named in that block's prose, trips it again, and rewording can't
  remove a member.
