# Delta check, Determinism and replay lens (fold 3)

Lens: Determinism. Tree 88b8f778, the fold's own edits only (`fold3.diff`, remerge diff). Read: IP §4.2 "Saves and
branches", `npcs_and_sem.md` §6.6's header list, O230 and its index row, `fold_status.md` §6. Nothing run: no status
rests on Maxim.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| DD-1 | SHOULD-FIX | **fixed** | IP §4.2: "Each live thought's header records its request not yet landed (in flight or held) with its `(hash, index)` and its canonical request. … an in-flight one is re-dispatched with its saved bytes at its saved index." `npcs_and_sem.md` §6.6's header list now names "the in-flight requests and any `held_reply`" and points to IP §4.2 for the fields. |

**DD-1 re-run (hash h, saved counter 5, request 41 at `(h, 4)`, in flight at the save).**
- **The save:** the header holds 41's key `(h, 4)` and its canonical request bytes.
- **The load:** the child copies `(h, 0..3)`. It leaves out `(h, 4)` as a saved key and anything at 5 or above. It
  re-dispatches the saved bytes, not a prompt rebuilt from the agent body. Those bytes hash to h, so the request goes
  out as `(h, 4)`, and the reply ("lift") is written there in the child's own cache.
- **The child's rerun:** it never dispatches. At 41's landing tick it reads `(h, 4)`. The read gate recomputes the hash
  from the entry's canonical request, which is the saved bytes, so it gets h and the read passes. There is one text per
  key and no loud miss.
- **The held order is unchanged:** a held 41 is rebuilt from `held_reply` and never re-dispatched.

So the prompt can no longer drift between the save and the re-dispatch, and NF-3 (both its index and its canonical
request) is closed with it.

**Still true, not raised again:** save v1's description ("the world plus each NPC's agent home") does not name the
host header that holds these bytes. The coordinator routed it to part 11 (`fold_status.md` §6, "save v1's host header
(part 11)").

## New findings (text this diff changed)

**1. NIT: `decisions/inference_placement/O230`: the record now states less than its owner section.** The diff widened
IP §4.2, so every unlanded request's header record now carries its canonical request and an in-flight request is
re-dispatched "with its saved bytes". O230's body, and its row in the generated index, were not touched and still
read: "a `held_reply` also carries its canonical request … an in-flight one is re-dispatched at its saved index".

*Scenario.* A part-11 builder reads O230 as the ruling. It saves canonical bytes only for held replies, and DD-1's
failure returns: a loud miss on the rerun, not a silent divergence. IP §4.2 is the contract's owner and wins under
one-owner, so this is a NIT. Saying so in O230, or adding an author's note like the one O230 already carries for
D2-1, would close it.

**Stop rule:** no BLOCKER in this diff's text.
