# Bio-faithful integration, contract round

**Reader:** Bio-faithful integration. **Diff:** `git diff origin/main...60f2658` (c86bb67 records O191; 60f2658 is the contract edit). **Read:** CLAUDE.md, the brief `docs/plans/next_steps/sem_5a_half.md`, O177, O191, O152, `reviews/content_identity/delta_bio_faithful.md` (BD3), `reviews/planning_3/round1_bio_faithful.md` (BF-S3), `reviews/intent_log/delta_bio_faithful.md` (D2, D3) and `round1_bio_faithful.md` (BF3, BF4), and the edited sections (`sem_stimuli.md` §4.5, §5, §6.2, §7.1, §11.1; `boundaries.md` §4.4, §6.2, §6.3; `sim_core.md` §14; `bodies.md` §6.1, §12; the checklist sections; the roadmap rows). I also read the known gap `docs/known_gaps/a-region-s-authored-name-reaches-maxim-as-its-entity-s-name.md` and roadmap OD-C16, OD-C17 and OD-C19. For Maxim I read the local clone's `origin/main` ref at `63443874b` (2026-12-17), without fetching, so I can't say whether it is current: `src/maxim/embodiment/tool_bridge.py::generate_tools_for_entity` and `::deregister_entity_tools`. Nothing was run.

**Summary:** two SHOULD-FIX and three NIT. The version move, per-lane typing, `Replay.sem` taking its replaying side from the world, the `constants` rule ("no value is invented") and moving the lifecycle records to 5b all keep their Maxim-facing jobs. The slot policy protects bound lanes only when a lane's key changes. It is silent on the case that matters most for what an NPC lived: a bound lane whose values differ under an unchanged key. BD3's tag names an earning step that this repo's own known gap says the world can't finish alone.

---

## BIO-1 SHOULD-FIX: the slot policy doesn't say what happens when a bound lane's values change under an unchanged key, or when a bound lane disappears

**Where:** `sem_stimuli.md::§5` ("Replay compares lanes whose key is unchanged, naming its first differing tick, refuses when a changed lane is one an NPC in the log bound (from `phase1/agents`), and reports the rest"); O191 item 3; `checklists.md::The agent line's PR` (plant: "a changed bound lane is refused").

**Defect.** "Changed lane" isn't defined. The rule can be read three ways: the key changed, the values changed, or the lane is missing from the replaying world. Only a key change is clearly refused. The other two cases plausibly fall to "reports the rest":

