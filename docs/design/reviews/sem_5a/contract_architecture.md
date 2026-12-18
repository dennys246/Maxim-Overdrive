# Architecture, contract round

Reader: Architecture. Diff: `git diff origin/main...60f2658` (c86bb67 records O191; 60f2658 edits the contract). I only read files. I ran nothing that writes.

## Verdict

The per-lane direction is sound: lane keys sit in `sem_stimuli.md` §5, slot meanings in `boundaries.md` §6.3 and the format in `sim_core.md` §14. The author was right to keep the slot list at §6.3 rather than §5. Four problems remain:

- One edited sentence in §5 contradicts the world part.
- The judgement on a differing lane chain is unstated.
- The per-lane header shape only fits row lanes, so `phase1/agents` inherits a format bump.
- A word-budget cut removed the only header statement of F15's `derivation_version`.

The tick line's new `lanes` map also changes the log's 64 MiB budget, and nothing states its cost. No finding is a BLOCKER on its own, but A1 to A4 should fold before code. Each one changes what the code does.

## Findings

### A1 SHOULD-FIX: `sem_stimuli.md::§5` says an unbound row's law swap keeps goldens green; the world part refuses it

**Text:** §5's edited bullet says: "Adding a row, or an unbound row's law swap, keeps goldens green."

**What the tree does:** the law tuple is the world part's `laws` (`intent_log.py::WORLD_KEYS`). `replay.py::replay` refuses any difference there with `CONTENT_MISMATCH` before it steps a tick (lines 56–59). The registry digest covers every `Field` and `Input` (`simulation.py::identity`, lines 186–193), so a change to declared reads or writes is refused the same way. A law upstream of a body row also writes `body_points`, which is digest member 8 (`sim_core.md` §9).

**Consequence:** a law swap is refused at the header, or turns red at the tick digest. It never stays green. The `producers` part of a lane key can never decide a replay outcome, because every change it encodes is refused first. Until `rows` exist, only a `derivation_version` bump can change a lane key without a refusal. The brief's item 5 relies on exactly that.

**Failure scenario:** the tissue law ships v2 while no NPC binds `tissue_temperature`. §5 promises the golden stays green. Replay refuses with `content_mismatch: laws`. Whoever reconciles the two will be tempted to move `laws` out of the world part, which would weaken tier-1 replay.

**Fix (unverified):** drop "or an unbound row's law swap". Also say that `producers` names which lane a law change reached and does not let a replay continue past one.

### A2 SHOULD-FIX: `sem_stimuli.md::§5` does not say what a differing chain under an unchanged key does

**Text:** §5 now says replay "compares lanes whose key is unchanged, naming its first differing tick, refuses when a changed lane is one an NPC bound … and reports the rest."

**The gap:** it says what happens to a changed key. It doesn't say whether an equal key with a differing chain fails the replay or is only reported. It also doesn't say whether an environment mismatch downgrades that check, as §6.3 downgrades the tick digest. Lane values are reductions of world state through stimulus code. A change to a stimulus model that skipped its version bump moves the lane and not the world digest, so the lanes are the only detector for that drift.

**Failure scenario:** the 5a code records the difference in `found["sem"]`. `Replay.ok` doesn't read it, and a nondeterministic reduction passes tier-1 replay.

**Fix (unverified):** state at §5 that a chain mismatch under an equal key is a replay failure, like a tick-digest mismatch, with the same environment downgrade.

### A3 SHOULD-FIX: per-NPC lanes don't fit the header's per-lane entries

**Where:** `sem_stimuli.md::§5` and `boundaries.md::§6.3`.

**Text:** §5 says "the header lists the keys, each tick line the chains". §6.3 says "`lanes`, each lane's key by name". O191 (2) fixes the entry as `(name, derivation_version, producers)`.

