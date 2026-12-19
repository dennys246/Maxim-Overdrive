# Delta check on the second inference fold: Concurrency and lanes

Lens: Concurrency and lanes. Tree e5273e32 (the fold's own edits: `fold2.diff`, `git show --remerge-diff`), pymaxim
1.3.5. Read: IG §3 to §5; IP F5, §2.5 to §2.7, §6.3; roadmap OD-A23, OD-A25; `docs/known_gaps/`.
Maxim 1.3.5: `router.py:780-799`, `utils/http.py:688-760`, `:1075-1130`, `openai_backend.py:456-559`. Ran nothing new; my earlier probe (`fold_concurrency/probe_leak.py`) still applies.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| N1 = NC-1 (a cancel on `openai_compatible` classified `failed(empty)`, a load outcome) | SHOULD-FIX | **fixed** | IG §5, first row: "anything after our `cancel`, by the gateway's own cancel state, as Maxim's router judges (`router.py:780-799`), not the transport's result (IP F5) → `cancelled`". Rerun: a pinned local model on `openai_compatible` is interrupted, and the gateway sets the bound event. `complete_with_usage` breaks out of its retry loop and returns `content=""` (`openai_backend.py:456`, `:559`). The cancel state is set, so the first row matches before the `failed(empty)` row: `cancelled`, which is in neither IP §2.7 list, so no load delay. Maxim's router keys on the same state (`_is_cancelled` is `is_cancelled()`). |
| Cancel racing a genuine timeout, under the new rule | (question) | **no defect** | The rule now keys on the gateway's cancel state alone, for every result. A genuine `BackendTimeout` classified after the `cancel` frame is read becomes `cancelled`; one classified before becomes `failed(call_timeout)` (IG §5 row, now unconditional). Thread timing picks it; the request has already ended, the slot frees on the `reply`, and at most one live load signal is lost. |
| A ceiling cancel and two terminal records | (question) | **one record** | IP §2.6, the `cancelled` row's log column: "the one logged when `cancel` was sent". At the liveness ceiling the request ends as `thought_failed(reason=timeout)` and the host sends `cancel` (IP §2.5). The late `reply` (`cancelled`) only frees the slot and goes to the cache (IG §3: "the later `reply` is expected. It frees the slot"; IG §5: "any text still goes to the cache"). No second record. |
| F5's corrected text | (status-pass item) | **fixed** | IP F5 now says that a bound cancel "cuts a read only on a checked client, `http://` private or public", and that an `https://` `owner_lan` read ignored it. It says `openai_compatible` "returns empty content", read but not run, and that `anthropic` is unverified. This matches `http.py:1075-1130`: an `"any"` policy gets an unchecked client. My earlier probe cut an `http://` loopback read (0.46 s for a cancel at 0.3 s). IP §2.5: "makes that `reply` come sooner, where F5's cut applies". Where it doesn't, the slot is held until the reply or the `call_ceiling_s` kill, which is still bounded (liveness unchanged). |
| C-2 (a gateway that never reaches `ready`) | SHOULD-FIX | **deferred** (unchanged), **still not a registered Known gap** | The diff doesn't touch IG §4's start rule or IP §6.3. Its only new gap record is `world-text-taint-is-permanent`. `npc-inference.md` is unchanged. The deferral stands on `status_pass.md` §5 (1), as before. |
| Concurrency N2 (chunks after a cancel, once streaming lands) | NIT | **deferred** | `docs/roadmap.md`, OD-A25: "When it lands, chunks after a cancel need a rule (Concurrency N2, `reviews/inference_placement/check_other_lenses.md`)". Trigger: OD-A25 landing. Reason: no chunk is sent until then (IG §3: `chunk` is "**reserved**, never sent under O50"). It names the need, not the rule; enough for a deferral. |

## New findings (contract, on this diff's text)

None.

One looseness, not a finding: the row also swallows a fault that races a cancel, so health learns of it one
attempt later. That is the price of N1 (a), which the owner ruled.
