# NPC-authoring note, round 1: Wire integrity

**Diff:** `git diff origin/main...HEAD` on `phase1/npc-authoring-note` at `f6c505c` (origin/main `7b70372`):
`docs/plans/npc_authoring_note.md`, O166, O167, the roadmap section "NPC authoring (proposed 2026-12-12)", and the
two regenerated decision indexes. Docs only; a planning input, not a contract.

**What I ran.** Read the diff, `docs/code_review.md` (Wire integrity), the cited Overdrive sections
(`npc_inspector.md` §1, §4, §5, §7, §9; `boundaries.md` §6.3; `sim_core.md` §5.1; `stage1b_brief.md` §4; roadmap
Phase 4, Phase 9, OD-B1 to OD-B3; B5, B39; O14, O57, O58, O97, O106, O157, O158) and the Exp 64 draft. Read Maxim at
`c56fb0e03` through `git show` (nothing run): `street_fixer.yaml`, `curriculum_runner.py`'s header,
`hippocampus.py`, `deferred/persona_convergence_crucible.md`, `grounding.md` G6, G8, G16. Regenerated the indexes in a
scratch copy (`git archive HEAD`, then `scripts/records.py index` with another worktree's venv,
`PYTHONDONTWRITEBYTECODE=1`): 16 files, 390 records, **no diff**, so the indexes match the records. Checked PR states
with `gh pr list`: #125 and #126 are OPEN; #124 and #127 merged.

**Counts:** 2 BLOCKER, 5 SHOULD-FIX, 3 NIT.

## Contracts the diff names (planned, none built)

| Contract | Producer | Consumer | Owner named | Status on main |
|---|---|---|---|---|
| Life timeline (episode list, "typed, versioned") | NA2 generator, creator edits | NA3 living, NA5 twins | `npc_authoring.md` (future) | nothing; no name, no version |
| Provenance labels `experienced` / `narrated` | NA3, O167 Q1 | Maxim GL3.B1 | Maxim `grounding.md` G6, G16 | mis-mapped (W-B2) |
| Persona string (role and voice) | creator | OD-B2 hook, Exp 64 arms | O166, O167 Q3 | Exp 64 draft not updated (W-S2) |
| Stored agent home | NA3 workbench | the shipped game | none | unnamed (W-S4) |
| CC6 mechanism format, EC1 plugin, CC3/5/7, EC2, EC4, O160 | #125, #126 | NA1, NA6, O167 Q6 | #125, #126 | not on main (W-S1) |
| Inspector record | `simcore.host` writer at the membrane | NA1 step 5 | `npc_inspector.md` | unbuilt; no record for Maxim-run lives (W-S3) |

## BLOCKER

### W-B1. Exp 64 tests the written path that NA3 rejects, yet O167 Q2 and O166 gate the lived path on it

**Anchor:** `docs/plans/npc_authoring_note.md::§1 "In this repository"` (Exp 64 "is the experiment this tool rests
on"), `::NA3`, `::§5 Q2`; `O167` (Q2); `O166` (the author's revisit clause).

The Exp 64 draft's mechanism is "cradle episodes **written through the seed-memory path** → Hippocampus → recall"
(`docs/maxim_upstream/exp64_cradle_conduct_prereg_DRAFT.md`, lines 29 and 41; its prerequisite 3 is OD-B3's
backdated `experience_us`), and its lives are "assembled, not written per seed ... **in code**" (line 56 on). That is
exactly the path NA3 calls "text to recall, without the pain, valence and clustering that living produces" and
labels for background facts only. NA3's lived-scene path (scripted scenes through `cradle_mother.py` /
`curriculum_runner.py`) is not an arm of Exp 64 at all. The arms that carry learned state (F, G) get it by
transplanting a hivemind bundle, not by living.