1. **Same key, different values.** A lane's key is `(name, derivation_version, producers)`, and law versions sit in the world part, which refuses any change. With the world part equal, a lane's values can therefore change only when the derivation changed without a `derivation_version` bump (`sem_stimuli.md` §2.1's tag rule: "closing one bumps `derivation_version`"), or through nondeterminism. That is exactly an NPC being fed stimuli it never lived, with nothing to say so. D13 doesn't catch it either: an agent home "records its bound lane keys, refused on a change the load doesn't name", so it compares keys, not values. That leaves the per-tick chain as the only detector, and the text has it report rather than refuse.
2. **A bound lane that disappears** (a row removed or renamed, so its key is gone). "Compared by name" (O191 item 2) finds no partner, and nothing says this case counts as changed.

**Failure scenario.** After `phase1/agents`, a session fixes a rounding detail in a row model and doesn't bump `derivation_version`. The world digest is unchanged, the agent home's D13 check passes because the keys are equal, and a tier-2 rerun of a recorded session replays that NPC against stimuli that differ from tick N onward. Replay prints "lane `skin_warm` first differs at tick N" as a report, among other reports (D2's own warning: a report that always fires is soon ignored), and the rerun goes ahead. What the NPC learned is now attributed to stimuli it never had.

**Fix (unverified).** Define "changed" at §5 as a changed key, a lane missing on either side, or values that differ under an unchanged key. Have replay refuse when any of these hits a lane an NPC in the log bound, and report it for unbound lanes. Name the second and third cases in the agent line's plant as separate tests: "a bound lane absent from the replaying world is refused" and "a bound lane's values moved by one quantum under an unchanged key are refused". Only the third makes the per-tick chains protect what an NPC learned rather than merely localise a difference. If the owner prefers that an unchanged-key divergence be treated as a determinism failure rather than a slot refusal, say which component owns it; either way it must not be a report.

## BIO-2 SHOULD-FIX: BD3's earning step is stated as game-side, but the same channel is already a known gap that "the world cannot close alone"

**Where:** `boundaries.md::§4.4` ("an entity name known without being perceived is ANALOG until the perceiver half covers names"; "Lands: … the perceiver half, names included, with the first NPC body"); `checklists.md::The SEM stimulus laws` (the new BD3 item); against `docs/known_gaps/a-region-s-authored-name-reaches-maxim-as-its-entity-s-name.md` and roadmap OD-C17 (#1971) and OD-C16 Q6 (#1810).

**Defect.** BF-S3 (planning 3) warned that entity names reach an agent through Maxim's tool names and descriptions, not through a percept reduction, so a line-of-sight gate on percepts never covers them. The fold answered with a sentence saying the perceiver half "covers names". That sentence names the intended outcome, not a mechanism, and it doesn't cite the existing record of the same channel. The known gap (2026-12-13) states that `Entity.name` reaches the agent three ways: tool names (`sense_{name}`, `read_{name}_{sensor}`, `{name}_{affordance}`), `entity_name` in tool outputs, and the `structure` target. It also says "the world cannot close it alone": the fix waits on Maxim's answer to how an agent's tools address an entity it wasn't told the name of. BD3 is the visibility half of that same channel. So the earning step, as written, can't be done inside this repo without a Maxim answer, and the ANALOG tag points at a step that can't deliver it. Under CLAUDE.md ("A future bar is tracked, never dropped"; "Without both it is our bug"), a divergence whose closure depends on Maxim needs its Phase 3 item named where the tag lives.

At Maxim `63443874b` (local ref, not fetched), `deregister_entity_tools` exists. So the membrane could mechanically register a carrier's tools when it is perceived and remove them when it is not. Whether churning an agent's tools with visibility preserves what the agent learned about those tools is OD-C19 L1 ("what an agent may act toward and learns about a thing is what its senses delivered", #1970). OD-I14 (#1969, D86) already shows the drop path in this lifecycle leaving `read_*` tools registered. The game-side route exists, but its correctness is an open Maxim question.

**Failure scenario.** The first NPC body lands and the checklist item is picked up. The implementer finds that names arrive through tool registration, not through §4.4's reduction. They then either write a per-tick register/deregister loop whose learning consequences are unasked in Maxim (a workaround in this repo, which "Push back on Maxim" forbids), or they leave the item open. The ANALOG stays on with no gate, the same outcome BF-S3 predicted. Meanwhile two records (§4.4 and the known gap) describe one channel and link to neither.

**Fix (unverified).** At §4.4, cite the known gap and the Maxim items the closure depends on (OD-C16 Q6 on #1810, OD-C17 on #1971, OD-C19 L1 on #1970). Have the checklist item name the route (tool registration from `Entity.name`) and its dependency: "closes when Maxim answers OD-C16 Q6 / OD-C19 L1; until then a strict red gate, with a passing test that the membrane hands the name only while its carrier is perceived, if the game-side half can be built". Alternatively, make the known gap the one owner of the divergence's numbers and trigger, with §4.4 linking to it.

## BIO-3 NIT: "its attribution is accepted" doesn't say what is accepted, and "perceived" is the wrong condition for a name

**Where:** `boundaries.md::§4.4` (the BD3 bullet); `checklists.md::The SEM stimulus laws` ("a name reaches an agent only while its carrier is perceived").

**Defect.** BD3 accepted the attribution because "a maker's mark on an object is a real percept". A mark is a claim its creator chose (`ip_and_licensing.md` §6 item 6: "its creator chose it"), read by sight. Two gaps follow. First, "accepted" can be read as the NPC knowing provenance rather than having read a label. Maxim keys tools, and likely memory, on the name, so the label becomes an identity key with no claim tag; BF6's residual risk sat next to O14's gate 5, which is memory provenance. Second, "while its carrier is perceived" would let an NPC that only feels a crate's warmth in the dark, or hears it fall, learn `vex_made_this`. Perceiving the carrier isn't reading its mark.

**Failure scenario.** The perceiver half gates names on any percept of the carrier. An NPC touching a crate in a dark room learns its maker. That is BD3's own example, still open after the step meant to close it.

**Fix (unverified).** Word the accepted part as "the name is a mark its creator chose, accepted as perceivable text, not as provenance". Word the condition as "only while the mark is legible to the perceiver (a vision row with line of sight, or the name spoken within hearing)", which ties BD3's closure to the vision row (M11/M12, OD-C18 #1967) rather than to "the first body".

## BIO-4 NIT: `receipt_version` now has one meaning, but three names, and the receipt format's own version has no stated home

**Where:** `sem_stimuli.md::§6.2` ("The header's `receipt_version` names the kinds' version"; "Target-dependent kinds return, as a receipt version bump"); `::§5` (the bound lane key's "receipt-vocabulary version"; the version rules' "receipt" format); `boundaries.md::§6.3`.

**Defect.** BF4 is substantively answered, and answered correctly for bio-faithfulness. What an NPC can sense is the kinds, so the slot and the bound lane key should name the kinds' version, and they now agree. The same quantity is still spelled three ways, though: "receipt-vocabulary version", "the kinds' version" and "receipt version bump". Meanwhile §5's version rules still list "receipt" as a format with a version and a gate row, separate from the kinds. A later author can read §6.2's "receipt version bump" as the format version, which is BF4's original failure: kinds change, the slot doesn't.

**Fix (unverified).** Use one term, "receipt-vocabulary version", in §5, §6.2 and §6.3. Say in one clause either that the receipt format's version rides in the `BoundFrame` version, or that it has no header slot because it doesn't change what an NPC senses.

## BIO-5 NIT: "an unbound row's law swap keeps goldens green" can't happen under this header

**Where:** `sem_stimuli.md::§5` (kept in the rewritten bullet).

**Defect.** Law versions are the world part's `laws`, refused on mismatch (`boundaries.md` §6.3; the brief: "a changed law version can't serve: the world part refuses it first"). Any law swap is therefore refused before the slot policy is reached, bound or not. The sentence overstates what the bound/unbound distinction governs: in a world with an unchanged law tuple, the policy bites only on `derivation_version` changes and on unversioned divergence (BIO-1).

**Fix (unverified).** Drop "or an unbound row's law swap", or replace it with "an unbound row's `derivation_version` bump".

---

## Checked, nothing found

- **No number an NPC couldn't sense.** Lanes, chains, the header slots and `constants` are host-side log data. Nothing in the diff adds a value to a `BoundFrame`, a receipt or `SensorReading`. `cell_size_m` is still dropped (the rationale clause was cut, but the rule stands). The receipt kinds' contract line is unchanged.
- **`constants`** stays null as a whole until every member has a derived source, with each member's source step named in the checklist and "no value is invented". This is the right handling for truth constants that would otherwise be guessed.
- **Bound-side deferral.** Before `phase1/agents`, nothing binds. 5b's joins carry null binding tables (O184), so 5b's row lanes can only be reported. The refuse side, its plant and the null meanings of the other slots are one state item in "The agent line's PR". This isn't a perception or learning bar, so no strict red gate is owed now. The deferral has a trigger. BIO-1 concerns what that item must test, not whether it is tracked.
- **`Replay.sem`** compares against the replaying world's slots, not `EMPTY_SEM` (checklist "Step 5a"; the brief's exit grep), which answers D2. Per-lane entries compared by name, plus per-tick chains, answer D3's "which lane changed". The O191 record states the amendment to O152 (2) and appears in the index.
- **v0 migration ("null slots read as no lanes")** is faithful: a v0 world had no NPC, so it had no lanes, and nothing an NPC lived is reinterpreted.
- **Replay never runs agents** is still stated once, at `boundaries.md` §6.2. Cutting its restatement from `sem_stimuli.md` §5 and the `memory_write` rationale loses no contract.
- **Lifecycle records** (`agent_ready`, `agent_failed`) move to 5b under O177, keyed on `body_key`. `sem_stimuli.md` §4.5's table is unchanged, and membership still comes from logged records, never from delivery.
- **§7.1 seams** (`per_tick`, an antisymmetric `contact_exchange`, `radiant_emitters` reserved) don't touch the membrane.
- **BF3** stays with step 7 and the agent line, as the checklist says. It isn't re-deferred silently.
- **Maxim changes implied:** only through BIO-2, and those items already exist (OD-C16, OD-C17, OD-C19). They need citing, not filing. No new Phase 3 item is needed for this diff.
- **Not checked:** whether Maxim's `origin/main` has moved past `63443874b`, since I didn't fetch; and anything in code, because none exists yet.
