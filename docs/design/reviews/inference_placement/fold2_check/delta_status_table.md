# Readers' statuses for fold 2 (e5273e32, the fold's own edits by `git show --remerge-diff`), 2026-12-19

Six readers resumed on the lenses that own the rows (Determinism, Wire integrity, Concurrency, Bio-faithful, Trust
boundary, Architecture), against pymaxim 1.3.5. Each delta report is in this folder (`delta_<lens>.md`). The
coordinator of the pass read `utils/http.py:540-556` at 1.3.5 to settle ND-1.

**Correction (Wire reader):** the round-2 "fixed" on BF-c covered `maxim_peer` only.

## Rows

| Item | Severity | Status | Set by | Evidence |
|---|---|---|---|---|
| D2-1 | SHOULD-FIX (owner ruled (b)) | **fixed** | determinism | The header records each live thought's request not landed (in flight or held) with its `(hash, index)`, and `held_reply` carries its canonical request. npcs §6.6 names "the cache keys". Re-runs with counter 5 and request 41 at `(h, 4)`: under B2 the child copies `(h, 0..3)` and re-dispatches 41 at 4. Both NF-2 race orders give one text per key, and the rebuilt entry now passes the hash check. The counter clause is needed: without it the parent's `(h, 5)` would collide. |
| N1 = NB-1 = NC-1 = P2-1 (BF-c) | SHOULD-FIX | **fixed** | wire integrity, concurrency, bio-faithful | IG §5's first row decides `cancelled` "by the gateway's own cancel state", as Maxim's router does (`router.py:780-799`). Re-runs: `openai_compatible` empty content → `cancelled`; `maxim_peer` `BackendTimeout` → `cancelled`; an uncut read → `cancelled`. No load delay starts. A cancel racing a genuine timeout loses at most one load signal on an ended request: not a defect. |
| F5 (`openai_compatible` half) | SHOULD-FIX | **fixed** | concurrency, bio-faithful | "returns empty content", marked "read, not run". But see ND-1 for the `https://` clause. |
| NWF-1 | SHOULD-FIX | **fixed** | wire integrity, architecture | O231 now reads: fault → cooldown → wait → `thought_failed(timeout)`, matching IP §2.4/§2.6/§2.7. The edit in place is allowed: O231 isn't on main (records_layout §4, §5), and it is marked as an owner-ruled change. |
| NWF-2 | NIT | **fixed** | wire integrity, concurrency | IP §2.6: `cancelled` logs "the one logged when `cancel` was sent", so a ceiling cancel has one terminal record. |
| NW1's "in flight" NIT | NIT | **fixed** | determinism, wire integrity | "not landed (in flight or held)". |
| TF-1 | SHOULD-FIX (owner ruled (a)) | **fixed as a Known gap** | trust boundary, architecture | `known_gaps/world-text-taint-is-permanent.md` gives the defect, its consequence (O54's unlock can't reach world text) and that it fails closed. Gate: none, with a reason; `closes_at`: unscheduled, with a trigger. IG §6 says "which nothing removes today". |
| Missing-model start check → part 6 | (owner ruling) | **deferred, recorded only in `fold_status.md` §5** | wire integrity | No decision record, IG text, checklist line or part 6 brief carries it. `checklists.md:700` and `phase1/agents-audit`'s `agents_6_inference_1.md:25-26` still say "refuses the session at start" as if IG defined it. |
| Concurrency N2 | NIT | **deferred** | concurrency | The OD-A25 roadmap row now names it; the trigger is OD-A25 landing. |
| Roadmap OD-I10 | SHOULD-FIX (records) | **fixed** | bio-faithful | "Answered in 1.3.5", with part 7's confirm-and-pin in the row. |
| Roadmap OD-A23 | NIT | **open** | bio-faithful | "Partly answered" is right, but it repeats ND-1's false clause. |
| Records (O230–O235 edits), IG §9, IG §7 pointer | NIT | **fixed** | architecture | `lint_standards` PASS, and the generated files match. |
| Word budgets | | **fixed** | architecture | IP 4,615 → 4,592; IG 2,486 → 2,486 (at its limit, no room left); npcs 15,804 → 15,803. |
| C-2 | SHOULD-FIX | deferred (O229); still not a registered Known gap | concurrency | |
| D2-2, TF-2 | NIT | **open** (no trigger) | determinism, trust boundary | |
| TF-3 | NIT | **open** (touched: the false "verified" was dropped) | trust boundary | |

## New findings (on fold 2's own text; no BLOCKER)

| Id | Severity | Where | Defect |
|---|---|---|---|
| DD-1 | SHOULD-FIX | IP §4.2 "Saves and branches" | A request in flight at the save is "re-dispatched at its saved index", but its canonical request is saved nowhere (only `held_reply` carries one). On load the child either fails the thought, an outcome the text doesn't state, or rebuilds the prompt. A one-byte difference then hashes to h′ under key `(h, 4)`, and the read gate refuses it: a loud miss, not a silent divergence. The fold's claim that the keys "also answer NF-3" is half true. |
| ND-1 | SHOULD-FIX | IP F5, IP §9 OD-A23, roadmap OD-A23 | "A bound cancel never cuts an `https://` `owner_lan` read" is false for `maxim_peer`. Every endpoint-registry client gets the deadline backend (`utils/http.py:549-555` at 1.3.5, whose comment names "a leader behind an https:// tunnel" as #1902's case). Probe on a loopback TLS server: cut 1.04 s after a cancel at 1.0 s, against 5.68 s uncut. It holds only for the `openai_compatible` SDK client, where the round-2 5.03 s figure came from. The OD-A23 ask to Maxim would then contradict Maxim's code. Classification and the slot rule don't depend on it. |
| N2-W1 | NIT | IG §5 | Fold 2 dropped "otherwise" and doesn't say the first matching row wins, so a cancelled `BackendTimeout` also matches `failed(call_timeout)`. A builder who checks the type before the cancel state brings N1 back. One sentence ("rows are read in order; the first match wins") closes it, and the older empty-plus-length-stop overlap too. |

Not a finding (it predates this fold): save v1 is "the world plus each NPC's agent home" (roadmap Phase 4, boundaries
§7.1), and the host header holding these keys is in neither, so save v1 must list it.

Also not a finding: `anthropic` is still "unverified" in F5 and OD-A23. By the code it isn't cut (`anthropic_backend.py:240`
builds its own client, and `router.py:1087` says so).

## Stop rule and acceptance

No reader raised a BLOCKER in fold 2's own text, so the rounds stop (owner's stop rule). All three O229 holds (NW1,
NF-2, TB-1) are fixed, and D2-1, the gap in NF-2's closing text, is fixed. O229's condition for acceptance is met. The
two new SHOULD-FIXes need a home, by the owner's choice:
- DD-1: carry it to part 11 with the save format, where NF-3 already goes, or fold one sentence ("the header also
  saves the in-flight request's canonical request").
- ND-1: a wording fix of three sentences, needed before the OD-A23 ask goes to Maxim.
