# Round 1: Wire integrity

**Scope read.** The export of 25101021b332; `round1.diff`; `inference_gateway.md` (IG) §1–§8 in full;
`agent_channel.md` (AC) §1–§11; `boundaries.md` §6.3 and §9.1; O232, O259 and the un-numbered record O232 corrects;
AD-S7 and its status rows in `reviews/agents_design/delta1_architecture.md`; IP's references to IG §3 and §4; the part 6
and part 7 briefs; `contracts.md`. No git, no Maxim run, no network.

**Bottom line.** The diff fixes the defect AD-S7 named: a codec built from IG §3 will no longer demand `actor_id` or kill
the gateway on concurrent dispatches or a `cancel`. But IG §3 now takes AC §4 "only" and says its binding rules
"replace" AC §5. Those binding rules cover the attempt lifecycle (`reply`, `cancel`, `chunk` for an unknown attempt) and
nothing else. AC §5 and §10 also gave the worker's channel its rules for a kind sent the wrong way, a frame answering
nothing, an unknown kind, field or version, and EOF. The gateway channel now has no rule for any of these. The new
`codec_version` has no value and no reader rule. The new `error(endpoint_refused)` case uses the existing vocabulary and
§4's lifecycle consistently on paper. But it puts a check that depends on DNS behind a code that marks the placement down
for the session, and the wider wording ("its class's rules in §7") also takes in §7's proxy rule, which must not refuse at
`open`. I find no BLOCKER: no shipped code exists yet, and every gap below has a narrower trigger than "wrong on the
shipped path". Six SHOULD-FIX, two NIT.

## Contracts the diff touches

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after |
|---|---|---|---|
| Gateway launch | host: "like a worker", `spawn`, `-I` (self-contradictory against AC §2) → `Popen` over `socketpair`, `-I` | the gateway entry (`engine.adapters.inference`); the part 6 brief (IG §2–§4) | a coherent process rule now; still no argv or fd handoff (W-7) |
| Channel framing | `inference_wire` both sides: "the worker codec's rules (AC §4)" → AC §4's framing and encodings, own `codec_version`, no `actor_id` | host lane reader, gateway reader | correct framing; version value and unknown-version handling lost (W-1) |
| Sequencing and pairing | AC §5 (by link, arguably) → IG §3's binding rules | host lane reader, IP §2.4–§2.7 slot accounting (IP line 174 cites IG §3) | concurrency now right; per-kind validity and EOF handling gone (W-2, W-3) |
| `error(endpoint_refused)` | gateway at `open`: loopback literal + `owner_lan` cleartext → every "class rule in §7" | IG §4 (down for the session), IP §2.4 eligibility ("not down", IP line 151), `inference_status` (§8) | private-address refusal now ends the placement for the session; scope ambiguous (W-4, W-5) |

## Checked and holding

- `endpoint_refused` was already in §3's closed `error` list, and §4 already marks it down for the session. The new case
  adds no code and contradicts neither section's text.
- The loopback rule: the cut drops old §3's "must *resolve to* a literal 127.0.0.1 or ::1", leaving §7's "a literal
  127.0.0.1 or ::1". The review history (`reviews/inference_placement/executor.md` E-N6: "§5.1's literal-IP rule refuses
  `localhost`") says the literal reading was always the rule. The cut removes a loose phrasing; no rule is lost.
- `cleartext`: §7's `owner_lan` bullet still states it, matching O232.
- Strict JSON: AC §4 cites `boundaries.md` §9.1 (integers below 2⁵³, no repeated keys, no NaN). The float
  `transport_timeout_s` in `open` crosses as 16-hex IEEE bits under AC §4. Holds.
- `cancel` of a finished attempt is a no-op. A late `reply` after a cancel or the liveness ceiling is expected, and a
  second `reply` is a protocol error. Together these replace "one outstanding" correctly for the attempt lifecycle.
- The §1 cut ("It holds no `maxim` import"): the table's import column still says `engine.checks` only, and the import
  contracts enforce it. The §4, §5 and §6 cuts remove reasons, not rules. The §7 cut points at a rule `npcs_and_sem.md`
  §6.6 states (its "One gate for guest text" bullet).

## Findings

### W-1. SHOULD-FIX: the gateway codec's `codec_version` has no value, no bump rule and no reader action (introduced)

*Location:* `inference_gateway.md::§3` (first paragraph); O259.

