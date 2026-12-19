# Delta check on the third inference fold: Bio-faithful integration

Lens: Bio-faithful. Tree: 88b8f778, the fold's own edits only (`fold3.diff`, `git show --remerge-diff`). pymaxim 1.3.5.

**What I checked the new text against:**
- `utils/http.py`, the endpoint registry (`:535-556`) and `address_checked_client` (`:1075-1130`);
- `maxim_peer_backend.py::_typed_http_failure` (`:1223-1270`);
- `anthropic_backend.py:240`;
- `router.py:1087`.

**Evidence from earlier probes.** I ran no new probe in this round. These outputs come from round 2, in
`<scratchpad>/fold_bio_faithful/`:
- `probe_https_peer.py`: an endpoint client gets `_DeadlineBackend` for `https://`, strict or not.
  `address_checked_client("any")` gets `None` when not strict, and a plain `SyncBackend` when strict.
- `probe_tls_read.py`: an `https://` endpoint client reading from a loopback TLS server that never answers is cut
  1.04 s after a cancel at 1.0 s. With no cancel, the read runs to 5.68 s.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| ND-1, IP §1.3 F5 | SHOULD-FIX | **fixed** | F5 now says the cut works "only through `utils/http` (`:540-556`, `:688-750`)". It says Maxim's own endpoint clients (`maxim_peer`, `http://` or `https://`) are cut, raising `BackendTimeout` 0.04 to 0.07 s after the cancel. It says `openai_compatible`'s SDK client is cut only when address-checked (`http://` private or public), and an `https://` `owner_lan` read ignored a cancel. Each clause checks out (details below the table). |
| ND-1, IP §9 OD-A23 | SHOULD-FIX | **fixed** | "At 1.3.5 on Maxim's own clients, not on `openai_compatible` over `https://` nor `anthropic` (F5)." This matches the code and both probes. Re-run of ND-1's scenario: Maxim's session reads `maxim_peer` over `https://` and finds it is cut, which is what the row now says. |
| ND-1, roadmap OD-A23 | NIT | **fixed** | "a bound cancel cuts a read on Maxim's own clients (`maxim_peer`, any scheme), not on `openai_compatible`'s SDK client over `https://`, nor on `anthropic`'s own client ... Left: the two uncut transports". This agrees with IP F5 and §9. |
| `anthropic` "unverified" (NIT) | NIT | **fixed** | F5 now reads "`anthropic` builds its own client, so is never cut (`anthropic_backend.py:240`, `router.py:1087`)". At 1.3.5 that line is `Anthropic(api_key=..., timeout=...)`, with no `http_client` and no cancel checkpoint. `router.py:1087` says "a backend outside it is not". |
| BF-c, still holding after N2-W1's reorder | SHOULD-FIX | **fixed (unchanged)** | IG §5 now says "Rows are read in order; the first match wins", and the cancel-state row is first. A cancelled `openai_compatible` call returns empty content, which matches row 1 and becomes `cancelled`. A cancelled `maxim_peer` `BackendTimeout` matches row 1 too. |

**How each F5 clause was checked:**
- `maxim_peer`'s `https://` cut is my TLS probe. That probe ran one layer down, in `utils/http`. `maxim_peer` turns the
  resulting `HTTPTimeout` into `BackendTimeout` (`_typed_http_failure`, `:1267-1270`), so "raising `BackendTimeout`"
  holds.
- "Only when address-checked" is `address_checked_client`: an `"any"` policy gets either no client or one with no
  deadline backend.

**Precision nit, not a finding.** F5 calls the `maxim_peer` `https://` figure "measured" through `maxim_peer`. It was
measured at the `utils/http` layer, and the step up to `BackendTimeout` is read from code, not run.

## New findings

None. No contract defect in text this diff added, under this lens.

## Stop rule

No BLOCKER.
