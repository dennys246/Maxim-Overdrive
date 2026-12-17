# Wire integrity, contract delta round

Diff read: `git diff 551a243~1 551a243 -- . ':!docs/design/reviews/sem_5a/contract_*'` (the fold), with O191 items 2,
4, 5 and 6 as the owner's rulings and the author's notes in `README.md`. Outside the hunks I also read
`src/simcore/host/intent_log.py` (`SEM_SLOTS`, `_TICK`, `tick_line`, `read_log`, `_close`), `recorder.py`
(`_TICK_LINE_BYTES`, the budget check), `replay.py` (`replay`, `found["sem"]`), `src/simcore/core/schema.py::Format.read`,
the 5a brief (`next_steps/sem_5a_half.md`), and the known gap file the fold edited. I ran only reads and greps. This is
the last round, so a BLOCKER here would go to the owner. I found none.

## Round-1 statuses (set from the tree at 551a243)

| Finding | Status | Where I checked |
|---|---|---|
| F1 BLOCKER (no lane without an NPC) | **fixed** | O191 (4); `sem_stimuli.md` §5 "a test-only row's probe points in metres"; checklist "Digest plants 5a can build" now uses a test-only row passed to both worlds, with a plant for each claim. The one-quantum plant can now go red, because the row has sites. |
| F1b (sibling briefs re-record `v0/`) | **fixed** | `6_1b_torch_pilot.md` item 3, `imagination_budget.md` item 5 and its file list, and `chemistry_v1.md`'s file list now say "its newest directory, `v1/` from 5a (O191)". Checklist "Step 5a" says `v0/` stays byte-identical as the reading fixture and `v1/` is recorded on CI's image. `sim_core.md` §12 says "a later step re-records the newest directory". |
| F2 (migration vs the one-form check) | **fixed** | `sim_core.md` §14 "Versions": "each line's one form is checked at its own version, tick lines gain null lanes". The checklist adds "`read_log` reads `replay/v0/alley.log` whole". Two residues are new findings D6 and D2. |
| F3 (lanes per tick spend the log budget) | **fixed** for the cost, by O191 (2)'s second batch: one combined hash per line, and per-lane chains only on a checkpoint line at most every 100 ticks or so. My arithmetic, not measured: about +100 B per tick, plus about 0.9 B per lane per tick amortized. At 200 lanes that is roughly 4.5 h to 64 MiB, against about 14 h today. The writer's fixed bound is **open** as D5. |
| F4 (events-lane key, per-NPC names) | **deferred** (reason: per-NPC lanes don't exist before 5b and the agent line). §5 now reads "Per-NPC lanes are keyed on `join` by the step that builds them, and logged from then", and checklist "Step 5a" puts them out of scope. **Trigger:** the step that builds the first per-NPC lane. That step must also state how per-NPC lanes enter §14's combined `lanes` hash, which is defined "in header order" while these lanes are keyed on `join`, not in the header, and how their names stay disjoint from row-lane names in `lane_chains`. |
| F5 (SEM vocabulary in the world part) | **fixed** | `boundaries.md` §6.3 bullet 1 no longer lists it; the slot is renamed `binding_vocabulary`. |
| F6 (rule for the non-lane slots) | **fixed** at the contract level: §6.3 says "judged through the lane keys holding them, else reported", and a `constants` member that shapes world state joins the world part (O191 (5)). Which lane key holds which slot waits on F4's trigger, because the events lane's key is the one that would hold `event_byte_budget`. |
| F7 (5b brief and checklist) | **fixed** | `5b_code.md` Replay bullet; checklist "Step 5b" adds "Intent log v2 (O191): a v1 log migrates; a test reads `v1/` whole and refuses it on replay by its vocabulary". |
| F8 NIT (`contracts.md` citation) | **fixed** | `contracts.md` `record.kinds` cites step 5b. |
| F9 NIT (receipt format's version) | **fixed** | §5's version rules: "`BoundFrame` (a receipt's format rides its version)"; §6.2: `receipt_version` is the receipt-vocabulary version. Both are in the bound lane's key. |
| F10 NIT (migration stated twice) | **fixed** | §6.3 now says only "Older headers migrate (`sim_core.md` §14)". |
| F11 NIT (`bodies.md` §6.1) | **fixed** | "A vocabulary-v0 log …; an older format migrates first". |
| F12 NIT (v0 golden can't replay) | **fixed** | Checklist "Step 5a": the `registry` digest moves, so `v0/` is refused `content_mismatch: registry` on replay. |

## Contract table (the fold's changes only)

| Contract | Owner section | Producers and consumers outside the hunks: before, then after |
|---|---|---|
| Tick line `{…, lanes, lane_chains}`, chain rule, checkpoint cadence | `sim_core.md` §14 | Before: `intent_log.tick_line` and `_TICK` (five members, closed), `recorder._TICK_LINE_BYTES` (fixed), and `replay` comparing `Ending` only. After: all of them are 5a's to change. `_TICK` needs the two members, which are nullable. `replay` must compare the combined hash beside `Ending` and "go on" past a lane difference, because today it returns at the first `Ending` mismatch. |
| Lane digest per tick in `TickReport` | `sem_stimuli.md` §5 (the encoding), `sim_core.md` §2 (that it is carried) | Before: no consumer. After: the recorder (chains), replay (compares). There is no scheme name (D1). |
| Header `sem.lanes` as per-lane entries; `binding_vocabulary` | `boundaries.md` §6.3 | Before: `SEM_SLOTS.lanes: Digest`, `SEM_SLOTS.vocabulary: Digest`, `EMPTY_SEM`, `recorder.header_of` (writes `EMPTY_SEM`), and `replay` (compares with `EMPTY_SEM`). After: all are 5a's. The entry's encoding is unstated (D1), and so is the form with no rows (D2). |
| v0 → v1 migration | `sim_core.md` §14 | `Format.read` migrates the header only. `read_log`'s one-form check today runs on the migrated document, so it must move before migration, as §14 now says. The `sem` slot mapping is incomplete (D6). |
| Golden directories | `sim_core.md` §12 ("the newest directory") | Every brief that re-records now agrees with it. The known gap's measurements still describe `v0/` (D8). |
| Slot policy (reported, refused, inexact) | `sem_stimuli.md` §5 | `Replay.sem` and `Replay.exact` gain a lane input. Naming a lane depends on a checkpoint line existing (D4). |

## New findings

### D1. SHOULD-FIX: `sim_core.md::§14` and `boundaries.md::§6.3` leave the new members' encodings unstated, and the lane chain has no scheme name

The owner sections say what the new values are made from, but not how they are written:

- **The header's `lanes` entries.** "each row lane's key by name": a map from name to `{derivation_version, producers}`, or a list? Is `producers` a list of `[law, version]` pairs or a map from law to version?
- **The combined `lanes` member.** "hashes all chains in header order": the hash's output form is not given. Is it 64 lowercase hex like `digest`, or a prefixed digest? Is the input the bare concatenation of the 32-byte chains?
- **`lane_chains`.** "lists them by name": a map from name to hex, or a list?
- **"Header order".** For a map it is only c14n's code-point key order. For a list it is whatever order the writer chose, for example registry order, so adding a row in the middle reorders every combined hash.
- **No scheme name.** §9's digest has a scheme in the header (`tick_digest: sha256/raw-1`) that the reader refuses by name ("Its reader refuses unknown versions and digest schemes"). The lane digest ("§9's members with values as int64 quanta of the row's quantum") and the chain rule have none. They are engine-wide, not per row, so no `derivation_version` covers a change to them.

**Failure scenarios.**
- A later change to how lane rows are encoded (say, site index width) leaves every key equal and moves every chain. Replay then reports "inexact, lane X, tick 1" on every old log. That reads as a determinism break, not a format change, and it is the same shape as round 1's F9.
- Separately, 5a's committed hex fixture (checklist "a toy lane's digests and chains over three ticks, in hex") then becomes the only statement of the bytes. A test fixture is not the contract's owner.

**Fix (unverified).** State at §14 (and §6.3 for the header entry) each member's JSON form, the combined hash's input and output form, what "header order" means, and a scheme for lane digests and chains, recorded in the header and refused by name like `tick_digest`.

### D2. SHOULD-FIX: `boundaries.md::§6.3` gives no single form for "no lanes" in the header

§14 says the tick line's `lanes` and `lane_chains` "are both null without lanes", and the v0 migration leaves the header's `sem.lanes` null. But §6.3 lists `lanes` among the slots filled now, not among those "null until `phase1/agents`". The 5a brief (items 1 and 4) calls it "the empty set in every shipped world". So a v1 header for a world with no rows could carry either `null` or an empty map or list.

**Failure scenario.** The recorder writes `{}` for a shipped world. A migrated v0 header, or a hand-written v1 log, carries `null`. Both pass `read_log`'s one-form check, because each round-trips its own document. They are two forms of one header. `Replay.sem` (`_differ(log.header.sem, world's slots)`) then reports `lanes` as differing on a log whose world is identical. Or, if the fix is to normalize in the comparison, that becomes a special case in the replay path.

**Fix (unverified).** Pick one form at §6.3. Either null means no rows, and the writer never emits empty, or an empty collection is required and the migration writes it, so the reader refuses the other form.

### D3. SHOULD-FIX: `sim_core.md::§14` doesn't say what the reader refuses in `lanes` and `lane_chains`

§14 states the writer's cadence ("on a segment's first published line and 100 or more ticks after the last that did, else null"). The checklist adds one reader check: "refuses a lane chain the header doesn't list". Unstated:
- Does the reader refuse `lane_chains` that is present when not due, or null when due?
- Does it refuse a checkpoint line whose names don't match the header's lanes exactly (a missing lane, not just an extra one)?
- Does it refuse a checkpoint line whose `lanes` isn't the hash of its own `lane_chains`?
- Does it refuse a non-null `lanes` on an unpublished or rolled-back line, or a null one on a published line when the header has lanes?

`_TICK` today only types its members, so a closed schema with two nullable members would accept all of these.

**Failure scenario.** A log with a hand-edited checkpoint, or a recorder bug that skips a checkpoint, is accepted. Replay then names the lane from `lane_chains` that disagree with the combined hash it named the tick from. That gives two statements of one tick's state, and nothing refuses the inconsistency. The bug report points at the wrong lane.

**Fix (unverified).** List the reader's refusals at §14, one clause each, with a gate row and a test per path. This is a trust boundary: logs are held by others, per O123.

### D4. SHOULD-FIX: `sem_stimuli.md::§5` and the 5a checklist promise to name the lane, but the format can name it only at a later checkpoint

The combined hash lets replay name the first tick that differs. Only `lane_chains`, written about every 100 ticks, can say which lane. Replay holds its own per-lane chains but sees only the log's combined hash until the next checkpoint.

**Failure scenarios.**
- A bug-report log ends, by crash (the last line is `rolled_back`, with null lanes) or by its tail, fewer than about 100 ticks after the first difference. With two or more lanes, replay knows the tick but cannot name the lane.
- When any key differs, or a lane is in one header only, §5 already says the first tick is named only "when every key matches". Every other lane's divergence is then located only to its checkpoint interval.

The checklist's N-F5 plant uses one toy lane, so it passes and hides this. §5's "names … the lane" overstates what the format carries.

**Fix (unverified).** State at §5 what replay names when no later checkpoint exists (for example, "the lane, when a later checkpoint shows it; otherwise the tick alone"), and add a checklist plant with two lanes and a log that ends before the next checkpoint.

### D5. SHOULD-FIX: `recorder._TICK_LINE_BYTES` stays a fixed bound, but from 5a a checkpoint line grows with the lane count

§14 keeps "the log at most 64 MiB, … also enforced by the writer". The recorder checks `size + _TICK_LINE_BYTES` against `MAX_LOG_BYTES`, using a constant computed from the five-member line. From 5a a checkpoint line carries every lane's name and 64-hex chain, roughly name + 69 bytes each. The checklist moves the measurement against `_TICK_LINE_BYTES` to "The agent line's PR", but 5a's own toy row already writes such lines.

**Failure scenario.** Near the cap, a checkpoint tick passes the writer's estimate and the log ends over 64 MiB. Its own reader then refuses the bug report the recorder just wrote. With one toy lane the error is about 100 bytes, so it hits only at the boundary. With many lanes it is kilobytes.

**Fix (unverified).** Add a checklist "Step 5a" item: the writer's tick-line bound is a function of the header's lanes, the longest of a plain line and a checkpoint line, with the existing bound test extended to a header with lanes.

### D6. SHOULD-FIX: `sim_core.md::§14` "Versions": the v0 → v1 migration's `sem` mapping is incomplete

§14 says only that tick lines gain null lanes and a non-null `sem.lanes` is refused. The v0 `SEM_SLOTS` accepts a non-null digest in every slot, including `vocabulary`, which §6.3 renames `binding_vocabulary` in v1. Unstated:
- the rename, in the migration;
- what happens to a v0 log whose `vocabulary`, `rows` or `id_maps` is non-null. These are valid v0. Do they carry across, which is a type change for `rows` if v1 types it per row, or are they refused like `lanes`?

**Failure scenario.** The migration carries `sem` through unchanged. Every real v0 log (all-null) then fails v1's closed `SEM_SLOTS` on the unknown key `vocabulary`, and `read_log` on `v0/alley.log`, the checklist's own test, is refused `bad_shape`. Or the implementer renames silently and drops non-null values the format accepted. Either way it is a behaviour the owner section doesn't state.

**Fix (unverified).** One clause at §14: v0 `vocabulary` becomes `binding_vocabulary`, and any non-null v0 SEM slot is refused `bad_shape`, as `lanes` is. No shipped v0 log fills one, which `tests/fixtures/replay/v0/` can confirm.

### D7. NIT: the checkpoint cadence is worded three ways

- `sim_core.md` §14 and O191 (2): "100 or more ticks after the last that did", an interval of at least 100.
- Checklist "Step 5a": "`lane_chains` every 100 ticks".
- `README.md`'s fold notes: "per-lane chains at least every 100 ticks", an interval of at most 100.

§14 is the owner. A 5a test written from the checklist or the notes that asserts an interval of at most 100 contradicts it on any run with unpublished ticks. **Fix:** cite §14 in the checklist instead of restating it.

### D8. NIT: `known_gaps/replay-across-environments-checks-no-outcome-class.md` attaches `v0/`'s measurements to `v1/`

The fold made the gap name "`v1/alley.log` from 5a". The same paragraph keeps "Measured so far: the golden's 14 digests are equal under numpy's X86_V2 and X86_V3 … an arm64 recording differs from it in tick 3's digest alone, of 14". Those numbers were measured on `v0/`.

**Scenario.** After 5a re-records the golden, the gap claims cross-environment equality for a file no one measured. **Fix:** say the numbers are `v0/`'s until 5a's re-record is measured, or have 5a remeasure and update them in the same commit as the golden.

## Not found

- No owner section or brief in the fold still says 5b's log is v1, that the tick line has five members, or that `v0/` is the live golden. All such remnants are code and tests for 5a to change: `_TICK`, `tick_line`, `_TICK_LINE_BYTES`, `EMPTY_SEM` in `recorder.header_of` and `replay`, and `INTENT_LOG = Format(…, 0, …)`.
- The fold introduces no second statement of the migration, the slot policy or the golden rule.
- Every new format claim has a writer and a reader on the shipped path (`Recorder`, `read_log`, `replay`). On every shipped world those carry only the null branch, because shipped worlds build no rows (O191 (4)). The non-null path runs on shipped code under the test-only row. The owner chose this knowingly, so it is no finding.

## Summary

There are no BLOCKERs, six SHOULD-FIX findings (D1 to D6) and two NITs (D7, D8).
- Round 1: eleven findings are fixed (F1, F1b, F2, F5, F7 to F12). F3 is fixed for the cost, with its writer bound left open as D5. F4 is deferred to the step that builds the first per-NPC lane. F6 is fixed at the contract level.
- The new findings are all contract-statement gaps in the text the fold added: encodings, the reader's refusals and the migration's slot mapping, plus one overstated claim (D4). Each is fixed by a clause in its owner section or a checklist item, with no redesign.
