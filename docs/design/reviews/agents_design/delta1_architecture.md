# Agent line part 0, delta 1: Architecture lens (2026-12-19)

**Read:** `docs/code_review.md`; my round-1 report; `fold.md` and the README's "Round 1" and "Open owner questions";
`git diff 463191d0 c727f2c1 -- docs/` (stat, then every design, roadmap and checklist hunk); `agent_channel.md`
whole; the sections elsewhere that use a contract the diff changed (`boundaries.md` §3, §5.2, §5.3, §6.1–§6.3, §7.1,
§8.1; `sem_stimuli.md` §4.1–§4.5, §6.2; `inference_gateway.md` §2, §3; `npc_inspector.md`; `world_model.md` §10;
roadmap OD-A18 and Phase 4); O241–O243. **Ran:** `scripts/lint_standards.py --base origin/main` printed
`PASS (0 finding(s))`. Word counts against `origin/main` (`982cc04e`; no design changed there since `eff62f1a`
except a decisions record): `sim_core.md` 3,755 → 3,755; `boundaries.md` 10,643 → 10,621; `npcs_and_sem.md`
15,803 → 14,891; `sem_stimuli.md` 5,885 → 5,841; `npc_inspector.md` 4,326 → 4,282; `world_model.md` 3,663 → 3,662;
`agent_channel.md` new at 1,823 (limit 6,000). Every existing design held or shrank. Fixes proposed below are
**unverified**.

**Counts:** round 1's 16 findings: 12 fixed, 1 deferred, 3 open (all NITs, or residues filed below). Two ledger rows
I left open (ATR-S7, ATR-S10) are now fixed. New: **1 BLOCKER, 9 SHOULD-FIX, 6 NIT**. Every new BLOCKER and
SHOULD-FIX is about a **contract**. The NITs are contract hygiene. None is a mechanism finding.

## Status of round-1 findings (read from the tree)

| Id | Status | Evidence |
|---|---|---|
| A-B1 | fixed | `join.lanes` in `boundaries.md` §6.2; standing lanes in §6.3 and `sim_core.md` §14 |
| A-B2 | fixed | `step.heard`, `load.bodies`, `ack.bodies`, `codec.errors` (`agent_channel.md` §6–§8). New gap: AD-B1 |
| A-B3 | fixed | `boundaries.md` §3 names both host modules, layer 8; §5.2, §5.3 name the decoder. Residue: AD-S1 |
| A-S1 | fixed | `npcs_and_sem.md` §4.7 and `agent_channel.md` §10 agree. Residues: AD-S4, AD-N5 |
| A-S2 | fixed | No `model_door_refused` in any design. Sentinels count by door in `checks` (`npcs_and_sem.md` §6.6, `agent_channel.md` §7) |
| A-S3 | fixed | `agent_channel.md` §7's intent; `seq` from the host's counter (`boundaries.md` §6.2) |
| A-S4 | fixed | `sem_stimuli.md` §4.2: the frame's receipts are "a percept, never credit". §6.2: credit comes "from `settle`'s copy alone" |
| A-S5 | fixed | `npcs_and_sem.md` §6.4 is scoped ("a receipt of an intent sent with a pid carries it"). The roadmap's restatement still carries the old clause: AD-S8 |
| A-S6 | fixed | `roadmap.md:461` points at `boundaries.md` §6.3; O43, O45 reach it through O243 |
| A-S7 | fixed | `sim_core.md` is 3,755 words, equal to `main` |
| A-N1 | open | `boundaries.md` §3 mixes `engine.*` and `simcore.*` names; §7.1, §8.1 unchanged |
| A-N2 | fixed | `boundaries.md` §8.1 says "the gate pins 2.17" |
| A-N3 | fixed | `sem_stimuli.md` §11.2: "Q7 is answered: the session opens in build, before `hello`" |
| A-N4 | fixed | `sim_core.md` §14 says "the agent fields' version", with no number |
| A-N5 | deferred (reviewer) | Line citations in `audit.md` §3. The fragility predates this branch, and the file is outside the brief. Trigger: the parts 8–11 briefs, which edit `audit.md` |
| A-N6 | open, in part | Title and link fixed; `checklists.md:258`'s D-BF5 trigger still names this part |
| ATR-S7 | fixed | `boundaries.md` §5.2: "Nothing from Maxim reaches the host in process", plus the decoder's row per kind |
| ATR-S10 | fixed | The contradiction is gone (A-S1). Residue: AD-S4 |