**The problem:**
- The events lane and the bound lane are per NPC. An NPC joins after the header is written.
- The bound lane's key is `(npc_key, BoundFrame version, receipt-vocabulary version, bindings_digest, reduce version, bound row keys)`, which is not the header entry's shape.
- Checklist "The agent line's PR" already says that key is "logged with the bindings", which means on `join`, not in the header. So the contract text and the checklist disagree.
- Nothing names how a per-NPC lane is keyed in the tick line's `lanes` map, or how it avoids colliding with a row-lane name.

**Failure scenario:** `phase1/agents` finds that header v1 can't hold its lanes. It must bump the log again, or put lanes in the header for NPCs that don't exist yet. A replay of a log where an NPC joined at tick 500 then can't name that NPC's lane from the header at all.

**Fix (unverified):** say at §5 that the header lists row lanes, that per-NPC lane keys ride the `join` that creates them, and how a per-NPC lane is named in the tick map. Each is one clause, and it costs 5b and the agent line nothing.

### A4 SHOULD-FIX: the toy-row "first differing tick" plant can't be built in 5a

**Where:** `sem_stimuli.md::§5` and `checklists.md::Step 5a`, "Digest plants".

**The conflict:** a row lane chains `(npc_key, site index, value)` arrays, and §5 now adds "none without an NPC". `npc_key` is `body_key` (§3.1), which 5b defines. 5a has no body, so a toy row has no values, its chain can't differ, and its lane may not even appear in the tick map.

**Failure scenario:** two outcomes, both bad.
- The plant is built with an invented `npc_key` or site set. That is a stand-in, a second binding contract, which the brief forbids for the bound side.
- The plant asserts on an empty chain that can't go red. Under CLAUDE.md, a test that can't fail is a BLOCKER at code review.

**Fix (unverified), either of:**
- state the toy world's empty-NPC behaviour, and move the first-differing-tick plant to the first step with a body and a row (5b at the earliest, realistically the tissue law);
- or state how a toy row's sites are keyed without a body.

The key-change and added-row plants are buildable in 5a.

### A5 SHOULD-FIX: the per-tick `lanes` map's cost against the 64 MiB log budget isn't stated

**Where:** `sim_core.md::§14` and `sem_stimuli.md::§5`.

**What the cut removed:** the earlier §5 said "Stored chains find the first bad *interval*; the first bad tick needs a reference run". That was the cost trade-off. The edit removes it and stores a 64-hex chain per lane on every published tick, still under the 64 MiB log limit, which the writer enforces by refusing the tick.

**Measured today:** a published `tick_digest` line in `tests/fixtures/replay/v0/alley.log` is 143 bytes. At `tick_us` = 100,000 (10 Hz), 64 MiB holds about 470k ticks, about 13 hours, before counting records.

**Estimated, not measured:** v1 has 4 row lanes, plus an events lane and a bound lane per NPC. With 10 NPCs that is 24 entries at about 89 bytes each (`"tissue_temperature":"<64 hex>",`), so about 2.1 KB more per tick. The log's life drops to about 50 minutes.

**Failure scenario:** a co-op session with 10 NPCs hits the writer's refusal before the first hour, because a contract value was never costed.

**Fix (unverified):** state the per-lane cost at §14, or a chain cadence (every K ticks, as the old interval wording had), or a budget the agent line must measure. It may read "measured at step N", but it needs an owner.

### A6 SHOULD-FIX: no stated carrier for chains from the core to the recorder

**Where:** `sim_core.md` (the `TickReport` bullet, §3) and `sem_stimuli.md::§4.1` step 4.

**The gap:** step 4 builds, reduces and digests frames in the simulation lane, in the core. The tick line that holds the chains is written by `Recorder`, in the host. The `TickReport` bullet lists the tick, refusals, effects, digest and work counters, and the diff doesn't add lane chains to it. No section says which object carries them.

**Failure scenario:** 5a's code computes chains in `host/recorder.py` from published frames or a frame view. Reduction and rounding then live in the host. That is a second implementation of §4.1 step 4 and a layer inversion, and it diverges from the core's own digest once `reduce.py` exists.

