# Wire integrity, contract round

Diff read: `git diff origin/main...60f2658` (c86bb67 records O191; 60f2658 edits the contract). I also read the consumers outside the diff's hunks: the briefs (`sem_5a_half.md`, `5b_code.md`, `agent_line.md`, `6_0b_fuel_objects.md`, `6_1b_torch_pilot.md`, `imagination_budget.md`, `chemistry_v1.md`, `7_protocol.md`, `9_save_v0.md`), `contracts.md`, and the code and tests at origin/main (`src/simcore/host/intent_log.py`, `recorder.py`, `replay.py`, `src/simcore/core/schema.py::Format.read`, `tests/test_formats.py`, `tests/test_intent_log.py`, `scripts/gate_rows.py`, `tests/fixtures/replay/v0/`, `tests/fixtures/formats/`). I ran nothing except reads and greps.

## Contract table

| Contract | Owner section (after the diff) | Second statements | Producers and consumers outside the hunks: before, then after |
|---|---|---|---|
| Intent log format version (v0 → v1 at 5a; 5b → v2) | `sim_core.md` §14 | `boundaries.md` §6.3 "Header v1" also states it, which is acceptable since §6.3 owns the header. `bodies.md` §6.1 and §12 name v2. The checklist's "Step 5b" says "the next after 5a's v1". | `intent_log.py::INTENT_LOG` (`Format(..., 0, ...)`), which `tests/test_formats.py::test_no_shipped_format_migrates_yet...` asserts `== 0` with no migrations, and `tests/test_intent_log.py:207` the same: all are 5a's to change. `6_0b_fuel_objects.md` already says "the next after whatever merged", which is consistent. `5b_code.md` says "read 'the next'", which is consistent but stale (F7). |
| The header's SEM slots and their meanings | `boundaries.md` §6.3 (slots), `sem_stimuli.md` §5 (policy) | The checklist's "The agent line's PR" and `agent_line.md` both list the six slots that stay null until agents. The checklist's "SEM stimulus laws" lists the `constants` members. `boundaries.md` §6.3 bullet 1 still puts "the SEM vocabulary" in the world part (F5). | Code: `intent_log.SEM_SLOTS` (`lanes: Digest`, nullable), `EMPTY_SEM`, `recorder.header_of` (writes `EMPTY_SEM`, `version: 0`) and `replay.replay` (compares with `EMPTY_SEM`); its comment still says "reported, never in the world part". After the diff: `lanes` becomes a list of per-lane entries, the other slots stay null. This is code for 5a to change. |
| Slot policy (unbound lanes reported, bound lanes refused) | `sem_stimuli.md` §5 | O191 (3), the checklist's "Step 5a" and "The agent line's PR" | O152 (2) is amended for bound lanes only. Non-lane slots have no stated rule (F6). The `replay.py` docstring ("the SEM slots are compared and reported") is code for 5a to change. |
| `tick_digest` line, new member `lanes` | `sim_core.md` §14 | `sem_stimuli.md` §5 ("each tick line the chains") | Producers: `intent_log.tick_line`, `_TICK` (closed, five fields), `recorder._TICK_LINE_BYTES` (a fixed bound) and `tests/test_intent_log.py::test_a_crashed_ticks_line_fits_the_writers_bound_on_a_tick_line`. The per-line golden is `tests/fixtures/formats/v0/intent_log_tick.json` (`test_intent_log.py:668`). After the diff the line's size grows with the lane count, so the fixed bound stops holding (F3). |
| v0 → v1 migration | `sim_core.md` §14 | `boundaries.md` §6.3 ("null slots read as no lanes") is a second wording of the same rule (F10) | `Format.read` migrates the header document only. `read_log`'s line-1 round trip compares the line with `header.document()` at the current version, and `_TICK` has no version (F2). |
| Lane key and chain | `sem_stimuli.md` §5 | checklist "Step 5a" bullet 1 (keys restated), the README (zero seed, published ticks only) | Brief items 5 and 10 and the checklist's "Digest plants 5a can build, on a toy row" consume them (F1). The events lane's key and the per-NPC lane names are not stated (F4). |
| `receipt_version` meaning | `sem_stimuli.md` §6.2 ("names the kinds' version") | none | `intent_log.SEM_SLOTS.receipt_version` (Whole, nullable), `agent_line.md`. The bound lane key's "receipt-vocabulary version" is consistent. The receipt *format's* version (§5 "Each format has a version: … receipt") now has no slot (F9). |
| Record kinds moved to 5b (`join`, `leave`, `agent_ready`, `agent_failed`, `body_points`) | `boundaries.md` §6.1 (`record.kinds`), `sem_stimuli.md` §11.1 | checklist "Step 5b" | `5b_code.md` (yours), with its exit test grepping `agent_ready\|agent_failed`, which is consistent. The `contracts.md` justification line for `record.kinds` still cites the checklist's step 5a (F8). The new "Step 5b" list item holds 4 of the kinds, under the restates-at count of 5, so it passes the lint. |
| Golden fixture directories (`v0/`, `v1/` from 5a, `v2/` from 5b) | No section owns them. `sim_core.md` §12 names only `v0/`. `bodies.md` §12 states 5a's `v1/`. | checklist "Step 5b" §12 line | `6_1b_torch_pilot.md`, `imagination_budget.md` and `chemistry_v1.md` say "the live golden: `v0/` until 5b moves the log" (F1b). `5b_code.md`'s Replay bullet says "the live replay golden becomes the format-refusal fixture" (F7). Checklist "Step 5a" doesn't say 5a records `v1/` and keeps `v0/`. |

