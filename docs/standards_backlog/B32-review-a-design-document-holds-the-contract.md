---
version: 1
id: B32
slug: review-a-design-document-holds-the-contract
title: 'Review: a design document holds the contract'
date: unknown
rule: 'Review: a design document holds the contract'
lands_with: open
status: open
---
Review asks of each value in a design whether another module depends on it: if so it stays, as contract; if not, and only running can check it, it moves to the build checklist as a test citing the design section it serves. No mechanical check is in sight (owner, 2026-11-21)
