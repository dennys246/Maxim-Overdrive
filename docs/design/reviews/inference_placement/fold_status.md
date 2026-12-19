# The status pass's fold (O229), 2026-12-19

**Fold 1 (78200112) and fold 2 (the owner's rulings on the readers' check).** The author's claims are in "What
changed". The statuses of §1–§4 were set by the status pass's eight readers on 78200112 (O25); their table and
reports are kept verbatim in `fold1_check/`. §5's rows are fold 2's, and they stay open for the readers' delta. Ids
O230–O235 from the coordinator. Base: `phase1/inference-status` 9736d741, branched before it merged (owner,
2026-12-19), then merged with `origin/main` 0f50f29c. Scope: O229 (1) and (4), plus three contract edits pymaxim 1.3.5
forces (`reviews/agents_audit/citations_135.md` on `phase1/agents-audit`), taken here so the code parts never rewrite
accepted contract unreviewed. Maxim was read at v1.3.5 (36b4fd95) with `git show` and `git grep`; the author ran
nothing.

**Corrections, the author's own.** Fold 1's F5 said "verified on `maxim_peer` and `openai_compatible`". Only
`maxim_peer` was measured, and on `openai_compatible` a cancel returns empty content (`openai_backend.py:456-559`).
O231's stated consequence ("ends `unavailable`, never degrading into timeouts") was false under IP §2.4. Fold 1 also
said IG §7's Known-gap line became a pointer; it was deleted, and IP §6.3 keeps the link to IG §7.

