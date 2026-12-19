# Readers' statuses for fold 3 (88b8f778, the fold's own edits by `git show --remerge-diff`), 2026-12-19

Four readers resumed on the lenses that own the rows (Determinism, Bio-faithful, Wire integrity, Architecture),
against pymaxim 1.3.5. Each report is `delta3_<lens>.md` in this folder.

| Item | Severity | Status | Set by | Evidence |
|---|---|---|---|---|
| DD-1 | SHOULD-FIX (owner accepted) | **fixed** | determinism | IP §4.2: each live thought's header records its request not landed "with its `(hash, index)` and its canonical request"; "an in-flight one is re-dispatched with its saved bytes at its saved index". Re-run with 41 at `(h, 4)`, counter 5: the child copies `(h, 0..3)` and re-sends the saved bytes as `(h, 4)`, and the rerun's hash check passes. NF-3 is closed in both its parts. |
| ND-1 (IP F5, IP §9 OD-A23, roadmap OD-A23) | SHOULD-FIX (owner accepted) | **fixed** | bio-faithful, wire integrity | The cut is stated per client. Maxim's endpoint clients (`maxim_peer`), `http` or `https`, are cut (`utils/http.py:535-556`). The `openai_compatible` SDK client is cut only when address-checked, so an `https` `owner_lan` read is not (`:1075-1130`). `anthropic` is never cut (`anthropic_backend.py:240`, `router.py:1087`). This matches the round-2 probes (TLS: 1.04 s against 5.68 s; SDK `https`: 5.03 s). |
| `anthropic` "unverified" | NIT | **fixed** | bio-faithful | F5 now says it is never cut, with citations. |
| N2-W1 | NIT | **fixed** | wire integrity | IG §5: "Rows are read in order; the first match wins." A cancelled `BackendTimeout` and a cancelled empty reply both stop at row 1. The table is closed, and every earlier overlap is settled by the order. |
| Empty content + a length stop → `truncated(length)` (the author's choice, `fold_status.md` §6) | | **agrees with IP; no ruling needed; for the owner's information** | wire integrity | No lane effect: it is a request outcome, with no retry, load delay or cooldown (IP §2.6, §2.7). The agent now gets `truncated("", reason=length)` instead of `complete("")`, which is truthful for a thinking model that spent its budget, but it changes what reaches an NPC's mind and was made unasked. |
| O239 (the missing-model start check → part 6) | | **deferred**, recorded with reason and trigger | architecture, wire integrity | An owner record (`who: owner`, quoting "let it go to part 6"). Reason: IG has no hook and no `error` code for it. Trigger: part 6's first commit states the check and its code in IG §3–§4 for review, before code relies on them. NIT: it names IG §4 as owner but says §3–§4. Note for part 6: IG §3's `error` codes are a closed vocabulary, so the new code extends it. |
| `checklists.md:700` (and the part 6 brief on `phase1/agents-audit`) | NIT | **open**, routed by `fold_status.md` §6 to the audit session | architecture, wire integrity | It still reads as if IG defined the start check. |
| BF-c after the reorder | | **still fixed** | bio-faithful, wire integrity | |
| Records, generated index, lint | | **fixed** | architecture | `lint_standards` PASS on 88b8f778; `decisions_index.md` is the regenerated form, with O239 in order. |
| Word budgets | | **fixed** | architecture | IP 4,615 → 4,610; IG 2,486 → 2,486 (at its limit); npcs 15,804 → 15,803. |

## New findings (no BLOCKER, no SHOULD-FIX)

| Id | Severity | Where | Defect |
|---|---|---|---|
| D3-1 | NIT | `decisions/inference_placement/O230` and its index row | O230 still says only `held_reply` carries a canonical request, and re-dispatch "at its saved index" without the saved bytes. A part-11 builder who follows O230 instead of IP §4.2 brings back DD-1's loud miss. IP §4.2 owns the contract and wins. An author's note in O230 closes it, like the note it already carries for D2-1. |
| W3-1 | NIT (text this diff didn't touch) | IG §3 `cancel` | It still promises, unqualified, that `cancel` makes the `reply` come "sooner (IP F5)". That is false for `anthropic` and for `https` `openai_compatible`. Copy IP §2.5's "where F5's cut applies". |
| B3-1 | not a finding | F5 | The `maxim_peer` `https` cut was measured one layer down (`utils/http`); the step up to `BackendTimeout` was only read (`maxim_peer_backend.py:1267-1270`). |

## Outcome

The readers' checks of fold 3 leave nothing open above NIT. Across the pass and its three folds, every BLOCKER (B2,
N-B1, NF-2, TB-1) and every SHOULD-FIX a reader raised is fixed, deferred under a recorded ruling (O229 (1), O239,
known gaps), or carried by name. O229's acceptance condition is met. Still open, all NITs or carried: D3-1, W3-1, the
checklist line, D2-2, TF-2, TF-3, and C-2 (a SHOULD-FIX carried under O229, not yet a registered known gap).
