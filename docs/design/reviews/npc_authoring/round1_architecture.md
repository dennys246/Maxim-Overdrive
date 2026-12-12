# NPC authoring note, round 1: Architecture

**Lens:** Architecture (`docs/code_review.md`). **Diff:** `git diff origin/main...HEAD` on
`phase1/npc-authoring-note` at `f6c505c`: `docs/plans/npc_authoring_note.md`, O166, O167, the roadmap section
"NPC authoring (proposed 2026-12-12)" and the regenerated indexes. **Read against:** `docs/design/boundaries.md`
§6.2, §6.3, §8.1; `docs/design/records_layout.md` §6; `docs/roadmap.md` Phase 3 tier B and Phase 4;
`docs/maxim_upstream/exp64_cradle_conduct_prereg_DRAFT.md`; `docs/design/npc_inspector.md` §1; the sibling notes
at `origin/phase1/engine-components-note` (#126) and `origin/phase1/creator-content-note` (#125, `f2426a9`); Maxim
`c56fb0e03` through git refs (`git show c56fb0e03:src/maxim/_data/components/npcs/street_fixer.yaml`). Nothing was
run apart from those reads.

**Counts:** 1 BLOCKER, 5 SHOULD-FIX, 3 NIT.

The note is a planning input and says so, and most of it routes to owners correctly (CC5 for bodies, CC6 for the
mechanism format, the inspector unchanged, OD-B1 to OD-B3 by id). The findings below are where it, or the two
records that make its rulings binding, contradicts a document that owns the thing it relies on.

---

## BLOCKER

### A-B1. The rulings gate on Exp 64, which tests the path the note calls `narrated`

**Anchor:** `docs/plans/npc_authoring_note.md::§1 (Verdict), §3 NA3, §5 Q1/Q2`;
`docs/design/decisions/npcs_and_sem/O167-npc-authoring-rulings-q1-q6.md` (Q1, Q2);
`O166-an-npc-s-dispositions-are-lived-not-typed.md` (the revisit clause).

**Defect.** The note says Exp 64's draft "is the experiment this tool rests on" and that the tool is "a front end
to the Phase 4 cradle writer". O167 Q2 then schedules the workbench's design "after Exp 64's first verdict", and
O166's open clause revisits the rule "if Exp 64 returns a null". But Exp 64, as drafted, tests the other path:

- its mechanism is "cradle episodes written through the seed-memory path → Hippocampus → recall into the NPC
  prompt" (draft, "Claim"), and its prerequisite 3 is the seed-memory write path (OD-B3);
- its lives are "assembled, not written per seed": a fixed event pool, assembled in code, "a seed costs no LLM
  calls before the probe" (draft, "Lives are assembled"). Phase 4's cradle writer is that same assembler.

NA3 and O167 Q1 rule that formative episodes are **lived as scenes** (`experienced`), and that writing episodes
into memory is `narrated` and discounted under Maxim's provenance plan. So the experiment named as the gate
measures exactly the path the ruling demotes, and the cradle writer the workbench "fronts" produces written
memories, not lived scenes.

**Failure scenario.** Exp 64a passes on recall of written cradle text. The planning session reads O167 Q2 as
satisfied and opens `npc_authoring.md` for a lived-scene pipeline whose central claim (a lived life changes
conduct) has never run; the crucible's "behaviorally inert" result, which concerns the substrate a lived life
writes, is untouched by that pass. Or Exp 64a returns a null on written recall, and O166 is revisited although
the path O166 requires never ran. Either way a recorded owner ruling is triggered by evidence that cannot answer
its question.

**Why BLOCKER.** O167 records the owner's acceptance of Q2 on the note's premise that Exp 64 is the evidence this
tool rests on. That premise is false as the documents stand, so the ruling should be re-put to the owner with the
mismatch stated (which evidence would show a lived scene changes conduct: an Exp 64 arm with lived cradles, a
separate experiment through Maxim's process, or the GL4 S1 revival the note's §4 already points at). Which of those
is a design choice, not this review's. The note's §1 and §3 NA3 also need to say that Phase 4's cradle writer, as
the roadmap and Exp 64 describe it, writes rather than lives.

---

## SHOULD-FIX

### A-S1. "Exp 64's arms use such a string" is false at the draft that owns Exp 64's arms

**Anchor:** `docs/plans/npc_authoring_note.md::§2 (The persona string)`, `§5 Q3`; `O167` Q3.

**Defect.** The note states that Exp 64's arms use a role-and-voice persona with no disposition, "so its result
measures the life, not the prompt". The owner of Exp 64's arms is the pre-registration draft, which says only that
all arms "share the persona" and the body, "`npcs/street_fixer`-derived". At Maxim `c56fb0e03`,
`street_fixer.yaml` carries `persona_prompt: "You are a street fixer … Everyone owes you something. You smile too
much and always know more than you let on. Loyalty is bad for business."` and sensors with `initial` values
`trust: 0.4`, `greed: 0.7`, `reputation: 0.6` (verified with `git show` at that commit). That is a typed
disposition and hand-set dispositions, both of which O166 forbids for a shipped NPC.

**Failure scenario.** The pre-registration is filed upstream as drafted. Every arm carries "Loyalty is bad for
business" and `trust` 0.4; arm A's betrayal is measured on top of a typed distrust, so a null is confounded by a
ceiling and a pass doesn't show what O166 says it shows. The note and O167 claim a property the experiment's
owning document doesn't have, and nothing will catch it, because the claim lives only in the plan.

**Owner of the fix:** the Exp 64 draft (its "Arms" section and prerequisite 2), edited in this branch or with a
named trigger before the draft is filed; this is the one-owner rule's "move it to one owner in the same branch".

### A-S2. The note changes boundaries §8.1's NPC-authoring surface without citing it, and doesn't say whose world a life is lived in

**Anchor:** `docs/plans/npc_authoring_note.md::§3 NA1, NA3, NA5`; `docs/design/boundaries.md::§8.1`.

**Defect.** Boundaries §8.1 owns which Maxim surface each adapter may use; its row reads "NPC authoring | game,
when it exists | `AgentFactory`, seed memory, the arc loader". The note never cites that row, and moves the
surface:

- NA3 lives formative episodes "the way `cradle_mother.py` and `curriculum_runner.py` already do", and NA5 uses
  `analysis/substrate_diff.py`, which reads NAc, EC, hippocampus and ATL. None of these is in §8.1's surface, and
  running an agent is the **Agent stepping** adapter's surface (`engine.adapters.agents`: host-called `step`, the
  worker process, the experience driver), not the game's.
