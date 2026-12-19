# Agent line part 0, round 1: Executor lens (2026-12-19)

Reader: Executor. Tree: `phase1/agents-design`, uncommitted, against `origin/main` `eff62f1a`. Read: the brief, `rules.md`,
the README and its ledger, the diff of every touched file, `reviews/npcs_v3_1/executor_wire.md`, the agent briefs 1–3.
Ran: the brief's exit test; the OD-A20 probe; a simulated UTC fix for OD-A20 (c); `-s -P` against `-I`; reads of
pymaxim 1.3.5 (the venv), import-linter 2.17 (the venv) and Maxim `c4d5e637f` (read-only `git show`). Nothing written
but this file and `reviews/npc_inspector/fold_delta.md`'s statuses (O82).

**Counts: 5 BLOCKER, 4 SHOULD-FIX, 7 NIT.**

**The verdict first.** The fold is real work and most of executor_wire.md landed: the `-I` hash-seed bug, the
resume guard, HOME, §6.2's port, the tier-2 floor records. The OD-A20 probe reproduces exactly. But the branch's
central claim, that every format's **whole** field set is settled so "no later part adds a field", is false. The
codec's kinds are named, and several of their fields are names without shapes. One path the design depends on
(returning a continuation body to a worker) has no field at all. Two log vocabularies are used outside their
registered lists, which is Exec S3 again. The worker-channel module (Exec S5) is "left to part 2", and part 2 can't
edit the contract that blocks it. And the redesigned OD-A20 gate 1 no longer measures the defect it is named for. I
showed that by run.

## Exit test

Ran the brief's block with `.venv/bin/python`. It passes: words 15801 ≤ 15803, 10636 ≤ 10643, 5882 ≤ 5885; the
`codec.kinds` marker holds `purge` and `hello`; `agent_down` is in `sem_stimuli.md`; `lint_standards.py --base
origin/main` passes on the dirty tree. The rest of the exit (`prepush: PASS <sha>`, six CI jobs) can't hold yet: the
tree is uncommitted. The word checks pass by 2, 7 and 3 words. Part of that margin came from cutting the BF3-3 and
BF3-8 bullets (N1).

## BLOCKER

### B1. The continuation body can't get back into a worker (`npcs_and_sem.md::§6.6` codec table, "Who writes … continuation")

§6.6 says the agent-owned body "reaches the host only as `ack.body` for saving" and is "bytes the host stores and
returns, never decodes". No kind carries it back. `load` has `npc_key`, `session_id`, the envelopes, two digests and
`snapshot` (a digest). `resume` has `thought_id` and `reply`. *Scenario:* part 3 or part 11 writes §6.6's resume
equivalence test (save mid-thought, load, continue, same digest; DET-S5). After the load the worker holds no body,
so it can't continue the thought. The builder either adds a field, which breaks the brief's "no later part adds a
field", or writes the body into the home snapshot, which contradicts "stays in the worker and reaches the host only
as `ack.body`". *Fix (unverified):* a `bodies` field on `load` (or `body` on the first `resume` after a load), with
its byte budget, and say which.

### B2. "Whole field sets" holds for the top level only (`npcs_and_sem.md::§6.6` codec table)

These are named but have no shape that a codec, its golden fixtures or its rejection frames could be built from:
- **`step_output.intents`**: "`boundaries.md` §6.2's record less the ticks the host stamps". It doesn't say which of
  `observed_tick`, `issued_tick`, `apply_tick`, `apply_us` the host stamps, or **who mints `seq`**. `seq` keys every
  receipt (`(actor_id, seq)`, `sem_stimuli.md` §6.2) and sits in the canonical order key. If the worker mints it, the
  host must check it, and §6.6 checks only the pid's `seq`. *Scenario:* a worker (or a bug in the double) repeats a
  `seq`. Two receipts share a key, and "each receipt is credited exactly once" (§6.4) can't be held.
- `requests`, `writes` (the provenance set: actor, session id, host index), `retrievals`, `checks` (thread names,
  door counts, bites: no keys), `speak` and `speech` (text? chunks?). None has a field list.
- **`error.code`** is "from the codec's closed vocabulary". No such vocabulary exists in any design (grep for a
  contract marker or a list: none). The text also doesn't say whether an `error` ends the agent.
- `ack.body` is bytes inside a JSON frame. The encoding (base64?) and its budget are unstated.

