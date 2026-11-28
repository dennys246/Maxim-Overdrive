---
version: 1
id: 8
slug: done-to-and-done-by-are-different-affordances
title: '"Done to" and "done by" are different affordances'
date: '2026-11-16'
section: Acting, refusals and learning
amended: []
---
**Maxim's actor tool reads every scene affordance as something the entity does to a target; a world's structure
affordances are things done to it.** *Evidence:* `actor(entity="crate", affordance="ignite")` is refused by default
(target "player"); a call aimed at the wall through the crate's tool would be booked against `crate_strike`.
*Consequence:* OD-C3, a declared direction per affordance, and OD-A16's `wrong_target` kind.
