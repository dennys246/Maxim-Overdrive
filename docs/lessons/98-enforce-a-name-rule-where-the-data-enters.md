---
version: 1
id: 98
slug: enforce-a-name-rule-where-the-data-enters
title: A name rule a later layer relies on is enforced where the data enters, in every version that can carry it
date: '2026-12-30'
section: Game and general engineering
amended: []
---
**A rule a later layer relies on (here, a body key a lane can name) is enforced where the data enters, in every
log version that can carry the data, or a value that passes the earlier, looser check fails late and inside the tick.**
*Evidence:* `npc_lanes.md` §2 said a join whose `body_key` is not a wire name is refused at stage 1. The `Join` type
held it only to the looser identity-key rule (any printable Unicode), so four of five code-round lenses reproduced the
same failure: `café` passed stage 1, then raised inside the step window when its lanes were named, and the tick rolled
back (Architecture A-5, Wire S-3, Determinism D-4, Executor S4). A v2 log carrying such a key, legal when written, no
longer replayed. *Consequence:* the owner ruled the rule into the `Join` type, and the reader refuses an older log's
join with such a key by name (O297). For Maxim, a prediction: an agent's identity string reaches its RNG stream
and, here, its lane names alike (the `:` rule comes from this game's `npc_key:stream` composite, `npcs_and_sem.md`
§3.4, not from `make_agent_rng`, whose int base seed is unambiguous), so any name rule an identity must meet belongs
where the identity is made, never at the first consumer that trips on it.
