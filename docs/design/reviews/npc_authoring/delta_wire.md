# NPC-authoring note, delta round 1: Wire integrity

**Diff:** `git diff 1ff1b95 170484a` on `phase1/npc-authoring-note` (the round 1 fold): the note, O168, lesson 67,
roadmap OD-B14 to OD-B17 and section "NPC authoring", the foundations plan's id list, and the regenerated indexes.

**What I ran.** Read the diff and the cited Overdrive sections (`boundaries.md` §5.3 agent-homes row, §6.3, §8.1;
roadmap Phase 4 save v1, OD-A1, OD-B11; `npcs_and_sem.md` §6.6's `engine.text.player_text`;
`simcore/adapters/sem/_compat.py`). Read Maxim at `c56fb0e03` through `git show` only: `grounding.md` G6, G16, G24;
`persona_cleanup_and_mode_transition.md` lines 59-60, 133; `bio_system_plugin_plan.md` Phase 4; and checked that
every Maxim path the fold names exists. Regenerated the records in a scratch copy (`git archive 170484a`, then
`scripts/records.py index` with another worktree's venv, `PYTHONDONTWRITEBYTECODE=1`): 16 files, 392 records, **no
diff**. `scripts/lint_standards.py` in that copy: PASS, 0 findings. `gh pr view`: #125 and #126 still OPEN.

**Counts.** Round 1's ten findings: 8 fixed, 1 deferred (W-S4), 0 rejected, 1 open (W-N2, a NIT). New: 0 BLOCKER,
3 SHOULD-FIX, 3 NIT.

## Round 1 statuses (set from the tree, O25)

| Finding | Status | Evidence |
|---|---|---|
| W-B1 Exp 64 tests the written path | **fixed** | §1 says Exp 64 "tests the written path, not the lived one"; O168 re-rules Q2 and the revisit clause on a lived-path verdict (OD-B17). See new W2-S1 on OD-B17's producer. |
| W-B2 provenance mis-mapped | **fixed** | §1 cites G6 (`narrated`, discounted) and G16 (`apparatus`, excluded) and G24's flag; NA3 labels scripted feeds and harness writes `apparatus`; O168 corrects Q1. Over-reach in the new text is W2-S2. |
| W-S1 unmerged citations | **fixed** | Header lists the #125 and #126 ids; inline marks on CC5, CC6, CC7, CC9, O160, EC1, EC4. O167 still cites CC6 and EC1 unmarked, but records are not edited after ruling, and the note now carries the marks. Merge order is still a PR-description item, not checkable here. |
| W-S2 Exp 64 persona | **fixed** | §1 states the draft's body derives from the dispositional `street_fixer`; O168 scopes O166 to shipped NPCs and lets an experiment hold a dispositional persona as a control, and records the author's correction to O167 Q3. |
| W-S3 scenes in Maxim's world | **fixed** | NA3: scenes run in Overdrive's world through the membrane; Maxim's runners are prior art only; "A scene runner does not exist" and the B5 time cost are named as open. |
| W-S4 stored agent home | **deferred** (author-set via the owner's ruling O168; reviewer accepts) | Reason: the home stays on the machine it was lived on, under `boundaries.md` §5.3's existing row (HMAC, pickle-free trigger). Trigger: Phase 4's save format v1 (roadmap: "the world plus each NPC's agent home"), which NA3 says "also sets what a pymaxim move does to it". |
| W-S5 first slice has no row | **fixed** | The roadmap section now says "the third planning session schedules the first slice, the inspector plus twins", and OD-B14 to OD-B17 carry the Maxim asks. "Hand-built NPCs" is gone. |
| W-N1 O166 title | **fixed** | O168 states the reading ("no dispositional persona prompt") and both indexes show O166 "amended by O168". |
| W-N2 O167 delegates to the plan table | **open** (NIT) | The failure scenario has now happened: O167 says "The table there is now the ruling" and restates Q1 as `narrated`; the §5 table now reads `apparatus` (O168's ruling). The amendment marker saves a careful reader; a reader of O167's body alone gets two rulings. Author left it; no reviewer-accepted reason. |
| W-N3 NA6 "refused"; checked-at sha | **fixed** | NA6 is cut to the editor and its one rule; NA4 reads "refuses a value outside its range"; header says `7b70372`. |

## New findings

### W2-S1 (SHOULD-FIX). The gate on the design has no producer before the design: OD-B17's lived scenes need the runner only the design builds

**Anchor:** `docs/plans/npc_authoring_note.md::NA1` ("Owner ... after a lived-path verdict (O168, OD-B17)"),
`::NA3` ("A scene runner does not exist ... the design sets the runner and its budget"); `docs/roadmap.md::OD-B17`
("scenes lived through an embedder's membrane ... Its verdict gates the NPC-authoring design"); O168 (Q2).

OD-B17's lived arm needs scenes lived through Overdrive's membrane (O168 Q1 forbids Maxim's own runners as the
lived path). NA3 says that runner does not exist and assigns it to `npc_authoring.md`, which O168 holds until
OD-B17's verdict. No other producer is named: Phase 4's cradle writer is "assembled per NPC in code" (the written
path, per round 1), and no draft exists in `docs/maxim_upstream/` for the lived arm (the Exp 64 draft is unchanged).
The roadmap's "first slice, the inspector plus twins" inherits the same gap: twins of a lived life need the runner.

**Failure scenario.** The third planning session schedules nothing that builds a scene runner, because NPC
authoring is "waits on OD-B17"; Maxim can't run OD-B17's lived arm without an embedder's runner; the verdict never
arrives, and O166's revisit clause (also keyed to that verdict) can never fire.

**Fix (unverified):** name the producer of OD-B17's lived scenes outside the gated design (a Phase 4 step, or a
runner scoped for the experiment alone), or say the runner is the one piece built before the verdict.

### W2-S2 (SHOULD-FIX). O168, lesson 67 and the note state as Maxim's label what OD-B16 asks: G16 does not name seed-memory writes

**Anchor:** O168 ("Maxim's `grounding.md` labels a harness write, a seed-memory write or `cradle_mother`'s feeds
included, `apparatus`"); `docs/lessons/67-...md` ("labels both `apparatus`"); note `::§2` ("a scripted write to the
NPC's drives, sensors or memory cannot. That is G16's line"), `::§4` ("OD-B3 (seed memory; its writes are
`apparatus`)"); versus `docs/roadmap.md::OD-B16` (a **question**: "`apparatus` for seed-memory writes").

At `c56fb0e03`, G16 reads "any harness write to **a drive**", with examples (rescue teleport, heal, respawn, teacher
writes, mother feeds); none is a memory write. Nothing in `grounding.md` mentions seed memory. So "seed-memory writes
are `apparatus`" is this repo's proposal, correctly filed as OD-B16, but stated as Maxim fact in a ruling, a lesson
(the evidence base for pushbacks) and the note. Same for `reported`: G6 keeps whether to add it "open at the start of
GL3.B1", yet O168 rules it as a label.

**Failure scenario.** GL3.B1 decides seed-memory captures are `narrated` (a tool-written consequence, discounted) or
adds no `reported`. O168's Q1 and lesson 67 then cite Maxim for a mapping Maxim never made, and the next pushback
built on lesson 67 cites a false quote; no check sees it.

**Fix (unverified):** word O168's correction, lesson 67 and §2/§4 as "G16 covers drive writes; we ask (OD-B16) that
seed-memory writes be `apparatus` and that `reported` exist", leaving the ruling conditional on GL3.B1.

### W2-S3 (SHOULD-FIX). "The engine sets each label" has no channel: the SEM types the bridge mirrors carry no provenance

**Anchor:** note `::NA3` ("Labels come from the path ... The engine sets each label"); O168 Q1 ("The engine sets
each label"); `docs/roadmap.md::OD-B16`.

The labels' consumer is Maxim's GL3.B1 registry. The producer the note names is Overdrive's engine, but the only
things it hands Maxim are the frozen types (`_compat.py`: `SensorReading` has `sensor_name`, `entity_name`, `value`,
`unit`, `timestamp`, `extra`; no kind), and CLAUDE.md forbids adding fields Maxim lacks. In G6 and G16 Maxim stamps
the kind by which of its own writers produced the record (narrator tools, harness writes), not from an embedder's
label. OD-B16 asks which kinds exist, not how an embedder's percept or heard speech declares its kind.

**Failure scenario.** GL3.B1 lands stamping every `SensorReading` ingress `experienced` and every speech-path
percept by Maxim's own rule; actor lines the note calls `reported` arrive as `experienced` (or vice versa), and NA5's
twin comparisons count speech as lived. The engine had no way to set anything.

**Fix (unverified):** either say Maxim stamps by ingress path and list which Overdrive path maps to which ingress,
or add to OD-B16 the question of how an embedder declares a percept's kind through the SEM types.

### W2-N1 (NIT). OD-B15's consumer plan is about enabling bio-systems, not per-agent NAc gains

**Anchor:** note `::§1 Temperament` ("`bio_system_plugin_plan.md` Phase 4 is the per-agent config plan");
`docs/roadmap.md::OD-B15`. At `c56fb0e03` Phase 4 is "Per-agent config for bio-system **enablement**"
(`enabled`/`disabled` lists, ~100 LOC). A question asking it for `NACConfig` gains may be answered "out of scope",
leaving NA4 with no owner. Say "an extension of Phase 4's per-agent profile" or search for a plan that owns NAc
parameters.

### W2-N2 (NIT). One Maxim path in the fold does not resolve under the note's own rule

**Anchor:** note `::§1 Temperament` ("`bodies/infant_humanoid.yaml`"; the paragraph says paths are under
`src/maxim/` unless shown). The file is `src/maxim/_data/components/bodies/infant_humanoid.yaml` (with `_chilled`,
`_cold` and `_naming_v1` siblings); `street_fixer` in the same section is given with `_data/components/`.

### W2-N3 (NIT). OD-B14 cites "do not touch" for a narrower scope than it argues against

**Anchor:** `docs/roadmap.md::OD-B14`; note `::§1`. The persona clean-up's "do not touch" (lines 59-60, 133) names
`persona_prompt` on NPCs in `scenarios/campaigns/*.yaml`; the note's example is `_data/components/npcs/street_fixer.yaml`.
The pushback holds either way, but a Maxim reviewer can answer that the component NPCs were never in scope. Cite
both locations.

## Checked and found consistent

- Indexes: `decisions_index.md`, `npcs_and_sem.md` and `lessons_maxim_in_games.md` regenerate byte-identical
  (392 records). O168's `amends: [O166, O167]` shows as "amended by O168" on both.
- OD-B14 to OD-B17 are defined once in the roadmap and listed in `foundations_plan.md`'s "Not in it yet".
- `boundaries.md` §5.3's agent-homes row says what §1 and NA3 quote (HMAC, local saves, pickle-free trigger);
  roadmap Phase 4's save v1 holds the agent home; §8.1 names NPC authoring's surface; `engine.text.player_text` is
  the name the design documents use (code: `simcore/core/text.py::player_text`).
- Every other Maxim path the fold names exists at `c56fb0e03`, including `agent_pool.py::_generate_llm_response`
  ("Your personality:") and `create.py::nac`.
- The note is 2,425 words (`wc -w`), under the plan budget.