**Fix (unverified):** name `TickReport.lanes`, computed in the core at step 4, null for an unpublished tick, in the `TickReport` bullet.

### A7 SHOULD-FIX: a word-budget cut removed the only header statement of F15's `derivation_version`

**Where:** `boundaries.md::§6.3`.

**What was cut:** the old "Header v0" bullet ended "`derivation_version` waits for F15". At 60f2658, `boundaries.md` has no occurrence of "derivation" at all (`git show 60f2658:docs/design/boundaries.md | grep -n derivation` prints nothing).

**Why it was contract:** `world_model.md` §8 gives derived fields a `derivation_version` (F15) and hands the header's fields to `boundaries.md` §6.3. O123 lists it among the entries that arrive later by a version bump.

**Failure scenario:** a bump to a derived field's `derivation_version` (flames, `contact`, a sub-cell solid's derivation per `subcell_solids.md`) reaches no header entry. A replay across it fails at a tick digest with no named cause. The only `derivation_version` left near the header is now the row lane's, which is a different quantity with the same name.

**Fix (unverified):** restore one clause in the "Every version" bullet, saying where F15's version goes when it lands. Cut a rationale clause elsewhere to stay within budget.

### A8 SHOULD-FIX: how non-lane slots are judged once filled is unstated, and `constants` holds world physics

**Where:** `boundaries.md::§6.3` and `sem_stimuli.md::§5`.

**The gap:** §6.3 says the slots are "judged by `sem_stimuli.md` §5", but §5 judges lanes only. Once `phase1/agents` fills `stimulus_schema_version`, `receipt_version`, `vocabulary`, `id_maps` or `constants`, nothing says whether a change is reported (O152 (2), still live for these) or refused.

**The layering problem:** several `constants` members are truth constants of world physics, not stimulus metadata: K tolerance and its Ω error, the emitter count, refresh and clustering, and the cutoff floors. All of them shape `body_points` state, which is digest member 8.

**Failure scenario:** a replay built with a different `k_tolerance` passes the header, because the slot is only reported, then fails at some tick digest with no named cause. The same rule ("a world input is refused, by name") is kept for `config` and `laws` but not for these.

**Fix (unverified):** state each filled slot's judgement at §6.3 or §5. Move the world-physics members of `constants` into the world part when they get sources, as `SimConfig` already is. Recording that as an owner question now is enough.

### A9 SHOULD-FIX: what the v0 golden becomes after 5a is stated wrongly or not at all

**Where:** `bodies.md::§12`, `checklists.md::Step 5b` (§12 item), and `docs/known_gaps/replay-across-environments-checks-no-outcome-class.md`.

**The mechanism:** the checklist reserves `contact_exchange` and `radiant_emitters` "in the registry". The registry digest covers every `Field` and `Input`. If either reservation is a registry entry, every v0 log is refused `content_mismatch: registry` after 5a, migration or not. The `per_tick` slot may move `laws` too.

**Consequences:**
- The v0 migration has no log it can make replayable.
- §12's "6c's and 5a's goldens … stay committed as [vocabulary] refusal fixtures" and the checklist's "the v0 and v1 goldens migrate, are refused by vocabulary" are wrong for the v0 golden. It is refused by the registry first.
- The known gap still names `v0/alley.log` as the golden "compared digest for digest".

**Failure scenario:** 5a's code keeps a v0-replays test green only by bypassing the world-part check, or a later reader trusts the known gap's path.

**Verification:** I confirmed the digest's scope in `simulation.py`. I did not confirm that the reservations are `FIELDS` entries; that is a reading of the checklist text.

**Fix (unverified):** state at §14 what a v0 log yields after 5a (refused by name at the world part; the migration serves reading and reporting), and repoint the known gap when `v1/` is recorded.

## NITs

