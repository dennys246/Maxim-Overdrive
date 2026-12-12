# NPC authoring note, round 1: Executor lens

**Diff:** `git diff origin/main...HEAD` on `phase1/npc-authoring-note` (HEAD `f6c505c`, base `7b70372`): `docs/plans/npc_authoring_note.md`,
O166, O167, the roadmap's "NPC authoring (proposed 2026-12-12)" section and the regenerated indexes.

**What I ran.** Read the note, both decisions and the roadmap section. Checked every Overdrive citation against
the branch tree and `origin/main`. Checked every Maxim citation at `c56fb0e03` through `git -C <maxim> show`,
with no checkout and no edits. `scripts/lint_standards.py --base origin/main` printed `PASS (0 finding(s))`. The
note is 1,928 words, under the 2,500-word plan budget.

**Counts:** 1 BLOCKER, 6 SHOULD-FIX, 7 NIT.

## BLOCKER

### X-B1. Exp 64 tests the written path, but the note uses it to gate the lived path

Anchors: `npc_authoring_note.md::§1` (the Exp 64 bullet, "the experiment this tool rests on"), `::NA3`, `::§5 Q2`;
`O167` Q2; `O166` (the "revisit if Exp 64 returns a null" clause).

The note's mechanism is NA3: formative episodes are *lived as scenes* (`experienced`), and writing them into memory
(OD-B3) gives "text to recall, without the pain, valence and clustering that living produces", labelled
`narrated` and discounted. But Exp 64's draft tests the opposite path. Its mechanism line
(`docs/maxim_upstream/exp64_cradle_conduct_prereg_DRAFT.md`, "Claim") reads "cradle episodes written through
the seed-memory path → Hippocampus → recall into the NPC prompt". Its prerequisite 3 is the seed-memory write
path. Arm A's episodes are "text + pain 0.8", and the draft names a secondary mechanism: "NAc percept-valence /
cluster fear written by the betrayal's pain". The draft has no lived-scene arm.

So the note also contradicts its own repository's plan for OD-B3. In Exp 64, a written episode does carry pain and
does reach NAc.

**Failure scenario.** Q2 (ruled) holds the design until "Exp 64's first verdict".
- If Exp 64 passes, the design opens on evidence about written memories, the path NA3 treats as secondary and
  discounted. Whether lived scenes change conduct is still untested.
- If Exp 64 returns a null, O166's proposed revisit clause fires on a path O166 doesn't rely on.

Either way, a design author acting on Q2 waits for a verdict that can't answer the question the note says the
tool rests on.

**Fix (unverified).** Do one of these before handing the note over:
- say that Exp 64 tests written lives and that NA3's lived-scene claim has no planned test, then name the
  experiment or arm that would test it (a Phase 3 item if it needs Maxim); or
