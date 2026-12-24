# Round 1: Concurrency and lanes

**Reviewed:** `round1.diff` (`origin/main...25101021b332`). I read IG §1 to §5, IP §2.4 to §2.7 and §8,
`agent_channel.md` §2, §4 to §6, §10 and §11, O259, AD-S7, ATR-N1, the earlier IP concurrency reviews and the
checklist's gateway rows. No code was run.

**Verdict.** Taking IG off §5's one-message pairing is correct (AD-S7's scenario, confirmed). But two claims fall
short:
- The launch paragraph replaces a link that, for all its faults, carried the worker's descriptor and reaping rules
  (ATR-N1), and the new text doesn't keep them.
- "The binding rules below replace" §5. §5 held more than pairing: the drain-before-declare rule for EOF and the
  wrong-direction rule. The binding rules also never say how the gateway runs concurrent attempts.

**Counts (round 1):** 0 BLOCKER, 5 SHOULD-FIX, 3 NIT. C-1 was introduced by the diff and C-3 made explicit by it;
the rest predate it.

## What I checked and found sound

Slot bounds (IP §2.5), generation-scoped retries, the `cancel`/`reply` crossing (IG §3, §5) and the budget cuts.

## Findings

### C-1. SHOULD-FIX (contract; introduced by the diff): `inference_gateway.md::§2 Launch`. The rewrite drops the descriptor and reaping rules the old link carried

The old text ("spawned like a worker (`agent_channel.md` §2)") pointed at a line that also fixes:
- `stdin=DEVNULL`;
- `close_fds=True, pass_fds=(<n>,)`;
- the fd passed by argument (`--fd <n>`);
- "The host closes its copy of the child end at once and reaps with `wait()` (ATR-N1)".

The same link also brought in `-I` and `spawn`, which contradicted that section. The new text keeps only
"`subprocess.Popen` over a `socket.socketpair()`". None of the lifetime rules is stated or cited.

**Failure scenario.** The host keeps its copy of the child end, so nothing in IG forbids it. Placement A's gateway is
OOM-killed during a call. The host's end never sees EOF, because the host still holds the peer end. The death is found
only by "no `pong` within `ping_ceiling_s`", which IG §4 lists as a kill. IP §2.6 makes every attempt on a killed
gateway "host only when collateral of a kill". The attempts are retried with no cooldown, and A never cools. That is
`status_concurrency.md` N-S1's never-cools scenario reached by a new route: a crash on every call looks like a host
kill.

A death between attempts is never detected at all: no ping runs when nothing is in flight. The next `dispatch` is
written into the socket buffer and waits the full `ping_ceiling_s`.

The other direction matters too. If the host's end is ever made inheritable (to pass it with `pass_fds` by mistake,
say) and a later worker or gateway inherits it, the gateway's "exits with `os._exit` on EOF from the host" never fires
after the host dies. The orphan keeps spending, against IG §4's stated purpose.

**Fix (unverified as text; the source rule is verified in `agent_channel.md` §2 and in ATR-N1 in
`round1_architecture.md`).** IG §2 cites `agent_channel.md` §2 for the descriptor and reaping clause and excepts only
the flags, the stderr handling and `cwd`. Or it states them: pass only the child end, close the host's copy at once,
`stdin` from `/dev/null`, reap with `wait()`. Add a test that a gateway killed with SIGKILL while idle is found by EOF,
not by a ping.

### C-2. SHOULD-FIX (mechanism; pre-existing text, in the launch the diff rewrites): `inference_gateway.md::§2 Its log`. "stdout and stderr go to a size-bounded log" doesn't say who bounds it or how the writer avoids blocking

There are two ways to build this, and each fails:
- **The child writes to a file directly** (`stdout=<file>`). The host can't bound the file: a C extension or a
  traceback writes past any handler's limit.
- **Pipes the host drains.** The text doesn't say the drain runs concurrently with the channel, or that bytes past the
  bound are dropped rather than left unread.

The old link pointed at the worker's rule ("drains stderr into a 64 KiB ring ... oldest bytes dropped, never written
to disk"). That rule contradicted the on-disk log, and the diff rightly doesn't import it. Nothing replaces it.

**Failure scenario.** The host implements "size-bounded" by stopping its reads once the log is full. A failing
transport then logs a traceback per call (IG §5: "its text is logged in the gateway log"). The 64 KiB pipe fills, and
every call thread that logs blocks in `write(2)`. If the reader thread ever logs (a decode warning, say), it blocks
too, pongs stop, and the gateway is ping-killed. The kill is host collateral (as in C-1). The restart refills the
pipe, so the cycle repeats.