**Failure scenario.** Exp 64 returns a positive on the written path. Under O167 Q2 the workbench design opens, but
nothing has shown that lived scenes (the producer NA3 chose for formative episodes) change conduct; the crucible's
evidence on that path is still the negative Roy result. Or Exp 64 returns a null, and O166's revisit clause fires
on evidence about writing, not living. Either way the owner ruled Q1, Q2 and O166's trigger on the premise that
Exp 64 measures what the workbench does, and it doesn't. The ruled path has no experiment that measures it.

**Fix (unverified):** say in §1 and NA3 that Exp 64 measures the written path; name what would measure the lived
path (a lived-scene arm in Exp 64, or a separate test), and put both back to the owner, since O167 Q2 and O166's
clause were ruled on the current framing.

### W-B2. The provenance vocabulary is Maxim's, and the note maps it wrongly: harness writes are `apparatus`, not `narrated`

**Anchor:** `docs/plans/npc_authoring_note.md::§1 "Provenance is planned"`, `::NA3 "Two ways"`, `::§4` (second
bullet); `O167` (Q1).

At `c56fb0e03`, `grounding.md` G6 stamps `narrated` on "consequences written by the **narrator's tools**"
(`SetEntitySensorTool`, `DamageComponentTool`, ...), discounted. G16 adds a fourth kind, `apparatus`, for **harness
writes** ("Exp 56's teacher writes, **Exp 52's mother feeds**, any harness write to a drive"): "recorded, never a
forward-model training target, never credit". The note's §1 lists only `experienced`, `narrated` and `imagined`,
omitting G16's own addition while citing G16. Two consequences:
- A background fact the workbench writes through OD-B3 is a harness write, so under G16 it is likely `apparatus`
  (excluded), not `narrated` (discounted). O167 Q1 records `narrated` as the label.
- NA3 calls scenes lived "the way `cradle_mother.py` ... already do[es]" `experienced`; G16 names the cradle
  mother's feeds as `apparatus`. So a scripted scene is not wholly `experienced` either.

**Failure scenario.** GL3.B1 lands; Maxim stamps the workbench's seed writes `apparatus`; every "background fact"
is excluded from credit. The ruled design (Q1) and §4's ask ("so a written fact is never credited as lived") expect a
discount, get an exclusion, and the twin comparisons in NA5 change meaning with no change in this repo. The label is
a mirrored vocabulary whose owner is Maxim; this diff restates it with the wrong mapping in a ruling.

