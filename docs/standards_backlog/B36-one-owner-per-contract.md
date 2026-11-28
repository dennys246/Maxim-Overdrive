---
version: 1
id: B36
slug: one-owner-per-contract
title: One owner per contract
date: unknown
rule: One owner per contract
lands_with: '`phase1/docs-contracts`'
status: done in part
done_in: phase1/docs-contracts
---
**done** for enumerations (phase1/docs-contracts): `scripts/lint_contracts.py` checks every contract registered in `docs/design/contracts.md` (owner marker, members, restates-at count) and that no design holds a fold or decision table; the restructure of the existing designs landed on the same branch. Still review's: a rule restated in prose, a partial copy below a row's count, and contracts not registered (the Wire integrity lens checks that a changed contract has one owner).
