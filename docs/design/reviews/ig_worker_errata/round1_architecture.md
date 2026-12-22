# Round 1: Architecture

Reader: Architecture lens, on the export of 25101021b332 against `round1.diff`. I read `CLAUDE.md`,
`docs/code_review.md`, the scope note, the diff, `inference_gateway.md` (IG) in full, `agent_channel.md` §2, §4 and §5,
`boundaries.md` §5.3's rows, §6.3 and §7.1/§8.1, `npcs_and_sem.md` §6.3 and the `player_text` bullet of §6.6, O231, O232,
O259, and AD-S7 / Exec S1 with their status rows. I grepped the export's `docs/` for other statements of the gateway's
launch, codec, pairing, `endpoint_refused` and the owner_lan address rule. `wc -w` on the branch's IG gives 2479, as
the scope note says.

## What holds

- **AD-S7 and Exec S1 are carried.** IG §2 no longer says "like a worker … `spawn`, `-I`" next to a section that says
  "never `-I`"; IG §3 now takes §4's framing and encodings without `actor_id` and names its own binding rules in place
  of §5's pairing, which is the fix AD-S7 proposed.
- **`-I` for the gateway is consistent with the tree.** `boundaries.md` §6.3 gives a `PYTHONHASHSEED` to workers only
  ("the workers' `PYTHONHASHSEED` … the one seed in an environment"), IG §2's environment allowlist names none, and
  `-I` implies `-s` and `-P`, so the gateway keeps what the worker's `-s -P` buys.
