# Slice 2: the owner's rulings on the review (2026-11-25)

The owner ruled after reading the nine lens reports in this folder. Each ruling is quoted, followed by what it
changes in `docs/plans/slice2.md`. The plan is folded from these rulings. These are not decision records: those wait
for step 4 (O81) and are filed from this page.

| # | Ruling (owner's words) | What it changes |
|---|---|---|
| R1 | "I'd want user's to be true user character's with traditional ways to interact with the environment, and Maxim can percieve us and react to us ... so we'd not drive Maxim agent's but influence them" | No Wizard of Oz. The AI is scripted, lists every input it reads (oracle or carried by a named component), and acts from a closed set. Words reach it as requests mapped to that set, logged as data. |
| R2 | "Let's do the src/ change to enable moving and toggling regions, I feel like this is a necessary game dynamic and I'd like to test it in the slice" | S2-1 changes: slice 2 needs one core step, moving and toggling a region, built in `src/` before the slice uses it. That step is not spike code: it gets its own branch, design review and gate. |
| R3 | "the physics set plan sounds great" | `physics.md` R1 (ventilated room zone, plume at the intake), R2 (line of sight for radiation), R4 (the stall as a fuel object) and R5 (water with a cost). The wall is a barrier, not fuel. Burn-through and smoke wait. |
| R4 | "it should be both heat and pain ... heat by default then once it hit's a pain point ... it starts to experience pain" | Overdrive's cost is heat debt. Pain starts above a pain point, below the trip. This reconciles `roadmap.md` Phase 5 ("paid for in pain") with `world_v2.md` §10 (heat debt) as two stages of one cost, stated in one owner (B36) at the planning session. |
| R5 | "window wise that sounds good to me and holding off on the physics as long as we have the core pieces ready to evolve into that physics" | A glass window in the wall, drawn transparent, plus a cut-away camera. Glass is opaque to R2's ray for now. R2's ray reads a property per material, so transmittance can be added later without a rewrite. |
| R6 | "for the positive valence assignment we can actually use this game as the testing ground for this" | A Phase 3 item: the game as the testing ground for Maxim's planned positive, entity-relevant valence (the relief store, `bio_faithful.md` §1). It goes through Maxim's process, and game runs never go on Maxim's ledger. The game's half is ours: an NPC perceiving a specific person, and relief events it can sense. |
| R7 | The fresh player waits for an objective; slice 2's fire drill is that objective | The first fresh player plays slice 2, not slice 1. |
| R8 | The novel's ending: "We can note" it | It stays as recorded in `slice_week4/playtests.md`. |
| R9 | §9's walk-through, accepted | §9's items move to their owners: the planning session (9.1, 9.3, 9.5), a design document (9.2), and questions to Maxim's existing plans (9.4). |
