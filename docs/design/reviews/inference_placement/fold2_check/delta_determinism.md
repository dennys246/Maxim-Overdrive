# Delta check, Determinism and replay lens (fold 2)

Lens: Determinism. Tree e5273e32, fold edits only (`fold2.diff`, remerge diff). Read: IP §2.6, §4.2, O230, `npcs_and_sem.md`
§6.6, `fold_status.md` §5, save v1's descriptions. Nothing run.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| D2-1 (owner: (b)) | SHOULD-FIX | **fixed** | IP §4.2: "Each live thought's header records its request not yet landed (in flight or held) with its `(hash, index)`, and a `held_reply` also carries its canonical request. The child's copy holds the parent's entries below each hash's saved counter, less exactly those keys; a held one is rebuilt from its `held_reply`, and an in-flight one is re-dispatched at its saved index." `npcs_and_sem.md` §6.6 names "the cache keys". Re-runs below; residual: new finding 1. |
| D2-2 | NIT | **open** | Untouched; `fold_status.md` §5's "the author's call on NITs" names no trigger. |
| NW1's NIT ("in flight" vs held) | NIT | **fixed** | IP §4.2: "only the request a thought had not landed (in flight or held) when its terminal record … was logged is never looked up". A held reply at a cancel is skipped, and live play never resumed with it. |

**Re-runs (hash h, saved counter 5, request 41 at `(h, 4)`).**
- **B2:** 41 is in flight at the save, so the header holds key `(h, 4)`. "Stairs" arrives later and the parent writes
  `(h, 4)`, then `(h, 5)` for a later request. The child copies `(h, 0..3)`. `(h, 4)` is excluded as a saved key, and
  `(h, 5)` is at or above the counter. The child re-dispatches 41 at index 4 and writes "lift". One text per key.
- **NF-2, write, snapshot, hold:** 41 is in flight at the snapshot; `(h, 4)` is excluded and re-dispatched.
- **NF-2, hold, snapshot, write:** 41 is held with its key and canonical request. The parent's `(h, 4)` is excluded,
  and the rebuilt entry passes the hash check because it now has the canonical request. One text.
- **The added clause holds:** without "below each hash's saved counter", the parent's `(h, 5)` would sit under a key
  the child reuses. Kept entries no header names belong to landed requests
  or ended thoughts, which the child never writes or reads.

**Are the in-flight keys saved where the save format names them?** No. Save v1 is described as "the world plus each
NPC's agent home" (`roadmap.md` Phase 4; `boundaries.md` §7.1). The host-owned header is in neither. Only IP §4.2's sentences bind the header and its keys to a save. It predates this diff (save v1 has no design owner), so it is not a new finding; save v1 must list the header.

## New findings (text this diff added)

**1. SHOULD-FIX: `inference_placement.md::§4.2` "Saves and branches": an in-flight request is "re-dispatched at its
saved index", but its canonical request is not saved.** Only a `held_reply` carries the canonical request. For an
in-flight one the header holds just `(hash, index)`. The agent body does not list the `Pending` request either. The fold says the saved
keys "also answer NF-3", but NF-3 named both the index and the canonical request.

*Scenario.* A save is taken with 41 in flight, and the child loads it. To re-dispatch it needs the prompt, and nothing
saved holds it. The builder fails the thought (unstated) or rebuilds the prompt; one differing byte hashes to h′ under key
`(h, 4)`, and the rerun's read gate refuses it: a loud miss, not silent divergence.

**Stop rule:** no BLOCKER in this diff's text.