## Findings

### F1. BLOCKER: `sem_stimuli.md::§5` "none without an NPC" makes 5a's required lane plants vacuous or unbuildable

§5 now says the header lists the lane keys and each tick line the chains, "none without an NPC". A row lane chains its `(npc_key, site index, value)` arrays. 5a has no NPC, because O177 moved `join` to 5b. Yet 5a's own exit test needs `tests/test_sem_lanes.py` to do three things:
- Brief item 10 and the checklist's "Digest plants 5a can build, on a toy row": a one-quantum toy law change must name "its first differing tick through the lanes".
- Brief item 5: the toy row's `derivation_version`, bumped between the log and the replaying world, must be named in `found["sem"]`.
- The brief says the `lanes` slot is "keyed for real only on item 10's toy row".

**Failure scenario.** Read "none" as covering keys and chains, and the toy row's world has an empty `lanes` slot, so the item 5 plant can't reach `found["sem"]`. Read it as covering chains only, and the toy row's chain runs over zero NPCs, which is a constant hash of empty arrays: a one-quantum law change can't move it, so the N-F5 plant can't go red. Either way a test the step promises can't fail, which the charter treats as a BLOCKER. Escaping that by giving the test an `npc_key` source would be a stand-in NPC or binding contract, which brief item 3 forbids.

**Fix (unverified).** State at §5 what a row lane chains in a world with no NPC, and whether its key is listed. For example: "a row lane is listed and chained for every registry row; its arrays cover the NPCs present, none in 5a". Then rewrite the 5a plants against what the lanes can show in 5a; the one-quantum plant may have to move to 5b's first body. Either way, it needs the owner's call before code.

### F1b. SHOULD-FIX: `6_1b_torch_pilot.md`, `imagination_budget.md` items 5 and their file list, and `chemistry_v1.md` re-record `v0/` after 5a has moved the log

All three name "`tests/fixtures/replay/`'s live golden: `v0/` until 5b moves the log, never an older one after". This was the fix for the 5b brief review's W6 (`reviews/5b_code_brief/fold1.md`). Now 5a moves the log first, and `bodies.md` §12 says 5a's golden is `v1/`.

**Failure scenario.** The imagination budget merges after 5a and, following its brief, re-records `v0/alley.log` with a v1 header. The only committed v0 log is then gone, along with 5a's migration fixture. CLAUDE.md's rule that old fixtures stay committed is broken, and 5a's "a v0 log migrates" test either breaks or silently tests a v1 file. In the other order (5a recording into `v0/` because its checklist never says `v1/`), `bodies.md` §12's "(`v0/`, `v1/`)" is false.

**Fix (unverified).**
- Checklist "Step 5a" states that 5a records `v1/` on CI's Linux image and keeps `v0/` as the migration fixture.
- The three briefs read "the live golden: the newest directory under `tests/fixtures/replay/`, never an older one". That wording doesn't depend on which step moved the log.
- The 5a contract commit should edit them, since they are briefs this diff breaks.

### F2. SHOULD-FIX: `sim_core.md::§14` migration vs the reader's one-form rule and the unversioned tick line

`read_log` refuses line 1 unless `encode_line(header.document()) == first + "\n"`. `Header.document()` returns the migrated v1 document. Tick lines are read by `_TICK`, a closed schema with no version, and `Format.read` migrates only the header.

**Failure scenario.** A v0 bug-report log is read at 5a. If the round-trip check isn't changed, line 1 is refused `bad_shape` ("not the line its header writes"). If it is changed, every v0 tick line is refused by a v1 `_TICK` that requires `lanes`, or else a v1 log with `lanes` missing is accepted, giving a second form of a v1 line. The contract says only "its slots and tick lines with no lanes". It doesn't say which value a migrated *published* tick gets (`{}` or null; §14 reserves null for unpublished), or that the reader picks each tick line's schema by the header's *pre-migration* version.

