# Delta check, Wire integrity lens (fold 2)

Lens: Wire integrity. Tree e5273e32, fold edits only (`fold2.diff`). pymaxim 1.3.5. Read in Maxim: `router.py:780-799`,
`openai_backend.py:450-559`, `utils/http.py:1075-1130`. Also read: IG §2, §3, §5, §6, §9; IP F5, §2.4 to §2.7, §4.2,
§9; npcs §6.6; the roadmap rows; `checklists.md:700`; the part 6 brief on `phase1/agents-audit` (c4ca1e5e). Nothing
run.

**Correction first:** my earlier BF-c "fixed" rested on the `maxim_peer` path alone. On `openai_compatible`, a cancel
breaks the retry loop (`openai_backend.py:456-459`) and returns `LLMResponse(content="")` (`:559`). Under fold 1's
rows that was `failed(empty)`, a load outcome, so BF-c was open there.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| N1 (IG §5 cancelled row, F5) | SHOULD-FIX | **fixed** | IG §5's new first row: "anything after our `cancel`, by the gateway's own cancel state, as Maxim's router judges (`router.py:780-799`), not the transport's result → `cancelled`". Re-run on `openai_compatible`: the cancel is set, so the result is empty content with an `absent` stop. The first row decides by cancel state, so the result is `cancelled`, not `failed(empty)`, and no load delay starts. On `maxim_peer`, `BackendTimeout` becomes `cancelled`. An `https://` read that ignores the cancel (an unchecked `_proxyless_client`, `http.py:1075-1090`, `:1124-1127`) returns content after the cancel, which also becomes `cancelled`, with its text cached. The citation holds: `_is_cancelled` (`:780-799`) gates the router's state on `is_cancelled()`, not on the result. F5 now says what each transport does, matching `address_checked_client`. The IP §9 and roadmap OD-A23 rows agree with F5. |
| NWF-1 (O231's consequence) | SHOULD-FIX | **fixed** | O231 now reads: "a fault: a cooldown, then a probe, and failover under `spill`. With no other eligible placement the request waits for the cooling one (IP §2.4) and ends `thought_failed(timeout)`". Re-run with a guest present: remote placements are ineligible by consent and loopback only by cooldown, so the request waits and times out. That matches IP §2.4 and §2.7. (C) is now described correctly ("stays eligible with no cooldown"). The in-place edit is noted in the record, and O231 isn't on `main`. |
| NWF-2 | NIT | **fixed** | IP §2.6's `cancelled` row: "the one logged when `cancel` was sent". IG §3 sends `cancel` only on a cancel (`thought_cancelled`) or at the liveness ceiling (`thought_failed(timeout)`). Either way the thought keeps one terminal record. |
| Missing-model start check, to part 6 | (owner ruling) | **deferred**, recorded only in `fold_status.md` §5 | Reason: "the contract has no start-time check for a model's presence (a gateway's `ready` says nothing about the model), so writing that rule needs a new start step and a new `error` code". Trigger: "carried to part 6 (trigger), whose first commit adds the start check and its `error` code to IG" (Owner, 2026-12-19). Both are in the tree, but only in the author's fold table. No decision record, IG text, checklist or brief carries them. Two consumers still state the refusal as contract: `checklists.md:700` here and the part 6 brief (`agents_6_inference_1.md:25-26`), "refuses the session at start, typed". Neither says IG must gain the check first. That change would alter the contract inside a code part, outside a design round. |

## New findings (text this diff added)

**N2-W1. NIT. `inference_gateway.md::§5`, the table's precedence.** Fold 1 kept the rows disjoint with "otherwise".
Fold 2 dropped "otherwise" and added "anything after our `cancel`" as the first row. Now every cancelled result also
matches a second row (for example `BackendTimeout`, which is `failed(call_timeout)`), and §5 doesn't say that the first
matching row wins. Failure scenario: a builder writes a lookup keyed on the result type and checks cancel state last.
The `openai_compatible` cancel is then `failed(empty)` again, which is N1's defect. "Anything" implies precedence, so
this is a NIT, but one sentence ("rows are read in order; the first match wins") closes it. The older overlap (empty
content with a length stop) would close with it.

## Consumers of the changed rows

- **npcs §6.6** now lists "the cache keys and any `held_reply`", which agrees with IP §4.2's not-landed
  `(hash, index)` per thought. Determinism owns the clause about entries below each hash's saved counter.
- **IP §4.2's rerun rule** ("not landed (in flight or held)") uses the same set as D2-1's save, and the NW1 NIT closes.
- **The roadmap rows** OD-I10 (part 7 confirms and pins) and OD-A23 (partly answered, an `https://` `owner_lan` read
  isn't cut) agree with IP §9 and F5. OD-A25 names the rule for chunks after a cancel.
- **IG §6** says "which nothing removes today" and links the Known gap. IG §9's pointer agrees with boundaries §5.3.

Stop rule: no BLOCKER.
