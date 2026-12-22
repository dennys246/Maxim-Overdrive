# Round 1: Concurrency and lanes

**Reviewed:** `round1.diff` (`origin/main...25101021b332`), read in the export. I read `CLAUDE.md`, `docs/code_review.md`
(the lens row), the scope note, IG §1 to §5 in full, IP §2.4, §2.5, §2.6, §2.7 and §8, `agent_channel.md` §2, §4, §5,
§6, §10 and §11, O259, AD-S7 (`agents_design/delta1_architecture.md`) and its status checks, ATR-N1
(`agents_design/round1_architecture.md`), the earlier IP concurrency reviews (`concurrency.md` C5,
`delta_concurrency.md` D11, `status_concurrency.md` C-1 and C-2) and the `phase1/agents` checklist's gateway rows
(`docs/plans/checklists.md`). I didn't run git, Maxim or any code. Every claim below cites text I read.

**Verdict.** O259's main point holds. Taking IG off `agent_channel.md` §5's one-message pairing is correct: under that
rule a gateway carrying `max_in_flight` attempts plus a `cancel` would break on its second frame (AD-S7's scenario,
confirmed against §5's text). None of the budget cuts removes a concurrency rule. But the diff makes two claims that
the text doesn't fully support:
- The launch paragraph replaces a link that, for all its faults, carried the worker's descriptor and reaping rules
  (ATR-N1), and the new text doesn't keep them.
- "The binding rules below replace" §5. §5 held more than pairing: the drain-before-declare rule for EOF and the
  wrong-direction rule. The binding rules also never say how the gateway runs concurrent attempts.

**Counts:** 0 BLOCKER, 5 SHOULD-FIX, 3 NIT. One SHOULD-FIX (C-1) was introduced by the diff. C-3 was made explicit by
it: the diff names §5 as excluded, though main never imported it either. The others were already there, and the
diff's "replace" claim exposes them.

## What I checked and found sound

- **Who bounds in-flight attempts.** The host does. IP §2.5 says "The host owns the slot count", IP §2.2 caps
  `max_in_flight` at 1 to 16 (10 on `maxim_peer`), and `server` groups share one count (IP §2.4). A slot is held "from
  dispatch until its attempt finishes" (IP §2.5, IG §3). That bound is enough, since the host is the trusted side.
- **Retries.** A retry is a new attempt with a new `attempt_id` (IP §2.6, "as new attempts"), and the generation-scoped
  id keeps an old generation's reply from matching a new attempt (IG §3; `delta_concurrency.md` C5).
- **The `cancel` and `reply` race, in the common order.** The host sends `cancel` (IP §2.5, IG §3), and the gateway's
  `reply` is already on the wire. The host takes that reply as the attempt's one finish, since "the later `reply` is
  expected", and IP §4.2 places its text. The gateway reads the `cancel` after it has replied, and "`cancel` of an
  attempt that is already finished is a no-op" applies. The classification uses the gateway's own cancel state (IG
  §5, row 1). Defined.
- **The liveness ping.** Pings run only while an attempt is in flight (IG §4). The reader "never blocks on a write"
  and queues `pong` behind replies. Inbound frames on the host are bounded by its slots (at most `max_in_flight`
  replies, the pongs and one `ready`), so the host's handoff from reader to lane can't grow without bound. A wedged call
  thread doesn't stop pongs; `call_ceiling_s` catches it instead (IP §2.5). The GIL case is `status_concurrency.md`
  C-1's, not this diff's.
- **Orphans when the host dies.** The gateway exits with `os._exit` on EOF (IG §4). That holds only if no other
  process holds the host's end of the pair. See C-1.
- **The cuts** (O259's list, checked one by one):
  - §1, "It holds no `maxim` import": the module table's Imports column still says "`engine.checks` only". A
    restatement.
  - §4, "because a loaded machine starts slowly": a reason; the rule stays.
  - §5, O231's reasoning: in O231.
  - §6, "which nothing removes today": not about concurrency.
  - §7, what `player_text` refuses: owned elsewhere.
  - §3's old "(§4)", now "(§4 here)": a clarification; it was ambiguous next to the `agent_channel.md` §4 link.

  No concurrency rule was cut.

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

## Findings table

| Id | Severity | Location | Introduced by the diff? | Status |
|---|---|---|---|---|
| C-1 | SHOULD-FIX | `inference_gateway.md::§2 Launch` | yes (the link that carried ATR-N1's rules was replaced) | open |
| C-2 | SHOULD-FIX | `inference_gateway.md::§2 Its log` | no (pre-existing; the rewritten launch is where it lands) | open |
| C-3 | SHOULD-FIX | `inference_gateway.md::§3` / `§4 After a kill` | made explicit (§5 now excluded by name) | open |
| C-4 | SHOULD-FIX | `inference_gateway.md::§4 After a kill` | no | open |
| C-5 | SHOULD-FIX | `inference_gateway.md::§3 Binding rules` | no (exposed by "replace it") | open |
| C-6 | NIT | `inference_gateway.md::§3` (bounded outbox) | no | open |
| C-7 | NIT | `inference_gateway.md::§3 Protocol errors` | made explicit | open |
| C-8 | NIT | `inference_gateway.md::§4 Stopping` | no | open |

BLOCKER: none found.