- **No second statement of the gateway's launch or channel elsewhere.** The only other hits are historical review
  records (`reviews/inference_placement/performance.md` "a `spawn` with `-I`", O13's record) and IP §3's ownership
  list, which points to IG. `boundaries.md` §5.3 and §8.1 and `npcs_and_sem.md` §6.3 link to IG rather than restate.
- **The cuts in §1, §4 and §6 drop restatements or reasons, not rules.** §1's "It holds no `maxim` import" restates the
  table's Imports column ("`engine.checks` only"); §4's "a loaded machine starts slowly" is the reason; §6's "which
  nothing removes today" restates the OPEN bullet ("no region can be removed today"). §7's cut removes a restatement
  of the `player_text` gate that was also drifting from its owner (`boundaries.md` §5.3's row names format *and*
  default-ignorable characters, IG said "controls and format characters"), so the cut is an improvement.
- **O259 is honest that one contract was added** (the private-address refusal's code) and says where.

## Findings

### A-1 (SHOULD-FIX) `inference_gateway.md::§3` "The gateway checks `open` against its class's rules in §7"

The old bullet named the two checks the gateway runs at `open` ("against what it can see"). The new one points at all
of §7, and §7 holds more than `open` checks: the third_party provider ("can't attest it"), the out-of-sight local
forwarder, the Tailscale VM that passes "by design", and **"A detected proxy"**, which says the gateway *reports* the
proxy in `ready` and the lane treats it as `third_party`, "With guests, it is refused". With the new wording, a
mismatch against any §7 rule is `error(endpoint_refused)`, and §4 makes that "down for the session at once".

*Failure scenario:* the part 6/7 builder reads §3 as written, treats a detected proxy on a `loopback` or `owner_lan`
placement as a class mismatch, and sends `error(endpoint_refused)` instead of `ready` with the proxy report. The
placement goes down for the session, so the single-player path §7 grants ("needs a `third_party` opt-in with a
price") is unreachable, and the lane's re-read of the proxy state never happens. The gateway also can't know whether
guests are present, so it can't apply "with guests, it is refused" itself; the rule belongs to the lane.

A second, smaller consequence of the same sentence: for `https://` owner_lan, §7 says "the gateway can only look the
address up first". Tying the private-address refusal to `open` fixes *when* it is checked (once, at start) and makes a
transient public DNS answer a session-long `down`. That may be the intended contract, but O259 records only the code,
not the timing or that it now means down-for-session.

*Fix (unverified wording; checked only that §7's bullets are as quoted):* name the checks the gateway runs at `open`
by pointing at them, not at the whole section, e.g. "against §7's address and cleartext rules for its class (loopback
literal; owner_lan range and `cleartext`); a detected proxy is reported in `ready`, never refused". That is a few
words over the current line; §1's or §8's prose can pay for it. Record the timing and the down-for-session consequence
in O259 (or ask the owner, since it is an author record adding a refusal to a design O240 accepted).

### A-2 (SHOULD-FIX) `inference_gateway.md::§2` "Launch (O259)"

"Like a worker" imported, besides the bad flags, the descriptor discipline that `agent_channel.md` §2 states for a
`Popen` over a socket pair: pass only the channel fd (`pass_fds`, `close_fds=True`), "The host closes its copy of the
child end at once and reaps with `wait()`". The new paragraph takes `Popen` and the socket pair but neither states
these nor links to them; O259 says only the worker's launch *arguments* stay `agent_channel.md`'s. IG's own rules
depend on them: an attempt "is finished … by its gateway's death" (§3), and "After a kill. The old channel is closed
before its attempts are declared" (§4). Death is seen as EOF on the host's end only if the host has closed its copy of
the child end.

*Failure scenario:* the gateway builder writes `Popen(..., pass_fds=(n,))` from IG alone and keeps the host's copy of
the child socket open. A gateway that crashes with attempts in flight never produces EOF; its attempts hold their
slots until `ping_ceiling_s` kills an already-dead process, and a crash with nothing in flight (no pings are
required then, §4) is never noticed until the next `dispatch` blocks on a full outbox. Unreaped children also
accumulate as zombies across restarts with backoff.

*Fix (unverified):* one clause in §2: "its descriptors and reaping as a worker's (`agent_channel.md` §2)", or state the
three rules in IG. Either way, decide which document owns them for the gateway; today neither does. If the owner
judges this mechanism rather than contract, defer it to part 6/7's checklist as a test to write ("a gateway killed
with `SIGKILL` and no attempts in flight is seen dead within N"), with that build step as the trigger.

### A-3 (SHOULD-FIX) `decisions/inference_gateway/O259-…::body` "The worker's launch arguments (part 2's `--limits`, O254) stay `agent_channel.md`'s"

In this tree no decision O254 exists (grep over the export finds O254 only in O259 and its index row), and
`--limits` appears nowhere in `agent_channel.md`, whose §2 names only `--fd <n>`. The record cites an undefined
decision and a launch argument the cited owner does not state. Decision citations are not linted (`lint_ids.py`
checks lesson citations), so nothing will catch it. O254 is probably another branch's in-flight id; if that branch
renumbers on merge (CLAUDE.md, "A record id names one record"), this citation will silently point at the wrong record
or none.

*Failure scenario:* a reader checking O259's claim looks for `--limits` in `agent_channel.md` §2 and does not find it,
or a later O254 on another subject is read as the source. Records are never edited after the fact except by a new
record, so the dangling citation is permanent once merged.

*Fix (verified by grep that neither exists in the export):* drop the parenthesis, or cite only what is in the tree
("the worker's launch arguments, `agent_channel.md` §2, stay there"). If part 2's ruling must be named, cite its
branch and leave the id to its merge.

### A-4 (NIT) `decisions/inference_gateway/O259-…::body` "§3 said 'the worker codec's rules apply'"

On main, IG §3 read "The worker codec's rules apply (`agent_channel.md` §4)": the link already cited §4 alone, after part
0's fold (`delta1_executor.md`'s status row: "§3 (line 73) cites `agent_channel.md` §4 alone (pairing half fixed)").
O259 says the link imported §5's pairing and that "a codec built from that link would kill it on the first concurrent
dispatch or any cancel". That was true of the fold's intermediate text (§4–§5), not of main. What main still
imported was `actor_id`, plus the ambiguity of "the worker codec's rules". The record overstates what this errata
fixes. *Fix (unverified):* "§3 said 'the worker codec's rules apply (§4)': that imports `actor_id`, and the phrase
left §5's pairing open to being read in."

### A-5 (NIT) `inference_gateway.md::§3` "with the gateway codec's own `codec_version` and no `actor_id`"

Two small contract gaps in the new sentence. (a) `agent_channel.md` §4's encodings, which IG now takes, include the
thought id `[tick, actor_id, n]` and the request id `[thought_id, cycle]`; "no `actor_id`" is meant as no frame-level
field, but a builder can read it as stripping `actor_id` everywhere, and the request a `dispatch` carries may hold a
request id. (b) The gateway codec's `codec_version` has no stated value or owner of its bumps, while every format is
versioned and readers refuse unknown versions. *Failure scenario:* the codec module reuses the worker codec's
version constant, so a worker codec bump silently becomes a gateway wire bump (or the reverse). *Fix (unverified):*
"no frame-level `actor_id`", and "`codec_version` 1, its own".

### A-6 (NIT) `inference_gateway.md::§3` "The worker's pairing (§5 there) doesn't apply"

`agent_channel.md` §5 holds more than pairing: "a kind sent the wrong way is a protocol violation" and the EOF rule
(end found "after every whole frame already received is read"). The sentence excludes §5 wholesale by calling it "the
pairing", and IG's protocol-error list has no wrong-direction rule or a rule on a second `ready`, nor says whether a
`reply` already received before EOF finishes its attempt or the death does. These were absent on main too (the link
cited §4 only), so this is not a cut, but the new sentence is the place a reader decides what is imported. Flagged
for Wire integrity and Concurrency, whose rules these are.

### A-7 (NIT) `inference_gateway.md::§5` (the O231 sentence) and `decisions/inference_gateway/O231-…`

The cut sentence was IG's only statement that the gateway never *builds* a router, and it cited "(§2)", which never
said so; O231's record cites "the gateway builds no router (IG §2)" for the same premise. The rule survives elsewhere
(`boundaries.md` §7.1 "never its router"; IG §1 "never `LLMRouter`'s methods"), so nothing is lost, but O231's
citation now points at an IG section that does not hold its premise. Not this diff's defect; noting it because the
cut removed the last IG text near it. *Fix (unverified):* none in IG; a future correction to O231 may cite `boundaries.md`
§7.1 and IG §1.

## Counts

BLOCKER: none found. SHOULD-FIX: 3. NIT: 4.

| id | severity | location | status |
|---|---|---|---|
| A-1 | SHOULD-FIX | `inference_gateway.md::§3` (`open` check against all of §7) | open |
| A-2 | SHOULD-FIX | `inference_gateway.md::§2` (Launch: descriptor and reaping rules dropped with "like a worker") | open |
| A-3 | SHOULD-FIX | `decisions/inference_gateway/O259-…::body` (cites undefined O254 and an absent `--limits`) | open |
| A-4 | NIT | `decisions/inference_gateway/O259-…::body` (overstates main's §3 link) | open |
| A-5 | NIT | `inference_gateway.md::§3` (`actor_id` scope, `codec_version` value) | open |
| A-6 | NIT | `inference_gateway.md::§3` (§5 excluded wholesale) | open |
| A-7 | NIT | `inference_gateway.md::§5`, `O231-…` (router premise cited to IG §2) | open |
