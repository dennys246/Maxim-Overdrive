# Fold of round 1 (author's actions; the readers set the statuses)

Round 1 read 25101021 (gate: `prepush: PASS 25101021b332`, base origin/main 4f47fa6a). Counts: Architecture 0
BLOCKER, 3 SHOULD-FIX, 4 NIT; Wire integrity 0, 6, 2; Concurrency and lanes 0, 5, 3. This table records what the
author did and proposes. A status here is not a status: each reader sets its own findings' statuses from the fold
commit's tree, in its `round1_<lens>.md` table.

The fold keeps IG at 2479 words (main 2480, `wc -w`). Its new text is paid for by cutting reasons whose rule stands
without them, the Status line's history and §9's back-pointer; O259 lists them.

Every finding proposed for deferral below is written into part 6's checklist, `../../../plans/checklists.md` ("The
lane's model", "Gaps in accepted IG"), with its failure scenario where it is a contract gap, so it doesn't live only in
this folder.

| Finding | Author's action |
|---|---|
| A-1, W-5 | §3's `open` check cites §7's address checks for the class, "not its proxy rule, which `ready` reports". |
| W-4 | Same bullet: any resolved address failing them is `error(endpoint_refused)` (down for the session, §4, unchanged); a failed lookup is `error(transport_unavailable)`, a failed start that retries with backoff and counts. Keeping a public answer down for the session is put to the owner with O259. |
| A-2, C-1, W-7 (argv, fd) | §2 Launch: the host "passes, closes and reaps the pair's ends as `agent_channel.md` §2 does a worker's". |
| A-3, W-7 (O254) | O259 no longer cites O254 or `--limits`; neither is on main. |
| A-4 | O259 now says main's link cited §4 and that "the worker codec's rules" reads as taking §5's pairing too. |
| A-5, W-1 | §3: "their own `codec_version`, 1, and no frame-level `actor_id`"; an unknown `codec_version` is a protocol error. |
| W-2, C-7, A-6 | §3 protocol errors gain: a frame answering nothing (a `reply` for an attempt never accepted, a `ready` or `error` after the first of either, a `pong` echoing no outstanding `ping`), any `chunk`, a kind sent the wrong way, an unknown kind, field or `codec_version`. |
| W-3 (drain), C-3 | §3: "On EOF the host reads every whole frame already received before declaring the gateway dead (§4)." |
| W-3 (exit after `ready`; `shutdown` ack), C-8 | Not folded: on main before this branch. Proposed deferral to part 6, whose first commit edits IG §3 and §4 (O239). Trigger: part 6 starts. |
| C-2 | Not folded: on main. Proposed deferral to part 6's build checklist (the log pipe drained without blocking the child, tested with a burst as the worker's ring is). Trigger: part 6 starts. |
| C-4 | Not folded: on main. Proposed deferral to part 6 as a test that an attempt finishes once when a decoded `reply` races a kill. Trigger: part 6 starts. |
| C-5 | Not folded: on main. Proposed deferral to part 6 (whether `open` carries `max_in_flight`, no gateway-side queue, when an attempt's cancel state exists). Trigger: part 6 starts. |
| C-6 | Not folded (NIT, on main). Proposed deferral to part 6's checklist (outbox sized for 2 × `max_in_flight` plus pings). |
| W-6 | Not folded: on main. Proposed deferral to part 6 (each kind's ceiling, the frame budget defined, reply fields within it). Trigger: part 6 starts. |
| W-8 | Not folded (NIT, on main). Proposed deferral to part 6 (registering the kinds and codes, `attempt_id`'s JSON form, a pymaxim version mismatch in `ready`). |
| A-7 | No change: O231 is a ruling record and is never edited; the rule it cites stands in IG §1 and `boundaries.md`. |

## The status pass's findings (fold of c8d6b0eb's text)

The status pass read c8d6b0eb (gate: `prepush: PASS c8d6b0eb0d81`) and found four defects in the fold's own text. Two
drop rules main had, so they fold although the rounds have stopped (CLAUDE.md, "Review finds; it doesn't design":
contract defects still fold or the owner overrules them); the other two are one clause each, and one of those (A-9)
was then reverted. IG is at 2473 words.

| Finding | Author's action |
|---|---|
| A-8 | §2 again says the environment is an allowlist: "Its environment is an allowlist. It holds:". |
| W-9 | §3's `open` check cites §7's "address and `cleartext` checks", so `http://` on `owner_lan` without `cleartext: true` is refused again. |
| A-9 | Folded as §4's "Any other `error`, or a process that exits before `ready`, is a failed start", which drew C-10 and W-10. Reverted on the owner's ruling (2026-12-22, in the author's session: "Revert the A-9 clause and defer start counting to part 6"): §4's bullet is main's word for word, and start counting (A-9, W-10, C-10, W-3's exit after `ready`) is one contract item in part 6's checklist. |
| C-10, W-10 | Not folded: they concern the reverted clause. Proposed deferral to part 6 with the start-counting item. Trigger: part 6's first commit. |
| C-9 | §3: a `pong` "echoing no `ping` sent and not yet answered", whatever is in flight. |
| W-1 (open part) | When the gateway codec's version bumps is written into part 6's checklist as a contract item. Proposed: deferred, trigger part 6's first commit. |

Paid for by cutting the unset-`HOME` reason (`agent_channel.md` §3 gives it), the `llm_worker` example and §6's
"co-op is Phase 5" (O28 holds it).