- **N1, `sim_core.md::§14`, `boundaries.md::§6.3`, `bodies.md::§6.1`:** the v0-migrates rule is stated three times. The format's owner is §14. The other two should cite it ("migrates (`sim_core.md` §14)"). As written, an edit to the migration (for example `{}` versus null for a migrated tick's `lanes`) can leave a stale copy.
- **N2, `bodies.md::§6.1`:** the bullet heading says "A v0 log … never migrated", and its body says a format v0 log migrates. In the same bullet, "intent log v2" sits beside K1's vocabulary "v2". Write "a vocabulary-v0 log".
- **N3, `sem_stimuli.md::§5`:** row lanes chain "per published tick", but the bound lane still chains "every tick". Say whether an unpublished tick's `lanes: null` applies to bound lanes too.
- **N4, O191's record:** `owner_section: []`, while O152 and O153 name §6.3 and O191 says its rulings are stated at §6.3 and `sem_stimuli.md` §5. Name §6.3 and consider `also_in` for `sem_stimuli`.
- **N5, `boundaries.md::§6.3`:** the SEM slot `vocabulary` (a binding vocabulary digest) and the world part's `vocabulary` (the action vocabulary, an integer) share a key. A replay report then says "vocabulary" for two different things. Header v1 is the cheap moment to rename the slot (for example `binding_vocabulary`).
- **N6, `checklists.md`:** the new Step 5b bullet ("From the SEM 5a half (O177): the `join` and `leave` records …") sits directly above the existing `join`/`leave` bullet. Merge them. "The agent line's PR" restates §6.3's slot list; citing §6.3 would do.
- **N7, `boundaries.md::§6.3`:** in the toy world, `lanes` is filled from rows while `rows` is null. One slot describes rows that the other says don't exist. Say that `lanes` is computed from whatever rows the build declares, and that `rows` is the agent line's description of them.

## Checked, nothing found

- **Word budgets:** I recounted with `wc -w` on both revisions. `sem_stimuli` 5887 → 5886, `boundaries` 10645 → 10644, `sim_core` 3756 → 3755, `bodies` 5390 → 5386, the review README 445 words. All are as claimed.
- **Cuts with another owner** (A7 excepted):
  - "Replay reproduces the world, never the agents": `boundaries.md` §6.2 states it.
  - Unknown format versions: `sim_core.md` §14's reader refuses them.
  - "Body instances and bindings ride `join`": `boundaries.md` §6.2.
  - Dilation's client path: `npcs_and_sem.md` §5.4 states the host status channel.
  - "Agent state lives outside `Simulation`": `boundaries.md` §7.1, line 550.
  - `sim-clock` reserving lanes and records: now the 5a and 5b rows of §11.1.
  - "The rig is dropped": O123 holds it; it is a negative with no dependant. I'd accept that cut.
- **Slot placement:** I agree with the author: meanings at §6.3 (the header's owner), lane keys and policy at §5, with §5's "the header's stimulus slots are `boundaries.md` §6.3's" kept as the pointer. No contract is stated in both.
- **`receipt_version` (BF4):** §6.2's "names the kinds' version" agrees with the bound lane key's "receipt-vocabulary version" in §5 and with the `receipt.kinds` contract marker.
- **BD3:** stated once, at §4.4. The checklist cites it; no other design restates it (`grep BD3`).
- **O152 amendment:** the index shows "amended by O153; amended by O191"; O191's `amends: [O152]` is present. The policy (unbound reported, bound refused, refusal deferred to the agent line) keeps the replay-reproduces-the-world rule. Nothing in the log says which lane an NPC bound until bindings are logged, so deferring is right and adds no second binding contract.
- **O177 placements:**
  - `join`, `leave`, `body_points` and the lifecycle kinds are in checklist "Step 5b".
  - The bound lane key and its refusal plant are in "The agent line's PR".
  - The `constants` sources and BD3 are in "The SEM stimulus laws".
  - `sem_stimuli.md` §11.1's 5a and 5b rows match.
  - `5b_code.md` line 42 already reads named versions as "the next", so the v1 → v2 shift reaches 5b.
- **Determinism:** the chain from zeros at each segment's start needs no checkpointed state, and replay reruns step 4 in the simulation lane, so lanes stay world-side and need no agent.