- reframe NA3 so that written episodes carrying event pain (Exp 64's shape) are the primary path.

Either way, the owner rules again on Q1 and Q2, because O167 records both.

## SHOULD-FIX

### X-S1. "Exp 64's arms use such a string" is false at the cited revision

Anchors: `npc_authoring_note.md::§2` ("The persona string": "Exp 64's arms use such a string, so its result
measures the life, not the prompt"), `::§5 Q3`; `O167` Q3.

Exp 64's draft says only that the arms "share the persona" (prerequisite 2, "the same persona string", and "Arms
(64a)"). It never says what the string contains. The body is "`npcs/street_fixer`-derived". At Maxim `c56fb0e03`,
`src/maxim/_data/components/npcs/street_fixer.yaml` sets `persona_prompt` to "...Everyone owes you something. You
smile too much and always know more than you let on. Loyalty is bad for business." That is a disposition, which
O166 forbids, and it bears directly on Exp 64's betrayal cue.

**Failure scenario.** Someone freezes Exp 64 from the draft as written, using the street fixer's persona. The arms
then share a prompt that already says "trust no one", so the betrayal arm's effect is masked or confounded. The
note's claim that the result "measures the life, not the prompt" fails, and O167 Q3 records a fact that isn't
true.

**Fix (unverified).** Change "use" to "must use", and add the role-and-voice requirement to the Exp 64 draft
(Arms, and prerequisite 2) in this branch or in a named follow-up.

### X-S2. Both provenance labels in Q1 are the note's inference, not Maxim's plan

Anchors: `npc_authoring_note.md::§1` ("Provenance is planned"), `::NA3`, `::§4` (the second bullet); `O167` Q1.

At Maxim `c56fb0e03`, `docs/plans/grounding.md` says three things that matter here:
- **G16:** a fourth kind, `apparatus`, covers harness writes, naming "Exp 56's teacher writes, Exp 52's mother
  feeds, any harness write to a drive". These are recorded, never credited. That is the caregiver path NA3 cites
  (`cradle_mother.py`) as producing `experienced` records.
- **G6:** "whether to add `declared` and `reported` stays open at the start of GL3.B1". A background fact the NPC
  was "only told" is closer to `reported` than to `narrated`, which G6 defines as consequences written by the
  narrator's tools.
- **G24:** GL3.B1 "records provenance always and acts on it only behind the OFF credit flag". So "discounted" does
  not apply until that flag flips.

NA3 also says lived scenes run "the way `cradle_mother.py` and `curriculum_runner.py` already do". Those drive
Maxim's own simulation: `curriculum_runner.py` chains `start_simulation_mode` stages, and
`fixture_orchestrator.py` drives percepts through Maxim's `SimulationBridge`. They do not drive Overdrive's world
through the SEM membrane. The note never says which side runs a lived scene.

**Failure scenario.** The design author builds lived scenes on Maxim's cradle harness, as the note directs. Maxim
labels the caregiver's drive writes `apparatus` and never credits them. The "lived" life then teaches nothing
through credit, and a twin comparison (NA5) reports a null that comes from the harness, not from Maxim's
learning.

**Fix (unverified).** Say that lived scenes run in Overdrive's world through the membrane (if that is the intent).
State the G16 `apparatus` case and the open `declared`/`reported` kinds. Turn the label mapping into a question
for the §4 Phase 3 item, not a statement of Maxim's plan.

### X-S3. The crucible evidence is quoted without Maxim's own later caveats

Anchors: `npc_authoring_note.md::§1` ("The hard fact"), `::§1 Verdict` ("Maxim's evidence so far is negative"),
`::§4` (the third bullet); `O166` (the cost sentence).

The quote "substrate carryover writes correctly but is behaviorally inert" is exact
(`docs/plans/deferred/persona_convergence_crucible.md`, header, 2026-07-15). Three of Maxim's own caveats at
`c56fb0e03` are left out:
1. `docs/experiments/16_roy_1a.md` marks Roy-1a's NULL **bounded** after the 2026-10-25 re-assessment (#1301): the
   llm-primary test phase ran with `respond` reported as unavailable. `narrator_defects_reassessment.md` bounds
   "Roy-1a/3, Exp 30/33/34 NULLs" in the same way.
2. The revival trigger ("revives when GL4 S1 ships") is "(proposed 2026-10-18, owner to confirm)". The note states
   it as fact, and §4 builds a question on it.
3. `docs/experiments/36_roy_5b_confound_isolation.md` (2026-05-29) reports that the priming-to-test EC recognition
   gap, part of the inertness chain, is "already closed at HEAD" by a pattern-completion threshold change.

The headline stands as Maxim's recorded position, but "negative" overstates evidence Maxim itself has partly
bounded.

**Failure scenario.** The planning session, or a Phase 3 ask to Maxim, cites "Maxim's evidence is negative" and
"revives at GL4 S1" as settled. Maxim's reviewers reply with the bounded status and the unconfirmed trigger, and
the ask loses credibility (CLAUDE.md, "Search Maxim before proposing to it").

**Fix (unverified).** Quote the headline, then add "Roy-1a's NULL is bounded (#1301); the revival trigger is
proposed, not confirmed". Soften the verdict to "not shown, and the headline evidence is negative but partly
bounded".

### X-S4. Citations point at unmerged PRs without saying so

Anchors: `npc_authoring_note.md::header` ("Checked at Overdrive `43ed88a`"), `::§1`, `::NA1`–`::NA6`, `::§5 Q5`;
`docs/roadmap.md::NPC authoring (proposed 2026-12-12)` ("(#125)").

None of these is in the tree at `43ed88a` or at this branch's HEAD:
- `docs/plans/engine_components_note.md` (only on `origin/phase1/engine-components-note`), and EC1, EC2 and EC4
  from it;
- CC3, CC5, CC6, CC7 and O160 (only on `origin/phase1/creator-content-note`);
- "Phase 9's permissions": Phase 9 on `main` never mentions permissions (`grep -ci permission docs/roadmap.md` is
  0). They arrive with #125's CC9 and Q7.

The note says it was "checked at `43ed88a`", but most of NA1, NA2 and NA6 rests on documents that aren't there.
The creator-content note marks the same situation explicitly ("O155, on `phase1/remote-client`, unmerged").

**Failure scenario.**
- If this branch merges before #125 or #126, a reader of `main` follows `docs/plans/engine_components_note.md`
  and O160 and finds nothing.
- If #125's or #126's folds renumber or rename an item (fold rounds do), these citations go stale silently. No lint
  checks EC or CC ids.

**Fix (unverified).** Mark each one "(PR #125, unmerged)" or "(PR #126, unmerged)", say in the header which
branches were read and at which SHAs, and recheck the ids after those PRs merge.

### X-S5. The one action ruled for now has no owner, trigger or row

Anchors: `npc_authoring_note.md::§5 Q2` ("Until then, the loop's first slice is the inspector plus twins on the
hand-built NPCs"); `O167` Q2; `docs/roadmap.md::NPC authoring` ("nothing is scheduled until then").

Q2 rules on near-term work, but:
- "the hand-built NPCs" is defined nowhere;
- the inspector is a design (`docs/design/npc_inspector.md`), not a build;
- no Maxim NPC runs in Overdrive yet (Phase 4, `phase1/agents`).

The roadmap section says nothing is scheduled. None of NA1 to NA6 has a checkable exit. That is acceptable for an
input note, but not for the one slice that was ruled as happening "until then".

**Failure scenario.** The third planning session reads Q2 and either schedules a slice with no defined subject and
no exit, or drops it because the roadmap says nothing is scheduled. Either way the ruling isn't carried out.

**Fix (unverified).** Name the NPCs (or "none exist yet; trigger: the first agent NPC on the shipped path"), and
give the slice an owner, a trigger and one exit, such as "a twin pair's `substrate_diff` report and conduct rate
open in the inspector". Alternatively, move the slice to the planning session explicitly.

### X-S6. NA2 attributes a training-data rule to rulings that don't state it

Anchor: `npc_authoring_note.md::NA2` ("hosted output never becomes examples or training data (O58, O97, O158)").

Only O97 says that hosted output never becomes examples or training data, and O97 scopes it to stage 1b's hosted
ceiling diagnostic. O58 and O158 do not contain it; I read both records. O158 does contain item 4, "the content
standards are designed before any hosted caller ships". That applies directly to a hosted sketch-to-life
generator, but NA2 leaves it out.

**Failure scenario.** The design author treats "never training data" as an existing line-wide ruling and doesn't
ask for one. Or they ship a hosted sketch generator without the content-standards gate that O158 orders first.

**Fix (unverified).** Cite O97 with its scope, mark the general rule as a proposal, and add O158 item 4.

## NIT

- **X-N1** (`::§1`, `O166`). Maxim paths are shortened: `deferred/persona_convergence_crucible.md`,
  `grounding.md`, `_data/components/npcs/street_fixer.yaml`, `bodies/infant_humanoid.yaml`. At `c56fb0e03` they are
  `docs/plans/deferred/…`, `docs/plans/grounding.md`, `src/maxim/_data/components/npcs/…` and
  `src/maxim/_data/components/bodies/…`. A reader resolving them in a Maxim clone has to search.
- **X-N2** (`::NA6`). "tuning inside verified ranges refused at the host's loader" reverses O160: values *outside*
  the ranges are refused (CC6: "the host's loader refuses values outside them"). "an objective an observer never a
  writer" needs punctuation to parse.
- **X-N3** (`::§5 Q5`, `O167` Q5). "O14's gates allow guest NPCs": O14 gates guest *sessions* with real-Maxim NPCs,
  that is, guests talking to the host's NPCs, not guests authoring NPCs. A guest-authored NPC (a creator's NPC on
  someone else's host) is a different trust question that O14 doesn't cover.
- **X-N4** (`O166` title). The title says "never a persona prompt", but the body allows a persona string carrying a
  role and a voice. Nothing says how "carries no disposition" would be checked: no lint, no reviewer list, no test.
  The note §2 is clearer than the title.
- **X-N5** (`::NA3`, Cost). "B5's counters (EC4) carry it": `src/simcore/core/work.py` counts a tick's world work
  (physics steps, substeps, cells copied). No counter exists for agent steps, so the per-NPC budget needs a new
  counter, not EC4's.
- **X-N6** (`::§1`). "`Hippocampus.capture` … writes the episode store alone" is roughly right. It also takes a
  caller-supplied `situation` (EC cluster ids), and the insert notifies `ConceptExtractor`, which links concepts
  (`memory/hippocampus.py::capture`, its docstring). It doesn't cluster or credit, but it isn't isolated either.
- **X-N7** (`::§1`). "Creator content (PR #125) owns bodies (CC5)": CC5 names its owner as "step 5b's design …,
  step 8", not #125.

## Verified accurate

- **Phase 4 quotes:** `docs/roadmap.md` lines 413–414.
- **Roadmap section:** "The next steps after `v0.1.0` (O79)" exists.
- **OD-B1, OD-B2, OD-B3:** rows at `roadmap.md` lines 316–318 match the note's glosses.
- **The inspector:** `npc_inspector.md` §1 ("never calls `AgentPort`").
- **Replay:** `boundaries.md` §6.2 and §6.3 (tier-2 rerun, rerun manifest).
- **Flow:** `sim_core.md` §5.1.
- **Feedback:** `stage1b_brief.md` §4 (fixed sentences, engine-written codes).
- **Decisions:** O57, O106, O157 and O14 exist. B39 matches CC6's use on its branch.
- **Maxim, prompt path:** `agent_pool.py::_generate_llm_response` builds "Your personality: …" plus the percept,
  with no recall.
- **Maxim, specs and memory:** `street_fixer.yaml` has `trust` 0.4 and `greed` 0.7. `entity_designer.py` writes
  `persona_prompt`. `Hippocampus.capture` takes `experience_us`.
- **Maxim, harness and analysis:** `curriculum_runner.py`, `fixture_orchestrator.py` ("without a narrator LLM"),
  `cradle_mother.py` and Exp 48 exist. `substrate_diff.py` covers NAc, EC, hippocampus and ATL.
- **Maxim, configuration:** `NACConfig` is built from global settings in `bio_stack.py`. Drive `set_point` and
  `pain_scale` are set in `infant_humanoid.yaml`.
- **Maxim, provenance:** G6 and G16 exist, and GL3.B1 is the registry and provenance stage.
- **Maxim, the crucible quote:** exact, with "8 Roy iterations".