*Scenario:* part 3 freezes the codec with golden fixtures. Every one of these is invented there, which is the guessing
part 0 exists to prevent, and a reviewer of part 3 has no contract to hold it to. *Fix (unverified):* a field list
per nested value at §6.6 (or at its owner, linked), the `seq` minter and its check, and an `error` code marker.

### B3. Two log vocabularies are used outside their registered lists (`npcs_and_sem.md::§6.6`; `boundaries.md::§6.1` `record.kinds`; `inference_placement.md::§2.6` `thought_failed.reasons`)

- `model_door_refused(npc, door)` is "logged" (§6.6, "The model has more doors"). It is new on this branch. It is not
  in `record.kinds` or in §6.1's emitter table.
- `thought_failed(reason=validation)` (§6.6, "A protocol violation ends the agent", new on this branch). The one
  owner, IP §2.6, lists `budget timeout parse reloaded unavailable model_error refused context_overflow`.
  `validation` is a **`truncated`** reason.
- "Restarting from the last snapshot … is a host control record". Its kind and fields aren't named (`control` in
  §6.1 lists dial, pause, presets, `latency_policy` and the pace table).
- The refused-build ruling (`sem_stimuli.md` §3.2: `join` refused at stage 2, then `agent_failed(build)`) needs a
  refusal code for a bad binding table. `bodies.md` §6.2's refused-join codes don't include one, and `refusals.py` is
  append-only.

*Scenario:* the log reader is a strict closed-kind gate (`boundaries.md` §6.2). Part 3 or part 8 writes the first
`model_door_refused` line or `thought_failed(validation)`, and its own reader refuses it. Or someone widens the
reader without a version bump. This is executor_wire S3's failure, reintroduced by the fold. `lint_contracts` can't
see it, because it checks markers, not uses. *Fix (unverified):* register each one at its owner, or reword it to a
registered kind (for example `thought_failed(refused)`, if that's what is meant).

### B4. The worker channel still has no buildable home (`boundaries.md::§3` "A second sealed set", `§5.2`; executor_wire S5)

`boundaries.md` §3 puts `engine.adapters.agents`, minus one host-only module for wall timeouts, under the core's
banned list (`subprocess`, `socket`, `json`, `os`). §8.1's table says that package owns "the worker process". Part
2's brief builds the spawn (`subprocess`, `socketpair`) in `src/simcore/adapters/agents/` "with … its sealed set",
and its item 9 spends the one exemption on the timeout module. The README defers S5 "to part 2". But part 2's files
don't include `boundaries.md`, and part 2's brief doesn't carry the item. *Scenario:* part 2 builds the spawner as
written, the AST scan goes red, and part 2 widens the exemption itself, which the contract doesn't allow. Or the
codec ends up outside the gate registry and is never held to the trust-boundary bar. This is a contract decision in
part 0's files. *Fix (unverified):* name the module (host side, for example `simcore.host.agent_channel`), register
it in §5.2, list it as the sealed set's second named exemption or as outside the package, and say which side owns
the per-kind ceiling.

### B5. Redesigned OD-A20 gate 1 no longer measures (c), and its stated flip is false (`checklists.md`, "OD-A20's divergence"; `od_a20_probe.md`)

OD-A20 (c) is "`TemporalSignature.from_timestamp` uses local time, so the replay machine's timezone and DST move
credit" (roadmap OD-A20). The new gate 1 fixes `TZ=UTC0` and moves the **instant** (00:00:05 against 12:00:05). That
measures the host-time-of-day date step, which is the (b) family, not the timezone. The checklist says "a UTC fix for
(c) flips gate 1 alone". I ran it, and it doesn't:
- `datetime.fromtimestamp` patched to UTC inside `maxim.time.temporal_signature` (a simulated fix for (c)). The
  branch's gate 1 still gives `[]` at midnight against `a 1.0` at noon, so it stays **red**.
- The old design's dimension at a frozen instant: T0 = 2027-01-15 12:00:05 UTC, `TZ=UTC0` against `TZ=XXX+12`
  (local 00:00:05). Real 1.3.5: `a 1.0` against `[]` (red). Plant: 1.0 / 1.0 (green). Simulated UTC fix: 1.0 / 1.0
  (green). So this leg measures (c) and flips on its fix.

*Scenario:* Maxim makes the signature timezone-independent. Gate 1 stays red, the strict gate keeps reporting (c) as
open, and the only way to green it is to change the gate after the fact. That is a gate that cannot flip on the fix it
names, which the charter counts as a test that can't fail on what it guards. *Fix, verified as above:* keep the
frozen clock, which is a real improvement over the racy old spec, and vary `TZ` at one frozen instant for (c).
Either keep midnight against noon as a separate (b) leg or drop it. The probe's other rows I reproduced exactly
(gate 2a: 1.0 against `[]`; 2b: 0.2307681 against 0.2304286; plant equal).

## SHOULD-FIX

### S1. The header's save home is still a pointer to nothing (`npcs_and_sem.md::§6.6` "The continuation is split by owner"; executor_wire S2)

"Saved in the save's host header (`inference_placement.md` §4.2; O230)". IP §4.2 says what the header holds. No
save format names a host header (the audit's part-11 row says `boundaries.md` §7.1's list lacks it). DET-S5's other
agent-save items, the machinery clock's value and decay-on-load forced off (`nac.py`), have no carrier anywhere (grep:
none). *Scenario:* part 11 builds save v1 from §7.1's list and drops the machinery clock's value. A load then
restarts the clock, and resume equivalence holds only for the double. *Fix (unverified):* name the owner section
now, or defer it explicitly to part 11 with the two missing items added to its audit row.