Word budgets (`wc -w` against `origin/main`): IP 4,615 → 4,521 (fold 1) → 4,592 (fold 2); IG 2,486 → 2,485 → 2,486;
`npc_inspector.md` 4,326 → 4,326. Cut: IP §10 (v2's list of edits elsewhere: history); IG §5's restatement of IP
§2.7 and F2; IG §8's Known-gap restatement (a pointer now); evidence parentheticals; stale line citations; fold 2
cut IG §6's "So the owner can unlock a cloud model only by erasing what S said", which TF-1 made an overclaim.

## 1. The three findings O229 holds acceptance on

| Id | Where | What changed (fold 1) | Status (readers, 78200112) |
|---|---|---|---|
| NW1 = NF-1 | IP §4.2, rerun mode | One rule, keyed to the log: only the request in flight when the thought's terminal record (`thought_cancelled` or `thought_failed`) was logged is never looked up; earlier requests landed and are read. | **fixed** (wire integrity, determinism); NIT on "in flight", folded in §5 |
| NF-2 | IP §4.2, saves and branches | O230 (A): the child's cache is keyed to the saved header. | **fixed on its scenario** (determinism); D2-1 on its text, folded in §5 |
| TB-1 | IG §6 "Where taint lives"; IG §9 | Taint saved in two parts: each NPC's set and each world string's carried set, keyed by its region; the gate covers both. | **fixed** (trust boundary); TF-1 on "removed with it", folded in §5 |

## 2. The 1.3.5 contract edits

| Item | Where | What changed (fold 1) | Status (readers, 78200112) |
|---|---|---|---|
| F5 (#1902) | IP F5, §2.5, §9 OD-A23; IG §1, §2, §3 | F5 restated for 1.3.5's bound cancel; §2.5's slot rule kept; IG §3 binds the cancel event per call, so IG §1 imports `maxim.utils.cancellation` and IG §2 sets no *request* context variable. | **open** (bio-faithful, executor, performance; concurrency: slot rule and liveness fixed). Folded in §5 (N1) |
| BF-c | IG §5 | `BackendDown` or `BackendTimeout` after our `cancel` is `cancelled`. | **open** (bio-faithful, executor, performance, concurrency): `openai_compatible` returns empty content. Folded in §5 (N1) |
| F7 / O231 | IP F7; IG §5 | Nine subclasses; O231 (A): no row for the two build-time classes. | **fixed**, the count and the raise sites (wire integrity, bio-faithful, executor); NWF-1 on O231's consequence, folded in §5 |
| OD-I10 | IP F9, §9; IG §2 | Answered at 1.3.5 except `anthropic`; IG §2 sets `strict_address_check` where taken. | **fixed** in IP and IG (trust boundary, executor, bio-faithful); the roadmap rows OD-I10 and OD-A23 **open** (records, bio-faithful), folded in §5 |

## 3. Records hygiene (O229 (4))

| Item | What changed (fold 1) | Status (readers, 78200112) |
|---|---|---|
| IG's own log | `decisions/inference_gateway/` and its `_header.md`, from 2026-12-19; earlier IG-owned rulings stay in IP's log. | **fixed** (architecture) |
| The record with no id | O232–O234 each `corrects` it, `who: author` on O229 (4), as O73 corrected O71. | **fixed** (architecture); two NITs, folded in §5 |
| O50's citation | O235 corrects it to IG §3, IP §6.3. | **fixed** (architecture) |
| IP §0's count | Dropped. | **fixed** (architecture) |
| Word budgets | As above. | **fixed** (architecture); a NIT on the IG §7 claim, corrected above |
| IG §9 "each of these is a row" | Unchanged in fold 1. | **open** (NIT, architecture), folded in §5 |

## 4. Carried under O229 (1)

Each folds before the agent-line part that builds its contract. The readers found that `reviews/agents_audit/audit.md`
names none of them in its part rows, and that the part numbers below are the author's. The coordinator relays this to
the audit session, which has since dropped NF-3 and BF-c from its routing because this fold closes them.

| Id | Severity | Carried to | Status (readers, 78200112) |
|---|---|---|---|
| NF-3 | NIT | — | deferred (determinism); fold 2 closes it with D2-1 (§5) |
| TB-2 | SHOULD-FIX | part 7 | deferred (trust boundary) |
| NW2 | SHOULD-FIX | part 6 | **open** (wire integrity): part 6's brief builds to this text, which names no source for the model |
| C-1 | SHOULD-FIX | part 6 | deferred (concurrency) |
| C-2 | SHOULD-FIX | part 6 | deferred (concurrency); not yet a registered Known gap |
| N-P1 | SHOULD-FIX | part 6 | deferred (performance, concurrency) |
| Concurrency N2 | NIT | OD-A25 | **open** (concurrency), folded in §5 |
| D-8, reply-length half | NIT | — | **open** (performance, executor): unchanged |
| Bare line numbers (F2 `:377`, F4, pool `:67`) | NIT | — | **open** (executor), folded in §5 |

## 5. Fold 2: the owner's rulings on the readers' check (2026-12-19)

The owner: "agreed with your recommendations on the folds" (relayed by the coordinating session). Statuses are the
readers' delta's to set.

| Finding | Ruling | Where | What changed | Status |
|---|---|---|---|---|
| D2-1 (with NF-3) | (b) | IP §4.2; O230 in place; `npcs_and_sem.md` §6.6's header list now names the cache keys | Each live thought's header records its request not yet landed (in flight or held) with its `(hash, index)`, and a `held_reply` carries its canonical request. The child's copy is the parent's entries below each hash's saved counter, less exactly those keys; a held one is rebuilt from its `held_reply`, an in-flight one re-dispatched at its saved index. **The author added "below each hash's saved counter":** without it, entries the parent wrote for requests created after the save would sit in the child's copy under keys the child will reuse. O230's body carries a note that it was made buildable before merge. | open |
| NWF-1 | (a) | O231 in place | (A) kept on its real ground. The consequence now reads: a fault, a cooldown, and with no other eligible placement the request waits and ends `thought_failed(timeout)`; it doesn't refuse. A note says it was misstated when the owner chose. **Not written:** part 6's brief says "a missing local model with guests present refuses the session at start", but the contract has no start-time check for a model's presence (a gateway's `ready` says nothing about the model), so writing that rule needs a new start step and a new `error` code. That is a design change. **Owner, 2026-12-19:** carried to part 6 (trigger), whose first commit adds the start check and its `error` code to IG. | open |
| N1 = NB-1 = P2-1 = NC-1 | (a) | IG §5; IP F5, §2.5, §9 OD-A23 | IG §5's first row: anything after our `cancel` is `cancelled`, by the gateway's own cancel state, as Maxim's router judges (`router.py:780-799`, `_is_cancelled`), not by the transport's result; any text still goes to the cache. F5, per transport: a cut only on a checked client; measured `maxim_peer` (0.07 s, `BackendTimeout`) and an `https://` `owner_lan` read that ignored it (5.03 s against 1.02 s); read, not run, `openai_compatible` (empty content, SDK backoff unmeasured, which also answers P2-2); `anthropic` unverified. | open |
| TF-1 | (a) | IG §6; Known gap | "Removed with it" now reads "which nothing removes today"; IG §6's OPEN divergence says the carried taint is permanent; Known gap `world-text-taint-is-permanent` gives its counts. | open |
| NWF-2 (NIT) | — | IP §2.6 | The `cancelled` row's log record is "the one logged when `cancel` was sent", so a ceiling cancel keeps `thought_failed(timeout)` as its one terminal record. | open |
| NW1's NIT | — | IP §4.2 | "In flight" now reads "not landed (in flight or held)", the same set D2-1's save records. | open |
| Roadmap OD-I10, OD-A23 | — | `docs/roadmap.md` | OD-I10 answered in 1.3.5, confirm-and-pin left to part 7; OD-A23 partly answered (F5). | open |
| Concurrency N2 | — | `docs/roadmap.md` OD-A25 | The row names the rule chunks after a cancel will need. | open |
| O232–O234 NITs | — | the records | Titles read "ruled by the owner 2026-11-21; id given by the author"; O232 quotes O229 (4) instead of paraphrasing it. | open |
| IG §9 NIT | — | IG §9 | "Each of these is a registered gate …; `boundaries.md` §5.3 points here". | open |
| Bare line numbers | — | IP sources line | A line number is at 043eab8f unless its row says 1.3.5. | open |

Not folded, the author's call on NITs: D2-2 (order within a tick of a landing and a terminal record), TF-2 (two authors
on one region; unreachable today), TF-3 (the `NO_PROXY` claim names httpx 0.28.1; the probe holds), D-8.

