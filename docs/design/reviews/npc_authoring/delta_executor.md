# NPC authoring note, delta round 1: Executor lens

**Diff:** `git diff 1ff1b95 170484a` on `phase1/npc-authoring-note`: the note, O168, lesson 67, roadmap rows
OD-B14 to OD-B17 and the "NPC authoring" section, the foundations plan's id list, and the regenerated indexes.

**What I ran.** I read the diff and checked each claim the fold added against the tree at `170484a`. I checked every
Maxim claim at `c56fb0e03` through `git show` and `git ls-tree`, with no checkout, fetch or run. The things I
checked were `grounding.md` G6, G16 and G24, the crucible's header and Roy-2c/Roy-4 entries, the persona clean-up
plan, `bio_emergent_persona_foundations.md`, `bio_system_plugin_plan.md` Phase 4, `create.py::nac`, and the file
paths. `scripts/lint_standards.py --base origin/main` printed `PASS (0 finding(s))`. I ran it with another
worktree's interpreter, read-only, and installed nothing. The note is 2,425 words, under the 2,500 plan budget.

**Counts:** round-1 Executor findings: 13 fixed (X-S2 with a regression in the records, DX-S1), 1 open (X-N1), 0 deferred, 0
rejected, 1 open. New findings: 0 BLOCKER, 2 SHOULD-FIX, 4 NIT.

## 1. Status of round 1's Executor findings (set by this reviewer, O25)