IG §3 now says frames carry "the gateway codec's own `codec_version`". No value is given, and AC §4, the only text that
gives one ("`codec_version` (1)"), is the worker's. AC §6 ("a change bumps `codec_version`") and AC §10 ("an unknown kind,
field or version" is a violation) say when the worker's version moves and what a reader does with an unknown one, but IG
takes AC §4 "only". IG's protocol-error list has "a malformed frame", which doesn't say whether a well-formed frame with an
unexpected version counts. CLAUDE.md ("Every format is versioned … Readers refuse versions they don't know, loudly")
needs that stated for every format.

*Failure:* the part 6 builder of `inference_wire` imports the worker codec's `CODEC_VERSION` because §3 says the frames
"take the worker codec's framing". A later worker codec bump (any AC §6 field change) then moves the gateway's version,
or a gateway codec that has drifted keeps the worker's. Or the reader accepts any integer because no rule says to refuse
one. Either way, a host and a gateway from different builds (a stale editable install, a gateway spawned from another
interpreter) exchange frames under different field sets, and nothing refuses them loudly.

*Fix (unverified):* in §3, "`codec_version` 1, the gateway codec's own; a change to any kind or field bumps it", and add
"a frame of another version" to the protocol-error list. About 20 words; the budget is a cut elsewhere.

### W-2. SHOULD-FIX: no rule says when `ready`, `error`, `pong` or `chunk` is valid, or what an unknown kind or field is (introduced by the narrowing; partly pre-existing)

*Location:* `inference_gateway.md::§3` ("Binding rules", the protocol-error list).

The binding rules say they "replace" AC §5. AC §5 and §10 made "a frame answering nothing", "a kind sent the wrong way"
and "an unknown kind, field or version" violations. IG §3's list has four entries: a `reply`/`chunk` for an unaccepted
attempt, a second `reply`, over budget, malformed. Per kind:

- `ready`: "sent once, after `open`" is said, but a second `ready`, a `ready` after `error`, and a `reply` before
  `ready` are not called violations.
- `error`: "sent once, instead of `ready`" is said, but an `error` after `ready` is not called a violation, and nothing
  says how the host treats it.
- `pong`: nothing says it must echo the `n` of the last `ping`.
- `chunk`: **reserved, never sent under O50**, yet only a `chunk` "for an attempt this generation never accepted" is a
  protocol error. A `chunk` for an accepted attempt is valid by omission.
- A host-direction kind (`dispatch`, `open`) arriving at the host, an unknown kind, or a missing or extra field: none is
  named. "Malformed" might stretch to cover them, but AC §10 lists "framing" and "unknown kind, field" as separate items,
  so a reader taking AC's vocabulary won't read "malformed" that way.
- Gateway side: a `dispatch` before `open`, a second `open`, or a `dispatch` reusing an `attempt_id`. Nothing says what
  the gateway does (exit, or `error`?). The host is the trusted side, so this is the narrower half.

*Failure scenarios:*
(a) The gateway sends a second `ready` whose proxy report differs. §7 says "the lane re-reads it at each client build", so
a host codec that accepts it overwrites the proxy state. A placement that reported a proxy (treated as `third_party`,
refused with guests) is then re-read as clean.
(b) The host's liveness check counts any `pong` as alive. A gateway whose `ping` handling is wedged behind a backlog
releases a stale `pong` that resets the timer for a later `ping`, so the "no `pong` within `ping_ceiling_s`" kill in §4
fires late or never.
(c) The host buffers `chunk` text for an accepted attempt, a path O50 says never exists, so its handling is untested.

Before the diff, "the worker codec's rules apply" could be read as taking AC §10's enumeration. Now that the import is
explicitly "framing and encodings only", that reading is gone. The `pong` and `chunk` holes predate the diff.

*Fix (unverified):* one more protocol-error bullet: "any kind but `ready` or `error` before the first of them, or either
of them again; a `chunk` (reserved, O50); a `pong` whose `n` is not the last `ping`'s; a kind the gateway never sends, an
unknown kind, or a missing or unknown field". Plus one clause for the gateway: "it exits on a host frame it can't accept".

### W-3. SHOULD-FIX: EOF and a crash after `ready` have no rule; whether buffered replies are read first is lost (drain rule introduced; counting pre-existing)

*Location:* `inference_gateway.md::§3` (binding rules) and `::§4` ("After a kill", "Starting", "Stopping").

AC §5 says "EOF, a broken pipe or a reset connection before shutdown is acknowledged ends the agent as `crashed`, found
after every whole frame already received is read." IG §3 now excludes §5. IG §4 covers: exit before `ready` (a failed
start, counted), a kill ("old channel closed before its attempts are declared"), and the gateway's own EOF handling
(`os._exit`). Three cases are left open:

