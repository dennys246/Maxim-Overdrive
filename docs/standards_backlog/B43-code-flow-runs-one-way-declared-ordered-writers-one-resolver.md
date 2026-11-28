---
version: 1
id: B43
slug: code-flow-runs-one-way-declared-ordered-writers-one-resolver
title: 'Code: flow runs one way (declared, ordered writers; one resolver per input kind)'
date: unknown
rule: 'Code: flow runs one way (declared, ordered writers; one resolver per input kind)'
lands_with: step 5a
status: done in part
done_in: 'PR #44'
---
An import contract forbids every law module from importing another, with a planted import proving it; the write window hands a handle only to a field's declared writer holding its token, refuses an undeclared read or write, and revokes a block's handles when it ends, with tests that plant each and a scan that holds the tokens to their owners; the ownership scan holds the applier to writing inputs only, and `Topology` to being the only path to the topology fields; a test that every declared input kind names exactly one resolving law (`sim_core.md` §5.1, §6; owner, 2026-11-21)
