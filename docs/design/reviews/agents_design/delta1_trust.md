# Agent line part 0, delta 1: Trust boundary lens (2026-12-19)

**Read:** `docs/code_review.md`; my `round1_trust.md`; `fold.md` and the README's "Round 1" and "Open owner
questions"; `git diff 463191d0 c727f2c1 -- docs/` (stat, then `npcs_and_sem.md`, `boundaries.md`, `known_gaps/`,
`decisions/npcs_and_sem/`); `agent_channel.md` whole (1,823 words); `npcs_and_sem.md` §4.7, §5.2, §6.6;
`boundaries.md` §3, §5.2, §5.3, §6.1–§6.3; `inference_placement.md` §2.1; `inference_gateway.md` §9; O241–O243.
**Ran:** `.venv/bin/python scripts/lint_standards.py --base origin/main` (PASS, 0 findings); `wc -w`; on this Mac
(macOS 26.5, `python3 -I`) `LANG=C.UTF-8 TZ=UTC0` gives locale `C.UTF-8`, tzname `('UTC', 'UTC')`, so §3's allowlist
values exist on macOS; Maxim `origin/main` at `466290dab`, read with `git show` only: `utils/logging.py:304-380`
attaches file handlers only when `MAXIM_LOG_FILE` or a path is configured, which §3's allowlist withholds.

**Counts.** Round-1 findings: of 13, 11 fixed, 2 open (TR-S3, narrowed; TR-N6). New: 0 BLOCKER, 3 SHOULD-FIX, 5 NIT.
All three new SHOULD-FIXes are **contract**; the NITs are mostly mechanism and go to the build parts named.

## Round-1 statuses (read from the tree, O25)

| Id | Status | Evidence |
|---|---|---|
| TR-B1 | fixed | `agent_channel.md` §10 states the rule my finding asked for ("an outcome a guest can reach through content or length is a value refusal and the agent lives") and closes each path: (1) `thought_output` has no speech field, speech is the host-delivered text (§6, §10, `npcs_and_sem.md` §6.6); (2) a write over its budget or past the home's cap is refused and counted, and `npcs_and_sem.md` §4.7 now says the same, so one consequence per cap for writes; (3) stderr goes to a 64 KiB host ring, never disk (§2); (4) a model door returns its refusal value, never raising (§10, `npcs_and_sem.md` §6.6 "more doors"). Residual cases in text the fold added are D-S1 and D-S2 below. |
| TR-B2 | fixed | `npcs_and_sem.md` §5.2: every class enters as `UNKNOWN`, narration included, with the reason (`SIM` is a human approver; narration renders guest names, NPC words, mod text); no speaker is `OPERATOR`. `agent_channel.md` §7: `speaker_class` and `addressed` are stamped by the host, so the carrier now exists in `step.heard` (§6). Ruled by the owner (O241 (1)). |
| TR-S1 | fixed | `known_gaps/real-npcs-run-on-macos-and-linux-only.md` retitled and corrected with the measurement; `agent_channel.md` §3 sets `RLIMIT_AS` "where the OS allows it"; §12 and O242: no platform has the sandbox, guest sessions with real NPCs refused everywhere; the runtime refusal is held in `roadmap.md:442`. Accepting a macOS worker with no memory cap is owner question 5. |
| TR-S2 | fixed | `agent_channel.md` §9: ≤128 bytes, ASCII digits, no sign or leading zero, below 2⁵³, rising within the life; `agent_id` must be the `npc_key`, and G17's pids wait on OD-A7. One consequence: the channel checks before logging (protocol), and `boundaries.md` §6.2 makes `not_a_pid` a refusal of a log line failing the grammar on read. |
| TR-S3 | **open, narrowed** | Fixed: the §5.2 registry rule is rewritten (nothing from Maxim reaches the host in process; a row per codec kind, both directions); the channel row names `simcore.host.agent_channel`; `codec.errors` is a registered vocabulary mapped to reasons (§8); `hello` and `checks` are declared self-attested (§7, §5.3 row). **Still open:** `pending.request`. §6 says only that it is `inference_placement.md` §2.1's canonical request, and §10's host-side checks list intents, guest text and memory writes, not requests. Nothing states that the host checks the function is one the thought kind may call, recounts the prompt against the envelope (the counters are pure and need no model, §2.1, so it can), or holds the request's text to anything. *Scenario:* §12 says the worker can read what the user can; a worker compromised through a Maxim bug puts a file's bytes into a request whose function has a remote placement, and the host forwards it. With the offline latch on, this is the worker's one outward path. Severity stays SHOULD-FIX, contract (the host's checks on a kind's field). |
| TR-S4 | fixed | `npcs_and_sem.md` §6.6: the lower bound now counts every source heard since the last consolidation (covers carried context); `load.purges` replays logged purges on load; stderr is off the home and the ring is cleared by a purge; `ack.purged` stated as self-reported, the exit test proving the double only. One new hole in the replay rule is D-S3. |
| TR-S5 | fixed | `npcs_and_sem.md` §6.6: the reader re-checks C0/C1, bidi controls, lone surrogates and the cap; NFC and assignment judge live input only. |
| TR-N1 | fixed | `boundaries.md` §5.3 row names `simcore.core.text.player_text`. |
| TR-N2 | fixed | `agent_channel.md` §3: hard limits, soft equal to hard. |
| TR-N3 | fixed | §3: the latch engages before the first frame is processed. |
| TR-N4 | fixed | §3: `TZ=UTC0`, `LANG=C.UTF-8` (both exist on macOS, measured above). |
| TR-N5 | fixed | §7 and the §5.3 row. |
| TR-N6 | **open** | `fold.md` "Ledger corrections" describes the correction, but the README ledger row is unchanged: `README.md:60` still maps ATR-S2 to "refusing sentinels". See D-N1. |