1. **A gateway that exits after `ready`.** It isn't on §4's kill list, it isn't a failed start, and "Kills never count"
   is the only counting rule nearby. A builder who files it under kills has an uncounted restart loop: a gateway that
   segfaults in a native library on its first `dispatch` restarts with backoff forever. It is never marked down, and
   every request routed there waits to the liveness ceiling (IP §2.4: "the request waits for the cooling one").
2. **Whether whole frames already received are read before the attempts are declared dead.** A builder following §4's
   "closed before its attempts are declared" for a crash too would drop a `reply` that was already in the socket buffer.
   Whether that attempt's text reaches the cache (IP §4.2) then depends on reader-thread timing. A slot and its
   attempt's outcome are now decided by a race.
3. **`shutdown` has no acknowledgement** ("none"; "a bounded wait, then a kill"). Nothing says what the host waits for
   (EOF?), or whether replies sent during the wait are read and honoured or discarded.

*Fix (unverified):* in §4, "an exit or EOF after `ready`, before `shutdown`, is a crash: the host reads every whole frame
already received, then declares the rest; a crash counts toward `max_failed_starts`" (or the owner rules it doesn't,
recorded with the reason). In §3, "`shutdown` is answered by EOF; replies before it are read".

### W-4. SHOULD-FIX: the private-address refusal depends on DNS, and is now a session-down code (introduced)

*Location:* `inference_gateway.md::§3` (the `open` check), `::§4` ("Starting", first bullet), `::§7` (`owner_lan`).

Before the diff, the two checks behind `endpoint_refused` were static: a literal loopback IP, and the `cleartext` flag.
"Retrying can't fix either" (§4) was true of both. The diff adds §7's address-range check to the same code. For a
hostname endpoint, that check depends on a lookup ("the gateway can only look the address up first"), and the text
doesn't say:
- whether a failed lookup (NXDOMAIN, resolver timeout) is `endpoint_refused` or `transport_unavailable`;
- whether every resolved address must pass, or only one;
- that the check runs at `open` for `http://` too, rather than being left to Maxim's connect-time check, which §7 lists
  in the same bullet list.

*Failure:* the owner names their LAN box by a Tailscale MagicDNS name (§7 says a Tailscale VM passes by design) and
starts the game before `tailscaled` has its resolver up. Or split-horizon DNS returns a public address off-VPN. The
gateway refuses with `error(endpoint_refused)`, and §4 marks the placement **down for the session**, so it stays down
after the network comes up seconds later. The reverse is also possible: a builder treats an unresolvable name as
`transport_unavailable`, and an attacker-controlled name that resolves public half the time (the rebinding §7 names) gets
retried until it resolves private.

*Fix (unverified):* state in §7 that the lookup is made at `open`, that every address it returns must be in range, and
that a failed lookup is `transport_unavailable` (a failed start). Then either keep "down for the session" for a resolved
out-of-range address, with the owner accepting that transient DNS case, or make it a counted failed start. Which is a
ruling, not mine to pick.

### W-5. SHOULD-FIX: "its class's rules in §7" takes in the proxy rule, which must not refuse at `open` (introduced)

*Location:* `inference_gateway.md::§3` (last binding rule) against `::§7` ("A detected proxy").

Old §3 named the two rules the gateway checks. New §3 says the gateway checks `open` "against its class's rules in §7.
A mismatch is `error(endpoint_refused)`". §7 also holds rules that are not `open` checks: the disclosure text, the
connect-time check Maxim makes, and the proxy rule. Under the proxy rule, a gateway that detects a proxy "reports the
proxy state in `ready`" and is "treated as `third_party`": "with guests, it is refused" and "single-player, it needs a
`third_party` opt-in". Those are host decisions made after `ready`.

*Failure:* the builder reads "with guests, it is refused" as one of the loopback class's rules and refuses at `open` when
a proxy is detected. The gateway sends `error(endpoint_refused)`, never `ready`, and the placement goes down for the
session. The host never receives the proxy report §7 says `ready` carries, and the single-player opt-in §7 allows can
never be offered.

*Fix (unverified):* name the checks: "against §7's `loopback` address, `owner_lan` address range and `cleartext` rule; a
proxy is reported in `ready`, never refused here." That is about 15 words more than the branch's line, against the
budget. Checked: §7's text is as quoted.

### W-6. SHOULD-FIX: no ceiling for any gateway kind and no reply budget; the two sides can't agree on "over budget" (pre-existing, re-imported)

*Location:* `inference_gateway.md::§3` ("a frame over budget", "the gateway enforces the frame budget"); `::§5` (the
`failed(oversized)` row).