| Id | Status | Read from the tree |
|---|---|---|
| X-B1 | **fixed** | §1 says Exp 64's episodes are written through seed memory and that it "tests the written path, not the lived one". §5 Q2 and O168 gate the design on a lived-path verdict (OD-B17). The roadmap has an OD-B17 row, and O166's revisit clause is ruled on that verdict. |
| X-S1 | **fixed** | The false claim is gone. §1 says Exp 64's body derives from `street_fixer`, "whose persona is dispositional", and O168's author's correction retracts O167 Q3's claim. The confound the finding named is now an owner ruling (O168: "an experiment may hold a dispositional persona constant as a control"). It is not a fold claim. The Exp 64 draft is unchanged. |
| X-S2 | **fixed** in the note, with a regression in the records (see DX-S1) | NA3 places lived scenes in Overdrive's world through the membrane. §1 now carries G16's `apparatus`, the open `declared` and `reported` kinds, and G24's off flag. The label mapping is a question in OD-B16. O168 and lesson 67 restate the mapping as Maxim's. |
| X-S3 | **fixed** | §1 adds "Roy-1a's null is bounded since its re-assessment (#1301), and the revival at GL4 S1 is proposed, not confirmed". At `c56fb0e03` the crucible's revive line reads "(proposed 2026-10-18, owner to confirm)". The verdict is softened to "not yet shown". The Exp 36 caveat is omitted and is not cited, as README says. Nothing false remains. |
| X-S4 | **fixed** | The header marks EC1, EC2 and EC4 (#126) and CC3, CC5, CC6, CC7, CC9 and O160 (#125), and the ids carry their PR inline. Phase 9's permissions now cite CC9 (#125). CC9 exists on `origin/phase1/creator-content-note` ("Owner: Phase 9's design for permissions"). |
| X-S5 | **fixed** | "Hand-built NPCs" is gone. The roadmap section and §5 Q2 give the first slice to the third planning session, which is the finding's alternative fix. |
| X-S6 | **fixed** | The training-data sentence is removed. O158 item 4 is cited ("O158's content standards land before any hosted caller ships"), and O158 at line 25 says that. |
| X-N1 | **open** (residue) | The header now reads "paths under `src/maxim/` unless shown". `bodies/infant_humanoid.yaml` then resolves to `src/maxim/bodies/…`, but the file is `src/maxim/_data/components/bodies/infant_humanoid.yaml`. The other paths resolve. |
| X-N2 | **fixed** | NA6 is cut down to the editor. NA4 reads "the host's loader refuses a value outside its range". |
| X-N3 | **fixed** | §5 Q5 drops O14. O168's correction says O14 "gates guest talk, not authoring". |
| X-N4 | **fixed** | O168 states the reading ("no dispositional persona prompt"), and §2 hands the check to the design. The title is left as ruled, which is the owner's call. |
| X-N5 | **fixed** | NA3 Cost: "No counter for them exists (`work.py` counts world work); the design adds one". |
| X-N6 | **fixed** | §1: "writes the episode store and its links, with no pain and no NAc". |
| X-N7 | **fixed** | §2 cites "the body (CC5, #125)" as where CC5 is defined. It no longer claims that #125 owns bodies. |

## 2. New findings in the fold's text

### DX-S1 (SHOULD-FIX). O168 and lesson 67 present the seed-memory-as-`apparatus` label as Maxim's

Anchors: `O168` (the preamble: "Maxim's `grounding.md` labels a harness write, a seed-memory write or
`cradle_mother`'s feeds included, `apparatus`"); `lessons/67` (*Evidence*: "Maxim's `grounding.md` … labels both
`apparatus`"); `npc_authoring_note.md::§2` ("a scripted write to the NPC's drives, sensors or memory cannot. That
is G16's line").

At `c56fb0e03`, G16 defines `apparatus` as "the water trial's rescue teleport and `/effect` heal, R3's respawn, Exp
56's teacher writes, Exp 52's mother feeds, any harness write to **a drive**". `grounding.md` never mentions seed
memory: the only "seed" hits are lines 732 and 923, about ledger rows and hash seeds. A seed-memory write goes to the
hippocampus, not a drive. Whether it is `apparatus` is exactly what the fold's own OD-B16 asks GL3.B1. G6 also labels
a narrator tool's sensor write (`SetEntitySensorTool`) `narrated`, which is credited at a discount, not `apparatus`.
So §2's "drives, sensors or memory … is G16's line" covers two kinds, and one of them is the author's proposal.

**Failure scenario.** The decision record and the lesson are the evidence base for pushbacks to Maxim (CLAUDE.md,
"Record lessons"). An OD-B16 ask that cites lesson 67 or O168 tells GL3.B1's authors their plan already says
something it doesn't. The ask then reads as answered by Maxim, and it loses its standing as a question. This is the
same error class round 1 found (X-S2), moved from the note into two records.

**Fix (unverified).** In O168's preamble and lesson 67, quote G16's "harness write to a drive". Mark seed-memory
writes as `apparatus` as the proposal OD-B16 carries. In §2, cite G6 for sensor writes and G16 for drive writes.

### DX-S2 (SHOULD-FIX). OD-B14 pushes back on a "do not touch" that is scoped to campaign YAML, in an archived plan

Anchors: `docs/roadmap.md::OD-B14`; `npc_authoring_note.md::§1` ("rules NPC `persona_prompt` 'separate concept …
do not touch'"), `::§4` (the OD-B14 bullet).

At `c56fb0e03`, `docs/plans/archive/persona_cleanup_and_mode_transition.md` scopes its exemption in two places:
- line 60: "`persona_prompt:` fields on individual NPCs in `scenarios/campaigns/*.yaml`: narrative metadata for
  individual characters, fully wired through DM runtime, separate concept";
- line 133: "Do not touch `persona_prompt:` on NPCs in `scenarios/campaigns/*.yaml`".

The plan is ARCHIVED (2026-09-19, "COMPLETE … carried no revive trigger"). It says nothing about
`_data/components/npcs/street_fixer.yaml`, `entity_designer.py`'s `metadata.persona_prompt` or the lightweight
turn's prompt, which are the paths the note argues against. The fold quotes the clause without its scope, and the
roadmap row treats it as a live ruling on NPC personas in general. Round 1's Bio-faithful report read it the same
way (B-S3), so the fold inherited the error. It did not invent it.

**Failure scenario.** The OD-B14 pushback is filed against a completed plan's bullet about DM-campaign metadata.
Maxim's reviewers answer that the plan never ruled on component NPCs and is closed. The ask then has no live target,
and the real decision (if one exists: the component-NPC schema, or the agent pool's prompt) stays unnamed. That
breaks "Search Maxim before proposing to it", which requires naming the decision you argue against.

**Fix (unverified).** Quote the scope (`scenarios/campaigns/*.yaml`, DM runtime). Retarget OD-B14 at the live owner of
component-NPC `persona_prompt` and the lightweight turn's "Your personality". If a search finds none, say "searched,
nothing found" with the terms.

### DX-N1 (NIT). "Roy-2c shows what an agent learns from one percept source need not carry to another"

Anchors: `npc_authoring_note.md::NA3` (the first bullet); `lessons/67` ("clusters learned from one percept source
were disjoint from a test's").

Roy-2c found that the EC clusters from priming and from the test phase were disjoint, on one priming run and one
fixture. The crucible attributes the cause to the LinguisticEncoder/SensorEncoder split (Roy-4/5a), and Roy-4 adds
"Both linguistic and drive modality channels reproduce the disjointness — not an artifact of channel mismatch". So
"percept source" is the author's gloss. Maxim's own record cuts against a channel reading of it.
**Failure scenario:** someone cites the line as Maxim evidence that harness-run lives can't transfer to a game, and
Maxim answers with Roy-4's line. **Fix (unverified):** quote "structurally disjoint" with its encoder root cause,
and mark the transfer point as inference.

### DX-N2 (NIT). "About 1.4 times slower than real time (B5)" drops B5's load and scale range

Anchor: `npc_authoring_note.md::NA3` ("A scene runner does not exist"). B5 and the known gap give 1.4× at
1.92×10⁶ cells *lightly loaded*, about 3.6× at 5×10⁶ by scaling, and 2.3–7.7× under heavy load. A scene with actors
and a fire is not light load. **Failure scenario:** a budget for lived lives is sized at 1.4× and is short by up
to five times. **Fix (unverified):** cite the range.

### DX-N3 (NIT). "Hosted only as the creator's opt-in (O58, O158)" extends a player ruling

Anchor: `npc_authoring_note.md::NA2`. O58's title and body make a hosted model "the player's opt-in" through IG §6's
`third_party` class and spending cap, and O158 keeps "the player's opt-in". A creator using the workbench is a
different principal, and the rulings don't name creators. **Failure scenario:** the design treats creator opt-in
as already ruled and doesn't ask who pays or which cap applies. **Fix (unverified):** mark it "as O58 does for
players; for creators, the design's question".

### DX-N4 (NIT). Lesson 67 says `apparatus` is "never credited" without G24's flag

Anchor: `lessons/67` (*Evidence*). G16 at `c56fb0e03` qualifies its rule: under TR20 (G24), "the 'never credit'
half acts only once GL3.B1's credit flag flips; until then every writer, `apparatus` included, credits as today".
The note's §1 carries this caveat, but the lesson doesn't. **Failure scenario:** a reader of the lesson expects a
cradle-harness life to earn no credit today, when it does. **Fix (unverified):** add "once GL3.B1's credit flag
flips (G24)".

## 3. Verified accurate (fold text)

- G6's open `declared` and `reported` kinds, and G16's wording and examples ("Exp 52's mother feeds").
- The crucible's "(proposed 2026-10-18, owner to confirm)" revive line, and Roy-2c's "structurally disjoint".
- `bio_emergent_persona_foundations.md`: "Wires 1/2/3 + Wire-A" shipped.
- `bio_system_plugin_plan.md` Phase 4, "Per-agent config for bio-system enablement".
- `create.py::nac(**config_kw)`.
- Every Maxim path in §1 except the X-N1 residue.
- `boundaries.md` §5.3's agent-home row: foreign homes are a gate-to-be "until Maxim's persistence is
  pickle-free", and a foreign save re-seeds agents. This matches NA3 "Shipping" and O168.
- The roadmap's Phase 4 "Save format v1 … each NPC's agent home".
- `boundaries.md` §8.1's NPC-authoring row: `AgentFactory`, seed memory and the arc loader.
- `engine.text.player_text` is the designs' name for the gate; it is built as `simcore.core.text.player_text`.
- O14's line-separator and speaker-provenance gates.
- O158 item 4.
- OD-B14 to OD-B17 appear once each in the roadmap and once in `foundations_plan.md`'s "Not in it yet".
- Lesson 67's "five of six readers": Executor, Architecture, Wire, Bio-faithful, and Determinism's "outside this
  lens" note.
- O168's `amends: [O166, O167]` and the index statuses "amended by O168".
