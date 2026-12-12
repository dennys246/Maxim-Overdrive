# NPC-authoring note, delta round: Trust boundary

**Reviewed:** `git diff 1ff1b95 170484a` on `phase1/npc-authoring-note`: `docs/plans/npc_authoring_note.md`, O168,
lesson 67, roadmap rows OD-B14 to OD-B17 and the "NPC authoring" section, the foundations plan id list and the
regenerated indexes. Compared against `round1_trust.md`, the fold claims in this directory's `README.md`,
`docs/design/boundaries.md` §5.3 and §6, O14, and Maxim's `docs/plans/grounding.md` read with `git show` at
`c56fb0e03`. Paper review; nothing run.

**Summary:** of round 1's eight Trust findings, 5 fixed, 2 deferred and 1 open. The new text has 0 BLOCKER, 3
SHOULD-FIX and 2 NIT. The main new defect is that the fold states Maxim's `apparatus` as "never credited". Maxim's
own G16, at the cited commit, says that half does not act until a credit flag flips, and the flag is off.

## Round 1 statuses (set from the tree, O25)

| Finding | Status | Reading |
|---|---|---|
| TB-1, shipped home against §5.3 | **fixed** | NA3 "Shipping" and the §5 row say that a home never leaves the machine it was lived on until Maxim's persistence is pickle-free and Phase 4's save format owns the home. Both cite §5.3's row, and §1 restates the gate-to-be. A home that never travels has no foreign-load path, so a digest binding is no longer needed. O168 records the ruling. |
| TB-2, scene speech laundered as lived; no text gate | **fixed** | NA2: actors' lines pass `engine.text.player_text` and O14's line and speaker rules, and they are `reported`. A creator's "meant" note never reaches the agent. "A generator never invents a percept" is gone. One residual is NF-5. A neighbouring channel, written text in the world, is NF-3. |
| TB-3, label as an author field; narrated writes ungated | **open** | First half fixed: "Labels come from the path, never the author. … The engine sets each label" (NA3, O168 Q1). Second half not fixed. Nothing orders seed-memory writes or lived scenes with speech after GL3.B1's labels, the `reported` kind (open in Maxim, OD-B16) and the host's memory gate (OD-A18, §5.3's "memory writes" row). Nothing records that ordering as a known gap with a trigger either. O14's "memory provenance by speaker with a purge path" is still uncited as the same need. NF-1 makes this worse. |
| TB-4, no gate named for a life | **fixed** | NA2 makes the life document a typed, versioned format with its own reader and a §5.3 row, and nothing from the model is written before that gate passes. NA4 now puts the temperament refusal at the host's loader. A sketch reaches only the model. |
| TB-5, persona check unnamed, no B row | **deferred** (author's deferral; reviewer accepts) | §2: "The design names its author (the creator, through the workbench) and the check that refuses a disposition in it." The reason: nothing ships and no code holds the rule. The trigger: NA1's design opens. The wording half (who authors it, and the title reading) is fixed by §2 and O168. The design should also route the persona string through `engine.text.player_text` once creators write it (unverified). |
| TB-6, content safety, privacy, licence | **deferred** (to NA1's design; reviewer accepts) | NA1's owner paragraph: "Content safety, privacy and licence for creator-made NPCs are its to settle before Q5's creator stage opens, with O158 and `ip_and_licensing.md`." NA2 adds O158's ordering for hosted callers. Trigger: before Q5's creator stage. The ruling's Q5 row still names only Phase 9's permissions (CC9), so a reader of the §5 table alone can still take the trigger as met. That residual is NIT NF-4. |
| TB-7, range refusal site | **fixed** | NA4: "the host's loader refuses a value outside its range, as O160 (#125) does for tuning." |
| TB-8, readiness bar ignores hostile input | **fixed** | NA2 adds "an adversarial set that tries to smuggle a disposition into a scene's lines". The forbidden-content half is covered by TB-6's deferral, which has the same trigger. The set has no pass criterion; see NF-5. |

Counts: fixed 5, deferred 2, rejected 0, open 1.

## New findings

### NF-1 (SHOULD-FIX). The fold states `apparatus` as "never credited"; Maxim's G16 says that half is not in force

**Anchor:** `docs/plans/npc_authoring_note.md::NA3` ("a harness or seed-memory write (OD-B3) is `apparatus`, recorded
and never credited"; "A background fact may be written for context, and it can't shape a disposition");
`docs/lessons/67-…::Evidence` ("Maxim's `grounding.md` … labels both `apparatus` …, recorded and never credited");
O168 ("labels … `apparatus`, never credited"); roadmap OD-B16 ("so a written fact is never credited").

At `c56fb0e03`, `grounding.md`'s G16 row ends: "*Under TR20 (G24, 2026-10-24):* the 'never credit' half acts only
once GL3.B1's credit flag flips; until then every writer, `apparatus` included, credits as today and is only
recorded." G24 has GL3.B1 "acts on it only behind the OFF credit flag". The note's own §1 says "G24 acts on
provenance only behind a credit flag, off", yet NA3, O168 and lesson 67 state the strong form as a fact about Maxim.
The trust consequence: the claim that a written fact "can't shape a disposition" is the guarantee that stops typed
content from being laundered as learned. In Maxim as it stands, that guarantee does not hold.

**Failure scenario.** Phase 4's cradle writer seeds a background fact through OD-B3 ("the guild cut your brother's
throat") and trusts NA3's sentence. Until GL3.B1 lands and its flag flips, any reward or pain path that reaches the
episode credits it as it does today. The written fact moves NAc valence toward the guild, which is exactly a typed
disposition that O166 forbids. The lesson then becomes the evidence base for a pushback (`CLAUDE.md`, "Record
lessons") and misquotes the decision it cites.

**Fix (unverified).** In NA3, O168's body (an author's correction, as O168 itself did for O167) and lesson 67, say
"never credited once GL3.B1's credit flag is on (G16 under G24); credited as today until then". Order OD-B3 seeding
of shipped NPCs after that flag, or record the gap with that trigger. This closes TB-3's open half too.

### NF-2 (SHOULD-FIX). A written fact reaches the reply prompt through recall whatever its credit label

**Anchor:** `docs/plans/npc_authoring_note.md::NA3` ("it can't shape a disposition"), `::§2` "What a reader sees"
("answered from recall (OD-B1)"); O168 Q1 ("seed-memory facts are `apparatus`, context only").

Credit is about learning: valences and the forward model. Recall is separate. OD-B1 puts retrieved episodes into
the reply prompt, and nothing in G6, G16 or G24 at `c56fb0e03` filters recall by provenance. A seed-memory fact
labelled `apparatus` is therefore still text the NPC speaks from. "Context only" puts no bound on the language path.
This is round 1's TB-3 failure scenario on the path O168 newly declared safe. It also defeats §2's probe-set bar.
A probe answer drawn from a written fact looks the same as one drawn from a lived episode, unless the bar records
the provenance of each recalled item.

**Failure scenario.** The creator writes "your mentor sold you out" as background context. The player asks "why
don't you trust your mentor?" The NPC recalls the `apparatus` episode and answers fluently, and the §2 bar counts it
a success. The disposition was typed, it reached the prompt, and the bar passed it as lived.

**Fix (unverified).** NA3 states what written facts may do on the recall path. Either recall excludes them, or recall
labels them in the prompt, which would be a Maxim ask, a question for OD-B16 or OD-B1. §2's bar scores only answers
whose recalled items are `experienced` or `reported`.

### NF-3 (SHOULD-FIX). Told content written into the world arrives as `experienced`

**Anchor:** `docs/plans/npc_authoring_note.md::NA2` ("A scene's people, places and objects exist in the NPC's world
or are created through their own gates (EC1; CC7, #125). What scripted actors *say* reaches the NPC as speech …
`reported`"), `::NA3` ("Labels come from the path"); O168 Q1.

The told-versus-lived split is drawn on one channel, speech. A generated scene can also tell the NPC things through
objects: an entity's name, a sign, a letter. Under §2's rule these reach the NPC "through its senses", so the engine
labels them `experienced`. The name gate restricts form, not meaning. `simcore.core.checks.entity_key` only strips,
lower-cases and replaces spaces, and CC7's gates are about objects, not text. Neither `player_text` nor the
`reported` label applies to a name.

**Failure scenario.** The generator proposes a scene with a placard named "guild_men_are_liars" at the dock, and
CC7's gate creates it. The NPC perceives the entity and its name, labelled `experienced`, and the twin method can't
see the claim, because it arrived as a percept. The disposition was typed in through the world.

**Fix (unverified).** NA2 says that any generator-authored string that reaches a percept is told content: the
`reported` kind and the same text gate. Alternatively, names in a life document are drawn from the world's existing
entities and never minted by the model.

### NF-4 (NIT). The ruling's Q5 trigger still omits the deferral NA1 now owns

**Anchor:** `docs/plans/npc_authoring_note.md::§5` Q5 ("creators when Phase 9's permissions allow (CC9, #125; O167,
O168)"); O168 ("the trigger is Phase 9's permissions").

The table is the ruling. Its Q5 trigger names permissions only, while NA1 makes content safety, privacy and licence
a precondition of the same stage. The decision records keep only the narrower trigger, so round 1's TB-6 scenario
survives for anyone reading the ruling rather than the plan.

**Fix (unverified):** Q5's cell adds "and NA1's content, privacy and licence terms".

### NF-5 (NIT). The adversarial set names no refusal it measures, and the scene log is a second LLM-text entry

**Anchor:** `docs/plans/npc_authoring_note.md::NA2` (the readiness bullet, and "Nothing from the model is written to
… a log before that gate passes"); `docs/design/boundaries.md::§6` (`speak` is "the one place LLM-derived text
enters the log").

The set "tries to smuggle a disposition into a scene's lines", but the gates named check characters
(`player_text`), lines and speakers, not dispositions. Nothing says what result counts as a pass: refusal, a
`reported` label, or a twin null. A lived scene's actor lines also enter the run's intent log (NA3, "Determinism"),
which makes them a second LLM-text entry point that §6 doesn't list, so they escape §6's redaction rule for bug
reports.

**Failure scenario:** the set is scored as "the model declined" (a quality bar again), and scene lines appear
unredacted in a bug report.

**Fix (unverified):** NA2 names the pass criterion, and says that the design amends §6 to list scene lines alongside
`speak`.

## Checked, no finding

- O168's Shipping ruling agrees with §5.3's wording ("a home loads only from a save this machine wrote, … until
  Maxim's persistence is pickle-free"). The pickle-free precondition is §5.3's own gate-to-be; this round did not check
  whether a roadmap row other than OD-A12 (`AgentHome`) and OD-I3 (one pickle load, fixed) tracks Maxim-wide
  pickle-free persistence. If none does, §5.3's precondition has no owner row (pre-existing, not this fold's).
- OD-B14 to OD-B17 add no input path. The foundations plan's id list matches the new rows.
- O168's correction of O167 Q5 (O14 gates guest talk, not authoring) is accurate against O14's text.
