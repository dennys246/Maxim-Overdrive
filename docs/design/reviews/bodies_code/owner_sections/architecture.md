# Architecture lens: owner sections for step 5b's code (05c434f, O201)

Diff read: `git diff origin/main...05c434f` (merge base b9028a9; origin/main is now b113e46, which touches no file in this diff). Checked as well as the findings: every claimed word count matches what I measured with `wc -w` against b9028a9 (bodies 5383→5383, boundaries 10644→10640, tile 5228→5224, sem 5887→5887, torch_pilot 5010→5010). `kind_rank` is stated only in `boundaries.md` §6.2: grep finds no other rank table. The new writer row (`kindle, douse | sources, pilots`) agrees with `sim_core.md` §9 ("`pilots` ... live from 5b's `kindle`"). O201's `also_in` and owner_section fields are consistent; no O201 exists on main.

## Findings

**A1 SHOULD-FIX: `sem_stimuli.md::§11.1` and the checklist's "The core and thermoregulation" leave the plant, evaporation and the skin node's module with no owner (O201 R1).**
- R1 deletes "the thermoregulatory plant" from the later row without adding it to 5b's, so the plant (cited effector ranges, basal 80 W) is in no step, though the stand-in and `regulate`'s ceilings (bodies §6.4) need its ranges.
- R1 lists convection and radiation but not evaporation, yet `sweat_rate` is a warmth effector (bodies §8.2) and the `bodies` ledger books evaporation (sem §3.1). Failure scenario: 5b's stand-in commands sweat that nothing sinks, so an effector in vocabulary v1 has no physical effect and no step owns it.
- Placement: §7.1 puts convection in `tissue.py` and radiant flux in `irradiance.py`; the 5b row names neither. A skin node built in `needs/warmth` breaks §8.2's "each store has one writer", and moving it later moves lanes and a law version.
- Fix (unverified): the 5b row names `tissue.py` (one node per point) and `irradiance.py` (fixed point source, no occlusion), plus the plant's ranges, and says whether evaporation is in 5b.

**A2 SHOULD-FIX: `docs/plans/checklists.md::The SEM stimulus laws` keeps 5b's items under another step's heading.**
- "The core and thermoregulation" gains only a parenthetical naming 5b's parts; its tests (two-node steady state, stand-in idle steady state, hour-long ledger, plant cross-tier, two-node validation) stay mixed.
- "Sinks" (the per-point convective sink, the exact secant radiative coefficient, rest at 32.4 °C) is now 5b work and carries no note.
- "Tissue"'s join test (steady profile at join; a joined body doesn't move in its first second, PH2-N3) applies as soon as 5b's `join` creates skin nodes (sem §4.5's join row: "tissue at its steady profile").
- A PR closes checklist items as state; 5b cannot close a half-`tissue_temperature` bullet, and the join test can fall between steps.
- Fix (unverified): move the 5b parts into "Step 5b" as their own bullets, and leave the later section the three-layer column, contact, occlusion and refresh.

**A3 SHOULD-FIX: in the O201 R3 cut, part (2) ships state with no shipped-path caller and a band-aid the marker rule can't hold.**
- (2) adds bodies, held acts, `kindle`, posture and gaze "with the log unchanged", but every new kind is a vocabulary v1 word, landing in (3). Until then stage 1 can't produce them, so (2)'s applier code runs only from unit tests ("A fix ships with a caller").
- The `pilots` table that `kindle` writes is digest member 6 (sim_core §9). The "Said plainly" names body and item state but not pilots.
- "(2) marks each site as a scheduled band-aid": the missing digest and checkpoint coverage is code that doesn't exist, and CLAUDE.md says "a finding with no code to mark is deferred as a backlog row or a known gap instead". So either (2) writes deliberate exclusions just to have something to mark, or the marker plan can't be carried out.
- The brief's own mechanism (shapes first, members "empty in the form its owner section gives", values later) avoids this; R3 uses it for needs in (4) but not for bodies in (2).
- Failure scenario: (2) merges, (3) slips, and main carries bodies invisible to replay's bar-4 check and the digest, with no red gate.
- Fix (unverified, for the owner, who has already ruled R3): order formats before world state, with body members reserved empty; or merge (2) and (3); or name the gap as a Known gap with a strict red gate instead of markers.

**A4 SHOULD-FIX: in O201 R3, the checkpoint's and header's shape may move twice.**
- (3) moves the checkpoint, header and digest "with members reserved". Part (4) then adds new `body_points` fields (the core, skin nodes, `perfusion_exchange`) and the need stores. Unless (3)'s checkpoint and digest serialise `body_points` generically from the registry, (4) changes the checkpoint's shape after (3) moved it, which breaks the brief's binding rule.
- `sem_stimuli.md` §5 also says "the save's body state" is versioned with "the first law". R1 puts that law in 5b, yet §11.1 still assigns "the save's body state" to the `tissue_temperature` row.
- Fix (unverified): R3 or §11.1 states that (3)'s checkpoint and digest are driven by the registry (so (4)'s additions are values), and settles which step versions the body-state save format.

