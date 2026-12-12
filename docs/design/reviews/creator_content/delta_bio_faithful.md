# Delta round: Bio-faithful integration

**Reviewer:** the round-1 Bio-faithful reader, reading only the fold `git diff 00f73a9 7a2546f` (the note's rewrite,
one roadmap pointer, the new `.po` known gap and its index). Statuses are set from the tree at `7a2546f`, not from
the author's claims (O25). Citations the fold added in this lens were checked against Overdrive `19688e1` and Maxim
`origin/main` `b96c6bc09` in `<maxim clone>`, read only through `git cat-file` and `git show`; nothing was fetched or
run.

**Summary.** Of ten round-1 findings: 8 fixed, 0 deferred, 0 rejected, 2 open (BF2 in part, BF9, a NIT). New in the
fold's text: 0 BLOCKER, 2 SHOULD-FIX, 1 NIT. The new known gap (`.po` Plural-Forms) is outside this lens and was not reviewed here.

## Status of round 1

| Id | Sev | Status | Evidence at `7a2546f` |
|---|---|---|---|
| BF1 | BLOCKER | fixed | CC1: "Appearance NPCs perceive is a physical read-out, never a vocabulary. A colour class handed to SEM reads 'red' in a dark, smoky stall"; "Nothing a law or a receptor reads is a creator-declared label". Q2 now asks the §8.2 question I asked for ("this amends §8.2 so content sets them within engine ranges"). The interim gap (NPCs blind to appearance until a sight row) is not stated plainly; carried as D1, since it lives in Q2's new wording. |
| BF2 | BLOCKER | open, in part | Fixed: CC1 no longer claims a bound it lacks; decoration is "BS3's divergence, named, not 'kept'", and §3 lists BS3 among what changes. Open: nothing says which appearance dimensions decoration may vary; Q2 holds it to the optical properties only "where measurable", and legible text, logos and insignia (the sharpest case, the faction-logo scenario) are not named anywhere. Not deferrable as mechanism: whether a player-legible faction mark may be invisible to NPCs is a BS3 contract question for the owner, so it belongs in Q1 or Q2. See D2 for the narrow fix. |
| BF3 | SHOULD-FIX | fixed | §5: "entity and tool names built from creator names steer action choice through the drive table (`decisions/nac.py`; BF3, lesson 62), so NPCs bind engine kind names only", as a Phase 3 pushback candidate. The Overdrive-side rule has no owner; carried as D3. |
| BF4 | SHOULD-FIX | fixed | CC1, the physical spec bullet: insulation and coverage are in the physical spec "where a law reads it", not the perceivable layer (A3, BF4). |
| BF5 | SHOULD-FIX | fixed | CC5: cyberware "adds no sensor; a new sense is an engine stimulus row with a receptor (BF5)". |
| BF6 | SHOULD-FIX | fixed | CC5: creator animations "play only within the server's current posture, under CC1's bound (BF6, CR-S5)"; CC1's bound clips per fragment to the physical surface. |
| BF7 | SHOULD-FIX | fixed | CC3 "never a percept, never prompt or NPC text outside O14's gates"; CC6 "a detector or trigger reaches NPCs only through fields, never as a designer event (BF7, lesson 4)"; CC7 "zone tags reach NPCs neither as percepts nor as prompt text". The objective-as-NPC-goal clause is absent but CC6's "an objective is an observer ... never a writer" covers the world side; not worth another fold. |
| BF8 | SHOULD-FIX | fixed | §5 now carries the ref, the findings (no asset, marketplace or body-schema system; "body schema" only in `thalamic_relay.md`), M11 and OD-C16 as dependencies; CC7 cites `imagination/trigger.py` and `embodiment/component_index.py`; the draft's location no longer names the slice-2 branch. All five Maxim paths exist at `b96c6bc09`; M11 is `sem_stimuli.md` §9's row; OD-C16 is in the roadmap. |
| BF9 | NIT | open | No lesson file in the fold. Q7 asks the owner for "Ids for two lessons", but lesson ids are numbered by the session on its branch (CLAUDE.md "A record id names one record"; `scripts/records.py`), so nothing waits on the owner. Author's call; my trigger: the commit that folds this delta, or at the latest the third planning session's first commit that cites BF1 or BF3. |
| BF10 | NIT | fixed | §5 records the `cybernetic_arm.yaml` scalar-`proprioception` question as a pushback candidate "filed when a design binds them", which is the trigger I gave. |

