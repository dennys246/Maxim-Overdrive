# Readers' statuses for `fold_status.md` (status-only check of 78200112, 2026-12-19)

Eight independent readers (Executor, Architecture, Wire integrity, Trust boundary, Concurrency, Determinism,
Performance, Bio-faithful) read tree 78200112 (its parent is 9736d741) against pymaxim 1.3.5, the lock. Each reader's
report is in this folder (`<lens>.md`). The author's claims were used only as hints. The coordinator of the pass checked
two claims by reading Maxim itself: `openai_backend.py:436-559` at 1.3.5, and the O231/IP §2.4/§2.7 contradiction.

**Correction first.** The status pass's BF-c row (`status_pass.md` §3) said a cancelled non-streamed call raises
`BackendTimeout`. That holds only on `maxim_peer`. On `openai_compatible` a cancel breaks the retry loop and returns
`LLMResponse(content="")` (`openai_backend.py:456-459`, `:523-537`, `:559`), with no exception. The pass generalized
from one transport. The fold's F5 sentence "verified on `maxim_peer` and `openai_compatible`" rests on that error.

## The three acceptance holds (O229)

| Item | Severity | Status | Set by | Evidence |
|---|---|---|---|---|
| NW1 = NF-1 | SHOULD-FIX | **fixed** | wire integrity, determinism | IP §4.2 is one rule per request: only the request in flight when the terminal record was logged is skipped. Four cases were re-run: cycle 1 lands then cycle 2 is cancelled; `thought_failed` with nothing in flight; `unavailable`/`timeout`; floor-holding. NIT: "in flight" doesn't say whether a reply that arrived but hasn't landed counts. `checklists.md:708` here still reads "before landing"; the new wording is only on the unmerged `phase1/agents-audit` (`:718-720`). |
| NF-2 / O230 | BLOCKER (owner) | **fixed on its scenario** | determinism | Both race orders leave one text per key. But see D2-1: the closing text reads header fields that don't exist. |
| TB-1 | BLOCKER (owner) | **fixed** | trust boundary | IG §6 saves each world string's carried set, keyed by region, and IG §9's gate names both parts. The Monday/Tuesday scenario was re-run. In code: no region is renamed or merged, a split keeps the row, and ids are never reused. See TF-1. |

## The 1.3.5 contract edits

| Item | Severity | Status | Set by | Evidence |
|---|---|---|---|---|
| F5 | SHOULD-FIX | **open** | bio-faithful, executor, performance, concurrency (slot rule and liveness: fixed) | The `maxim_peer` half holds (1.0 s → 1.07 s). The `openai_compatible` half is false: it returns empty content, not `BackendTimeout`. It can't have been "verified": `openai` is not in the lock (`OptionalDependencyError`). An https `owner_lan` client is not sliced at all (executor probe: 5.03 s, against 1.02 s on the sliced path). |
| BF-c | SHOULD-FIX | **open** | bio-faithful, executor, performance, concurrency; the wire reader set "fixed", but its check covers the exception path (`maxim_peer`) only | A cancel on `openai_compatible`, the transport for every local model, classifies as `failed(empty)`, which is a load outcome on that transport (IP §2.6, §2.7). So it still starts a load delay on a healthy placement. |
| F7 / O231 | SHOULD-FIX | **fixed** (the count and the raise sites) | wire integrity, bio-faithful, executor | There are nine direct subclasses (`types.py:156-303`). Every raise of the two classes is at the five named sites, none in a backend. But see NWF-1: O231's stated consequence is false. |
| OD-I10 | SHOULD-FIX | **fixed** in IP/IG | trust boundary, executor, bio-faithful | Holds at 1.3.5. A loopback probe confirms `NO_PROXY=*` bypasses a set `HTTPS_PROXY`, with a control. The roadmap rows OD-I10 (`roadmap.md:238`, "in no release") and OD-A23 are still stale. Their hand-off to part 7 is recorded only in `fold_status.md`, and `audit.md`'s part 7 row doesn't list them: **open** (records, bio-faithful). |

## Records hygiene

| Item | Status | Set by | Evidence |
|---|---|---|---|
| IG's own log | **fixed** | architecture | `decisions/inference_gateway/` and `_header.md` follow records_layout §3, §4, §6. `lint_standards` PASS, generated files match. |
| Record with no id → O232–O234 | **fixed** | architecture | `corrects` is well formed, each owner section is right, and the old record is untouched. NITs: O232 paraphrases O229 (4) beyond its text, and O232–O234's titles say "(owner, …)" while `who: author`. |
| O50 → O235 | **fixed** | architecture | "IG §3, IP §6.3" is right. The lint checks an owner section's file, not its section. |
| IP §0 count | **fixed** | architecture | |
| Word budgets | **fixed** | architecture | IP 4,615 → 4,521; IG 2,486 → 2,485. The cuts lost no contract; nothing outside `reviews/` cites IP §10. NIT: IG §7's Known-gap line was deleted outright, not turned into a pointer; IP §6.3 still links IG §7. |
| IG §9 "each of these is a row" | **open** (NIT) | architecture | `boundaries.md:295` is one pointer row. IG §9 owns the list, so the sentence is false, and the author's reason is backwards. Not a hold. |