- NA1 places every step of the loop, including "Live" and "Talk and act", as views in EC1's plugin, which #126
  defines as an `EditorPlugin` in `client/addons/` writing world documents. The note doesn't say that the agents
  run in the host's worker, behind the membrane, with the plugin only viewing.
- It leaves open whose simulation a life is lived in. `curriculum_runner` and `fixture_orchestrator` run Maxim's
  own fixtures; NA2 requires an episode's places and people to "exist in the NPC's world" (EC1, CC7). A life
  lived in Maxim's fixture world never crosses this repository's membrane, so its percepts are not the ones the
  NPC will sense in play.

**Failure scenario.** `npc_authoring.md` is written from the note. Its author imports `maxim.simulation` and
`maxim.analysis` in `game/` or reaches Maxim from an editor-side process, which §8.1's `protected` import contract
refuses, or, worse, adds them to `allowed_importers` as "what the plan said". Or lives are run in Maxim's fixtures
for speed, and the NPC's learned clusters are keyed to fixture percepts that the game's membrane never emits, so
the twin comparison (NA5) measures a life the shipped NPC cannot recall cues against.

The note's §1 claim "the NPC inspector … never calls into the agent (its §1)" sits beside NA5's use of
`substrate_diff`, which reads agent internals. That is a different tool and may be fine on saved homes, but the
note presents Inspect as "unchanged" and Compare as built from it, without saying Compare is not observation.

### A-S3. O166 is a contract with no owner section, and the design that would own it comes after the phase it binds

