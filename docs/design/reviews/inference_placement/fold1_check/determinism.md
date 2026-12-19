# Fold status check, Determinism and replay lens (O229)

Lens: Determinism and replay. Tree 78200112 (diff 9736d741..78200112), pymaxim 1.3.5. Read: IP §2.6 and §4.2,
`npcs_and_sem.md` §6.6 (the host-owned header, the lifecycle, determinism at the edges), §4.3; `boundaries.md` §6.1;
O229, O230; `status_determinism.md`, `status_pass.md` §3 to §5; `fold_status.md` (hints only); on
`phase1/agents-audit`, `audit.md` §3 and §5 and `docs/plans/checklists.md` (read only). Nothing run: no status rests on Maxim.

## Statuses

| Item | Severity | Status | Evidence |
|---|---|---|---|
| NW1 = NF-1 | SHOULD-FIX | **fixed** | IP §4.2: "Keyed to the log, not the ticks: only the request a thought had in flight when its terminal record (`thought_cancelled` or `thought_failed`) was logged is never looked up. Its earlier requests landed and are read." The two disagreeing sentences are gone. Re-runs below. One NIT residual (new finding 2). |
| NF-2 (O230) | BLOCKER (owner) | **fixed** on its scenario, both race orders; the cut's inputs are not header fields (new finding 1) | IP §4.2: the child's cache "is keyed to the saved header, never to when an entry was written (O230): it holds the parent's entries for the requests the header shows landed, and an entry rebuilt from each `held_reply`. Every other request is re-dispatched by the child, so no key holds two texts." Re-runs below. |
| NF-3 | NIT | **deferred** (by the tree), but the part-11 trigger is not recorded | The tree records the carry: `status_pass.md` §5 item 1, "each to fold before the agent-line part that builds its contract: the cache (NF-3)", under O229 (1). That trigger is the part that builds the cache, which is part 7, and part 7's row excludes "save, rerun and purge". The part-11 trigger exists only in `fold_status.md`. `audit.md` on `phase1/agents-audit` names NF-3 nowhere: neither the part 7 row nor the part 11 row ("replies and reloads (743–745); part 7's save, rerun and purge items") carries it, and checklist lines 743 to 745 say nothing about what a save holds for a request in flight. So a part-11 builder reading its row will not see it. |
| B2 (earlier pass) | BLOCKER | **still holds as fixed** | Re-run below. |

**NW1 re-runs.**
- Multi-cycle, cancel: r1 lands at tick 10, `think` returns r2, `thought_cancelled` is logged at 15 with r2 in flight.
  The rerun reads r1 at tick 10 ("earlier requests landed and are read") and skips only r2. It matches live play.
- `thought_failed` with nothing in flight (`parse` after a landed reply, or `budget` between requests): none is
  skipped, and the rerun reads the last reply, which it needs to reproduce the parse failure. Correct. `unavailable` (created, never dispatched) and
  `timeout` both have one request in flight, which is skipped. Correct.
- Floor-holding, no `reply_landed`: under floor-holding a landing exists only as `reply_landed` (`npcs_and_sem.md`
  §6.6). A terminal record with no `reply_landed` before it means the request was in flight, so it is skipped. Defined
  from the log.
- Is "in flight when the terminal record was logged" defined from the log alone? Not alone: it is the log plus the
  rerun's own state (which `Pending` the thought holds, and the modelled landing ticks the host stamped). For a rerun
  that is enough, since the rerun rebuilds that state. One case is not defined: a modelled landing and the terminal
  record in the same tick (new finding 2).
- The checklist here (line 709) still says "cancelled before landing"; the audit branch's line 719 carries the
  per-request wording and `thought_failed`, and lands with that branch.

**NF-2 re-runs (request 41, index 4 for hash h).**
- Write, snapshot, hold: the parent writes `(h, 4)` = "stairs", and the header is snapshotted before `held_reply`.
  The header shows 41 neither landed nor held, so the child's copy leaves `(h, 4)` out. The child re-dispatches 41
  and writes "lift" into its own cache. There is one text per key.
- Hold, snapshot, write: the header holds 41's reply. Request 41 has not landed, so the parent's later `(h, 4)` is left
  out, and the child gets only the entry rebuilt from `held_reply`. The load resumes from the held reply and never
  dispatches it. There is one text per key.
The collision is gone in every order, because inclusion depends only on what the header shows.

**B2 re-run.** The parent saves with 41 in flight, and "stairs" arrives after the save. The header shows 41 neither
landed nor held, so the child excludes the parent's `(h, 4)`, re-dispatches 41 and gets "lift" in its own segment's
cache. The child's rerun re-dispatches the same way and reads "lift". It still holds. Index 4 or 5 on re-dispatch is NF-3.

## New findings (contract, on text this fold changed)

**1. SHOULD-FIX: `inference_placement.md::§4.2` "Saves and branches": the cut reads header fields that
`npcs_and_sem.md` §6.6 does not have.** The host-owned header holds, per thought in flight: "thought id and kind, the
triggering input id, the budget counters, the PFC cycle index and `max_cycles`, `basis_seq`, each segment's modelled
landing tick, cancel status and the delivered prefix, and any `held_reply` (text and provenance)". It holds no request
id, no `(hash, index)`, no canonical request and no list of landed requests. Completed thoughts have no header at all.
An entry holds "the raw output, the canonical request and the provenance", with no request id. So:
- "the requests the header shows landed" cannot be matched to any parent entry from recorded data;
- "an entry rebuilt from each `held_reply`" has no key and no canonical request, and IP §4.2's read gate "recomputes
  the hash and refuses a mismatch".

*Scenario.* A builder needs the inclusion set and has no field for it. The nearest recorded quantity is the saved
per-hash counter, so "index below the counter" becomes "landed". That is "created before the save", the cut B2 killed,
and with request 41's late "stairs" in the parent's cache the child's re-dispatch collides again. Separately, the
child's rerun "reads an occurrence at its landing tick" for 41. The rebuilt entry has no defined key, so the rerun
either misses (a loud error, by "any other miss is a loud error") or keys it by a re-created request (NF-3's index 5).
Neither is silent divergence, so SHOULD-FIX; it is the text that closes a BLOCKER, so the owner may rate it higher. It overlaps NF-3, deferred without a part-11 trigger.

**2. NIT: `inference_placement.md::§4.2` "A rerun reads and never dispatches": the order within one tick is not
stated.** The fold replaced "ended … before its landing tick" with "in flight when its terminal record was logged".
Under a modelled landing there is no `reply_landed` record, so a landing at tick T and a `thought_cancelled` at T are
ordered only by the host's tick loop, which no section states. One build agrees with itself; two builds that order
resume and cancel differently diverge at that tick.

**Stop rule.** This round finds no BLOCKER. Finding 1 is in text the fold itself added (O230's sentence). I rate it
SHOULD-FIX; if the coordinator or owner rates it BLOCKER-class, it is a BLOCKER only in fold-added text, and it goes to
the owner, not to another round.