## New findings in the fold's text

### D1. SHOULD-FIX: Q2's "Otherwise" implies the recommended ruling gives NPCs appearance; neither branch does until a sight row exists

**Where:** `creator_content_note.md::§6` Q2 ("Optical properties in the physical spec, sensed through a sight row
... Otherwise NPCs perceive no appearance and BS3 is amended") and `::CC1` ("Real perceived appearance needs optical
properties in the spec and a sight row").

**Defect.** The sight row doesn't exist on either side: Overdrive's v1 stimulus rows are tissue and core temperature
(`sem_stimuli.md` §2.2), and vision is M11, a Question to GL3 (§9). Q2 frames BS3's amendment as the price of the
non-recommended branch only. Under the recommended branch, too, NPCs perceive no appearance from the day decoration
ships until M11 lands, so BS3 is unmet on the NPC side for an open-ended time, and CC1's decoration is a divergence
over *all* appearance, not over decoration alone.

**Failure scenario.** The owner rules Q2 "yes" and reads BS3 as intact. The decoration pass (CC1, triggered by Q1)
ships; slice tests that need an NPC to tell two people apart (OD-C16) or to react to a uniform have nothing to read;
the miss is blamed on Maxim, though the stimulus was never emitted (lesson 47's first-layer rule, CLAUDE.md's
"future bar" rule needs the membrane evidence that would show it absent).

**Fix (unverified).** One clause in Q2: "Either way NPCs perceive no appearance until a sight row exists (M11); until
then BS3 is a recorded divergence for all appearance", and in §5 name the sight row as the dependency that closes it.

### D2. SHOULD-FIX: "held to them where measurable" leaves player-legible marks unbounded without asking the owner

**Where:** `::§6` Q2's recommendation and `::CC1`'s decoration limits.

**Defect.** The limits CC1 lists are geometric, emissive and colour-alone cues; none bounds what a texture *says*.
"Where measurable" excludes exactly what no sight row will measure soon: text, logos, insignia, faces. That is the
dimension that carries social meaning in a cyberpunk market, and Q2's wording lets it go silently rather than putting
it to the owner.

**Failure scenario.** A seller's skin puts a gang insignia on a jacket whose physical surface is plain grey. Every
player reads the gang; no NPC can, under any ruling of Q2. Players build plans on a cue the world never holds.

**Fix (unverified).** Add to Q2 (or Q1) a sub-question: may decoration carry legible text or symbols NPCs cannot
perceive? Recommendation for the owner to weigh: such marks are either physical (a surface marking in the spec,
perceivable once sight exists) or refused at import; decoration below the eventual sight row's resolution is free.
This is the residue of BF2.

### D3. NIT: "NPCs bind engine kind names only" is an Overdrive rule stated only in the section about Maxim

**Where:** `::§5`, last sentence.

**Defect.** The clause constrains Overdrive's own bridge (`adapters/sem/bridge.py` builds `Entity` names from region
and object names; lesson 60), but it sits in "What it needs from Maxim" as the consequence of a pushback, with no
owner section or trigger, and CC2, which defines `{namespace, name}`, doesn't mention it.

**Failure scenario.** The content-store step (CC2's trigger) implements namespaced names; the bridge keeps building
entity names from them; the rule is in a plan nobody reads at that step.

**Fix (unverified).** Add one bullet to CC2: "a content name never becomes an entity or tool name on the SEM path;
NPCs bind engine kind names (BF3, lesson 60, 62)", owned with the rest of CC2.

## What holds

The fold carried every round-1 rule in the right place: labels out of perception (CC1), insulation in physics (CC1),
no cyberware sensors (CC5), animation inside server postures (CC5), "never a percept" on CC3, CC6 and CC7, and a §5
grounded in a cited search. The new Maxim citations resolve at `b96c6bc09`.