**Anchor:** `O166-an-npc-s-dispositions-are-lived-not-typed.md` (`owner_section: []`); `docs/roadmap.md::Phase 4`;
note §3 NA1 ("Owner: a new design … after Exp 64's first verdict").

**Defect.** O166 is a rule other modules depend on: the NPC data the game ships, Phase 4's three NPCs "each
cradled from an authored life", the cradle writer, `docs/book_to_world.md`'s pipeline, and Exp 64's arms. By
CLAUDE.md's test ("if another module depends on a value, it is contract"), it needs one owner section in a design
document. It has none, and the only design named to hold it (`npc_authoring.md`) is scheduled by O167 Q2 after
Exp 64's verdict, which is Phase 4's exit. Phase 4 builds its NPCs before the owner exists.

**Failure scenario.** Phase 4's first-NPC build derives its three bodies from Maxim's `npcs/*` components, as
Exp 64 does, inheriting `persona_prompt` and `initial` trust values. No design section, data-file schema, loader
refusal or check says no; the rule lives only in a decision record and a plan, which Phase 4's checklist does not
read. The first shipped NPCs violate O166 on the day it should first bind. (No `B` row or contract registry entry
holds it either, so it is held by memory.)

### A-S4. O166's title contradicts its body and O167 Q3

**Anchor:** `O166-...md` (front matter `title`, and the bold first sentence); `docs/generated/decisions_index.md`
row O166; `docs/design/decisions/npcs_and_sem.md` row O166.

**Defect.** The title, which the index and the log carry alone, says creators author "never a persona prompt …
for a shipped NPC". The body says Maxim's language path "still needs some persona text", which carries "a role and
a voice", and O167 Q3 rules the same. A reader of the index (`decisions_index.md` shows only the title) gets the
opposite of the ruling on persona text.

**Failure scenario.** A Phase 4 or Exp 64 author reads the index, removes the persona string entirely, and Maxim's
path falls back to `prompt_builder.py`'s hard-coded "You are Maxim, a robot assistant." (OD-B2's row), so every NPC
introduces itself as Maxim's robot. Or a reviewer refuses OD-B2's hook as contrary to O166. The fix is wording
("never a disposition in persona text"), but it changes what a title-only reader is told, so it should fold.

### A-S5. A shipped NPC as a stored agent home is a new distributed format with no owner or version rule

**Anchor:** `docs/plans/npc_authoring_note.md::§3 NA3 (Determinism)`; `docs/roadmap.md::Phase 4` (save format v1);
`docs/design/boundaries.md::§6.2, §6.3, §8.1` (agent-state save; the rerun manifest).

**Defect.** NA3 proposes that "the workbench stores the resulting agent home, so a shipped NPC is the life that was
inspected, not a rerun of it." That makes an agent home shipped content, not save state. Its bytes are Maxim's
internal state (NAc, EC, hippocampus stores). Boundaries places agent-state save in the Agent stepping adapter and
the home's initial state, with the pymaxim version, in the rerun manifest under refuse-on-mismatch (§6.3). Phase 4
plans save format v1 for homes inside saves. The note names neither, and says nothing about the CLAUDE.md rule that
every format is versioned and old fixtures need a migration.

