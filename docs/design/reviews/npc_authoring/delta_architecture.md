# NPC authoring note, delta round 1: Architecture

**Lens:** Architecture (`docs/code_review.md`; one owner per contract, layering, records, roadmap and foundations
rows). **Diff:** `git diff 1ff1b95 170484a` (the note, O168, lesson 67, OD-B14 to OD-B17, the roadmap section
"NPC authoring", the foundations-plan id list, the regenerated indexes). **Read against:** `round1_architecture.md`,
the fold claims in `README.md`, `docs/roadmap.md` (Phase 3 tier B, Phase 4, "The next steps after `v0.1.0`"),
`docs/design/boundaries.md` §5.3 and §8.1, `docs/design/records_layout.md` §4 and §5, and Maxim `c56fb0e03` through
git refs only (`git show`, `git grep`, `git ls-tree`): `docs/plans/archive/persona_cleanup_and_mode_transition.md`,
`docs/plans/deferred/bio_system_plugin_plan.md`, `docs/plans/grounding.md`, `src/maxim/create.py`. I also ran a
collision scan of every `origin/*` branch for O166 to O168, lesson ids 6x (64 to 69) and OD-B14 to OD-B19. Nothing else was
run.

**Statuses (O25, read from the tree):** 8 fixed, 2 open (A-S3, A-N3), 0 deferred, 0 rejected. A-B1's unfolded
second half is carried into DA-1.
**New findings:** 0 BLOCKER, 4 SHOULD-FIX, 2 NIT.

---

## Round-1 statuses