## Carried items (O229 (1); the recorded trigger is `status_pass.md` §5 (1), "before the agent-line part that builds its contract")

All share one weakness: `audit.md` (phase1/agents-audit 668c737a) names none of them in its part rows. The part numbers
in `fold_status.md` are the author's.

| Item | Severity | Status | Set by |
|---|---|---|---|
| NF-3 | NIT | deferred (O229); not in `audit.md`, and part 7 excludes save, rerun and purge, so part 11 must name it | determinism |
| TB-2 | SHOULD-FIX | deferred (O229); add it to `audit.md`'s part 7 row | trust boundary |
| NW2 | SHOULD-FIX | **open**: part 6 builds "to the text `inference-fold` accepted", which names no source for the model | wire integrity |
| C-1 | SHOULD-FIX | deferred (O229) | concurrency |
| C-2 | SHOULD-FIX | deferred (O229); still not a registered Known gap | concurrency |
| N-P1 | SHOULD-FIX | deferred (O229); not in `audit.md`'s part 6 | performance, concurrency |
| Concurrency N2 | NIT | **open**: not a §3 finding, so O229 doesn't carry it, and the OD-A25 row and the checklist don't say it | concurrency |
| D-8 reply-length half (from the pass) | NIT | **open**: untouched; IP §6.3 still says "quiet M2" | performance, executor |
| Stale line numbers F2 `:377`, F4, pool `:67` (from the pass) | NIT | **open**: IP now mixes 043eab8f and 1.3.5 citations with no rule for a bare number | executor |

## New findings (all on text the fold added; no reader raised a BLOCKER)

| Id | Severity (reader) | Where | Defect |
|---|---|---|---|
| N1 = NB-1 = P2-1 = NC-1 | SHOULD-FIX (four readers, independently) | IP F5; IG §5's cancel row; IP §9 OD-A23 | The `cancelled` row keys on exception types that only `maxim_peer` raises. `openai_compatible` returns empty content, and https `owner_lan` isn't cut at all. Maxim's own router decides "cancelled" from its cancel state (`router.py:780-799`); IG diverges without naming it. |
| NWF-1 | SHOULD-FIX (wire), **owner ruling affected** | O231 against IP §2.4/§2.7 | O231 says `failed(unclassified)` ends `unavailable`, "never degrading into timeouts". But a fault starts a cooldown, and a request blocked only by a cooldown waits to the liveness ceiling: it ends `thought_failed(timeout)`, the outcome O231 cites to reject (C). The owner chose (A) on that comparison, and part 6's test written to O231 would assert the wrong thing. (Checked by the coordinator of the pass.) |
| D2-1 | SHOULD-FIX (determinism; "the owner may rate higher") | IP §4.2 "Saves and branches" (O230) | "The requests the header shows landed" reads fields `npcs_and_sem.md` §6.6 doesn't define: no request ids, no landed list, and finished thoughts have no header. An entry "rebuilt from `held_reply`" has text and provenance only. IP §4.1's provenance holds no canonical request or `(hash, index)`, so the entry can't pass the hash check or be found by key. A builder who reads "landed" as "below the saved counter" brings back B2's cut. `checklists.md:709` (and the audit's `:720`) still say "a branch cache cut at the save point". |
| TF-1 | SHOULD-FIX (fails closed) | IG §6 "removed with it" | No region is ever removed (`grid.py:61`, and `Destroy` keeps the row), so a carried set is permanent. The owner's purge-and-unlock path (O54) can't be reached. |
| D2-2 | NIT | IP §4.2 rerun | The order within one tick of a modelled landing and a terminal record is unstated. |
| NWF-2 | NIT | IG §5 against IP §2.6 | A ceiling cancel is now classified `cancelled`, but its log record is `thought_failed(timeout)`, so a builder could log two terminal records. |
| TF-2 | NIT | IG §6 "keyed by its region" | Two authors on one region: join or replace is unstated (unreachable today). |
| TF-3 | NIT | IG §2 | The `NO_PROXY` claim names httpx 0.28.1. The locked anthropic 2.16.0 runs on its own httpx2; the behaviour holds by probe, but no test would catch an SDK change. |
| P2-2 | NIT | F5, IG §3 | "About 0.25 s" is for reads only. On `openai_compatible` the SDK's backoff runs between a cancelled read and the next dial, unmeasured. |

## Stop rule and acceptance

No reader found a BLOCKER, so by the owner's stop rule the rounds stop here. All three holds O229 names (NW1, NF-2,
TB-1) are fixed on their scenarios. Three things go to the owner before "accepted" is written:
1. **D2-1** is in the text that closes NF-2, which the owner rated BLOCKER. If D2-1 is the same class, NF-2 is not
   closed in a buildable form.
2. **NWF-1:** O231's stated consequence is false, and the owner's choice of (A) rested on it.
3. **N1:** BF-c and F5 stay open on the transport every local model uses. That is not a hold under O229, but the fold
   claimed both fixed.