**Fix (unverified).** At §14, state three things:
- The one-form check is made at the line's own version, before migration.
- Tick lines are read at the header's recorded version.
- A migrated published v0 tick has `lanes: {}`, and an unpublished one `null`.

Add a checklist test: `read_log` on `tests/fixtures/replay/v0/alley.log` succeeds, not just `Header.read`.

### F3. SHOULD-FIX: `sim_core.md::§14` per-tick `lanes` map has no stated bound and spends the log budget

The tick line becomes `{…, lanes: {name: chain}}`, with L = rows + 2 × NPCs lanes (a row lane per row, plus an events lane and a bound lane per NPC). In c14n each entry costs about name + 69 bytes, roughly 90 B. The other inputs:
- `recorder._TICK_LINE_BYTES` is a fixed bound computed from a five-member line, and `tests/test_intent_log.py:538` asserts it.
- The writer refuses a tick that could pass `MAX_LOG_BYTES` (64 MiB, O152 (3)).
- `tick_us` is 100,000, so 10 ticks a second.

My arithmetic, not measured:

| Lanes per line | Bytes per tick (records aside) | Time until 64 MiB |
|---|---|---|
| 0 (today) | about 130 B | about 14 h |
| 50 (for example 30 rows, 10 NPCs) | about 4.6 kB | about 24 min |
| 200 (for example 20 rows, 90 NPCs) | about 18 kB | about 6 min |

At that point the writer refuses the next tick. Opening a segment needs a restore, and saves are step 9's.

The diff deleted §5's "Stored chains find the first bad *interval*; the first bad tick needs a reference run", which was the budget-aware form. O191 (2) ruled per-tick chains, so this is the owner's to keep, but the cost wasn't put to the owner with numbers.

**Failure scenario.** At `phase1/agents` with tens of NPCs, a session's log fills in minutes. Separately, the recorder's fixed tick-line bound under-counts, so a tick that fits by its estimate actually passes 64 MiB.

**Fix (unverified).** State the tick line's size as a function of L, and a maximum L that fits within 1 MiB per line. Name who pays the budget: the agent line, with a Known gap and its numbers. Put the interval-versus-per-tick cost to the owner before 5a's code freezes the member.

### F4. SHOULD-FIX: `sem_stimuli.md::§5` events-lane key and per-NPC lane names unstated, and the header's `lanes` entries are typed for row lanes only

O191 (2) types header entries as `(name, derivation_version, producers)`, which is a row-lane key. The events lane ("per NPC, covers `BodyFrame.events`") has no key at all. The bound lane's key goes to the agent line, "logged with the bindings" (checklist), so not in the header. The tick line carries "each lane's chain by name", but no name form is given for per-NPC lanes.

**Failure scenario.** Replay "compares lanes whose key is unchanged". An events lane has no key, so the rule can't apply to it: either it is never compared, or it is compared with no versioning. A coalescing change (§4.3) then shows as a tick divergence rather than a named key change. Separately, a row named like an NPC's events lane collides in the tick line's map, and nothing refuses it. The `entity_key` and `identity_key` rules (no `:`) constrain how an `npc_key` can be embedded, and the contract doesn't say how.

**Fix (unverified).** At §5, either give the events lane's key and the per-NPC naming rule (and say whether those keys ride the header or `join`), or say plainly that per-NPC lanes are absent from both the header and the tick line until the step that keys them, and name that step.

### F5. SHOULD-FIX: `boundaries.md::§6.3` bullet 1 still lists "the SEM vocabulary" among the world part's content digests

The edited slot bullet makes the binding `vocabulary` a SEM slot, null until agents and judged by §5's policy. Bullet 1 of the same section keeps "and the SEM vocabulary" in the list of content digests, and the world part is refused on mismatch. `intent_log.WORLD_KEYS` has no such entry: its `vocabulary` is the record vocabulary, an integer.

**Failure scenario.** The agent line implements bullet 1 and adds the binding vocabulary's digest to the world part. A bound-or-not vocabulary change is then always refused as `content_mismatch`, overriding O191 (3)'s reported side. Alternatively it implements the slot, and bullet 1 is a stale second statement. On top of that, two header members are called `vocabulary`.

**Fix (unverified).** Delete "and the SEM vocabulary" from bullet 1. That also stays within the word budget.

### F6. SHOULD-FIX: `sem_stimuli.md::§5` gives no rule for non-lane slots once filled

