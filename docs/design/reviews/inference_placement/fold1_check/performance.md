# Status check on the inference fold (O229): Performance

Lens Performance; tree 78200112 (fold diff 9736d741..78200112); pymaxim 1.3.5 in `<worktree>/.venv`. Read: the fold
diff, IP §1 (F5), §2.5, §2.6, §2.7, §6.3, IG §3, §4 (Tunables), §5, `status_pass.md` §3 and §5, `status_performance.md`,
`fold_status.md` (hints only), O229, `phase1/agents-audit:…/audit.md` §3, `docs/design/research/llm_spike.md`,
`utils/http.py:640-830, 1372-1376`, `models/language/openai_backend.py:140-153, 286-345, 400-559`. Ran two probes in
the scratchpad's `fold_performance/` (`env -i`, `python -I`, loopback servers of my own).

| Item | Severity | Status | Evidence |
|---|---|---|---|
| N-P1 (IG §4's tunables rule omits SDK backoff and names no retry count) | SHOULD-FIX | **deferred** | Recorded in the tree: `status_pass.md` §5 (1) carries "the gateway channel and classification (NW2, C-1, C-2, N-P1, BF-c)", "each to fold before the agent-line part that builds its contract", and O229 (1) accepts "with … the rest of the pass's §3". Reason: the owner's ruling; trigger: that part. **Not in audit.md:** part 6's row names only "the deferrals D8, D9, D-5 and C12"; N-P1 is absent, so the trigger is not wired at the part that fires it. "part 6 (tunables)" is in `fold_status.md` only (author's). IG §4's text is unchanged by the fold. |
| F5's effect on IG §4 and IP §2.5 | (question) | no text made wrong on timing | IG §4's relation bounds an uncancelled call; cancel is sent at the liveness ceiling, and `call_ceiling_s` is refused unless below it (IP §2.2), so F5 changes neither side. IP §2.5 now says the slot is held "until the `reply` or a kill; a bound cancel only makes that `reply` come sooner", with no number, which holds. The classification side is not right: see new finding P2-1. |
| The 0.25 s figure | (question) | accurate for reads only | `_CANCEL_POLL_S = 0.25` is a module constant (`http.py:699`). `_read_unless_cancelled` (`:730-750`) slices every socket read through `_DeadlineStream.read` (`:758-766`), headers and body alike. Connect and write are not sliced: `_refuse_if_cancelled` checks before a dial or a write, never inside (`:719-723`, `:769`, `:807`); a blocked write and an https proxy's TLS are documented residuals. Probe `probe_midbody.py` (`utils.http.post`, headers plus 13 of 1,000 body bytes, then silence): cancel at 1.00 s raised `HTTPTimeout` "abandoned by its caller" at 1.24 s; at 1.13 s, at 1.21 s. Trickle (one body byte per 0.1 s): 1.00 to 1.04 s, 1.13 to 1.14 s; the server saw the client leave (BrokenPipe). So a mid-body read ends within one slice. |
| D-8, second half (IP §6.3: 1.29 s as a short-reply figure; "quiet" machine) | NIT | **open** | The fold did not touch §6.3 (no hunk there). It still reads "a median of 1.29 s on a quiet M2". The spike's own heading is "The run was not on a quiet machine" (`llm_spike.md:18`), and 1.29 s is its "1 in flight" cell at load 6.7 with short prompts only (`:28`, `:34`). Nothing marks it a short-reply figure. |
| IP §10 cut | (question) | no dangling citation | `grep` of `docs/`, `scripts/`: no B5 row, checklist line or design cites IP §10. B5 cites IP §8 (`B5-performance-budgets.md:11`), which is unchanged. The only mention left is a review record (`reviews/npc_inspector/wire.md:139`), history. §10's one forward item, `inference_status` in `client_rendering.md` §4, is held by IG §8 (`inference_gateway.md:255`). |

## New findings (text this fold changed)

**P2-1, SHOULD-FIX. IP §1 F5 and IG §5's `cancelled` row: on `openai_compatible` a cancelled call returns empty
content, not `BackendTimeout`.** F5 now says a bound cancel ends the read "as `BackendTimeout` … verified on
`maxim_peer` and `openai_compatible`". In `openai_backend.py` at 1.3.5, the SDK's timeout error is caught
(`except Exception`, `:497`); the next step is either the cancel check at the loop head (`:456-459`, `break`) or
`_wait_unless_abandoned`, which returns at once when cancelled (`:146-148`, `:531-537`, `break`). Both reach
`return LLMResponse(content="")` (`:559`). No `BackendTimeout` is raised. Scenario: the liveness ceiling sends
`cancel` to an `openai_compatible` attempt; its `reply` is empty content with an absent stop reason; IG §5 has no
"after our `cancel`" row for that and classifies it `failed(empty)`, which IP §2.6 (`:199`) and §2.7 (`:236`) make a
**load** outcome on `openai_compatible`. A cancelled thought then starts a load delay on a healthy placement, the
scenario BF-c's fold meant to close. The "verified" cannot come from a run at the lock: `openai` is not installed
(my probe: `OptionalDependencyError … 'openai' is not installed` before any dial), and the pass's probes ran
`utils.http.post` and `maxim_peer` only (`status_bio_faithful.md` (b)). This is a contract defect in text the fold
added, not a BLOCKER.

**P2-2, NIT. F5's "within about 0.25 s" is read-only and transport-dependent.** On `openai_compatible` the SDK's own
retry loop runs between the cancelled read and the next refused dial (Maxim's comment, `http.py:719-723`: "an SDK's
own retry loop re-sent the whole POST after each cancelled read"), and the SDK's backoff sleep is not cancel-aware.
So the cancel-to-`reply` time there is 0.25 s plus that backoff, unmeasured (no `openai` at the lock). F5 says "ends a
non-streamed read", which is literally true, but IG §3's "its `reply` comes sooner" is the claim a slot budget would
read; no number in the tree depends on it yet.

Stop rule: no BLOCKER found in this lens.