**Updates to my round-1 ATR statuses** (`reviews/npcs_v3_1/architecture_trust.md`): ATR-S3 now fixed (TR-B1);
ATR-S6 fixed (TR-S4); ATR-S7 fixed (the §5.2 rule rewritten, TR-S3's residual is a different field); ATR-S10 fixed
(caps and their one consequence stated; macOS's missing memory cap declared as a Known gap).

## New findings

### D-S1. SHOULD-FIX (contract): the protocol list still holds two clauses a guest can reach through counts

**Where:** `agent_channel.md` §10, "Protocol violations": "a frame over its kind's ceiling (each above every value
budget)" and "a reply contradicting the host header"; `npcs_and_sem.md` §6.6 ("a reply that contradicts it is a
protocol violation"; the header holds "the PFC cycle index and `max_cycles`"); §4.7 ("Exceeding a thought's cap ends
it as `thought_failed(reason=budget)`").

The new rule says a guest-steerable outcome is never fatal, but two clauses of the protocol list overlap §4.7's caps on
quantities the model decides:

1. **Cycles.** How many PFC cycles a thought takes depends on model output, which a guest steers. The worker isn't told
   `max_cycles` (no field in `load` or `resume`), so when Maxim asks for one more, the worker sends a `pending` whose
   `cycle` is past the header's `max_cycles`. §4.7 says that is a budget end; §10 says a reply contradicting the
   header is protocol. *Scenario:* a guest's line makes the planner loop; the part 3 codec author reads §10, kills the
   NPC as `protocol`, and a guest can repeat it at will.
2. **Frame ceilings against summed budgets.** "Each above every value budget" reads as each ceiling above any one
   budget. A `step_output` or `thought_output` carries many writes and intents, each within its own budget; their sum
   can pass a ceiling set just above the largest single budget. The frame is refused before decode, so the per-write
   refusal never gets to run. *Scenario:* a long conversation makes one thought produce its full allowance of writes
   at full size; the frame crosses its ceiling and the NPC dies as `protocol`.

The contract that would close it (unverified): a cap the model can reach is checked as a value and ends the thought or
refuses the item, never as a header contradiction; and each kind's ceiling is above the largest frame a conformant
worker can send, the sum of the budgets it carries, or the worker drops items to budget before encoding.

### D-S2. SHOULD-FIX (contract): a continuation body over its cap has no stated consequence, and the nearest rule lets a guest block every save

**Where:** `npcs_and_sem.md` §4.7 ("continuation-body and agent-home bytes, checked before the host stores them and at
save"); §6.6 (the body holds the transcript, returned as `ack.bodies` at a save); `agent_channel.md` §6 `save` ("a save
any worker fails is refused whole").

§10's list of value refusals covers intents, speech chunks, writes and model doors, not a body. The body holds the
transcript, which grows with what a guest says. So when `ack.bodies` comes back over the body cap at a save, the text
gives three readings: the `ack` frame passes its ceiling (protocol, the agent dies); the worker "fails" the save, which
refuses the save whole for everyone; or the host refuses the body alone. *Scenario:* a guest keeps one NPC in a long
conversation. Every later save in the session is refused, the host's included, and the guest has disabled saving,
which is the same harm TR-B1 named, moved from the NPC to the world. The consequence for an oversize body (for
example, the thought ends as `budget` and its body is dropped before the save) is the author's to choose; it is
contract, because the save format (part 11) and the codec (part 3) both depend on it.

### D-S3. SHOULD-FIX (contract): `load.purges` has no source for a save loaded outside the lineage that logged the purge

**Where:** `npcs_and_sem.md` §6.6, "Memory provenance" ("a load replays the logged purges later than its snapshot
(`load.purges`), so a restart or an old save can't restore them"); `agent_channel.md` §6 `load.purges` ("logged after
the snapshot"); `boundaries.md` §6.1 (redaction records live in the log).

A purge is recorded in the log of the lineage running when it happens. A save written before that purge carries its
own log only up to the save. Loading it opens a new segment from the save; nothing in the design names where the host
finds purges logged on the other branch, after the save was taken. The fold removed round 1's "the host purges saves",
so the only remaining route back for a guest's words is the one the sentence claims to close. *Scenario:* a guest's
injected line is purged at tick 5,000 after the owner notices it. The owner loads the autosave from tick 4,000. The
save's log holds no purge, `load.purges` is empty, and the injected memory is back in the NPC. The contract needs one
owner for a purge list that outlives a lineage (per install, or written into every save on disk), or the sentence
must say old saves are not covered and the gap recorded. Unverified.

### D-N1. NIT (document): the README ledger contradicts the fold in two rows

`reviews/agents_design/README.md:60` still maps ATR-S2 to "refusing sentinels" (TR-N6), and `:68` still says an
ATR-S10 breach "is `protocol`", which is now the opposite of `agent_channel.md` §10 and `npcs_and_sem.md` §4.7. The
README says reviewers' statuses stand where they differ, but a reader of the ledger alone gets the old rule.

### D-N2. NIT (mechanism, part 2): `RLIMIT_FSIZE` still kills by default

`agent_channel.md` §3 sets a hard `RLIMIT_FSIZE` "above the home budget". A write past it raises `SIGXFSZ`, whose
default action ends the process, so a breach ends as `crashed`. Writes through `settle` are bounded by the home cap,
but `consolidate` runs Maxim's own consolidation, which writes the stores inside the worker and isn't named as
passing the write gate. The worker should ignore `SIGXFSZ` so that a breach is an `EFBIG` error it can report.
Part 2's worker tests, with a planted oversized write.

### D-N3. NIT (mechanism, part 2): a stderr pipe that isn't drained turns into `hung`

§2 uses `stderr=PIPE` with a pump draining it into the ring. If the pump drains only between parks, a worker logging
more than the pipe buffer (about 64 KiB) blocks on `write(2)`, misses its ceiling and ends as `hung`. Maxim logs
warnings that quote content, so the volume is partly guest-steerable. The drain has to run concurrently with the
park's wait. Part 2, with a test that has the double write 1 MiB to stderr in one step and checks the agent lives.

### D-N4. NIT (mechanism, parts 2 and 3): §14's tests don't cover the never-fatal rule

`agent_channel.md` §14 lists fatal cases (pickle frame, wrong actor, unsolicited frame, EOF) but none of §10's
value-refusal cases: a write over budget refused with the agent alive, a full home refusing writes until
consolidation, a model door returning its refusal value, a refused speech chunk ending as `truncated`. Each should be
a test that fails if the case is reclassified as protocol (proven by planting that reclassification). Parts 2 and 3
checklists.

### D-N5. NIT (contract, small): `frame_order` blames the worker for the host's error, and the worker picks the reason

`agent_channel.md` §8: `frame_order` is the worker refusing a `step` whose `BoundFrame` tick doesn't rise or whose
`npc_key` isn't its own, which is a fault in the host's frame. It ends the agent as `protocol`, the reason that means
a broken worker, so a host bug shows up in the log as a worker fault. More generally, `error.code` is chosen by the
untrusted worker, so `build` against `protocol` is worker-attested. That is acceptable, since the outcome is the same
(killed, tier 3), but §8 should say so, as §7 does for `checks`. Also not stated: any bound on restarts. A snapshot
that crashes Maxim on load restarts every tick. The log stays bounded at one `agent_failed` per actor per tick
(`boundaries.md` §6.2), but each tick pays for a spawn. This is mechanism, for part 2.

## Contract BLOCKERs

None new. TR-B1 and TR-B2 are fixed in the tree. The three SHOULD-FIXes are contract and, under the stop rule, must
fold or be overruled by the owner. D-S1 and D-S2 are the residue of TR-B1's invariant, in clauses the fold added or
left beside the new rule.

## Status check (2026-12-20)

Read from the tree at HEAD `0b78789c` (`git diff c727f2c1 0b78789c -- docs/`), statuses only (owner, 2026-12-20).

| Finding | Status | Evidence |
|---|---|---|
| TR-S3 | open | `agent_channel.md` §10 now refuses a `pending` off its kind's functions or over its envelope, but no section owns which functions a thought kind may call (`inference_placement.md` §2.1 keys envelopes by function only; "thought kind" appears nowhere else), so the check has no table; and the fold ends it `abandoned`, where `npcs_and_sem.md` §4.7 ends a cap breach as logged `thought_failed(reason=budget)`. Both introduced in the text that fixed it. |
| TR-N6 | fixed | `README.md:60`: ATR-S2 now maps to `agent_channel.md` §10's refusal value. |
| D-S1 | open | Part 2 fixed (§10: a ceiling is at least the sum of its fields' budgets). Part 1 not: §10 and `npcs_and_sem.md` §6.6 still make a header contradiction (`max_cycles`) protocol, beside §10's new cycle-cap value refusal, with no precedence; the new clause says `abandoned`, against §4.7. |
| D-S2 | open | `agent_channel.md` §6 `ack`: an over-cap body is left out and a guest never blocks a save, which closes the scenario; but it ends the thought `abandoned`, while §4.7 lists continuation-body bytes as a cap whose breach is logged `thought_failed(reason=budget)`. Two outcomes for one event, in the fold's text; a one-word fix. |
| D-S3 | fixed | `agent_channel.md` §7: O26's reach (its record lists saves) includes every stored save, so an older save outside the lineage is purged. `npcs_and_sem.md` §6.6 (line 796) still credits `load.purges` alone for old saves: now redundant, not contradictory. |
| D-N1 | fixed | `README.md:60` and `:68` (ATR-S10 breach is now a value refusal, §10). |
| D-N2 | deferred | Mechanism; trigger part 2's worker tests (planted oversized write, `SIGXFSZ` ignored). Not yet carried in `checklists.md`; the trigger lives in this report. |
| D-N3 | deferred | Mechanism; trigger part 2 (concurrent stderr drain, 1 MiB test). Not in `checklists.md` yet. |
| D-N4 | deferred | Mechanism; trigger parts 2 and 3 checklists (§14 still lists only fatal cases). Not in `checklists.md` yet. |
| D-N5 | open | Author left it with no reason (`delta1_fold.md` NITs); §8 unchanged on `error.code` being worker-attested and on `frame_order` naming a host fault as `protocol`; §11 states no restart bound. |

Counts: 10 rows; 3 fixed, 3 deferred, 0 rejected, 4 open (TR-S3, D-S1, D-S2 contract SHOULD-FIX; D-N5 NIT).

## Status check 2 (2026-12-21)

Read from the tree at HEAD `b36db7c4` (`git show b36db7c4 -- docs/`), statuses only (owner, 2026-12-20).

| Finding | Status | Evidence |
|---|---|---|
| TR-S3 | fixed | `agent_channel.md` §10: a `pending` over its function's envelope (`inference_placement.md` §2.1, which owns envelopes per function) ends as `npcs_and_sem.md` §4.7's budget failure, matching §4.7; the ownerless kind-to-function clause is cut. Request text stays unchecked, but §12 declares the worker reads what the user can and refuses guest sessions with real NPCs until a sandbox. |
| D-S1 | fixed | `agent_channel.md` §10: the header-contradiction clause now excepts "the caps above, which are refusals", and `npcs_and_sem.md` §6.6 says the same; a cycle past the cap is §4.7's budget failure. |
| D-S2 | fixed | `agent_channel.md` §6 `ack`: an over-cap body ends its thought as §4.7's budget failure and is left out; one outcome, and no guest blocks a save. |
| D-N2 | deferred | Mechanism; trigger part 2. Now carried in `docs/plans/checklists.md` ("Deferred to the parts by part 0's status check"). |
| D-N3 | deferred | Mechanism; trigger part 2. Carried in `checklists.md`, same list. |
| D-N4 | deferred | Mechanism; trigger parts 2 and 3. Carried in `checklists.md`, same list. |
| D-N5 | open | `agent_channel.md` §8: `frame_order` now "names the host's own defect, so the host stops loudly", and the same paragraph says "a code is the worker's word alone". Read together, a worker that sends `error(frame_order)` stops the whole host, a larger harm than the misattribution the NIT named; introduced in the text that fixed it. The host can check its own frame's tick and `npc_key` instead of trusting the code. The restart cap (§11) and the worker-attested code are fixed. |

Counts: 7 rows; 3 fixed, 3 deferred, 0 rejected, 1 open (D-N5, NIT, with a defect the fold introduced).

## Status check 3 (2026-12-21)

Read on HEAD `71f1aede` alone (`git show 71f1aede -- docs/`), statuses only (owner, 2026-12-20).

| Finding | Status | Evidence |
|---|---|---|
| D-N5 | fixed | `agent_channel.md` §8: the host checks its own `BoundFrame` (rising tick, the channel's `npc_key`) before sending and stops only on that check; a worker's `frame_order` ends that agent as `protocol`. No worker message stops the host; `checklists.md` (part 3) carries the test. |

Counts: 1 row; 1 fixed, 0 deferred, 0 rejected, 0 open.
