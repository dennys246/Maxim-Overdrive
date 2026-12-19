# Delta check on the second inference fold: Bio-faithful integration

Lens: Bio-faithful. Tree: e5273e32, the fold's own edits only (`fold2.diff`, `git show --remerge-diff`). pymaxim 1.3.5.
Ran, under `env -i` and `python -I`, loopback only, in `<scratchpad>/fold_bio_faithful/`:
- `probe_https_peer.py`: which network backend each `https://` (`"any"`) client gets. Output: the endpoint client
  (the client `maxim_peer` uses) gets `_DeadlineBackend`, strict or not. `address_checked_client` (the client the
  `openai_compatible` SDK uses) gets `None` when not strict and a plain `SyncBackend` when strict.
- `probe_tls_read.py`: an `https://` `"any"` endpoint client against my own loopback TLS server. The server completes
  the handshake, reads the request and never answers. Cancel at 1.0 s, read timeout 5 s. Output:
  `HTTPTimeout after 1.04s: ... The call was abandoned by its caller`. Control with no cancel:
  `HTTPTimeout after 5.68s: ... Request exceeded TimeoutPolicy`.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| NB-1 = BF-c (IG §5 cancel row) | SHOULD-FIX | **fixed** | IG §5's first row: "anything after our `cancel`, by the gateway's own cancel state, as Maxim's router judges (`router.py:780-799`), not the transport's result (IP F5) → `cancelled`". The two typed rows lost "after our `cancel`". Re-run: a thought on `openai_compatible` is cancelled at 1 s. The backend returns empty content (`openai_backend.py:456-559`). The first row matches, so the outcome is `cancelled`. IP §2.6 gives `cancelled` no placement kind, so no load delay starts. |
| BF-c parity: does IG decide `cancelled` from its own cancel record, and is a divergence named? | (part of BF-c) | **fixed; nothing left to name** | The rule is now state-keyed, as `_is_cancelled` is in Maxim's router: a cancelled call's success and failure alike leave provider state alone. IG cites the router as the model. I found no remaining divergence. |
| F5 (the `openai_compatible` half) | SHOULD-FIX | **fixed** for its scenario | F5 now says `openai_compatible` "stops its retry loop and returns empty content", marked "read, not run". That matches the code. |
| Roadmap OD-I10 | SHOULD-FIX (records) | **fixed** | `roadmap.md` OD-I10 reads "Answered in 1.3.5 (read 2026-12-19 at v1.3.5 `36b4fd95`) ... set per provider on `openai_compatible` and `maxim_peer`, not on `anthropic`. Left: confirm and pin it at the agent line's part 7". This matches what I verified earlier, and the hand-off now sits in the row itself with part 7 as its trigger. |
| Roadmap OD-A23 | NIT | **open** | It now says "partly answered", which is right. But it repeats ND-1's false clause: "never on an `https://` `owner_lan` one". |

## New finding

**ND-1 (SHOULD-FIX). The claim that `https://` reads are never cut is false for `maxim_peer`.** It appears in three
places, all text this diff added:
- IP §1.3 F5: "cuts a read only on a checked client, `http://` private or public ... an `https://` `owner_lan` read
  ignored it";
- IP §9 OD-A23: "only through a checked client, never an `https://` `owner_lan` one";
- `roadmap.md` OD-A23: the same clause.

**Why it is false.** The 5.03 s measurement was made on `address_checked_client`, the client the `openai_compatible`
SDK path uses. `maxim_peer` dials through Maxim's endpoint registry instead. That registry installs the deadline
backend on every client, "any" included (`utils/http.py:549-555`). Its own comment names "a leader behind an
`https://` tunnel" as the case #1902 fixed. My probe confirms it: an `https://` `"any"` read was cut 1.04 s after a
cancel at 1.0 s, against 5.68 s uncancelled.

**Failure scenario.** The OD-A23 row goes to Maxim's session as Overdrive's evidence, saying #1902 never frees an
`https://` LAN transport. Maxim reads its own code, finds the opposite for the peer backend, and the ask loses
credibility. The real gap is narrower: the `openai_compatible` SDK client under `"any"`, which never gets the
deadline backend (`:1116-1130`).

**Fix.** Scope the clause to that client. Leave `maxim_peer` out of it.

**What it does not break.** IG §5 is now state-keyed, and IP §2.5 holds the slot until the `reply`, so neither the
classification nor the slot rule depends on this. The defect is in the facts table and the upstream rows.

**A separate, related nit.** F5 and OD-A23 still call `anthropic` "unverified". By code the answer is no:
`anthropic_backend.py:240` builds its own SDK client with no cancel checkpoint, and `router.py:1087` says a backend
outside `utils/http` is not cut.

## Stop rule

No BLOCKER found in this diff's text.
