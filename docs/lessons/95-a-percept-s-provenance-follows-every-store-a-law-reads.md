---
version: 1
id: 95
slug: a-percept-s-provenance-follows-every-store-a-law-reads
title: A percept's provenance follows every store a law reads, not only the cell fields, and is enforced for every law
date: '2026-12-28'
section: Perception and the body
amended: []
---
**What an NPC perceives is keyed by the laws upstream of it, and that closure has to follow every store a law reads,
not only the world's cell fields: a read the key can't see lets a percept change while its key stays put.**
*Evidence:* agent line part 1 (`phase1/agents-stimuli`). Before O269, a body law's reads of the body store were
undeclared, so `core_temperature`'s lane was keyed on warmth alone; with store reads in the closure it is keyed on
tissue and warmth, and dropping them from the closure turns `test_stimuli_rows.py`'s real-laws test red with
`{'need/warmth'}`. Review round 1 then found, from three lenses independently (Architecture, Trust boundary,
Executor), that the store was narrowed only for laws that write it: a per-tick law writing a cell field read two body
rows with no refusal, and its lane key's producers missed the law that wrote them. No shipped law did it, so no test
had failed. *Consequence:* for the world, every law declares `store_reads`, a law writing no body field is handed no
store, and a store law must declare the rows it writes (`sim_core.md` §5, `sem_stimuli.md` §5). For Maxim, a lane is
what a tier-2 rerun compares for an NPC's percepts (`boundaries.md` §6.3): a hidden channel into a percept would let
two runs that perceived differently compare equal, so an agent's learning could diverge with replay unable to say
where. Provenance an engine can't enforce for every producer is a convention, not a contract.