**Fix (unverified).** State that the host drains both pipes concurrently and discards past the bound, so the child
never blocks on its log. Add the worker's test (checklist, D-N3: "a 1 MiB burst never stalls the channel") to the
gateway's rows. This can be deferred to the `phase1/agents` checklist as a mechanism, with that test as its trigger.

### C-3. SHOULD-FIX (contract; made explicit by the diff): `inference_gateway.md::§3` with `§4 After a kill`. A death the host didn't cause has no drain rule, and the diff excludes the one §5 had

The new text says "The worker's pairing (§5 there) doesn't apply", which excludes all of §5. §5 also holds a rule that
isn't pairing: "EOF, a broken pipe or a reset connection ... found after every whole frame already received is read."
IG §4 states only "After a kill. The old channel is closed before its attempts are declared". That is written for
kills, and IG §4's kill list doesn't include a crash. On main, the link cited `agent_channel.md` §4 alone, so the rule
was never imported. The gap is pre-existing, and the diff now excludes the rule by name.

**Failure scenario.** The gateway sends `reply(ok)` for attempt 7, then segfaults in the transport during attempt 8.
On the host, an exit watcher (`Popen.poll` or `wait`) and the reader race:
- If the exit is handled first with §4's close-then-declare, the buffered `reply` is discarded. Attempt 7 is declared
  `failed(unreachable)`, a fault (IP §2.6), and A cools on a call that succeeded. The text is lost and the request is
  retried, which is paid spend.
- If the reader wins, attempt 7 is `ok`.

The attribution depends on thread timing.

**Fix (unverified).** IG §4 states that on EOF, or on an exit the host didn't cause, the host reads every whole frame
already received, then declares the remaining attempts `failed(unreachable)`, a fault. Close-then-declare stays for
kills only. Test: reply, then exit, gives `ok` for that attempt, every time.

### C-4. SHOULD-FIX (contract; pre-existing): `inference_gateway.md::§4 After a kill`. Closing the channel doesn't stop a frame the reader already decoded, so an attempt can finish twice

"The old channel is closed before its attempts are declared, so no late frame can be read." With a reader thread
(IG §3), closing the socket stops future reads. It doesn't stop a frame the reader has already decoded and is handing
to the lane.

**Failure scenario.** The reader decodes `reply` for attempt 5. Before its handoff lands, the lane decides a ping or
call-ceiling kill. It closes the channel, declares attempts 5 and 6 `failed(unreachable)` and frees both slots. Then
the reader's handoff of attempt 5's `reply` lands. Attempt 5 is finished twice. The first rule of IG §3 says "finished
only by its one `reply`, or by its gateway's death", but not "whichever comes first". Two things follow:
- Its slot is freed twice, so the host dispatches `max_in_flight + 1`. On `maxim_peer` that is past the HTTP pool's
  10 (IP §2.2).
- Its request gets two outcomes: one may land in the cache and reach the agent, the other may log `thought_failed`.

`concurrency.md` C5 proposed "keep each attempt's outcome as the first one it decided; later replies are dropped and
metered". The fold took close-before-declare instead, which closes this race only for a single-threaded host reader.

**Fix (unverified).** IG §3 or §4 states that the lane records an attempt's end once, and that a later `reply` for an
attempt already ended (or for a dead generation) is dropped and metered, never a second finish. Add a checklist test
that injects the handoff after the kill.

### C-5. SHOULD-FIX (contract; pre-existing, exposed by "the binding rules below replace it"): `inference_gateway.md::§3 Binding rules`. The gateway's own concurrency is undefined

The binding rules say what the host may send. They don't say how the gateway runs it:
- `open` doesn't carry `max_in_flight`, so the gateway doesn't know how many calls to run at once.
- Nothing says a `dispatch` starts at once rather than waiting in a gateway-side queue.
- Nothing says when an attempt's cancel state comes into existence. `set_cancel_event` is bound "per call", which
  suggests by the call's thread.

**Failure scenarios.**
- **A gateway-side queue.** The gateway runs calls on a pool smaller than the host's `max_in_flight`. The extra
  dispatches wait inside the gateway, but the host counts `call_ceiling_s` from dispatch (IP §2.5). A queued attempt
  passes the ceiling without ever starting. It ends as `failed(call_timeout)`, a load outcome, and the gateway is
  killed, taking every other attempt as collateral. The load was made by our own pool, not the server.