## 6. Fold 3: the readers' delta on e5273e32 and the owner's rulings (2026-12-19)

The readers' delta (no BLOCKER; the rounds stop; O229's condition met) is kept verbatim in `fold2_check/`. The owner:
"ready to sign and accep those two items" (relayed by the coordinating session). Fold 3 also merges `origin/main`
b8091651 (#180). Statuses set by the readers' check of 88b8f778 (determinism, bio-faithful, wire integrity, architecture), kept
verbatim in `fold3_check/`: nothing open above NIT, and O229's condition is met.

**Correction, the author's own (ND-1).** Fold 2's F5 said no `https://` `owner_lan` read is cut. That generalized the
`openai_compatible` SDK client's 5.03 s to every client; Maxim's own endpoint clients are cut over `https://` too
(`utils/http.py:549-555`; the readers' TLS probe: 1.04 s).

| Finding | Ruling | Where | What changed | Status |
|---|---|---|---|---|
| DD-1 | fold | IP §4.2; `npcs_and_sem.md` §6.6 | Each live thought's header records its unlanded request's `(hash, index)` and its canonical request, so the child re-dispatches the saved bytes at the saved index. npcs §6.6's header list says "the in-flight requests" (was "the cache keys"). NF-3 is now closed whole. | **fixed** (determinism) |
| ND-1 | fold | IP F5, §9 OD-A23; roadmap OD-A23 | F5 per client: Maxim's own endpoint clients cut, either scheme (0.04–0.07 s); `openai_compatible`'s SDK client cut only when address-checked, uncut over `https://` `owner_lan` (5.03 s), then empty content; `anthropic` never cut, by the code (`anthropic_backend.py:240`, `router.py:1087`). OD-A23 asks about the two uncut transports. | **fixed** (bio-faithful, wire integrity); `anthropic`'s citation NIT fixed |
| N2-W1 (NIT) | fold | IG §5, §3 | "Rows are read in order; the first match wins." **The author reordered the rows** so first-match keeps their meaning: `cancelled`, `failed(oversized)` (IG §3 already says so), `truncated(length)`, `failed(refused)`, then the `ok` rows, `failed(empty)` and the exceptions. In the old order a reply with content and a refusal stop, or with over-budget text, matched an `ok` row first. **A choice to check:** empty content with a length stop is now `truncated(length)`, not `ok`, since the stop says the model was cut, not silent. Equal cut: IG §3's restatement of the worker codec's rules, which `npcs_and_sem.md` §6.6 owns. | **fixed** (wire integrity); the length-stop choice agrees with IP and needs no ruling, but it changes what reaches an NPC (`truncated("", reason=length)` for `complete("")`) and was made unasked. **Ruled by the owner, 2026-12-19** (O240): an empty reply with a length stop reaches the NPC as `truncated`, not `complete` |
| Start check → part 6 | owner | O239 (IG §4, trigger: part 6 starts) | The deferral is a decision record, not only this table's row. | **deferred** with reason and trigger (architecture, wire integrity); NIT: owner section §4 against "§3–§4" |
| OD-A23 roadmap NIT | — | roadmap | Folded with ND-1. | **fixed** (bio-faithful) |

Word budgets after fold 3 (against `origin/main` b8091651): IP 4,615 → 4,610; IG 2,486 → 2,486; `npcs_and_sem.md`
15,804 → 15,803; `npc_inspector.md` unchanged from base. Routed by the coordinator, not folded here:
`checklists.md:700` and part 6's brief (the start check), save v1's host header (part 11).

Readers' new NITs on fold 3, waiting on the owner: D3-1 (O230's body still describes the narrower rule; an author's
note pointing to IP §4.2 closes it), W3-1 (IG §3's "sooner" needs "where F5's cut applies"). Still open, NIT or
carried: `checklists.md:700` (routed), D2-2, TF-2, TF-3, and C-2 (carried under O229, not yet a registered Known
gap).

## 7. Fold 4: acceptance (O240) and the last NITs (2026-12-19)

The owner: "accepted your recommendations" (relayed by the coordinating session), on accepting
`inference_placement.md` with D3-1, W3-1 and the O239 note folded first, and on the length-stop row. O240 records it;
`inference_gateway.md` is accepted with it by O229 (1). Both designs' status lines now say so.

| Item | Where | What changed | Status |
|---|---|---|---|
| D3-1 (NIT) | O230 | An author's note: IP §4.2 owns the wider DD-1 rule and wins where O230 is narrower. | open |
| W3-1 (NIT) | IG §3 | "sooner where IP F5's cut applies". | open |
| O239's NIT | O239 | Its trigger names IG §3 for the `error` code and §4 for the start check; owner section §4. | open |
| Acceptance | O240; IP and IG status lines | As above. | open |