AC §4's framing, which IG keeps, checks a frame "against the largest kind's ceiling before allocation and against its own
kind's once decoded". IG defines no ceiling for any gateway kind. "The frame budget" appears three times and is defined
nowhere in IG, IP, AC or `data/`. The gateway cuts *text* to "the frame budget", but a `reply` also carries the
classification and the reported provenance fields. If the cut is to the frame ceiling, the reply's overhead can push the
frame over it.

*Failure:* a guest prompt draws a long completion. The gateway cuts the text to the frame budget and adds provenance, and
the frame lands just over the host's ceiling. The host calls a protocol error and kills the gateway (§4), along with
every other attempt in flight on that placement. Reply length is guest-steerable, so this is a guest-triggerable kill of
a shared placement. AC §10 forbids that for the worker ("a frame's ceiling is at least the sum of its fields' value
budgets"), and IG has no equivalent.

*Fix (unverified):* in §3, give each kind a ceiling (a number may read "measured at part 6"), and state that `reply`'s
ceiling is at least the text budget plus the other fields' budgets, so an in-budget reply never meets it.

### W-7. NIT: the gateway's argv and fd handoff are unstated, and O259 cites a record not in the tree (introduced)

*Location:* `inference_gateway.md::§2` ("Launch"); `decisions/inference_gateway/O259-…md`.

"Like a worker" used to imply AC §2's argv (`-m …, --fd <n>`, `pass_fds`, `close_fds`, stdin `DEVNULL`). The new text
gives `Popen` and `socketpair` but not how the gateway learns its socket. O259 says the worker's launch arguments "stay
`agent_channel.md`'s" and cites "part 2's `--limits`, O254". No O254 record exists in this tree (the index skips from O252
to O256), and `--limits` appears nowhere in `docs/design`. §2's log rule covers stdout and stderr, so only the fd is
missing. *Failure:* small, since a builder will copy AC §2. But the gateway entry is a gate (its fd argument is input),
and its rows are unstated. *Fix (unverified):* "`-I -m engine.adapters.inference --fd <n>`, `pass_fds`, `close_fds`,
stdin `DEVNULL`", and drop or qualify the O254 citation until that record merges.

### W-8. NIT: the gateway vocabularies are not registered contracts, and `attempt_id` and the `pymaxim` version have no wire form or check (pre-existing)

*Location:* `inference_gateway.md::§3`; `docs/design/contracts.md`.

`codec.kinds` and `codec.errors` are registered for the worker. The gateway's kinds and `error` codes are not, although
O239 calls the codes "a closed vocabulary it extends". `attempt_id` is "(gateway generation, sequence)" with no JSON form
(AC §4 encodes dataclasses as objects, and says nothing of tuples). `ready`'s pymaxim version has no stated host check,
where AC §8 makes a worker's mismatch a `build` failure. *Failure:* the host serialises `attempt_id` as an object and the
gateway as an array; a fixture catches it, so NIT. *Fix (unverified):* add contract markers for `gateway.kinds` and
`gateway.errors`, and "`attempt_id` is `[generation, seq]`, integers below 2⁵³".

## Counts

BLOCKER 0, SHOULD-FIX 6 (W-1 to W-6), NIT 2 (W-7, W-8). By origin: W-1, W-4, W-5 and W-7 were introduced by the diff;
W-2 and W-3 are partly introduced (the explicit narrowing removes AC §5's and §10's rules) and partly pre-existing; W-6
and W-8 are pre-existing.

| Id | Severity | Location | Status |
|---|---|---|---|
| W-1 | SHOULD-FIX | `inference_gateway.md::§3` (codec_version) | open |
| W-2 | SHOULD-FIX | `inference_gateway.md::§3` (binding rules, protocol errors) | open |
| W-3 | SHOULD-FIX | `inference_gateway.md::§3`, `::§4` (EOF, crash after `ready`, `shutdown`) | open |
| W-4 | SHOULD-FIX | `inference_gateway.md::§3`, `::§4`, `::§7` (`endpoint_refused` and DNS) | open |
| W-5 | SHOULD-FIX | `inference_gateway.md::§3` vs `::§7` (proxy rule scope) | open |
| W-6 | SHOULD-FIX | `inference_gateway.md::§3`, `::§5` (frame ceilings, reply budget) | open |
| W-7 | NIT | `inference_gateway.md::§2`; O259 (argv, fd, O254) | open |
| W-8 | NIT | `inference_gateway.md::§3`; `contracts.md` (vocabularies, `attempt_id` form) | open |