- **A cancel that arrives early.** The host sends `dispatch(7)` and then `cancel(7)` (the liveness ceiling passes
  while the call is still queued). The reader reads `cancel` before the call thread creates and binds 7's event. The
  gateway finds no attempt 7 and applies the only rule it has, "already finished ... is a no-op". The call runs in
  full, holding the slot up to `call_ceiling_s`. Its reply is classified `ok`, not `cancelled`, because row 1 of §5
  uses "the gateway's own cancel state", which never recorded the cancel. The text is paid for after the thought
  ended.

**Fix (unverified).** Add to §3: the gateway starts every accepted `dispatch` at once, with no queue of its own, since
the host's slot count bounds them (at most 16). The reader records the attempt and its cancel state when it reads the
`dispatch`, so a `cancel` read before the call starts still cancels it, and a `cancel` for an attempt the gateway
never saw is a no-op. Separately, C7's deferred Phase 4 instance-model test (checklist) should check the first rule
against each transport.

### C-6. NIT (mechanism; pre-existing): `inference_gateway.md::§3`. The outbox bound isn't sized against a healthy peer's largest burst

"A full outbox counts as a hung peer" kills the gateway (IG §4). Under pairing, one or two frames was always enough.
Without pairing, a healthy host can have queued at the same moment:
- up to `max_in_flight` dispatches;
- the same number of cancels (a burst of liveness ceilings);
- its outstanding pings.

A healthy gateway can have up to `max_in_flight` replies plus its pongs. An outbox smaller than that kills a healthy
gateway on a burst, and the kill counts as host collateral.

`delta_concurrency.md` D11 (deferred: "outbox overflow per kind") covers what an overflow does. It doesn't cover the
size. The gateway side's response to its own full outbox is also unstated, since IG §4 lists only host kills; D11's
deferral covers that.

**Fix (unverified).** Give D11's checklist test a lower bound: at least 2 × 16 + the pings in one `ping_ceiling_s`
frames, with a healthy burst at `max_in_flight` that never kills.

### C-7. NIT (contract; made explicit by the diff): `inference_gateway.md::§3 Protocol errors`. Rules for kinds out of order or out of direction are gone

`agent_channel.md` §5 and §10 make "a kind sent the wrong way" a violation. IG's list doesn't, and it now excludes §5
by name. These cases aren't listed:
- a second `ready`;
- `error` after `ready`;
- a `pong` for an `n` never sent;
- a host-only kind (`dispatch`, `cancel`, `ping`) arriving at the host.

Only an attempt-scoped `reply` or `chunk` is checked against what this generation accepted. The concurrency effect is
small, since the gateway is our code, but an unmatched `pong` would reset the liveness clock under a naive "any pong"
reading. The Wire integrity lens may own this.

**Fix (unverified).** Add "a kind sent the wrong way or out of order (`ready` or `error` after the first, a `pong` for
no outstanding `ping`)" to the protocol errors.

### C-8. NIT (contract; pre-existing): `inference_gateway.md::§4 Stopping`. `shutdown` with attempts in flight is undefined

IG gives `shutdown` no reply kind, and leaves three things unsaid:
- whether the gateway finishes and replies to in-flight attempts or exits at once;
- what it does with a `dispatch` read after `shutdown`;
- whether attempts still open at the post-wait kill are declared `failed(unreachable)` as host collateral.

IG also doesn't say when `shutdown` is sent. If it is ever sent mid-session (a placement reconfigured, consent
withdrawn), an attempt's end depends on the gateway's choice.

**Fix (unverified).** State that the host sends `shutdown` only with no dispatch after it, that the gateway stops
accepting on reading it, and that attempts open at exit or kill are declared like a kill's collateral.

## Status pass (c8d6b0eb0d81)

Read from the tree: IG §2 to §4, O259 and the checklist's "Gaps in accepted IG".

- **C-1 fixed.** IG §2 Launch now says the host "passes, closes and reaps the pair's ends as `agent_channel.md` §2 does
  a worker's".