## New findings

### BLOCKER

**AD-B1. A worker can't fill a write's provenance from anything the codec sends it** (`agent_channel.md` §7 "An
arrival", "A write"; `npcs_and_sem.md` §6.6 "Memory provenance"). *Contract.*
A write carries `provenance` `[[actor_id, source_session, index]]`, and the host refuses a claim below its lower bound
as a protocol violation. Nothing that reaches the worker carries `source_session` or the host's `index`. The arrival
is `{tick, offset_us, speaker_class, speaker, text, addressed}`, and `speaker` has no stated type. `load` sends the
NPC's own `session_id` and `run_seed`, but not `root_id`, so the worker can't derive a speaker's session (`boundaries.md`
§6.3) either. *Failure:* part 3 freezes the arrival with `speaker` as an `actor_id`, with goldens. In Phase 4 the
first remembered line has to claim provenance. Either the worker can't build the triple (and every claim falls below
the bound, which is `agent_failed(protocol)` for every NPC that hears a guest), or the arrival gains fields and
`codec_version` bumps after the freeze. That is A-B2's failure on a field this fold added, and it breaks part 0's
exit (every format's whole field set). *Fix (unverified):* make `speaker` the `[actor_id, source_session, index]`
triple, or add the two fields to the arrival.

### SHOULD-FIX

**AD-S1. The worker entry's input primitives sit outside every gate, and "the worker module" that may import `maxim`
is unnamed** (`boundaries.md` §3, §5.2 "Input primitives are allowlisted by module", §8.1 "As built"; `agent_channel.md`
§1, §2). *Contract.*
`simcore.host.agent_worker` reads `sys.argv` (`--fd`), receives on the socket and decodes JSON frames. §5.2 allows
each of those "only" in gate modules, and §1 registers only `agent_channel` as a gate. §8.1 and `sem_stimuli.md`
§7.3 still say "the worker module joins `allowed_importers`" without naming it, and §3 leaves open whether that is
`agent_worker` (layer 8, importing `maxim` directly) or a module of `adapters.agents` (the sealed step path).
*Failure:* part 2 writes the entry, and the forbidden contract on `json` and the AST lint go red. Part 2 then picks
alone between registering a gate, sharing `agent_channel`'s decoder, or widening an exemption. That is A-B3's
scenario on the worker side. *Fix (unverified):* say that the worker decodes through `agent_channel`'s codec (or
register `agent_worker` as a gate with its row), and name the module that joins `allowed_importers`.

**AD-S2. `root_id` is "minted from the OS's random source at construction", and the core can't do that**
(`boundaries.md` §6.3 "The agent fields"; `sim_core.md` §1; `boundaries.md` §3's banned list). *Contract.*
`sim_core.md` now seeds the world's randomness from the run seed, and the run seed derives from `root_id`. "At
construction" reads as `Simulation`'s construction. But `os`, `secrets` and `uuid` are banned in the core, and nothing
names the seam that "tests pin it" through. *Failure:* part 4 calls `os.urandom` in `from_scene`, and the sealed-core
scan goes red, or an exemption is added. Or `root_id` enters through an optional parameter that defaults to random,
and two constructions of one scene then differ in world randomness. That breaks the bit-identical rerun rule
(CLAUDE.md, "Determinism") silently, wherever a test forgets to pin it. *Fix (unverified):* the host mints `root_id`
and passes it as a required keyword-only parameter (CLAUDE.md, "Push invariants into types"), and replay reads it
from the header.

**AD-S3. A purge runs before `settle`, so `settle` can write the purged source back** (`agent_channel.md` §6, the
order column: `purge` 1st, `settle` 2nd; `npcs_and_sem.md` §6.6 "Memory provenance"). *Contract* (the order and the
purge rule).
The writes `settle` carries at T were gated at T−1. A purge commanded at T removes the source's records, and then
`settle` applies a queued write whose provenance holds that source. Only "a thought whose provenance holds the source
is cancelled" is stated, not the writes already queued. *Failure:* the purge exit test (a guest's line, relayed and
extracted, "leaves no trace") fails whenever the purge lands one tick after the thought ended. *Fix (unverified):* the
host drops queued writes whose provenance holds the source, or the purge goes after `settle`.