### S2. O13's record still describes the superseded mechanism (`decisions/npcs_and_sem/O13-…md`; executor_wire S4)

O13's record still reads "scrubbed environment … over a pipe … Workers start with `spawn`". §6.3 now says "fresh
interpreter, never forked (§6.6's `Popen`)". The README hands this to "reviewer to check the owner row". I checked:
it is unchanged and carries no note. *Scenario:* part 2 reads O13 as the owner's ruling and builds `spawn` with a
scrubbed environment. `decisions/` isn't in part 0's files, so this needs the coordinator or an owner-marked note.

### S3. Two values the log and the worker depend on have no rule (`sim_core.md::§14` agent fields; `npcs_and_sem.md::§6.6` environment)

- `root_id`: "shared by a lineage's segments". How it is minted isn't stated. It feeds every NPC's `session_id`,
  which is in every pid.
- `PYTHONHASHSEED`: "pinned per log lineage". Its value rule isn't stated.

*Scenario:* part 4 mints `root_id` as a `uuid4` (randomness outside the one `Generator`) and part 2 picks the seed
from the wall clock. Replay still reads both from the header, but two fresh sessions from the same scene and intents
differ in every pid and in hash order, and the determinism scan has to exempt them. *Fix (unverified):* derive both
from the construction header's digest, or state that they are host-chosen and logged and why that is allowed.

### S4. The rulings left stale copies at other owners (`npc_inspector.md::§7, §8`; `roadmap.md` lines 256, OD-A18; `checklists.md`)

- `npc_inspector.md` §7 joins a receipt to its intent "by delivery tick and kind" until G17, and §8 says the key's two
  owners disagree. Part 0 settled the key: receipts carry `seq`, keyed `(actor_id, seq)`. A viewer built from §7
  implements the weaker join.
- `roadmap.md:256`: "`invocation` field is reserved and unfilled, as `boundaries.md` §6.2 says". §6.2 now admits a
  checked non-null pid (owner question 1).
- Roadmap OD-A18, which Maxim reads: "the host writes a typed `agent_failed` refusal receipt". The receipt kind is now
  `agent_down`.
- `npc_inspector.md` §2 and §7 cite OD-A15 for the audit record. `boundaries.md` §6.1 now says OD-A18.

Most of these are outside part 0's files. They need the coordinator or a follow-up row, not silence.

## NIT

- **N1** (`npcs_and_sem.md::§6.6` "Biology at the edges"). The heading still says "BF3-1 to BF3-6, BF3-8", but the
  BF3-3 (Jefferson, unfilled silence) and BF3-8 (planning in overlap) bullets were cut. Jefferson is now cited nowhere.
  The Bio lens should confirm nothing it depends on went.
- **N2** (`sem_stimuli.md::§7.3`). The 2.17 sentence leaves out that with `as_packages` true a containment pair is
  also skipped (`forbidden.py::_modules_overlap`, read in the venv). The README's "only when both are the same
  module" holds only for `as_packages = false`. `boundaries.md` §8.1 still says "the gate pins 2.6".
- **N3** (`sem_stimuli.md::§11.2`). Q7 (session opened in build or at first step) was deleted without a ruling. The
  answer is implied by `hello` and §4.4's baseline at `agent_ready`. Say so.
- **N4** (`sem_stimuli.md::§3.2`). It names `welcome` (`client_rendering.md` §4.1), `load` and every `BoundFrame`.
  The checklist says W13's `welcome` "is the codec's `load`". Which `welcome` §3.2 means is now ambiguous.
- **N5** (`npcs_and_sem.md::§6.6` "The process"). `pass_fds` passes the child end, but neither the argv nor the
  allowlist tells the worker its fd number.
- **N6** (`hello.hash_flag`). `sys.flags.hash_randomization` is 1 for any nonzero `PYTHONHASHSEED` and also under
  `-I`. I verified this: `-s -P` with seed 7 prints flag 1 and a stable hash, while `-I` prints two different hashes.
  Only `hash_probe` discriminates. The "reference child" is undefined.
- **N7** (OD-A20 gates). The gate's worker replaces `time.time` before importing `maxim`, so it needs a test-only
  worker entry. Name it, so part 2's "never a test-only hook" doesn't refuse it.

## Ledger statuses (`reviews/npcs_v3_1/executor_wire.md`)

| Finding | Status | Reason, read from the tree |
|---|---|---|
| B1 hash seed | fixed | §6.6 `-s -P`, "Never `-I`"; `hello.hash_probe`. Verified: `-s -P` honours the seed and keeps cwd off `sys.path` |
| B2 resume guard | fixed | §3.1: the double folds step count and staleness into its output; the agent-state digest is compared; §6.6 plants resume-on-arrival at 1× against 20× |
| S1 §6.2 old port | fixed | §6.2's first bullet cites §6.6's signature and codec; §11.3 is consistent |
| S2 header save location | open | S1 above: no save format names the host header; the machinery clock value and decay-on-load have no carrier |
| S3 record kinds | open | `agent_failed`, `floor_event`, `reply_landed`, `agent_ready` registered; `model_door_refused`, `thought_failed(validation)`, the restart record and the binding-refusal code are not (B3) |
| S4 O13 contradicted | open | the O13 record is unchanged and has no note (S2 above) |
| S5 channel module | open | not deferrable to part 2, which can't edit `boundaries.md`, and whose brief doesn't carry it (B4) |
| S6 anchor wall clock | fixed | §6.6 BF3-1 names the anchor fallback's host-clock reads (`nac.py:3625-3640`, `:3715`, which match 1.3.5); `correction_1.md` is a historical record |
| S7 OD-A19 behaviour change | rejected (moot) | OD-A19 withdrawn (`roadmap.md:328`) |
| S8 no HOME | fixed | §6.6 sets HOME, XDG_*, TMPDIR, HF_HOME under the agent home; part 2's red-first test 2 plants a real-home read |
| S9 DET-S1 reversed | fixed | §6.6 and `boundaries.md` §6.3 agree: the rerun feeds `floor_event` and `reply_landed`, so floor-holding keeps tier 2 |
| N1 foldtable.py | rejected (moot) | the design no longer carries a generated fold table; the script is a closed review's tool |
| N2 draft title | fixed | `embeddable_agent_DRAFT.md` is v7 in title and status |
| N3 cancelled cache | fixed on its scenario, by `inference_placement.md` §2.6 and §4.2 (not this branch) | the 1×/20× next-request test is not named: deferred to part 6 as a test |
| N4 `handle` | fixed | `think(thought_id, …)` |
| N5 roadmap Phase 4 range | fixed | Phase 4's entry names OD-I3 and excludes OD-A13 |
| N6 OD-EA13 | rejected (moot) | no OD-EA13 row remains in the tree |
| N7 "strict red gate refuses guest joins" | open | `roadmap.md:441` is unchanged; §12.1 item 1 now says only "with its red gate" |
| N8 host imports `maxim` | fixed | `boundaries.md` §8.1: after the split, the host uses `_compat.py`, and `maxim` only in workers and gateways |

O82: the statuses are set in `reviews/npc_inspector/fold_delta.md`. The file had no status cells, so I added one
column and a single line for round 1's four open items; nothing else changed. In summary, 41 rows are fixed and
D2-S6 is deferred (by the Determinism delta reviewer, to the agent-line part that builds the record). Wire N7 and F5
are marked fixed at v3 but stale since this branch settled the receipt key (S4).