- **C-2 deferred.** The checklist's Tests row has "the log pipe drained without blocking the child, under a burst". I
  accept it as a mechanism (predates the branch; trigger: part 6's first commit).
- **C-3 fixed.** IG §3: "On EOF the host reads every whole frame already received before declaring the gateway dead".
  With C-1 fixed, a crash gives EOF.
- **C-4 deferred.** The checklist's Tests row has "an attempt finishes once when a decoded `reply` races its gateway's
  kill (else its slot frees twice …)". A test is enough; §3 carries the rule. Accepted
  (predates the branch; trigger: part 6).
- **C-5 deferred.** The checklist row's *Contract* part states it with its failure scenario. Trigger: part 6's first
  commit states it in IG §3 or §4 before code relies on it (O239's precedent). I accept it (predates the branch).
- **C-6 deferred.** The checklist has "the outbox sized for 2 × `max_in_flight` frames plus pings". I accept it, with
  part 6 as the trigger.
- **C-7 fixed.** IG §3's protocol errors now list the missing cases. See C-9.
- **C-8 deferred.** The checklist's *Contract* part has "`shutdown` with attempts in flight, and a `dispatch` after
  it", next to W-3's "what `shutdown` waits for". I accept it, with part 6's first commit as the trigger.

### C-9. NIT (contract; new in the fold): `inference_gateway.md::§3 Protocol errors`, "a `pong` echoing no outstanding `ping`"

"Outstanding" is undefined, and IG §4 judges pongs only "while an attempt is in flight".

**Failure scenario.** The host sends `ping(41)`. The last attempt's `reply` then arrives, nothing is in flight, and an
implementation that reads §4 that way stops the liveness clock and clears its outstanding pings. A new `dispatch`
goes out, and then the gateway's `pong(41)` arrives. It now "echoes no outstanding `ping`", which is a protocol error.
A healthy gateway is killed, and the new attempt becomes paid collateral.

**Fix (unverified).** A `ping` stays outstanding until its `pong` arrives or the gateway dies, whatever is in flight.
Only the ceiling's judgement depends on attempts in flight. Fixed in the status fold (below).

**Status fold (C-9, A-9).** I read `status_fold.diff`. IG §3 now reads "a `pong` echoing no `ping` sent and not yet
answered", which doesn't depend on attempts in flight, so C-9 is fixed. A-9's §4 clause raises C-10.

### C-10. SHOULD-FIX (contract; new in the status fold): `inference_gateway.md::§4 Starting`, "Any other `error` … is a failed start"

A failed lookup, `error(transport_unavailable)`, now counts toward `max_failed_starts`, while a start that times out
never counts (O48). The same resolver fault counts or not depending on whether it fails before `start_ceiling_s` or
after it. No tunable rule ties `max_failed_starts`, its window and the backoff together.

**Failure scenario.** The host's network drops for 30 s (a laptop changing Wi-Fi). A cloud placement's gateway is
restarted after a crash, and each restart's lookup fails fast with `transport_unavailable`. Backoff restarts
`max_failed_starts` times inside the window, and the placement is down for the session. Under `pinned`, every NPC on it
ends `unavailable` at once (IP §2.4) until the session ends. With a slow resolver instead, the same outage would time
out and never count.

**Fix (unverified).** Count `transport_unavailable` like a start timeout (never counted), or require the window to
span more than `max_failed_starts` backoff steps at the cap. This is a ruling for the owner.

**Owner ruling (2026-12-22): deferred.** I read `status_fold_reverted.diff`. §4's bullet is main's word for word again,
and the checklist's "Start counting" item carries C-10's scenario. Trigger: part 6's first commit.

## Findings table

| Id | Severity | Location | Introduced by the diff? | Status |
|---|---|---|---|---|
| C-1 | SHOULD-FIX | `inference_gateway.md::§2 Launch` | yes (the link that carried ATR-N1's rules was replaced) | fixed |
| C-2 | SHOULD-FIX | `inference_gateway.md::§2 Its log` | no (pre-existing; the rewritten launch is where it lands) | deferred |
| C-3 | SHOULD-FIX | `inference_gateway.md::§3` / `§4 After a kill` | made explicit (§5 now excluded by name) | fixed |
| C-4 | SHOULD-FIX | `inference_gateway.md::§4 After a kill` | no | deferred |
| C-5 | SHOULD-FIX | `inference_gateway.md::§3 Binding rules` | no (exposed by "replace it") | deferred |
| C-6 | NIT | `inference_gateway.md::§3` (bounded outbox) | no | deferred |
| C-7 | NIT | `inference_gateway.md::§3 Protocol errors` | made explicit | fixed |
| C-8 | NIT | `inference_gateway.md::§4 Stopping` | no | deferred |
| C-9 | NIT | `inference_gateway.md::§3 Protocol errors` (a `pong` echoing no outstanding `ping`) | new in the fold (c8d6b0eb0d81) | fixed |
| C-10 | SHOULD-FIX | `inference_gateway.md::§4 Starting` (any other `error` counts) | new in the status fold | deferred |

BLOCKER: none found.