**Fix (unverified):** cite G6 and G16 exactly, map OD-B3 writes and scripted-scene drive writes to the kind Maxim
would assign (or ask Maxim, as a Phase 3 question, which kind a game's seed write is), and have the owner re-confirm
Q1's labels.

## SHOULD-FIX

### W-S1. O167 and the note cite contracts that exist only in two open PRs

**Anchor:** `docs/plans/npc_authoring_note.md::header, §1, NA1, NA2, NA6`; `O167` (Q6); `docs/roadmap.md::"NPC
authoring"` ("the creator-content note's mechanism format (#125)").

`docs/plans/engine_components_note.md`, EC1, EC2, EC4 (PR #126) and CC3, CC5, CC6, CC7 and O160 (PR #125) are not on
`origin/main`: no `engine_components_note.md` in `docs/plans/`, no `O160` record under `docs/design/decisions/`.
Both PRs are OPEN. A ruling (O167 Q6: "a node graph over CC6's format in EC1's plugin") is merged before its
referents.

**Failure scenario.** This branch merges first; a reader of O167 or the roadmap section on main finds no CC6 or EC1.
Or #125 or #126 is revised before merging (renumbers CC6 or EC1, or loses an O-id collision under
`records.py renumber`, which rewrites only that branch's lines), and O167's citation silently points at the wrong
item or at nothing. `lint_ids` checks O-ids defined, not `CC`/`EC` ids, so no check catches it.

**Fix (unverified):** state the merge order (after #125 and #126) in the PR, or mark each CC/EC/O160 citation "(PR
#125, unmerged)" and re-check them at merge.

### W-S2. "Exp 64's arms use such a string" is not in the draft, which derives its body from a dispositional persona

**Anchor:** `docs/plans/npc_authoring_note.md::§2 "The persona string"`; `O167` (Q3, "Exp 64's arms use one").

The Exp 64 draft says only "the same persona string reaches the prompt" (line 40) and the arms share "the persona,
the body (`npcs/street_fixer`-derived ...)" (line 75). Maxim's `street_fixer.yaml` at `c56fb0e03` carries
`persona_prompt: "... Everyone owes you something ... Loyalty is bad for business."` and `trust` `initial: 0.4`,
`greed` `initial: 0.7`: dispositions, exactly what O166 forbids. The note states as fact what is at most a change
the draft needs; the diff does not edit the draft, so the ruling's one consumer in this repo is stale.

**Failure scenario.** Exp 64 is filed from the draft as it stands, with a street-fixer persona and hand-set
`trust`; its result then measures a life on top of a typed disposition, and Q3's "its result measures the life, not
the prompt" is false.

**Fix (unverified):** either amend the Exp 64 draft in this branch (a role-and-voice persona, sensors at an
engine-fixed neutral start), or reword §2 and Q3 as "Exp 64's draft must change to use one", tracked.

### W-S3. NA3's "lived" producer runs in Maxim's world, so the inspector, determinism and world-entity claims have no path

**Anchor:** `docs/plans/npc_authoring_note.md::NA1 steps 3 and 5`, `::NA2` (second bullet), `::NA3 "Determinism"`,
`::NA5` (last bullet).

`curriculum_runner.py` (Maxim `c56fb0e03`) runs each stage as "one `start_simulation_mode` call" over Maxim's own
fixtures, arcs and goals; `cradle_mother.py` is Maxim's scripted caregiver. Neither crosses Overdrive's SEM
membrane, `Simulation.step` or the intent log. But:
- NA1 step 5 inspects "the NPC inspector's views over the run, unchanged". The inspector records **at Overdrive's
  membrane** (`npc_inspector.md` §1, §4: writer in `simcore.host`); a life lived in Maxim's runner leaves no record.
- NA3: "its world half replays bit for bit". A Maxim fixture has no Overdrive world log; `boundaries.md` §6.3's
  header (scene, registry, material digests) has nothing to digest.
- NA2: an episode's people and places "must exist in the NPC's world ... through their own gates (EC1, CC7)". A
  Maxim fixture's places are not Overdrive entities.
- NA5: "a deterministic check that the membrane carried the cue" names a membrane the lived scenes never crossed.

The alternative producer, living each episode in Overdrive's world, has no driver (no scripted-scene runner exists
in `src/`), and "accelerated" conflicts with B5's measured heat law at 1.4x slower than real time at 1.92x10^6 cells.

**Failure scenario.** The design session builds NA3 on `curriculum_runner` as the note suggests; the inspector view
is empty for every formative episode, replay has no world to replay, and the "same cues" in NA5 are Maxim fixtures,
not Overdrive cues. Or it builds on Overdrive's world and finds no runner and a sub-real-time loop.

**Fix (unverified):** name which loop lives the scenes; if Maxim's, drop or qualify the inspector, replay and
membrane claims; if Overdrive's, name the missing runner and the time cost as open items.

### W-S4. The stored agent home is a persisted format the game would ship, with no owner, version or loader named

**Anchor:** `docs/plans/npc_authoring_note.md::NA3 "Determinism"` ("The workbench stores the resulting agent home,
so a shipped NPC is the life that was inspected").

An agent home is Maxim's state (hippocampus, NAc, EC, ATL), written by one pymaxim version. CLAUDE.md requires every
format versioned and refused loudly when unknown, and the lock (O32) moves pymaxim on a schedule, with the drift job
told to update the mirror, never pin. The note names no owner of the shipped home's format, no version check, and no
gate that loads it (`npc_inspector.md` §2 keeps host data out of records, but a home is a new kind of shipped asset).
It also does not say whether the home ships as content (licence, `ASSETS_LICENSE.md`).

**Failure scenario.** A pymaxim release changes the NAc or EC layout; every stored NPC home either fails to load or
loads silently wrong, and the "inspected life" no longer matches what ships. Re-living the life instead gives a
tier-2 rerun (`boundaries.md` §6.3), which is not the inspected one: the note's own guarantee breaks either way.

**Fix (unverified):** list the home's format, version and loader as an open contract for `npc_authoring.md`, and
the pymaxim-upgrade path as a question.

### W-S5. O167 Q2's "first slice" is ruled but has no roadmap row, and its parts don't exist

**Anchor:** `O167` (Q2, "until then its first slice is the inspector plus twins on the hand-built NPCs");
`docs/roadmap.md::"NPC authoring"` ("nothing is scheduled until then"); `docs/plans/npc_authoring_note.md::§4`.

The inspector is unbuilt ("Nothing to inspect yet", `npc_inspector.md` §9: Phase 4's first real NPC). "The
hand-built NPCs" are named nowhere on main (the only "hand-built" in `docs/` is renderer goldens); Phase 4's NPCs are
"cradled from an authored life", not hand-built. So the ruled first slice has no producer, no row, no trigger. The
roadmap section mentions neither it nor §4's three new Maxim asks (per-agent temperament, provenance labels, the
crucible question), which CLAUDE.md requires as Phase 3 items; they live only in a plan with the trigger "when NA1's
design opens".

**Failure scenario.** The third planning session reads the roadmap section, sees "nothing is scheduled", and never
sees that a slice was ruled or that three Maxim asks are owed; the ruling is lost the way O25 says fold tables were.

**Fix (unverified):** name the hand-built NPCs (or say there are none yet), and add the slice and the three asks to
the roadmap section with their triggers.

## NIT

### W-N1. O166's title forbids a persona prompt that its body and Q3 allow

**Anchor:** `O166` title (and both index rows) "never a persona prompt or initial disposition for a shipped NPC";
O166 body and O167 Q3 ("that text carries a role and a voice"). A reader of `decisions_index.md` sees "never a
persona prompt" and builds an NPC with none, which OD-B2's hook can't take. Suggest "never a disposition in a
persona prompt".

### W-N2. O167 makes a non-contract plan table the ruling, and restates it

**Anchor:** `O167` ("The table there is now the ruling; in short: ..."). The note says "nothing here is a contract",
yet O167 delegates its ruling to the note's §5 table and also restates each row. Two copies of one ruling; an edit
to the plan by the planning session changes what O167 points at. Suggest the record hold the ruling and the note link
to it.

### W-N3. NA6's tuning clause reads backwards, and the check revision predates a cited section

**Anchor:** `docs/plans/npc_authoring_note.md::NA6` ("tuning inside verified ranges refused at the host's loader");
`::header` ("Checked at Overdrive `43ed88a`"). The NA6 clause says inside-range tuning is refused; presumably
outside. The header's `43ed88a` has no Phase 9 (counted: zero mentions), but Q5 cites Phase 9's permissions, which
arrived with #124 (`7b70372`); say the note was rechecked at the merge.

## Checked and found consistent

- Indexes: `docs/generated/decisions_index.md` and `docs/design/decisions/npcs_and_sem.md` regenerate byte-identical.
- O-ids cited (O14, O57, O58, O97, O106, O157, O158) exist and say what the note uses them for; OD-B1, OD-B2, OD-B3,
  B5 and B39 exist and match.
- Cited sections exist: `npc_inspector.md` §1; `boundaries.md` §6.3; `sim_core.md` §5.1; `stage1b_brief.md` §4;
  roadmap Phase 4 quotes are verbatim (lines 413, 414).
- Maxim paths at `c56fb0e03` exist (all eleven files named), and `street_fixer.yaml`'s `trust` 0.4, `greed` 0.7 and
  the crucible's "behaviorally inert" and GL4 S1 revival match.