**AD-S4. A continuation body over its budget has no outcome, and a guest steers its size** (`npcs_and_sem.md` §4.7
"continuation-body … bytes, checked before the host stores them and at save"; `agent_channel.md` §6 `save`, §10).
*Contract.*
§10 lists the value refusals (intent, speech chunk, write, home cap) and doesn't list the body. Frame ceilings sit
"above every value budget", so an oversize body in `ack.bodies` isn't a protocol violation either. §4.7's
`thought_failed(budget)` is the nearest rule, but the breach is found at a save, where "a save any worker fails is
refused whole". *Failure:* a guest's long conversation grows the transcript. Either every save is refused while the
conversation lasts (a guest blocks saving), or the thought fails mid-save with no rule for whether the save stores
it, or part 3 classes the breach as `protocol` and ATR-S3 is back. *Fix (unverified):* name the outcome in §10 and say
what the save stores.

**AD-S5. Moving `sem_stimuli.md` §4.3's partial-send rule dropped the crash classification** (`sem_stimuli.md` §4.3,
deleted lines; `agent_channel.md` §5, §11, §13). *Contract* (the mapping from a failure to its `agent_failed.reasons`
code).
The deleted text said "only ceiling expiry is `hung`; only `BrokenPipeError`, `ConnectionResetError` or EOF is
`crashed`" (sem_stimuli delta-2 F5's fold). §13 kept the outbox and dropped this. §5 now calls "EOF before shutdown"
"a protocol violation (`crashed` for EOF)", while §10 says protocol violations end as `protocol`. *Failure:* a send
to a dead worker raises `BrokenPipeError` on the pump thread. With no mapping, it escapes, and under the lanes rule
that is a dead server, the concurrency round's original scenario. Or it is logged as `protocol`, and the crash
injection test (world_model row 10) expects `crashed`. *Fix (unverified):* restore the two-line mapping in §11 and
take EOF out of §5's list of protocol violations.

**AD-S6. `boundaries.md` §7.1 still gives `StepOutput` `speak` acts, which the codec removed** (`boundaries.md` §7.1
"`StepOutput` is a frozen value: intents …, `speak` acts, thought requests, and memory writes"; `agent_channel.md` §6
`step_output`). *Contract.*
The fold dropped `speak` from `step_output` (W-S4), and an NPC speaks only through a thought (`boundaries.md` §6.1).
`npc_inspector.md` cites §7.1 as "the contents list". So two documents state the type's fields, and they disagree.
*Failure:* part 3 builds `StepOutput` from §7.1 with a `speak` field, and its golden doesn't match the codec's frame,
or the type carries a field the wire can't. *Fix (unverified):* make §7.1 link to `agent_channel.md` §6 instead of
listing the fields.

**AD-S7. The re-pointed links make the inference gateway import worker rules that contradict it**
(`inference_gateway.md` §3, "The worker codec's rules apply (`agent_channel.md` §4–§5)", and §2). *Contract.*
§4 requires `actor_id` on every frame, and gateway frames have none. §5 allows "one message outstanding", while a
gateway takes many `dispatch`es on slots plus a `cancel` while a `dispatch` is still out, and it calls "a frame
answering nothing" a protocol violation. Before the fold the link pointed at §6.6, which had neither rule. §2's link
now points at a section that says "never `-I`" beside text that says `-I`. The README lists §2 for that design's
owner, but not §3. *Failure:* the gateway's codec module reuses `agent_channel`'s pairing check as the link says, and
it kills the gateway on the first concurrent dispatch or on any cancel. *Fix (unverified):* scope §3's link to §4's
framing and encodings, without `actor_id`, and leave the pairing to the gateway's binding rules.

**AD-S8. Pointers to §6.6 for content that moved, and one stale restatement** (each `file:line`). *Contract*
pointers (B36).
- `boundaries.md:290` (the agent homes row: "environment as `npcs_and_sem.md` §6.6 sets them"), `:368` (the owner of
  `agent_ready` and `agent_failed`) and `:646`;
