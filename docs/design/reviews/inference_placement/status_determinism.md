# Status pass, Determinism and replay lens (O205)

Lens: Determinism and replay. Base e48e5176, pymaxim 1.3.5 (no status here depends on Maxim's behaviour, so nothing
was run). Read: `inference_placement.md` (IP) §2.3 to §2.7 and §4 in full; `npcs_and_sem.md` §6.6 (the host-owned
header, the lifecycle, determinism at the edges, replay ids); `boundaries.md` §6.1 to §6.3 and §7.1; `roadmap.md`
Phase 4 (save v1); `npc_inspector.md` §3 and §8; `docs/plans/checklists.md`, "The lane's model"; the finding texts in
`check_other_lenses.md`, `check_wire_integrity.md` and `delta_concurrency.md` (D7). I checked with
`git show ed55c2f:` that the text quoted below is fold text, not older text.

## 1. Statuses

| Finding | Severity | Status | Evidence |
|---|---|---|---|
| B2 (delta determinism) / D7 (delta concurrency): the branch cache copy for requests in flight at the save | BLOCKER (B2), SHOULD-FIX (D7) | **fixed** on its own scenario; one residual as new finding NF-2 | IP §4.2 "Saves and branches": "Its cache is the parent's cache **as it stood at the save's header snapshot**: an entry written after the snapshot is excluded, even if its request was created before. So a reply in flight at the save is re-dispatched by the child and never collides. The per-hash occurrence counters are saved with the save, so the child continues the parent's count as of the snapshot." The old cut ("created at or before the saved high-water request id", IP at ed55c2f line 308) is gone. Re-run below. |
| N-h: branch occurrence indices continue or restart; the singular high-water request id | NIT | **fixed** | IP §4.2: "the child continues the parent's count as of the snapshot". The singular "saved high-water request id" is removed from IP. Thought request ids are `(tick, actor, n)` from the host's thought gate (`boundaries.md` §6.1), one id space the index is ordered by (IP §4.2 "Occurrences"); the per-NPC sequencer (O43) is the pid's, saved in the agent home (`npcs_and_sem.md` §6.6, "Replay ids"), and IP no longer leans on it. |
| N-N1 (determinism) and C-S3 (wire): `single` versus cooling, wait or end | NIT (N-N1), SHOULD-FIX (C-S3) | **fixed** | IP §2.4: "**`single`:** only the first placement in the list, ever." and "**When no candidate is eligible,** under every policy: if any candidate is ineligible only by a cooldown, the request waits for it, bounded by the liveness ceiling; otherwise (consent, budget, down) it ends at once as `unavailable`." The sentence "If it isn't eligible, the request ends at once" is gone (grep over IP, IG, npcs and the drafts finds no other "at once" rule for `single`). IP §2.7 agrees: "Under `pinned` and `single`, requests keep waiting". |
| C-S2 (wire owns it): rerun read point | SHOULD-FIX | **fixed** for its two cases; the fold's rule over-reaches, new finding NF-1 | IP §4.2: "The rule is keyed to the log: a request whose thought has a terminal record (`thought_cancelled` or `thought_failed`) is never looked up, whatever the ticks." A same-tick cancel and a floor-holding cancel no longer depend on a landing tick. |

**B2 re-run against IP §4.2 as it stands.** The parent saves with request 41 in flight. Its index 4 for hash h was
assigned at creation, before the save, so the saved counter for h already stands past it. The reply "Take the stairs."
arrives after the snapshot and the parent writes `(h, 4)` into the parent segment's cache. The player loads.

- **The child's copy** is the parent's cache as it stood at the snapshot, so it does not hold `(h, 4)`.
- **Re-dispatch:** yes. No `held_reply` exists (the reply had not arrived at the snapshot), and IP §4.2 says the
  child re-dispatches it. The child gets "Take the lift." and writes `(h, 4)` into its own segment's cache.
- **Two texts for one key:** not within one cache. Caches are per segment (IP §4.2 "One cache per log segment"), so
  the parent's segment holds "stairs" and the child's holds "lift". That is the intended branch.
- **The child's tier-2 rerun** reads its own segment's `(h, 4)` at the landing tick: one defined text, "lift".

The scenario as B2 and D7 wrote it no longer happens. The residual is whether the cut and the hold are the same
instant (NF-2).