`boundaries.md` §6.3 says the slots are "judged by `sem_stimuli.md` §5". But §5 judges only lanes, and O191 (3) amends O152 (2) only "for bound lanes". `constants`, `id_maps`, `stimulus_schema_version`, `BoundFrame` version and `receipt_version` get no stated policy.

**Failure scenario.** The agent line fills `constants`. A log recorded with `event_byte_budget` 4096 is replayed at 2048. Coalescing changes the events lane, whose key (F4) doesn't hold the budget. Whether replay refuses or reports depends on which document the implementer reads: O152 (2), now partly amended, or §6.3's "judged by §5".

**Fix (unverified).** Add one sentence at §5 that either maps each non-lane slot into the lane keys it changes, so it is judged through them, or states "reported" for the rest.

### F7. SHOULD-FIX: `5b_code.md` "Replay" bullet and scope rule contradict the edited owners

`5b_code.md` says "the live replay golden becomes the format-refusal fixture when 5b moves the log's version". After O191, `bodies.md` §12 and checklist "Step 5b" say the v0 and v1 goldens *migrate* and are refused by *vocabulary*. That needs a v1 → v2 migration, which only `bodies.md` §6.1 ("a format v0 or v1 log migrates first") implies, and no 5b checklist item names it. The brief's "(`v1/`, `raw-2`, intent log v1), read 'the next'" is now stale too, because `bodies.md` §12 says v2.

**Failure scenario.** 5b follows its brief, refuses v1 by format version, and writes no migration. The §6.1 test "the refusal names `vocabulary`" on the `v1/` golden then gets `bad_version` and fails, or the test is rewritten to match the code.

**Fix (unverified).**
- Correct the brief's Replay bullet to "each older golden migrates and is refused by vocabulary".
- Add a "Step 5b" checklist item: the v1 → v2 migration, with a test on `v1/`.
- Note: a migration whose only outcome is a vocabulary refusal could instead be `Format.refused[1]` with a reason. That is the owner's call, but say which one.

### F8. NIT: `contracts.md` justification for `record.kinds` cites "`checklists.md` step 5a's SEM-contract item names the lifecycle records it reserves"

That item no longer names them; checklist "Step 5b" does. The count still holds. The fix is to retarget the citation.

### F9. NIT: `sem_stimuli.md::§6.2` `receipt_version` names the kinds' version, so the receipt format's version has no slot

§5 says "Each format has a version: … receipt (`phase1/agents`)".

**Scenario.** A receipt's wire shape changes while its kinds don't. `receipt_version` and the bound lane key are unchanged, but the bound lane's chain (over receipts) differs, so replay reports a first differing tick on an unchanged key. That reads as a determinism bug rather than a version change.

**Fix (unverified).** Say whether a receipt format change bumps the kinds' version, or where its version is logged.

### F10. NIT: the migration rule is stated twice

`sim_core.md` §14 says "a v0 log migrates to v1, its slots and tick lines with no lanes". `boundaries.md` §6.3 says "A v0 log (O123) migrates, null slots read as no lanes". §14 owns the format and §6.3 the header. Keep the header half at §6.3 and the tick-line half at §14, and link each to the other rather than restating.

### F11. NIT: `bodies.md::§6.1` reads as self-contradictory

"A v0 log is refused by its vocabulary, never migrated (DC-S5)" is followed by "a format v0 or v1 log migrates first (O191)". "v0 log" now means two things: format v0 and vocabulary v0. The fix is to write "a log in vocabulary v0 … never migrated *by vocabulary*", or similar.

### F12. NIT (unverified): the v0 golden migrates but probably can't replay at 5a

§7.1's seams reserve `contact_exchange` and `radiant_emitters` "in the registry". If that moves the `registry` digest, which is a `WORLD_KEYS` entry, `v0/alley.log` is refused as `content_mismatch` after migration. The migration test should then assert a read and the content-mismatch refusal, not a replay. It's worth one line in the checklist so the test's claim isn't overstated.

## Summary

There is one BLOCKER: F1, the lane plants against "none without an NPC". There are seven SHOULD-FIX findings (F1b to F7) and five NITs (F8 to F12).

The cross-document contradictions the round was told to look for:
- **Present:**
  - Sibling briefs still re-record `v0/` (F1b).
  - `5b_code.md` still says the old golden is refused by format version (F7).
  - `boundaries.md` §6.3 still has the SEM vocabulary in the world part (F5).
  - `contracts.md` still says step 5a names the lifecycle records (F8).
- **Not found:** nothing outside the diff still says 5b's log is v1, that the tick line has five members, or that `phase1/sim-clock` reserves join and leave. The tick line's five-member form survives only in code and tests for 5a to change (`_TICK`, `recorder._TICK_LINE_BYTES`, `test_formats.py:407`, `test_intent_log.py:207`).
