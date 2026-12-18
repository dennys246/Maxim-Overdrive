# Bio-faithful integration, delta round

**Reader:** Bio-faithful integration. **Diff:** `git diff 551a243~1 551a243 -- . ':!docs/design/reviews/sem_5a/contract_*'`
(the contract round's fold). **Read:** the diff; my round-1 report (`contract_bio_faithful.md`); the README's fold
notes; O191 as folded; `sem_stimuli.md` §3.1 (`BodyFrame`, `BoundFrame`), §5, §6.2; `boundaries.md` §4.4, §6.3;
`sim_core.md` §14; checklists "Step 5a", "Step 5b", "The agent line's PR", "The SEM stimulus laws"; `docs/roadmap.md`
Phase 3 rows OD-C16 to OD-C19 and OD-I14; the known gap
`docs/known_gaps/a-region-s-authored-name-reaches-maxim-as-its-entity-s-name.md`. Paper only: nothing was run and
Maxim was not fetched or read.

**Summary:** round 1's five findings are all `fixed`. The fold's diff adds one SHOULD-FIX and two NITs. The
SHOULD-FIX is in the new chain cadence: it removes the per-lane attribution that BIO-1's refusal depends on in short
segments and in a segment's tail. No BLOCKER.

---

## Round-1 statuses (set by this reviewer, read from the tree at 551a243)

| Finding | Status | Where checked |
|---|---|---|
| BIO-1 (a bound lane with differing chains under an equal key, or a missing bound lane, isn't refused) | **fixed** | `sem_stimuli.md` §5 "Replay compares lanes by name": a lane in one header only, or with a changed key, "is reported, or refused if an NPC in the log bound it"; equal key and differing chains "makes the replay inexact, or is refused if bound". O191 item 3 says the same. Checklist "The agent line's PR" names all three cases ("whose key changed, that is missing on one side, or whose chains differ under an equal key"), each with its plant. The 5a plant ("Digest plants 5a can build") moves a reduction by one quantum under an unchanged `derivation_version` and requires the inexact verdict, planted by comparing no lanes. The contract is right. Its mechanism has a hole the fold introduced; see D-BIO-1. |
| BIO-2 (BD3's earning step is game-side, but the channel is a known gap the world can't close alone) | **fixed** | Checklist "The SEM stimulus laws", BD3 item: names the route ("tool registration keyed on `Entity.name`, whether or not it is perceived"), cites the known gap by id (the file exists), and names the Maxim dependencies OD-C16 Q6 (#1810), OD-C17 (#1971) and OD-C19 L1 (#1970), plus OD-C18 (#1967) for legibility. Every issue number matches `docs/roadmap.md` (OD-C16 row: Q6 posted on #1810 with the region-name evidence; OD-C17: #1971; OD-C18: #1967; OD-C19: #1970, L1 "what an agent may act toward and learns about a thing is what its senses delivered"). §4.4 links to the checklist item rather than restating it, which keeps one owner. The future-bar evidence test is still missing; see D-BIO-2. |
| BIO-3 ("accepted" is unclear; "perceived" is the wrong condition for a name) | **fixed** | `boundaries.md` §4.4: "a mark its creator chose, accepted as text, not provenance". The checklist's condition is now "only while legible (a vision row with line of sight, or spoken within earshot; OD-C18, Maxim #1967)", which ties closure to the vision row and no longer to "the first body". The §4.4 sentence slipped from "reaches" to "known"; see D-BIO-3. |
| BIO-4 (`receipt_version` has three names; the receipt format's version has no home) | **fixed** | `sem_stimuli.md` §6.2: "`receipt_version` is the receipt-vocabulary version"; "Target-dependent kinds return, as a receipt-vocabulary bump". §5's bound lane key says "receipt-vocabulary version". §5's version rules: "`BoundFrame` (a receipt's format rides its version)". `grep "kinds' version\|receipt version" docs/design/*.md` returns nothing. A stale checklist line remains outside the diff; see D-BIO-3's companion NIT, D-BIO-4. |
| BIO-5 ("an unbound row's law swap keeps goldens green" can't happen) | **fixed** | `sem_stimuli.md` §5: "A law change is refused by the world part first; `producers` say which lanes it reaches (D13). Adding a row keeps goldens green." |

---

## New findings on the fold's diff

### D-BIO-1 SHOULD-FIX: per-lane chains at "100 or more ticks" leave a bound lane's divergence unattributable in short segments and in each segment's tail, so the refuse-if-bound rule can't be applied

**Where:** `sim_core.md::§14` ("`lane_chains` lists them by name on a segment's first published line and 100 or more
ticks after the last that did, else null"); O191 item 2 ("one at least 100 ticks after the last");
`sem_stimuli.md::§5` ("One with an equal key and differing chains makes the replay inexact, or is refused if bound;
replay names the first tick the combined chain differs, when every key matches, and the lane, and goes on").

**Defect.** Under an equal key, a lane's divergence is detected through the combined `lanes` hash, and it is
attributed to a lane only on a `lane_chains` line. `lane_chains` appears on a segment's first published line and then
no sooner than 100 ticks after the previous one. Nothing writes one at a segment's end, and a log may end mid-tick.
So:

1. In a segment shorter than about 100 ticks, the only per-lane record is the first line's. A divergence after that
   tick shows in the combined chain and in no lane's.
2. In every segment, a divergence after the last `lane_chains` line can't be attributed either.

In both cases replay can't tell whether the lane that differs is bound, and §5 doesn't say what happens. Its rule is
"inexact, or refused if bound". The default reading of an unnamed lane is the unbound path: inexact, and "goes on".
Segments are short whenever restores happen often, since each restore opens one (`boundaries.md` §6.3).

The cadence also has two different statements. The README's fold notes say "per-lane chains at least every 100 ticks"
(a maximum gap). `sim_core.md` §14 and O191 say "100 or more ticks after the last" (a minimum gap, with no upper
bound). Under the second reading an implementation may write `lane_chains` arbitrarily rarely and still match the text.

**Failure scenario.** After `phase1/agents`, an NPC binds `skin_warm`. A row-model rounding fix lands without a
`derivation_version` bump, the case BIO-1 was written for. A player's session restores often, so its segments run
40 to 80 ticks. A tier-2 rerun differs in the combined chain from tick 12 of a segment. No `lane_chains` line follows
in that segment, so replay can't name the lane. It reports "inexact at tick 12" and goes on, and the NPC's rerun is
built on stimuli it never lived. The agent line's plant, "a bound lane's chains differ under an equal key → refused",
passes on a long fixture with a divergence before a `lane_chains` line, so the hole doesn't show in the test. This is
the case BIO-1 closed, reopened through the cadence.

**Fix (unverified).** In §5, one clause: a combined-chain difference that no `lane_chains` line attributes counts as
bound (refused) whenever any lane in the log is bound, and as inexact otherwise. Fix the cadence at "at most 100
ticks apart" in §14 and O191 to match the README. Add a plant to "The agent line's PR": a bound lane's divergence after
a segment's last `lane_chains` line is refused. The other option, writing `lane_chains` on every tick of a segment that
has a bound lane, is a Determinism and cost question I don't rank. Either way, the unattributable case needs a stated
verdict, and it can't default to "goes on".

### D-BIO-2 NIT: BD3's "strict red gate" has no evidence test isolating the game's half, and no Phase 3 row or the known gap names what flips it

**Where:** `checklists.md::The SEM stimulus laws` (BD3 item: "held by a strict red gate until then. Depends on
Maxim: OD-C16 Q6 (#1810), OD-C17 (#1971), OD-C19 L1 (#1970)");
`docs/known_gaps/a-region-s-authored-name-reaches-maxim-as-its-entity-s-name.md` (`gate: 'none'`, `closes_at`
"unscheduled", no mention of BD3 or the checklist item); `docs/roadmap.md` OD-C16, OD-C17, OD-C19 (none names this
gate or its flip).

**Defect.** CLAUDE.md ("A future bar is tracked, never dropped") asks for three things when a bar waits on Maxim:

1. A strict red gate naming the Phase 3 item. The item has this.
2. A Phase 3 row with the trigger that flips the gate. None exists: the three rows cite the known gap's evidence, but
   none names BD3's gate.
3. A separate, passing test that isolates the cause. Here that is a test that the membrane withholds what it
   controls: `entity_name` in tool outputs and the `structure` target while the mark isn't legible. Absent.

"Without both it is our bug." My round-1 proposed fix carried the evidence test, and the fold kept only the gate. The
known gap and the checklist item describe the same channel, and the link runs one way only: the gap's `closes_at`
still reads "the first that does must close it", with no reference to the BD3 item or its gate.

**Failure scenario.** The first-body step writes the strict red gate on "a name reaches the agent only while legible"
and stops. The gate stays red. When Maxim answers #1810 Q6, nothing says which of the three routes is the game's to
withhold, or whether the game's two are already withheld. The next session can't tell whether the red is Maxim's or
ours, which is the ambiguity the rule exists to prevent.

**Fix (unverified).** Add to the checklist item: "and a passing test that the membrane hands `entity_name` and the
`structure` target only while the mark is legible; the gate flips when Maxim answers OD-C16 Q6". Add one clause to
the known gap's `closes_at` naming the BD3 item. Add one phrase to the OD-C16 row's status naming the gate as Q6's
flip. Each is a citation, not new contract.

### D-BIO-3 NIT: §4.4 says a name is "known only while legible", which forbids an NPC remembering a mark it once read

**Where:** `boundaries.md::§4.4` ("**an entity name known without being perceived** is ANALOG until it is known only
while legible"); compare checklist "The SEM stimulus laws" ("a name reaches an agent only while legible").

**Defect.** The checklist's condition is about delivery ("reaches"), and that is faithful: a mark is read when it is
legible. §4.4's condition is about knowledge ("known"), and knowledge outlives the percept. An NPC that read
`vex_made_this` on a crate in daylight knows it in the dark, as a person does. Taken literally, "known only while
legible" means the name is withdrawn when the mark goes out of sight. With names carried by tool registration, that
reads as deregistering the entity's tools when it isn't seen. Whether an agent keeps what it learned about a thing's
tools across that churn is OD-C19 L1 (#1970), open in Maxim, and OD-I14 (#1969) already shows the drop path leaving
`read_*` tools behind.

**Failure scenario.** The first-body implementer follows §4.4, the owner section, over the checklist. They build
per-tick register and deregister keyed on legibility, which answers OD-C19 L1 in this repo by mechanism. The NPC also
loses the ability to address a crate it remembers but can't currently see. That outcome is unfaithful, and it is a
workaround of an open Maxim question.

**Fix (unverified).** In §4.4, change "until it is known only while legible" to "until it reaches the agent only
while legible". This makes it word-for-word with the checklist, with no change in length.

### D-BIO-4 NIT: the agent line's version item still lists a "receipt" format and plants "bumping the receipt version"

**Where:** `checklists.md::The agent line's PR` ("Versions and gate rows: binding table, `BoundFrame`, receipt,
`welcome`, `step_output` (W13); replay refuses an unknown format version by name, planted by bumping the receipt
version (W11)"). This line isn't in the diff, but the fold made it stale.

**Defect.** The fold's §5 drops the receipt as a separately versioned format ("`BoundFrame` (a receipt's format rides
its version)"). §6.2 now uses "receipt-vocabulary bump" for the kinds. The checklist still asks for a receipt gate row,
and plants "the receipt version", which can now be read as either the vocabulary or a format that no longer exists.
That is BIO-4's ambiguity, moved from the design into the step's checklist.

**Failure scenario.** The agent line plants W11 by bumping `receipt_version`, the vocabulary. Replay then refuses by
"format version", the bound lane key also changes, and the plant passes for the wrong reason. Or the implementer adds
a receipt format version that §5 says doesn't exist.

**Fix (unverified).** Edit the line to "binding table, `BoundFrame` (receipts ride it), `welcome`, `step_output`",
and plant W11 by bumping the `BoundFrame` version.

---

## Checked, nothing found

- **What an NPC can know without perceiving it.** The fold adds no NPC-facing value. The new `TickReport` lane digests
  are host-side, and `sim_core.md` §2 still says no stimulus or wire path reads `TickReport` (the receipt cross-
  reference moved to `sem_stimuli.md` §6.2, unchanged). The test row's probe points are test-only, "fixed at
  construction", and "shipped worlds build no rows" (O191 item 4). They are no NPC's sensor and never reach the
  membrane. Per-NPC lanes start at `join`, so nothing is chained for an NPC before it exists.
- **`constants` joining the world part** once a member shapes world state (§6.3, O191 item 5): right. A truth constant
  that changes physics should refuse, not report. "No value is invented" is unchanged.
- **Cut rationale.** "Painless 90 °C wood hurts at 0.4–2.35 s" left §7 and survives in the checklist (line 973,
  with its planted red case). "A body feels no refusal of a pathway it lacks" left §6.2. The rule it justified
  (`no_regulation` stays `accepted`) stands, so no contract was lost. The `thought_cancelled` and `"actor": 0`
  rationale cuts in `boundaries.md` §5.3 aren't on this lens's ground.
- **Workarounds of Maxim.** None in the diff. BD3's route is named together with its Maxim dependencies, rather than
  being solved game-side. The test row is a game verification device, not a stand-in for a Maxim capability. No new
  Phase 3 item is needed. D-BIO-2 asks for citations on existing rows only.
- **Lifecycle records and `join`/`leave` moved to 5b** (checklist "Step 5b", `contracts.md`'s `record.kinds`):
  consistent with O177. Membership still comes from logged records.
- **v0 and v1 migration:** a v0 world had no NPC and no lanes, so reading null lanes reinterprets nothing an NPC
  lived. A v0 header with non-null `sem.lanes` is refused (`bad_shape`) rather than guessed.
- **Not checked:** Maxim's current `origin/main` (this round reads paper only), and whether OD-C16 Q6 has an answer on
  #1810 since 2026-12-13.