| Finding | Status | Reading from the tree |
|---|---|---|
| A-B1 (rulings gated on Exp 64, which tests the written path) | **fixed** | O168 Q2 re-gates the design on a lived-path verdict (OD-B17). Note §1 now says Exp 64 "tests the written path, not the lived one", and §5 Q2 matches. The finding's second ask, that §1 and NA3 say Phase 4's cradle writer writes rather than lives, was not folded. That part is carried as DA-1 together with A-S3. |
| A-S1 (Exp 64 arms' persona claim false) | **fixed** | The false claim is gone: §1 says Exp 64's body derives from `street_fixer`, whose persona is dispositional, and O168 records the author's correction. O168 scopes O166 to shipped NPCs and lets an experiment hold a dispositional persona constant as a control. That is the owner's ruling, so the Exp 64 draft needs no edit for O166. Whether the constant persona confounds Exp 64 is a question for the Bio-faithful or Executor lens, not for this one. |
| A-S2 (§8.1 surface; whose world) | **fixed** | NA1 now places the agents in the host's agent workers and says the design amends §8.1. NA3 and O168 settle whose world it is: Overdrive's, through the membrane. NA5 no longer presents Compare as built from the inspector, and it calls `substrate_diff` explanatory only. Its `maxim.analysis` import surface falls under the §8.1 amendment NA1 hands to the design. |
| A-S3 (O166 has no owner section; Phase 4 binds first) | **open** | The author did not fold this, giving the reason "Phase 4's design is its owner when it opens". Nothing in the tree records that: `owner_section: []` on O166 and O168, and no Phase 4 bullet (roadmap lines 396 to 421) cites O166 or O168. The failure scenario stands and is now sharper (DA-1). A one-line Phase 4 bullet citing O166 and O168 would close it, because no owner section is needed until the design exists (unverified). |
| A-S4 (O166's title contradicts its body) | **fixed** | This is the owner's path: O168 states the title's reading, and both generated indexes now show O166 as "live; amended by O168" beside the title. A title-only reader is pointed to the amendment. |
| A-S5 (shipped agent home as an unowned format) | **fixed** | NA3 "Shipping" and O168 keep the home on the machine it was lived on. The owner is named: Phase 4's save format together with §5.3's agent-home row, which also covers a pymaxim move. I checked §5.3 (line 312): it holds the gate-to-be and the per-install HMAC as cited. |
| A-S6 (Maxim asks held only in the plan) | **fixed** | OD-B14 to OD-B17 are in Phase 3 tier B and in the foundations plan's "Not in it yet" list, and the collision scan found no other branch using them. Their content has new defects (DA-2, DA-3, DA-5). |
| A-N1 (NA6 restates CC6) | **fixed** | NA6 is cut to the editor and its one rule, and it links to CC6 and to `sim_core.md` §5.1. |
| A-N2 (citations to unmerged ids) | **fixed** | The note's header lists every id from an open PR together with its PR, and inline marks back that up. O167's Q6 line is still unmarked, but O167 is an owner-ruled record, now amended. |
| A-N3 (O167 makes a mutable plan the ruling's text) | **open** | The failure scenario happened in this fold. §5's table was rewritten to O168's rulings, while O167 still says "The table there is now the ruling" and its bullets give the old Q1 and Q2. O168 amends the changed rows, which limits the damage, but no record says that the record, not the plan, wins. The second half (the planning-inputs list) is moot: the roadmap section names the note as an input for the third planning session. |

---

## New findings

### SHOULD-FIX

#### DA-1. The workbench still "fronts Phase 4's cradle writer", and Phase 4 builds shipped NPCs with no O166/O168 bound

**Anchor:** `docs/roadmap.md::NPC authoring (proposed 2026-12-12)` (rewritten in this fold: "a no-code workbench that
fronts Phase 4's cradle writer"); `docs/plans/npc_authoring_note.md::§1 Verdict` ("buildable as a front end to the
Phase 4 cradle writer"); `docs/roadmap.md::Phase 4` (lines 417 and 418, unchanged).

**Defect.** Phase 4's cradle writer is "an arc's fixed event pool plus handcrafted inflection points, assembled per
NPC in code". That is Exp 64's assembler, which writes through seed memory. O168 rules that seed-memory facts are
`apparatus` and context only, and that formative scenes are lived in Overdrive's world through the membrane. The fold
kept the "fronts the cradle writer" framing in two places it rewrote, and left Phase 4's "three NPCs … each cradled
from an authored life" without saying which path cradles them. Those three NPCs are shipped NPCs, which is exactly
what O166 binds under O168, and Q2 makes them the building gate.

**Failure scenario.** Phase 4's session reads its own section, which is the only one its brief cites. It builds the
cradle writer as specified: assembled lives, written through OD-B3's seed memory. It ships the ripperdoc, the fixer
and the street kid with dispositions that come from apparatus writes. Under O168 those NPCs are non-compliant, and the
workbench Q2 then builds on them fronts a writer whose output O168 refuses to count as a lived life. This is A-B1's
unfolded second ask and A-S3's scenario, made concrete by text the fold rewrote.

**Fix (unverified):** state in the note's §1 and in the roadmap section that Phase 4's cradle writer, as written,
produces `apparatus` lives, and add a Phase 4 bullet that binds its NPCs to O166 and O168. Which path Phase 4 then
uses is the owner's call.

#### DA-2. OD-B14 pushes back against a scope note that doesn't cover the files it targets, in a plan that holds no ruling

**Anchor:** `docs/roadmap.md::Phase 3 tier B, OD-B14`; `docs/plans/npc_authoring_note.md::§1` ("rules NPC
`persona_prompt` 'separate concept … do not touch'") and §4.

**Defect.** At Maxim `c56fb0e03`, the "do not touch" in `persona_cleanup_and_mode_transition.md` (its lines 59, 60
and 133) covers "`persona_prompt:` fields on individual NPCs in `scenarios/campaigns/*.yaml`": narrative metadata for
the DM runtime. The note's evidence is `_data/components/npcs/street_fixer.yaml` and
`runtime/agent_pool.py`'s "Your personality:" turn, and neither falls under that exclusion. The plan is also
"ARCHIVED … COMPLETE", a clean-up plan whose exclusion bounds its own deletion. It does not rule that NPCs keep
dispositional personas. The principle the note quotes (line 40: "identity emerges from learned experience") is
quoted accurately. CLAUDE.md's pushback rule requires naming the decision argued against, and this names the wrong
target.

**Failure scenario.** The pushback is filed as written. Maxim's answer is that the line scoped a finished clean-up to
campaign YAMLs, that component personas and the pool's prompt were never covered by it, and that there is nothing to
reverse. The real question, whether Maxim's component NPCs and the lightweight turn should carry dispositional
persona text, is never asked of the code that does it. OD-B14 is closed as answered.

**Fix (unverified):** retarget OD-B14 at what does it at `c56fb0e03` (the `npcs/*` component personas and the pool's
"Your personality:" turn), cite the archived plan's line 40 as the supporting principle, and say "searched, no ruling
found" if a search of `DECISIONS.md` finds none. I found no `persona_prompt` hit in `DECISIONS.md` at `c56fb0e03`.

#### DA-3. OD-B15 calls `bio_system_plugin_plan.md` Phase 4 "the per-agent config plan"; it is per-agent enablement, in a plan deferred on unrelated triggers

**Anchor:** `docs/plans/npc_authoring_note.md::§1 (Temperament)`, `NA4`; `docs/roadmap.md::OD-B15`.

**Defect.** At `c56fb0e03`, Phase 4 of that plan is "Per-agent config for bio-system **enablement**": it turns
bio-systems on or off per agent (`enabled: [...]`, `disabled: [nac]`), at about 100 lines. It has no per-agent
parameter values and no ranges. The plan as a whole is "Deferred", revived by an external contributor adding a
bio-system, by the `BioSystem` Protocol plus appetite, or by a research A/B need. Under CLAUDE.md's "search Maxim
before proposing" rule, an ask that duplicates an existing plan becomes a question to it. This ask (per-agent NAc gains
with verified ranges) is not in that plan, so filing it as a "question" to it is a misclassification.

**Failure scenario.** The planning session reads OD-B15 as "Maxim has a plan; we only ask a question", and gives it no
proposal or draft. Maxim answers that Phase 4 is enablement and the plan waits on its revive triggers. Q4's "none
until then" then waits on triggers that NPC authoring can't fire. NA4's knobs stay unexposed with no tracked new ask.

**Fix (unverified):** record OD-B15 as a new ask, citing the plugin plan's Phase 4 as adjacent (enablement only) and
`create.nac(**config_kw)` as the existing standalone path.

#### DA-4. O168 and NA3 promise that seed-memory facts are never credited and "can't shape a disposition"; at `c56fb0e03` that holds only after GL3.B1's credit flag flips, and no row tracks the flag

**Anchor:** `O168-…md` (Q1, amended: "seed-memory facts are `apparatus`, context only");
`docs/plans/npc_authoring_note.md::NA3` ("recorded and never credited … it can't shape a disposition");
`docs/roadmap.md::OD-B16` ("so a written fact is never credited").

**Defect.** `grounding.md` G16 at `c56fb0e03`, the row these cite: "Under TR20 (G24) … the 'never credit' half acts
only once GL3.B1's credit flag flips; until then every writer, `apparatus` included, credits as today and is only
recorded." The note's own §1 says G24's flag is off, yet NA3, O168 and OD-B16 state the guarantee unconditionally. An
owner ruling now rests on a Maxim behaviour that is off by default. Neither OD-B16's question nor any row names the
flag's flip as a precondition.

**Failure scenario.** Phase 4 or the first workbench slice writes background facts through OD-B3 once it lands,
relying on O168's "context only". With the flag off, those writes credit as today, and to the extent OD-B3's path
reaches NAc they shape valences. The shipped NPC's disposition then partly comes from text, which is the outcome O166
forbids, and no check or row would notice.

**Fix (unverified):** make the guarantee conditional in NA3 and OD-B16 ("once GL3.B1's credit flag is on"), and add
the flag's flip to OD-B16 as the trigger on which background facts may be written for a shipped NPC. O168's wording
is the owner's: report it rather than edit it.

### NIT

#### DA-5. OD-B17, the one gate on the design, has no draft, no owner and no filing trigger

**Anchor:** `docs/roadmap.md::OD-B17`; `docs/plans/npc_authoring_note.md::§4`.

A new Maxim experiment needs a pre-registration and a four-lens design review (CLAUDE.md, "Keep Maxim untouched"). The
row has neither a draft in `docs/maxim_upstream/` nor a "No draft yet; the owner decides when it is filed" line of
the kind #126 used for OD-C17. The roadmap section gives the third planning session the first slice, not OD-B17. Since
O168 makes OD-B17's verdict the design's gate, no step owns starting it, and the design can wait indefinitely without
anyone being asked.

#### DA-6. O168's index title and its front matter overstate "an agent home stays where it was lived" as unconditional

**Anchor:** `O168-…md` `title`; `docs/generated/decisions_index.md` row O168.

The body makes the rule conditional ("until Maxim's persistence is pickle-free and Phase 4's save format owns the
home"), but the title, which is all the index shows, does not. This is the same title-versus-body pattern as A-S4, on
a new record that can still be edited before merge. A title-only reader concludes that homes never move. That is low
harm today, because it is the stricter reading.

---

## Not found

- **No id collisions:** no other `origin/*` branch holds O166 to O168, lesson 67 or OD-B14 to OD-B17. Lesson ids 6x (64 to 66)
  are on #125 and #126, so 67 skips correctly.
- **Records are well-formed:** O168's `amends: [O166, O167]` derives "amended by O168" on both rows of both indexes,
  and lesson 67's slug may differ from its title (`records_layout.md` §5). O168 is about 280 words, under the
  decision budget.
- **The note is within budget:** about 2,430 words by `wc -w`, under the 2,500-word plan budget, with little room
  left.
- **No layering breach:** NA1 keeps agents in host workers behind the membrane, and the editor only views documents.
