# The status pass's fold (O229), 2026-12-19

**Author's claims only.** The status column is the readers' to set (O25): a status-only check by the status pass's
readers, on this branch's diff. Ids O230–O235 from the coordinator. Base: `phase1/inference-status` 9736d741, branched before it merged (owner,
2026-12-19). Scope: O229 (1) and (4), plus three contract edits pymaxim 1.3.5 forces (from the agent line's audit,
`reviews/agents_audit/citations_135.md` on `phase1/agents-audit`), taken here so the code parts never rewrite accepted
contract unreviewed. Maxim was read at v1.3.5 (36b4fd95) with `git show` and `git grep`; nothing was run.

Word budgets (`wc -w` against `origin/main` e48e5176): IP 4,615 → 4,521, IG 2,486 → 2,485.
Cut to make room: IP §10 (v2's list of edits elsewhere: history, not contract; git holds it); IG §5's "what the
classification can tell apart" (a restatement of IP §2.7 and F2, now a pointer); IG §7's and §8's Known-gap
restatements (pointers to IP §6.3); two evidence parentheticals and the stale line citations in IG §5's stop-reason
note.

## 1. The three findings O229 holds acceptance on

| Id | Where | What changed | Status |
|---|---|---|---|
| NW1 = NF-1 | IP §4.2, "A rerun reads and never dispatches" | The two disagreeing sentences are one rule, keyed to the log: only the request a thought had in flight when its terminal record (`thought_cancelled` or `thought_failed`) was logged is never looked up; the thought's earlier requests landed and are read. Re-run of NW1's scenario: cycle 1 lands at tick 100 and is read; cycle 2 is in flight when the cancel is logged at tick 130 and is skipped. The checklist's test line (it names cancels only, "before landing") is the audit session's file: the coordinator relays the per-request wording and `thought_failed` to it. | open |
| NF-2 | IP §4.2, "Saves and branches" | The owner chose (A), O230: the child's cache is keyed to the saved header, never to when an entry was written. It holds the parent's entries for the requests the header shows landed and an entry rebuilt from each `held_reply`; every other request is re-dispatched. Re-run of NF-2's race: the entry `(h, 4)` = "stairs" is written, the header is snapshotted before the hold, so the header shows request 41 neither landed nor held; the child's copy leaves `(h, 4)` out, re-dispatches 41 and writes "lift" into its own cache. The reverse order (held, entry not yet written) rebuilds the entry from `held_reply`. Counters are saved with the header. | open |
| TB-1 | IG §6, "Where taint lives"; IG §9 | Taint is saved in two parts: each NPC's set, and each world string's carried set (its guest author, or its NPC author's taint, stamped when the intent applies), keyed by its region and removed with it. IG §9's gate covers both parts. Re-run: Monday A's label on region r carries {G}; the save holds `r → {G}`; Tuesday B perceives r after the load, its taint gains G, and `third_party` is ineligible. The save-and-load test leg is a test line for part 11's brief (the audit's file, relayed). | open |

## 2. The 1.3.5 contract edits

| Item | Where | What changed | Status |
|---|---|---|---|
| F5 stale (#1902) | IP F5, §2.5 "Cancel", §9 OD-A23; IG §1 imports, §2, §3 `cancel` | F5 now states 1.3.5's bound cancel: a non-streamed read ends within about 0.25 s, closing its connection, as `BackendTimeout` (`utils/http.py:688-750`; the pass measured 1.0 s → 1.07 s), verified on `maxim_peer` and `openai_compatible`, not on `anthropic` (the audit's "not checked" list names the Anthropic SDK client's wrapping). §2.5's slot rule is unchanged in substance: the slot is held until the `reply` or a kill, and a bound cancel makes the `reply` come sooner. IG §3: `cancel` sets the attempt's cancel event, bound per call with `maxim.utils.cancellation.set_cancel_event` (`cancellation.py:118` at 1.3.5). That needs the import, so IG §1's import cell names `maxim.utils.cancellation`, and IG §2's "sets no context variable" now reads "no request context variable" (it contradicted the binding). OD-A23's row reads as answered at 1.3.5, except `anthropic`. | open |
| BF-c | IG §5 | Follows from F5: `BackendDown` **or `BackendTimeout`** after our `cancel` is `cancelled`; the `BackendOverloaded` / `BackendTimeout` row now reads "otherwise" and sits after it. So a cancelled thought no longer starts a load delay on a healthy placement. | open |
| F7 (nine subclasses) | IP F7; IG §5 | F7 now counts nine at 1.3.5 (`types.py:156-303`). The owner chose (A), O231: no row; IG §5 says they are raised only where Maxim builds a router, which the gateway never does, so one that reaches the call boundary is `failed(unclassified)`. Evidence: both are build-time classes; their only raise sites at 1.3.5 are `cli.py:244`, `runtime/lane_backends.py:1981` and `:2617` (the router builders) and `simulation/orchestrator.py:690`, `:693`; the gateway builds no router (IG §2). | open |
| OD-I10 met | IP F9, §9 OD-I10; IG §2 | At 1.3.5, `strict_address_check` means "never route through an env proxy" (#1782, fixed by #1822; `utils/http.py:226-231`), set per provider on `openai_compatible` and `maxim_peer`; the Anthropic backend doesn't take it. IG §2: every provider entry that takes it sets it, and `anthropic` relies on `NO_PROXY=*` alone. The flag adds no connect-time check for `https://` (`utils/net.py`, `base_url_address_policy` gives `"any"`), so IG §7's first-hop limit stands. `docs/roadmap.md`'s OD-I10 row ("in no release") is part 7's to update by its brief; not edited here. | open |

## 3. Records hygiene (O229 (4))

| Item | What changed | Status |
|---|---|---|
| IG has no log | `docs/design/decisions/inference_gateway/` with its `_header.md`, starting 2026-12-19. Its earlier IG-owned rulings stay in IP's log, because a decision file never moves (`records_layout.md` §4); the header names them. IG's status line points to both. | open |
| The record with no id | O232 (IG §7), O233 (IP §2.7), O234 (IP §4.2), each `corrects` the record with no id, `who: author` on O229 (4), as O73 corrected O71. The old record stays (never edited or deleted). | open |
| O50 cites IG §6.3 | O235 `corrects` O50: its owner sections are IG §3 and IP §6.3. | open |
| IP §0's "11 rulings" | The count is gone: the log is the count. | open |

## 4. The pass's other §3 findings: carried under O229 (1)

Answered, not folded (O229 (1); the coordinator confirmed this scope on 2026-12-19). Each folds before the agent-line
part that builds its contract (`reviews/agents_audit/audit.md` §3, O228).

| Id | Severity | Carried to | Status |
|---|---|---|---|
| NF-3 (what a save holds for a request in flight) | NIT | part 11 (restore), with the save format | open |
| TB-2 (the imagine generator's call and the author's taint) | SHOULD-FIX | part 7 (taint) | open |
| NW2 (no named source for the model the gateway calls) | SHOULD-FIX | part 6 (the channel) | open |
| C-1 (host-collateral kills retry a wedged placement forever) | SHOULD-FIX | part 6 (lifecycle) | open |
| C-2 (a gateway that never reaches `ready`, not for load; no Known gap) | SHOULD-FIX | part 6 (lifecycle) | open |
| N-P1 (the tunables rule omits the SDK's backoff and retry count) | SHOULD-FIX | part 6 (tunables) | open |
| Concurrency N2 (chunks after a cancel, once streaming lands) | NIT | OD-A25's trigger | open |

The pass's leftovers that are not findings (§3's list) are not touched, except one: IG §9 still says "each of these
is a row", which the Architecture reader named; unchanged here, since `boundaries.md` §5.3's pointer row is its owner.