- `sem_stimuli.md:241` (`agent_ready` and `agent_failed` "are `npcs_and_sem.md` §6.6's");
- `world_model.md:242` (row 9b's channel and codec; the fold re-pointed row 10 beside it);
- `npc_inspector.md:264` and `:338` (the codec's step output; "§6.6's barrier budget", which is §6.3) and `:150`
  (README question 8);
- `roadmap.md:327` (OD-A18): "the host's side of the pid is `npcs_and_sem.md` §6.6's", and it still restates "no
  receipt arrives without a minted pid", the clause A-S5's fold scoped. The fold edited this row, so it is in scope.

*Failure:* part 9 takes the settle invariant from OD-A18 as written, and the test is red for every real-Maxim intent
(A-S5's scenario, moved). *Fix:* re-point each link, and cut the restatement down to a link to `npcs_and_sem.md` §6.4.

**AD-S9. The new rank-35 records have no tie-breaker** (`boundaries.md` §6.2 ordering key, "the host's thought,
floor and landing records 35"). *Contract.*
The key is `(apply_tick, kind_rank, apply_us, actor_id, seq)`, and nothing says what `apply_us` and `seq` are for
`thought_failed`, `thought_cancelled`, `floor_event` or `reply_landed`. Thought ids `[tick, actor_id, n]` allow
several thoughts per NPC, so two of one NPC's records can fail or land in one tick. *Failure:* two `thought_failed`
records of one actor at T tie. The write order then depends on lane timing, and bit-identical live reruns diverge in
the log, although "ordering keys … never tie" is the stated design for every other unstamped kind. *Fix
(unverified):* key them like lifecycle lines with a defined last component (the thought's `n`, say).

### NIT

- **AD-N1** (`sem_stimuli.md` §6.2 receipt; §4.2 `StimulusEvent`): `caused_by` now has two types in one
  `BoundFrame`: a pid or null in a receipt, and `(actor_id, seq)` or null in an event. `npcs_and_sem.md` §6.6 says
  both carry `(actor_id, seq)`. Give them one meaning or two names.
- **AD-N2** (`boundaries.md` §6.3): the header lists "the run seed" among its digests and also derives it from
  `root_id`, so a reader has two values and no rule for a mismatch. "Seeds are inputs, never environment entries"
  sits beside `agent_channel.md` §3, where `PYTHONHASHSEED` *is* an environment entry. It means the header's
  environment record, so say that.
- **AD-N3** (O242, O243): records with `who: author` correct an owner ruling (O13) and amend three (O43–O45).
  README question 7 asks for "the acceptance" but doesn't name them; the owner should see them by id. O243's cell
  is `boundaries.md` §6.3, but its seq rule is in §6.2.
- **AD-N4** (`decisions/boundaries/O21…md`): its `owner_section` cites `boundaries.md` §11.3, which the fold deleted
  (along with §11.1's 2b/2c text) to stay within budget. The lint doesn't check cells.
- **AD-N5** (`npcs_and_sem.md` §6.6, §4.7): "where it and an earlier section differ, it wins" survives. It is a
  precedence rule standing in for one owner. §4.7 also restates `agent_channel.md` §10's write-refusal rule instead
  of linking to it.
- **AD-N6** (`boundaries.md` §3, §8.1): the second sealed set still exempts "one named host-only module (wall
  timeouts)" in `adapters.agents`, while the per-kind ceilings and kills are now `agent_channel`'s, in the host. The
  §8.1 row for `adapters.agents` still lists "agent-state save", which §3 gives to `agent_worker` ("the atomic save").
  Say which module owns each.

Layering otherwise holds. Both channel modules sit in the host layer, and nothing folded makes a lower layer call a
higher one. Moving the channel to `agent_channel.md` gave it one clean owner, with its three vocabularies registered.

## Status check (2026-12-20)

HEAD `0b78789c` (fold `c727f2c1..0b78789c`), read from the tree; statuses only.

| Finding | Status | Evidence |
|---|---|---|
| AD-B1 | fixed | `agent_channel.md` §7: `speaker` is `[actor_id, session_id, seq]`; provenance lists speakers |
| AD-S1 | fixed | `agent_channel.md` §1 makes `agent_worker` a gate decoding through the codec; `boundaries.md` §8.1 names it |
| AD-S2 | fixed | `boundaries.md` §6.3: the host mints `root_id`, a required keyword to `Simulation`; the run seed is its own input |
| AD-S3 | fixed | `agent_channel.md` §7 "A purge": held writes naming the source drop before the next `settle` |
| AD-S4 | open | `agent_channel.md` §6 `ack`, §10: the fold ends an over-cap body's thought `abandoned`, counted, but `npcs_and_sem.md` §4.7 ends a continuation-body breach as a logged `thought_failed(budget)`; two outcomes |
| AD-S5 | fixed | `agent_channel.md` §5: EOF, broken pipe or reset is `crashed`; §10 no longer lists EOF |
| AD-S6 | fixed | `boundaries.md` §7.1 drops `speak`; it agrees with §6's `step_output` (still a restatement) |
| AD-S7 | open | `inference_gateway.md` §3 cites `agent_channel.md` §4, which requires `actor_id` on every frame; §2's `-I` stands (README "Open items", queued for the owner) |
| AD-S8 | open | re-pointed except `boundaries.md` §8.1 (lines 645–647): "`maxim` itself only in workers and inference gateways" still cites `npcs_and_sem.md` §6.6, which no longer states it |
| AD-S9 | open | `boundaries.md` §6.2: "ties break by thought id" sits outside the integer key it says is stated nowhere else, and `floor_event` carries no thought id (`npcs_and_sem.md` §6.6) |
| AD-N1 | fixed | `sem_stimuli.md` §6.2: a receipt is `(seq, pid, kind)`; `caused_by` is the event's alone (§4.2) |
| AD-N2 | fixed | `boundaries.md` §6.3: the run seed is an input, not derived; "the one seed in an environment" |
| AD-N3 | fixed | O243's cell is §6.2, §6.3; README names O242 and O243 under "Open items" |
| AD-N4 | fixed | O244 records §11.3's cut against O21 |
| AD-N5 | fixed | no precedence sentence in `npcs_and_sem.md` §6.6; §4.7 links `agent_channel.md` §10 |
| AD-N6 | open | `boundaries.md` §3 still exempts the "host-only module (wall timeouts)"; the save half resolved (§3 no longer gives `agent_worker` the save) |
| A-N1 | open | `engine.*` names in `boundaries.md` §3, §7.1, §8.1 unchanged; the author leaves it to a rename pass with no named step |
| A-N6 | fixed | `checklists.md:258`: D-BF5's trigger is the first seeding of NPC memory, Phase 4 |

**Counts:** delta 1's 16: 11 fixed, 5 open (AD-S4, AD-S7, AD-S8, AD-S9, AD-N6). Round-1 leftovers: A-N6 fixed, A-N1
open. AD-S4 and AD-S9 are open because the fold's own text carries the defect.

## Status check 2 (2026-12-21)

HEAD `b36db7c4` (fold `0b78789c..b36db7c4`), read from the tree; statuses only.

| Finding | Status | Evidence |
|---|---|---|
| AD-S4 | fixed | `agent_channel.md` §6 `ack`: an over-cap body ends its thought as `npcs_and_sem.md` §4.7's `thought_failed(budget)` and is left out of the save; one outcome |
| AD-S6 | fixed | still fixed: `boundaries.md` §7.1 now links `agent_channel.md` §6's `step_output` instead of listing fields |
| AD-S7 | deferred | `inference_gateway.md` §2, §3 untouched. Reason: a separate design's errata. Trigger: `phase1/ig-worker-errata`, after part 0 merges (README "Open items", `delta1_fold.md`) |
| AD-S8 | fixed | `boundaries.md` §8.1 now cites `agent_channel.md` §1, which names `agent_worker` as the importer |
| AD-S9 | fixed | `boundaries.md` §6.2: rank-35 records take `apply_us` 0 and their actor's next seq from the never-reused counter; "ties break by thought id" is gone |
| AD-N6 | fixed | `boundaries.md` §3 and the B-3 row drop the host-only exemption; wall ceilings are `agent_channel.md` §11's |
| A-N1 | deferred | `engine.*` names unchanged in §3, §7.1, §8.1. Reason: a whole-document rename, not an agent contract. Trigger: agents part 2, which names the first such package |

**Counts:** delta 1's 16: 15 fixed, 1 deferred (AD-S7), 0 open. Round 1: A-N1 and A-N5 deferred, the rest fixed.