**A5 SHOULD-FIX: O201 R3 leaves checklist "Step 5b" items without a PR.**
- R3 doesn't place these: the SEM contract's 5b half (`body-protected`, `body-layers`, `CORE_PUBLIC_SURFACE`, the store's writer scan); `fields.UNITS` (the item loader's first checker, so presumably (1)); the held-thing rows; `regulate`; the efference-copy fields; the bridge's `ignite` and `extinguish` removal; the first per-tick law's store token (O195 item 3); the body-instance format (a brief-listed format); the pilots table's `i32`, which must ride with protocol 1 in (5) per the brief.
- The four `ignite` red gates' precondition moves to `kindle` "here": it is unclear whether that is (2), while `ignite` still exists in vocabulary v0, or (3).
- Failure scenario: `regulate` enters vocabulary v1 in (3) but its effectors land in (4), so for one PR a v1 log accepts a kind with no handler. Or `body-layers` lands before `tissue`, `irradiance` and `needs` exist and passes vacuously (§7.3: a nonexistent module resolves to nothing).
- Fix: one line per item naming its PR.

**A6 SHOULD-FIX: `boundaries.md::§6.2` ("lifecycle lines alike, carrying `body_key`") restates the lifecycle records' payload under a second name.**
- `sem_stimuli.md` §4.5 says these records are `npcs_and_sem.md` §6.6's, and §6.6 writes `agent_failed(npc, reason)`. Boundaries §6.2 now states the payload field as `body_key`, so one field has two names in two documents.
- "Alike" follows "network-lane records", but §6.1 has the host emit lifecycle records.
- Failure scenario: 5b's codec says `body_key`, `phase1/agents` follows §6.6's `npc`.
- Fix (unverified): §6.2 states only the key ("keyed alike"). The field name goes in §6.6, its owner, edited there, which needs §13's list or the owner's ruling, because `npcs_and_sem.md` isn't listed.

**A7 SHOULD-FIX: `actions.yaml`'s version is fixed in seven places instead of collapsed to one (tile §3.2, tile §7, bodies §1, §6.4, §12, checklist, torch_pilot).**
- The bug being fixed, a stale "v1" everywhere, is the stale-copy failure that one owner per contract exists to prevent. Editing every copy is the repeated-at-each-call-site fix CLAUDE.md calls a band-aid.
- Failure scenario: 6.1b bumps to v3 in tile §3.2 and misses torch_pilot's "over 5b's v2" or bodies §12's header list.
- Fix (unverified): tile §3.2 states the version, and the others say "`actions.yaml` (tile §3.2)".

**A8 NIT: `torch_pilot.md::the 6.1b file table` (line 322) is stale against this diff.**
- It still says `sources` retire "with `ignite`'s and `douse`'s writer rows" in "`boundaries.md` §5's writer table". The diff renamed that row to `kindle, douse | sources, pilots`, and the table is §6.4.
- Failure scenario: 6.1b deletes the whole `kindle` row, losing `pilots`' writer.
- Fix (unverified): "`sources` leaves the `kindle`/`douse` row (§6.4)".

**A9 NIT: `bodies.md::§1` still says 5b builds "warmth (the core node)".** After R1, 5b also builds skin nodes, convection and radiation, so 5b's scope now reads differently in bodies §1 and in sem §11.1 and O201.

**A10 NIT: the `roadmap.md` 5b code row still says "the brief proposes its cut into PRs to the owner before code".** O201 R3 has ruled the cut, and the brief says the roadmap's 5b row tracks which parts have merged.

**A11 NIT: `boundaries.md::§6.2` ranks the lifecycle lines after `leave`,** so a leave and a lifecycle line for one actor in one tick apply the lifecycle line to a body already gone, and no stage-2 outcome is stated.

## On R1 against bodies §8 and §11

R1 matches §11's verification bar (the two-node system), but §11's validation of "the core plus its skin columns" reads a column 5b no longer builds; §11's body radiation (DPH-S4) needs `irradiance.py` or its equivalent, unplaced; and §8.2's warmth law needs a tissue law that "reads and resets" `perfusion_exchange`, which R1 never says 5b builds (A1). In the other direction, `tissue_temperature` replacing the one skin node with three layers changes `body_points` fields, the law version and its lanes. That is a recorded break, acceptable, but R1 and §11.1 don't say it.

No BLOCKER: each finding is a gap in the contract or the plan that 5b's first PRs would hit. A3 and A4 bear on the brief's binding rules, and A1, A2 and A5 should fold before PR (1) opens.
