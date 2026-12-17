# Determinism and replay, delta round

Diff read: `git diff 551a243~1 551a243 -- . ':!docs/design/reviews/sem_5a/contract_*'`, against O152, O153, O191 as
folded, `sim_core.md` §9 and §14, `sem_stimuli.md` §1's row table and §5, `world_model.md` F15, and
`src/simcore/core/simulation.py::Simulation.step` at the same commit. I ran nothing and edited nothing but this file.

**Summary:** round 1: 7 fixed, 1 deferred, 2 open (both NITs). New: 0 BLOCKER, 3 SHOULD-FIX, 3 NIT. The chain is now
determined to the byte in structure. What the fold does not deliver is the ruling's promise to *name the lane*: the
100-tick interval leaves lanes unnamed in short runs and at a segment's tail, and the one plant that should prove the
per-tick combined chain can pass without it.

---

## Round-1 statuses

| Finding | Status | Where checked |
|---|---|---|
| D1 (equal key, differing chain: no verdict) | **fixed** | `sem_stimuli.md` §5, "One with an equal key and differing chains makes the replay inexact, or is refused if bound … and goes on"; O191 (3); checklist step 5a, second bullet ("a differing chain under an equal key making the replay inexact, with the lane and tick named") |
| S1 (chain bytes unspecified, no fixture) | **fixed** | `sem_stimuli.md` §5 ("encoded as `sim_core.md` §9's members with values as int64 quanta of the row's quantum"), which settles the `<U` key and `-0.0` problems; `sim_core.md` §14 (the step `SHA-256(last chain ‖ TickReport digest)`, 32 zero bytes per segment); checklist step 5a, first bullet (the format fixture in hex). Residues are N-new-1 |
| S2 (`producers` unreachable; plant can't fail) | **fixed** | `sem_stimuli.md` §5 strikes the law-swap sentence ("A law change is refused by the world part first; `producers` say which lanes it reaches (D13)"); the checklist's one-quantum plant moves to the reduction with world digests asserted equal, and the two-hop plant is labelled a key test. A sibling of S2 is now open as SF-new-2 |
| S3 (v0 golden's fate, regeneration overwrites) | **fixed** | checklist step 5a, third bullet: `v0/` byte-identical as the reading fixture, refused `content_mismatch: registry`; `v1/` on ubuntu-26.04; regeneration writes the newest directory; the known gap names `v1/`; the 5b, 6.1b, chemistry and budget briefs say "newest directory, never an older one" |
| S4 (migration under-defined) | **fixed** | `sim_core.md` §14 "Versions": identity at the line's own version, null lanes, non-null `sem.lanes` refused `bad_shape`; the checklist adds its gate row. S4.2's `{}` against `null` is moot: `lanes` is now one hash, null without lanes |
| S5 (lane set; NPC source) | **fixed** | `sem_stimuli.md` §5 (a lane on one side only is reported, or refused when bound); checklist ("the reader refuses a lane chain the header doesn't list"); "Per-NPC lanes are keyed on `join` … and logged from then"; the test row passed at construction to both worlds is the owner's O191 (4). It is not silent: the replaying world's header lacks the row's lane, so it is reported. One residue is N-new-2 |
| N1 (transient lane difference; chain owner) | **open** (NIT) | The owner is settled: the core digests, the log chains (§14). The unpublished-tick half isn't. `Simulation.step` returns no `TickReport` when publication raises, so that tick's lane digests are never chained. A lane difference confined to that tick is lost, not deferred, unlike the world digest, whose state carries forward. Nothing says so |
| N2 (non-law writers out of the closure) | **open** (NIT) | §5 still reads "the closure over the laws' declared reads and writes" with no reason given for excluding the applier, topology and construction. Harmless: their behaviour is versioned in the world part |
| N3 (tick-line size bound) | **deferred** | checklist "The agent line's PR": "the tick line's bytes with per-NPC lanes, measured against `_TICK_LINE_BYTES` before the budget is set". Trigger: the agent line. 5a's writer still needs a bound for `lane_chains` with test rows; it is computable from the header's lane count |

---

## New findings

### SF-new-1 (SHOULD-FIX). The lane often can't be named: a difference after the last `lane_chains` line, or several in one interval, has no attribution
`sim_core.md::§14` ("`lane_chains` lists them by name on a segment's first published line and 100 or more ticks
after the last that did"); `sem_stimuli.md::§5` ("replay names the first tick the combined chain differs, when every
key matches, and the lane"); O191 (3) ("naming the lane and tick").

The log carries per-lane chains only on a segment's first published line and then at most once per 100 or more
ticks. After the combined `lanes` first differs at tick T, replay can name the lane only from the **next**
`lane_chains` line, which may not exist:

- **Short runs.** The committed golden has 14 tick digests. A run under 101 ticks carries `lane_chains` once, on its
  first line, so a difference starting at tick 2 or later is never attributed.
- **The tail.** A segment or log that ends, or that `restore` closes (the new segment's chains restart from zeros),
  before the next `lane_chains` line leaves the difference unattributed.
- **The world digest stops first.** If the world digest's first difference stops the replay before the next
  `lane_chains` line, the lane is unnamed even though the lanes "go on".
- **Several lanes.** If several lanes differ by the next `lane_chains` line, replay sees the set but not which lane
  differed at T. The other lanes' first ticks are bounded only to the interval.

The contract and O191 say replay names "the lane". Nothing says what replay reports when it can't. At 5a the verdict
stays correct (inexact), so nothing passes silently today. The refuse side is where it bites: the agent line must
refuse when a **bound** lane's chain differs. A bare combined difference doesn't say whether the differing lane is
bound, and §5 gives no rule for that case.

**Failure scenario.** An agent-line session of 80 ticks has one NPC with a bound lane, plus unbound row lanes. A
build changes the bound lane's reduction from tick 10. The combined `lanes` differs at 10, and no `lane_chains` line
follows. A build that refuses only lanes it can *name* as bound reports "inexact at tick 10, lane unknown" and
replays a bound NPC's diverged stimulus without refusing it. That is the BIO-1 case the policy was written for.

**Fix options (unverified, for the owner, not designed here):** state that an unattributed combined difference is
reported as unattributed and, from the agent line, refused whenever any lane in the header is bound; or have the
writer add `lane_chains` on the line after a combined value it can't vouch for. The writer can't know that, so the
first option is the one a writer can honour.

### SF-new-2 (SHOULD-FIX). "F15's `derivation_version`s … in the world part, refused on mismatch" contradicts §5's "a changed key is reported", and the checklist's plant depends on which reading wins
`boundaries.md::§6.3` ("Every version: … and F15's `derivation_version`s as they land, in the world part, refused on
mismatch", added by this fold); `sem_stimuli.md::§5` (a lane "with a changed key, is reported"); `sem_stimuli.md::§1`
(a row's `derivation_version` is "the model's version") and §5's "Version rules: F1 and F15 are `world_model.md`
§8's"; checklist step 5a ("its `derivation_version` bumped is reported in `Replay.sem`").

F15 (`world_model.md` §8) is the `derivation_version` of derived **fields** (contact, flames). A row's
`derivation_version` is the stimulus model's version, a lane-key member, and §5 ties rows' versions to F15 by name.
Read literally, the new §6.3 sentence puts every row's `derivation_version` in the world part. Then a bumped row
version is refused `content_mismatch` before any tick, the reported side of the slot policy can be reached only by
adding or removing a row, and the checklist plant ("bumped is reported in `Replay.sem`") is red the moment it is
built. This is S2's unreachability again, moved from `producers` to `derivation_version`. Read the other way, a
derived field's version and a row's version share a name and an F-number but are judged oppositely, and a builder has
no text to say which is which.

**Failure scenario.** The 5a author follows §6.3 and adds the test row's `derivation_version` to the world part. The
plant goes red. The cheap repair is to drop the plant or exempt "test rows", a band-aid. Or the author follows §5 and
leaves it out, and then, when a real derived field (`contact`) gets F15 versioning in the world part, a later reader
applies the same rule to rows.

**Fix (unverified):** say in §6.3 that the sentence means derived *fields'* versions, and that a row's
`derivation_version` lives only in its lane key (`sem_stimuli.md` §5).

### SF-new-3 (SHOULD-FIX). The one-quantum plant can pass with the per-tick combined chain ignored
`docs/plans/checklists.md::Step 5a, "Digest plants 5a can build"` ("Its reduction moved by one rounding quantum …
makes the replay inexact, naming the lane and its first differing tick … plant: compare no lanes, and it goes
green").

The plant removes **all** lane comparison. It doesn't remove the per-tick combined `lanes` alone. If the toy row's
reduction differs from tick 1, as a reduction changed at construction does, the first differing tick is the
segment's first published line, which also carries `lane_chains`. A build that never compares the combined `lanes`
and compares only `lane_chains` lines then names the right lane and the right tick, and the plant stays green. The
combined chain is the only mechanism that names a tick between `lane_chains` lines, and nothing proves it.

**Failure scenario.** A build compares `lane_chains` only (simpler: no combined hash to recompute). A reduction
regression that starts at tick 40 of a 300-tick run is reported at tick 101, sixty ticks late. The bisection the
first-tick contract exists for starts in the wrong place, and every test is green.

**Fix (unverified):** make the reduction change start at a tick strictly between two `lane_chains` lines (a toy
reduction keyed on the tick, or a probe value that crosses a quantum at tick k), assert that exact tick, and add the
plant "compare only `lane_chains`", which must go red. The plant's wording also reads backwards: the replay goes
exact, and the *test* goes red. Say "and the test goes red".

### N-new-1 (NIT). Residual byte questions the format fixture should pin
`sim_core.md::§14`, `sem_stimuli.md::§5`; checklist step 5a ("a toy lane's digests and chains over three ticks").

- Is `‖ its TickReport digest` the raw 32 bytes or the 64-character hex?
- How are the combined `lanes` encoded: the raw chains concatenated in header order, or with names or lengths? Is
  "header order" the name-sorted order?
- What is the rounding rule to int64 quanta (`rint` half-to-even, or floor)?
- Where is "the row's quantum" declared? It is not in the lane key, so a quantum change without a
  `derivation_version` bump shows only as an inexact replay. That is safe, but say it.
- What is a probe point's "site key"?

A one-lane fixture pins none of the combined encoding or its order. Make it at least two lanes, with the combined
`lanes` and a `lane_chains` line in hex, and include a value at a rounding tie.

### N-new-2 (NIT). The reader holds neither `lane_chains`' placement nor its completeness
`sim_core.md::§14`; checklist step 5a ("the reader refuses a lane chain the header doesn't list").

Line identity checks each line alone, so a log whose writer skipped a `lane_chains` line at the rule's tick, or listed
only some header lanes, reads clean. Replay then attributes later, or never, with no refusal. The fix is a reader
check that `lane_chains` appears exactly where the rule puts it and lists every header lane, each with a plant.
Related: the README and checklist say "at least every 100 ticks" or "every 100 ticks", which reads as a *maximum*
gap. §14's rule ("100 or more ticks after the last") is a *minimum* gap with no maximum once unpublished ticks
intervene. §14 is the owner, so the restatements should link to it instead.

### N-new-3 (NIT). The unpublished tick, again
`sim_core.md::§14`. "A lane's chain is SHA-256(last chain ‖ its `TickReport` digest)" no longer says "per published
tick", and `Simulation.step` returns no `TickReport` when publication raises. So the chain implicitly skips that
tick. That is deterministic, since both sides share the status, but a builder who computes lane digests in step 4 and
caches them could chain them anyway. State "advances only on ticks with a report" (round-1 N1, still open).

---

## Questions asked, answered

- **Is the chain fully determined?**
  - Start: 32 zero bytes per segment. Determined.
  - Segment: restarts at each restore. Determined.
  - Order: sites by site key; the combined chain in header order. Partly determined; see N-new-1.
  - Encoding: §9's conventions, values as int64 quanta. Determined in kind; residues in N-new-1.
  - Quantum: the row's, but undeclared where (N-new-1).
  - Advance: implicit (N-new-3).
- **Can replay name the first differing tick and the lane?**
  - The tick: yes, per published tick, but only when every lane key matches. Otherwise it is bounded to a 100-tick
    interval, and §5 doesn't say what is reported then; folded into SF-new-1.
  - The lane: only when a later `lane_chains` line exists inside the stepped range, and only as a set (SF-new-1).
- **Can each plant go red?**
  - The `EMPTY_SEM` plant: yes.
  - The two-hop key test: yes, as a unit test.
  - The unlisted-lane refusal: no plant is named (N-new-2).
  - The one-quantum plant: red only if all lanes are ignored, not if the combined chain alone is (SF-new-3).
  - The `derivation_version` plant: may be unbuildable as written (SF-new-2).
- **Are the golden rules consistent with O152 and O153?** Yes.
  - `v1/` is recorded on ubuntu-26.04 on the locked stack (O153 (2)), and its digests are asserted only where the bit
    entries match (O152 (4), the known gap).
  - `v0/` stays committed and is refused by `registry`. That honours "goldens regenerated only on a recorded change"
    without rewriting an old directory.
  - O152 (2)'s "reported, never refused" is amended only for bound lanes, by O191 (3) with `amends: O152`, and the
    refuse side is deferred to the agent line.
  - The 5b, 6.1b, chemistry and budget briefs agree on "newest directory, never an older one".
  - O153 (2)'s "a move of the pin re-records it" now means the newest directory only. That is implied, and fine.