**What "the save's header snapshot" means in the tree.** No section defines it. Save v1 has no design owner. Its whole
description is `roadmap.md` Phase 4 ("Save format v1: the world plus each NPC's agent home, including the agent's
`EventSequencer` high-water seq") and `boundaries.md` §7.1 ("Save v1 persists the world plus each NPC's agent home,
separately"). Neither lists the segment cache, the per-hash occurrence counters or `held_reply`. The host-owned header
is `npcs_and_sem.md` §6.6's continuation header, and its field list holds no occurrence counter and no in-flight
request. `npc_inspector.md` §3 reuses the term by pointing to IP §4.2. So the counters being saved is stated once, in
IP §4.2, the cache's owner. That is the right owner for the rule, but the save format the rule writes into has no
owner section that carries it.

## 2. New findings (contract, on fold text)

**NF-1. SHOULD-FIX (contract): `inference_placement.md::§4.2` "A rerun reads and never dispatches": the log-keyed
rule skips requests that live play delivered.** The fold added "a request whose thought has a terminal record
(`thought_cancelled` or `thought_failed`) is never looked up, whatever the ticks." A thought spans several requests:
`think` returns "another `Pending` (the next PFC cycle, counted)" (`npcs_and_sem.md` §6.6, "The lifecycle"), each
with its own landing tick.

*Scenario.* An NPC's thought issues request r1, which lands at tick 10. Live play reads the reply and resumes `think`,
which returns cycle 2's request r2. A world event cancels the thought at tick 15, logged as `thought_cancelled`. On
the tier-2 rerun, r1's thought has a terminal record, so r1 is "never looked up". `think` is not resumed with r1's
text at tick 10, and the rerun diverges from the run it reproduces. A cancel is a world event, so the run is still
tier 2. The same happens to any multi-cycle thought that later ends in `thought_failed(timeout)`. The two sentences
in the paragraph ("ended … before its landing tick" and "whatever the ticks") also disagree on exactly this case.
What kind of rule closes it: scope the skip to the request in flight when the terminal record is logged, still keyed
to the log. `docs/plans/checklists.md` tests only "a rerun that never looks up a request cancelled before landing",
which does not catch it.

**NF-2. SHOULD-FIX (contract): `inference_placement.md::§4.2` "Saves and branches": the cut point has no defined
instant shared by the cache and the header.** The fold cuts the copy "at the save's header snapshot", and IP §4.2
writes an entry "when its reply arrives". `held_reply` is a header field (`npcs_and_sem.md` §6.6). Neither text says
that writing the entry and holding the reply are one event relative to the snapshot. No save-format section defines
the snapshot either (above).

*Scenario.* The thinking lane writes `(h, 4)` = "stairs" when request 41's reply arrives. The save takes its header
snapshot before the host has put the reply into the header's `held_reply`. The copy then holds `(h, 4)`, but the save
holds no `held_reply`. The child re-dispatches 41, gets "lift" and writes `(h, 4)` into a cache that already holds
"stairs". This is B2's collision again, now on a lane race instead of a request-id cut. What kind of rule closes it: one
stated instant at which a reply counts as arrived for both the cache and the header, in IP §4.2. The cache's owner
then states it, and save v1 cites it. Checklist line: "a branch cache cut at the save point; a held reply across save
and load". A race between two lanes is unlikely to be exercised by those tests unless they are written to.

**NF-3. NIT (contract): `inference_placement.md::§4.2`: "re-dispatched by the child" does not say what is saved
for the request in flight.** The continuation header's field list (`npcs_and_sem.md` §6.6) holds no pending request,
canonical request or `(hash, index)`. If a builder re-creates the request on load, it takes a fresh index from the
saved counter (5, not 4). One build is still self-consistent between its live child and its rerun, so I rate it NIT.
But IP §4.2's "the index is assigned when the request is created … whether or not an entry is ever written" then
names two indices for one request.

## 3. O205 named open items (Determinism's view)

- **§6.2 OPEN divergences.** These are out of my rows. I note one interaction: NF-1 is not in §6.2's list, and it is
  a defect, not a divergence, so it does not belong there.
- **Maxim citations at the locked pymaxim.** No Determinism status rests on Maxim code. `npcs_and_sem.md` §6.6's
  "single-threaded loop paths (`thalamic_relay.md` §5.5)" is a Maxim document citation, not code, and I did not
  re-read it at 1.3.5.

## Summary for the coordinator

- B2/D7: **fixed** on its own scenario. The child's copy excludes the post-snapshot entry and caches are per segment,
  so one key holds one text per cache and the child's rerun reads "lift". The residual is NF-2, a SHOULD-FIX: the
  snapshot is not one stated instant for both the cache write and `held_reply`, so a lane race can still put "stairs"
  in the child's copy with no held reply. That repeats B2's collision. It is not a BLOCKER in my reading because the
  intended cut is stated. If the coordinator treats a possible two-texts-per-key as BLOCKER-class, as B2 was, it goes
  to the owner.
- N-h: **fixed**.
- N-N1 / C-S3: **fixed**. There is one rule now, and the Exp 64 arm waits on a cooling `single` placement in every
  build.
- C-S2: **fixed** for its two cases, but the fold's "whatever the ticks" over-reaches (NF-1).
- New findings: NF-1 SHOULD-FIX, NF-2 SHOULD-FIX, NF-3 NIT, all on fold text.
- Save v1 has no design owner section, and neither of its descriptions lists the cache, the counters or
  `held_reply`. The counters are saved only by IP §4.2's sentence.
