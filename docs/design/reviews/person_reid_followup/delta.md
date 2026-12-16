# OD-C16 follow-up: delta round

**Lenses:** Bio-faithful integration, Executor and Architecture, one reader. **Reviewed:** the staged fold on
`phase3/person-reid-followup` (unsigned, GPG waiting): `diff -u` of the round-1 draft against
`docs/maxim_upstream/person_reid_followup_DRAFT.md`, and `git diff --cached` for the OD-C16 and OD-C17 roadmap rows,
the README row, the new known gap `a-region-s-authored-name-reaches-maxim-as-its-entity-s-name` and the regenerated
`docs/known_gaps.md`. **Maxim read:** `24c8c6847`, `git show` and `git grep` only (working tree untouched, nothing
fetched); `gh issue view 1971` read only. **Also read:** `bridge.py`, probe `protocol.md` §3, §7 and `results.md`,
`person_reid_DRAFT.md` §2 to §4, O159, O161, O162, O163, sibling known-gap records. `scripts/lint_standards.py` on the
staged tree: PASS, 0 findings.

Statuses are mine (O25), read from the tree, not from the fold table.

## Status of round-1 findings

| Finding | Status | Evidence in the tree |
|---|---|---|
| BF1 B | fixed | "both a per-person merge rate and a miss rate ... median merge ≤ 0.10 and median miss ≤ 0.20 at P = 20" matches `protocol.md` §7 (game bar, owner 2026-11-25); the never-recognise trap is named. Residual in the roadmap row: DL11 |
| BF2 S | fixed | σ_w 0.1, never under clothing stress, 1 to 8 combinations are stated and match `results.md` item 1. Wording: DL6 |
| BF3 S | fixed | centroid policy back in the ask, with Q3's three options |
| BF4 S | fixed | centre vs surround, self-motion and context named; the question is now "take places, and on what input?" |
| BF5 S | fixed | the declared-feature list is withdrawn, so Maxim can no longer plan on handed features. The replacement text has two new defects: DL2, DL10 |
| BF6 S | fixed | the `structure` target claim is gone |
| BF7 N | fixed | voice and gait named as other receptors' inputs |
| BF8 N | rejected (author's non-fold accepted, on a different reason) | the fold removed the "value widens vs clone nodes" framing BF8 objected to; Q4's place form is now a neutral question, so the omitted counter-evidence no longer tilts it. The author's own reason ("citations unverified") is weak alone: Hollup et al. 2001 and Dupret et al. 2010 are checkable |
| BF9 N | fixed | "a population code for bearing". Its location is still wrong: EX6 |
| EX1 S | fixed | as BF6 |
| EX2 S | fixed | "No Overdrive NPC acts through this path yet"; verified: outside `bridge.py`, nothing in `src/` or `scripts/` calls `to_maxim_entity` or `RegionInstrument`, whose docstring says "never an NPC's input" |
| EX3 S | fixed | Venue now adds a pointer on #1967; the roadmap row records it. Its text is not drafted: DL8 |
| EX4 S | open | the §4 self-contradiction is gone, but EX4's second half (voice pitch and gait are not appearance; O162 doesn't rule on them) is now answered by attributing the whole list's withdrawal to O162: DL2 |
| EX5 S | open | parts 1 and 3 fixed ("#1810 itself states no completion rule; this is Overdrive's"). Part 2 isn't: Done when lists Q1's and Q6's place forms but not Q4's, Q5's and Q7's, which the comment asks; and "Q4 to Q7, and Q6's place form" makes the omission read as deliberate |
| EX6 N | open | the header still says §B "has a population code for bearing". At `24c8c6847` §B is lines 234–258 of the fabric plan and holds no population code; the terms are at line 84 (rev 4 table), 155–156 (Representation) and 364 (Stage 0b) |
| EX7 N | open | made worse: "Of the code #1810's §2 cites, `memory/atl.py` changed ... `similarity/ec.py` changed one line" now reads as the complete account of §2's code. `git diff --stat 0dd412e4 24c8c6847` also shows `agents/memory_agent.py` (+56/−10 lines), `memory/concept_extractor.py` (123 lines), `runtime/substrate_proposal.py` (+17), `similarity/encoder.py` (5), all cited in #1810 §2 |
| EX8 N | rejected (author's reason accepted) | the draft's "2026-11-29 UTC" is labelled and correct (GitHub createdAt 2026-11-29T00:23:54Z); the roadmap's pre-existing "2026-11-28" is the local date and matches the probe documents and round-1 reports. Two labelled clocks are tolerable; relabelling the roadmap's date "(local)" would cost one word |
| AR1 B | fixed | Q6 now names `to_maxim_entity` and `generate_tools_for_entity`, says the world can't withhold the name alone, and aims the question at tool addressing. Verified at `24c8c6847`: `tool_bridge.py:1069` `sense_{ent.name}`, `:1077` `read_{ent.name}_{sensor.name}`, `:1089` `{ent.name}_{aff_name}`; `bridge.py:234–239` `Entity(` from the region name. The closing paragraph reopens the commitment: DL3 |
| AR2 S | fixed | known gap filed, cited from both rows. Two defects in the new record: DL1, DL4 (and DL9) |
| AR3 S | open | the place forms stay on #1810 "beside #1971's questions", but nothing on #1971 points here (no cross-link comment drafted or planned, and the OD-C17 correction comment isn't said to carry one), and Done when omits Q4, Q5, Q7 for places (EX5). The failure scenario stands: the place-map plan's owner never sees Q5 and Q7 for places |
| AR4 S | fixed | the misstatement is gone, and the question targets the tool layer |
| AR5 N | fixed | "Where each question now lives" is one sentence citing #1967's comment |
| AR6 N | fixed | the pairwise numbers are gone. The body now neither gives a number nor links the results comment: DL7 |

**Counts:** fixed 16, open 5 (EX4, EX5, EX6, EX7, AR3), rejected 2 (BF8, EX8), deferred 0.

## New findings in text the fold added

No BLOCKER. The stop rule isn't triggered.

### DL1 (SHOULD-FIX): the "correction" of #1971 §4 is itself wrong: `entity_name` does reach the agent

**Location:** `docs/roadmap.md` OD-C17 row ("§4 places the region-name leak in `SensorReading.entity_name` and the
`structure` target rule; it is `Entity.name`"); the known-gap record's last sentence ("#1971 §4 misplaced this leak
in `SensorReading.entity_name` and the `structure` target rule").

At `24c8c6847`, `tool_bridge.py::SensorReadTool.execute` returns `{"entity": reading.entity_name, ...}` to the caller
(line 318), and `ModulatorAffordanceTool`'s output dict carries `"entity": result.entity_name` (line 909). Overdrive's
bridge sets both to the region name (`bridge.py:99`, `RegionInstrument.read`; `:165`, the structure result). And
`_TARGET_RULE` (`bridge.py:115`) tells the agent, in every affordance description, to give the target "by its name".
So #1971 §4 named two real channels and missed the third and largest (`Entity.name`, into every tool name). It was
incomplete, not misplaced.

**Failure scenario:** the correction comment on #1971, written from this row, tells Maxim that `entity_name` isn't the
carrier. A later fix addresses only tool names; the NPC's sensor-read results and affordance results still say
`"entity": "east_corridor"`, and `_TARGET_RULE` still asks for the name. The second public statement on #1971 is
wrong the same way the first was. Also, the known gap then scopes itself to the part only Maxim can fix and drops the
part Overdrive can fix alone (what the bridge puts in `entity_name` and `_TARGET_RULE`).

### DL2 (SHOULD-FIX): "Its list of declared features is withdrawn (O162)" attributes to O162 a ruling it doesn't make

**Location:** draft, "What Overdrive brings", last sentence.

O162 (Q2) rules on appearance: "Optical properties go in the physical spec and NPCs sense them through sight ...
Until sight exists, NPCs perceive no appearance." #1810 §4's list is "height, build, clothing colour, voice pitch,
gait". Voice pitch is not optical, and O162 says nothing on hearing. The comment's own first paragraph says voice is
re-identified from "whatever receptor carries" it, which is a reasonable intent, but it's the author's, not O162's.

**Failure scenario:** a Maxim reader takes O162 as the owner ruling out a declared voice feature too, and plans
#1810's audio-identity route (the fabric's `audio_content` row) with no Overdrive input. If the owner later wants
a declared voice feature, or a hearing receptor before sight, the comment's citation says he already ruled against it.
This is EX4's open half.

### DL3 (SHOULD-FIX): the closing paragraph keeps a place-id commitment the Q6 paragraph says Overdrive can't keep alone

**Location:** draft, "What Overdrive brings": "ground-truth person and place ids stay on the evaluation side",
directly after Q6 says a place's name "reaches it through Maxim's own tool layer, which the world cannot withhold
alone".

A region's authored name is its place id in every practical sense: unique (`checks.entity_key`), stable and
individual. Round 1's AR1 was a BLOCKER because the comment committed Overdrive to withholding a name that Maxim's tool
layer publishes. The Q6 fold fixed that paragraph, but the commitment survives two paragraphs later, unqualified.

**Failure scenario:** Maxim reads the last paragraph as Overdrive's promise and the Q6 paragraph as an exception it
doesn't reconcile; the first place-learning NPC on today's bridge breaks the promise publicly. A clause tying the
place half to Q6's answer and the known gap would close it.

### DL4 (SHOULD-FIX): the known gap cites O159 and O163 for a rule neither states

**Location:** known-gap record: "An NPC that acts through this path is told every place's name, which O159 and O163
rule out as perception for an NPC that must learn places".

O159 rules that sight is Maxim's and crosses as pixels; it says nothing on names. O163 (2) keeps the goal "places known
from motion, recognised by sight and labelled by the names people use". The nearest owner text is O161 (Q6), which O163
amends: a location concept formed "from what is perceived there (the name people give it, the structures one sees)".
None says a world-assigned name may not reach the agent; that is an inference (a sound one), and the explicit rule is
the author's own (#1971 §4, "never ... hand an NPC ... a place label as perception").

**Failure scenario:** a later session treats the gap as an owner ruling and refuses an owner-approved design that,
say, lets a lab NPC read region names; or the owner, reading the record, finds a ruling attributed to him that he
didn't make. Either way it's the overstatement O25 exists to catch. Cite O161 (Q6) and O163 (2) as the goal and say
the rule is inferred from them.

### DL5 (NIT): "builds each tool's name and description from `Entity.name`" overstates for affordance tools

**Location:** draft, Q6 paragraph; same claim in the known gap's list.

`tool_bridge.py:420` uses `schema.description or f"Execute {affordance_name} on {entity.name} ..."`; Overdrive's
`StructureModulator` supplies every description, so its affordance tools carry the name only in the tool name (and in
`_TARGET_RULE`'s "by its name"). Sense and read tools do carry it in both name and description (lines 308, 1013).
`_resolve_tool_name` may also prepend parent names. **Failure scenario:** a maintainer checks the claim against an
Overdrive-built entity and finds an affordance description without the name. The claim is otherwise right.

### DL6 (NIT): "met only at low within-person noise (σ_w 0.1)" has lost the layer it was about

**Location:** draft, "What the probe still supports".

`results.md` item 1's "10 conditions ..., all σ_w 0.1" is the shipped encoder's online stage, whose mechanism cross
ran only σ_w {0.1, 0.4} (`protocol.md` §3, Stage 2). With AR6's cut the comment no longer says which layer, and the
offline main cross meets the game bar at σ_w 0 to 0.1 with N ≥ 6 and at 0.2 for N = 10 tight ("Where both fail").
σ_w's unit (a fraction of the between-person SD) isn't given. **Failure scenario:** a Maxim reader checks
`results.md`, finds passes at σ_w 0 and 0.2, and reads "only at σ_w 0.1" as wrong. Say "on the shipped encoder, of the
two noise levels crossed (0.1 and 0.4 of the between-person SD)".

### DL7 (NIT): the body gives neither a number nor a link for "not the pairwise band"

**Location:** draft, "What the probe still supports".

The header names the results comment; the comment body doesn't. AR6's fix was to cite the earlier comment's point 1;
the fold removed the numbers without adding the link. **Failure scenario:** the one substantive ask rests on an
unsupported assertion that pairwise bands mislead; a reader of #1810 must find the 2026-11-29 comment unaided.

### DL8 (NIT): the #1967 pointer has no drafted text

**Location:** draft Venue ("a one-line pointer on #1967"); "a pointer there links it"; roadmap OD-C16 row.

The pointer is a public post with no reviewed text, and BF's round-1 note (the A4 gain is `world`'s, and a visual
receptor is not `world`, so the point may not bear on pixels) is the kind of thing its one line must get right.
**Failure scenario:** the pointer is written at posting time, unreviewed, and overclaims the gain result's bearing on
the visual route.

### DL9 (NIT): the known gap's `closes_at` names a trigger, not a step

**Location:** known-gap front matter, `closes_at`.

Records without a scheduled step say so (`guest-text-carries-a-bounded-hidden-channel`: "unscheduled: ..."; the
header: "Each names the step that closes it"). "The step that first lets an NPC act through `to_maxim_entity`" names
none. **Failure scenario:** a scan for unscheduled gaps misses this one. Prefix "unscheduled:" or name the step
(Phase 4's first NPC body, if that's it).

### DL10 (NIT): "§4 stands where it concerns identity" lists four bullets of seven without saying the rest's fate

**Location:** draft, "What Overdrive brings".

Kept: no name in any field, errors are the point, oracle baseline, evaluation-side ids. Unmentioned: continuity only
as perceived, observer-chosen attention, no person table, and §4's "strict red gate ... beside a passing test that the
membrane hands Maxim the features", which O162 changes into a test on pixels. All three unmentioned bullets concern
identity. **Failure scenario:** a reader reads the list as exhaustive and asks whether Overdrive dropped "no person
table"; the membrane test's new meaning (BF5 and EX4 named it) is left unstated.

### DL11 (NIT): the OD-C16 row still summarises the probe point as "the probe's merge-bar method"

**Location:** `docs/roadmap.md` OD-C16 row, fold-added sentence.

The draft now asks for a two-sided bar (BF1). "Merge-bar method" is BF1's one-sided framing. **Failure scenario:** a
later session drafts from the row, not the comment, and asks for merge alone again. Say "the two-sided game bar".

## Also checked, no finding

- Probe facts restated in the fold: the bar (`protocol.md` lines 182–183), clothing stress row 1 in all 300 cells
  (`results.md` table), "1 to 8 of the mechanism combinations" (item 1). The centroid options match #1810 Q3.
- #1971's body says "place re-identification is person re-identification"; the draft's paraphrase is fair. #1971 §4
  (line 60 of its body) names `entity_name` and the `structure` target, as the OD-C17 row says, and never names
  `Entity.name`.
- The known-gap record matches its siblings' front matter (version, id, slug, title, date, kind `trust boundary`,
  gate, closes_at), and the regenerated index carries it; the standards lint passes.
- No request hands an agent a label or oracle; the Q6 question pushes the right way.