**Failure scenario.** The lock moves (the drift job turns red on a new pymaxim and the rule is "never pin the release
away", O32). Every shipped NPC's home was written by the old version. Either the host refuses them under §6.3's
manifest rule and every authored NPC is lost, or it loads them unchecked into a newer substrate. Re-living the
lives instead is a tier-2 rerun and does not reproduce the inspected NPC, which is the property NA3 promised. The
note should name the owner (Phase 4's save format v1 and the agent-state save) and that this question is open;
deciding it is the design's.

### A-S6. Three new Maxim asks are held only in a plan, not under Phase 3

**Anchor:** `docs/plans/npc_authoring_note.md::§4`; `docs/roadmap.md::Phase 3`; CLAUDE.md "Keep Maxim untouched"
and "Push back on Maxim".

**Defect.** §4 lists three asks (per-agent temperament configuration with verified ranges; provenance labels on
episodes; a question to the crucible's revival), "filed when NA1's design opens". CLAUDE.md: "Anything that needs
a Maxim change goes under Phase 3 in `docs/roadmap.md`", and each proposal is a Phase 3 item. The sibling #126 did
this for an unfiled ask (OD-C17, "No draft yet; the owner decides when it is filed"). The temperament ask is also a
pushback in substance (NAc's gains are global settings by design, `runtime/bio_stack.py`), which the
Bio-faithful lens asks to be named against the decision it argues with.

**Failure scenario.** The third planning session builds its step order from the roadmap. The asks are invisible
there; Q4's "none until then" has no tracked trigger, and the crucible question, which A-B1 shows is the actual
gate for the lived path, waits for a design that O167 Q2 schedules after evidence that cannot arrive without it.

---

## NIT

### A-N1. NA6 restates CC6's and sim_core §5.1's composition rules while naming CC6 the owner

**Anchor:** `docs/plans/npc_authoring_note.md::§3 NA6`.

NA6 says "the format is the contract (CC6's mechanism-catalogue design owns it)", then restates CC6's rule list:
no code (B39), tuning refused at the host's loader, coupling only through declared fields, firing order sorted by
id, an objective an observer never a writer, detectors reach NPCs only through fields. Those are CC6's bullets
(#125, `f2426a9`) and sim_core §5.1's contract. When the mechanism-catalogue design changes one (say, firing order
by a declared priority), NA6 is the stale copy a planner reads. A plan is not under B36's design rule, but the
charter's "a contract the diff states, or restates, in a second place is a finding" applies. A link to CC6 alone
carries the same information.

### A-N2. Citations of ids and sections that exist only on unmerged branches

**Anchor:** `docs/plans/npc_authoring_note.md::§3 NA1, NA2, NA6, §5 Q5/Q6`; `docs/roadmap.md::NPC authoring`.

The note and O167 rest on EC1, EC2, EC4 (#126), CC3, CC5, CC6, CC7 (#125) and O160, none of which is on
`origin/main` (`ls docs/design/decisions/*/ | grep O160` is empty here; O160 is on #125). `lint_ids` checks lesson
citations, not decision citations, so nothing will flag it. If this branch merges first, main cites a decision and
six proposals that do not exist; if #125 or #126 renumber on a collision, `records.py renumber` rewrites only that
branch's lines and these stay pointing at the old ids. The note says "PR #126" and "#125" in places, which helps;
O167's Q6 line and NA6's O160 do not. Either merge after both siblings or mark each such citation as on its PR.

### A-N3. O167 restates the ruling table and makes a mutable plan the ruling's text

**Anchor:** `O167-npc-authoring-rulings-q1-q6.md` ("The table there is now the ruling; in short:" plus six bullets);
`docs/plans/npc_authoring_note.md::§5`.

The ruling exists twice: the plan's §5 table, declared authoritative, and O167's summary. A plan is an input that
later folds edit; a decision record is the durable copy. When the note's table is reworded in a fold (for A-B1, Q2
will be), O167 says the table is the ruling while its own bullets say the old thing. O162 set this pattern for the
creator note, so it is a NIT here, but the record should say which copy wins (the record's, since records are
immutable and the plan is not). Also, the roadmap section does not add the note to "The next steps after `v0.1.0`"
inputs list for the third planning session, where #125 registered its note; the planning session's brief reads
that list.

---

## Not found

- No layering breach in the proposed Godot placement itself: the editor writes documents the server validates,
  and nothing proposes client-side computation feeding the world (authoritative server holds).
- No decision-id collision: O166 and O167 appear on no other remote branch (`git ls-tree` over every
  `origin/*` branch for `O16[6-9]`).
- Records layout: both records are in one log, the indexes are regenerated, and both are well under the 400-word
  decision budget (`records_layout.md` §6).
- The plan is about 1,930 words, under the 2,500-word plan budget.
- NA2's generator rules route to O57, O58, O97, O158 and the stage 1b brief by citation rather than restating
  their contracts in full.
