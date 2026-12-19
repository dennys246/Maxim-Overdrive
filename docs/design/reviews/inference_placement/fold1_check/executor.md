# Status check on the inference fold: Executor

Lens Executor; tree 78200112 (detached, parent 9736d741); pymaxim 1.3.5 in `<worktree>/.venv` (`http.py` and
`openai_backend.py` byte-identical to Maxim `v1.3.5`, checked with `cmp` against `git show v1.3.5:`). Read: the fold's
diff for IP, IG and O230 to O235, `fold_status.md`, `status_pass.md` §4, `status_executor.md`, `status_performance.md`.
Ran: one loopback probe (`<scratchpad>/fold_executor/probe_cancel.py`, `env -i`, `NO_PROXY=*`, `python -I`, a silent
server of its own).

**The tag.** `git rev-parse v1.3.5` gives 260ab960 (an annotated tag object); `v1.3.5^{commit}` gives
36b4fd950c78. So "v1.3.5 = 36b4fd95" holds.

## Citations

| Citation (where) | At 1.3.5 |
|---|---|
| `utils/http.py:688-750` (IP F5) | holds: the "Abandoned calls (#1902)" block, `_CANCEL_POLL_S = 0.25`, the `_Cancelled*` classes, `_read_unless_cancelled` (688 to about 750) |
| `cancellation.py:118` (fold_status only) | off by one: `set_cancel_event` is defined at `utils/cancellation.py:119`; :118 is blank. The tree's design text names the function without a line, so nothing in IP or IG is wrong |
| `types.py:156-303`, nine direct subclasses (IP F7) | holds: 156, 177, 183, 200, 206, 223, 269, 292, 303. No other `BackendError` subclass in the package |
| `cli.py:244`, `runtime/lane_backends.py:1981`, `:2617`, `simulation/orchestrator.py:690`, `:693` (O231) | hold: the only five raise sites of the two classes (grep for both constructors). None is in a backend. "The router builders" is loose: `cli.py:244` is `_refuse_if_named_model_missing` and `:1981` is `_ensure_lane_profiles_available`; `:2617` is `build_run_router`, `:690`/`:693` `_build_aut_router`. The claim that matters (the gateway's call path never raises them) holds |
| `utils/http.py:226-231` (fold_status, OD-I10) | holds: the `strict_address_check` comment and field |
| `base_url_address_policy` gives `"any"` for https | holds with `allow_local` only (`utils/net.py:96-108`); without it the policy is `"public"` |
| strict flag on `openai_compatible` and `maxim_peer`, not `anthropic` (IP F9, IG §2) | holds: `openai_backend.py:329`, `maxim_peer_backend.py:801-804`; `anthropic_backend.py:240` builds `Anthropic(api_key, timeout)` with no `http_client` |
| #1782, #1822, #1902, D16 | hold: `DECISIONS.md:1194` at v1.3.5 (D16, #1782); merge commits for #1822 and #1902 are in `v1.3.5`'s history |
| `utils/http.py:1029-1031` (IG §2, rewrapped by the fold) | holds at 043eab8f (request id and protocol headers), which IG's Sources line allows; at 1.3.5 they are `:1265-1266` and `:1029-1031` is proxy mounting |
| `utils/http.py:839-843` (IP F9) | holds at 043eab8f only; at 1.3.5 the lookup is `:1018-1022`. The row now mixes a 043eab8f line with "At 1.3.5" text |

**The earlier pass's stale lines.** Not touched by the fold, neither updated nor removed: F2's `anthropic_backend.py:377`
(at 043eab8f it is the shutdown return, one of F2's listed cases, so it is a partial cite, not a wrong one), F4's
`:391` and `:450`, and §2.2's pool `utils/http.py:67`. All hold at 043eab8f; at 1.3.5 they are `:380`, `:442`, `:505`
and `:68`. IP's Sources line still says only 043eab8f and "pymaxim 1.3.3 was locked then"; IG's was updated to "1.3.5
where a line says so". So these lines are consistent with IP's stated revision, but IP now mixes two revisions with
no rule saying which a bare line number means. Status of the stale-citation item: open (NIT).

## Item statuses

| Item | Severity | Status | Evidence |
|---|---|---|---|
| F7 wrong (nine subclasses) | as rated in `status_pass.md` §4 | fixed | IP F7: "At 1.3.5 `BackendError` has nine direct subclasses (`types.py:156-303`)". Counted above. O231's raise sites hold |
| OD-I10 met | as rated | fixed | IP F9 and OD-I10 row, IG §2 "Every provider entry that takes `strict_address_check` sets it"; code above |
| F5 stale (#1902) | as rated | open | the `maxim_peer` half holds; the `openai_compatible` half is overstated (N1 below) |
| BF-c (IG §5 cancel row) | as rated | open | the row catches `BackendDown` or `BackendTimeout`, but `openai_compatible` returns empty content after a cancel (N1) |
| Stale lines F2 :377, F4, pool :67 | NIT | open | unchanged; see above |

## "Verified on `maxim_peer` and `openai_compatible`": is it honest?

No. The only measurement (1.0 s cancel, raised at 1.07 s, `status_pass.md` §1) was on `maxim_peer`. `openai` is not
in the lock or the venv, so nobody ran `openai_compatible`. Its half can be checked only by reading, and reading shows
it is narrower than F5 says.

Probe output (bound cancel event set at 1.0 s, silent loopback server, 5 s timeout):

```
private strict: ReadTimeout cause=_CancelledRead after 1.02s
any strict: ReadTimeout cause=ReadTimeout after 5.03s
any nonstrict: address_checked_client returned None (SDK builds its own client)
```

## New findings (contract defects in text the fold changed)

**N1. SHOULD-FIX. IP §1.3 F5 and IG §5 (the cancel row; also IP §9 OD-A23).** F5 says a bound cancel ends the read
"as `BackendTimeout`", "verified on `maxim_peer` and `openai_compatible`". At 1.3.5 neither part holds for
`openai_compatible`:
- *Where the cut applies.* Only the deadline backend slices reads. `address_checked_client` returns `None` for
  `"any"` unless strict, and for `"any"` with strict it returns `_proxyless_client`, a plain `httpx.HTTPTransport`
  (`utils/http.py:1075-1090`, `:1126-1130`). `_install_deadline_backend` is called only for Maxim's own endpoint
  clients (`:555`). So an `https://` endpoint with `allow_local` (an `owner_lan` endpoint, which O232 makes https by
  default) gets no cut. The probe shows it: the cancel at 1.0 s was ignored and the read ran to 5.03 s. The cut does
  apply for `http://` loopback (`"private"`) and for `"public"`.
- *What comes back.* The SDK wraps the cancelled read; `openai_backend.py`'s loop catches every exception, its
  `is_cancelled()` checks then break out, and the call ends `return LLMResponse(content="")` (`:456-459`, `:533-558`).
  No `BackendTimeout` is raised. Also the SDK's own retries (default 2, not set by Maxim, `:356`) sleep their backoff
  before each retry's refused dial, so "within about 0.25 s" is unverified there.

Failure scenario: a lane cancels a thought on a loopback `openai_compatible` placement. The gateway gets empty content
with stop reason `absent`, IG §5 classifies it `failed(empty)`, not `cancelled`, and IP §2.7 reads empty content on
that transport as possible load (F2). So BF-c's scenario (a cancelled thought starts a load delay on a healthy
placement) still happens on the transport every local model uses. On an https `owner_lan` placement the slot is held
for the full read, which OD-A23's "a bound cancel does, except on `anthropic`" denies. Honest wording would be:
measured on `maxim_peer`; read, not run, on `openai_compatible`, where it cuts only through a checked client
(`http://` private or public policy) and returns empty content, not `BackendTimeout`; not on `anthropic`.

This is a BLOCKER-free round from this lens: N1 is in text the fold added, at SHOULD-FIX, so under the stop rule it
goes to the owner with the rest, not to another round.
