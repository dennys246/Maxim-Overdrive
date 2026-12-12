# Engine components, round 1: Wire integrity

Scope: `git diff origin/main...HEAD` on `phase1/engine-components-note` at 5a2b2b6: the new plan
`docs/plans/engine_components_note.md`, the roadmap's "Engine components" section and its OD-C17 row, decision record
O161 (`docs/design/decisions/boundaries/O161-…`), one line of `docs/plans/foundations_plan.md`, and the regenerated
`docs/design/decisions/boundaries.md` and `docs/generated/decisions_index.md`. Applied as a design review: every
line outside the hunks that produces or consumes a contract the diff touches or cites.

Read: `docs/code_review.md` (Wire integrity and its contracts subsection, Design reviews), `docs/design/records_layout.md`
(§5–§7), `tile_and_client.md` §1.3, §1.4, §2, §6.2, `client_rendering.md` §3.1, §4.2, `boundaries.md` §4.3, §4.4,
§6.2, §6.3, `sim_core.md` §14, `world_model` decisions D21 and D33, `docs/plans/long_term_features.md`
(Performance), `docs/plans/body_standard_note.md` R2, the B5 row, the roadmap's Phase 3 table, Phase 8, the
"next steps after `v0.1.0`" section and its `## ` headings, `src/simcore/core/inputs.py`, every declared `Format(`
in `src/`, `scripts/check_plan.py`, `scripts/lint_markers.py::phase_sections`, and on the open branches
`origin/phase1/creator-content-note` (PR #125: `creator_content_note.md`, its roadmap and foundations-plan hunks,
O159, O160) and `origin/phase1/remote-client` (PR #124: its roadmap's Phase 9).

Ran (read-only, `PYTHONDONTWRITEBYTECODE=1`): `/opt/homebrew/bin/python3.12 scripts/check_plan.py`, which gave PASS
with 0 findings. `lint_ids.py`, `lint_records.py` and `records.py` can't import `yaml` under that interpreter, so I ran
them with the main checkout's existing `.venv` (nothing installed): `lint_ids` exit 0, `lint_records` PASS with 0
findings, and `lint_standards.py --base origin/main` PASS with 0 findings (25 rules held by a check, 26 by review). The
id sweep ran `git grep -E 'OD-C17|\bO161\b|OD-C18|\bO16[0-9]\b|\bEC[1-5]\b'` over every `origin/*` branch except this
one, and found the highest decision id on each branch from `docs/design/decisions/*/O<n>-*` filenames.

## Id collisions

No collision. O161 and OD-C17 appear only on this branch. The highest O id on each branch: main O154, remote-client
O155, specgen1c-brief/-build O158, creator-content-note O160, this branch O161. On the creator branch, OD-C18 sits
next to this branch's OD-C17, so the two sessions coordinated their numbering. EC1–EC5 appear nowhere else.

## The contract table

| Contract | Producer (before → after) | Consumer (before → after) | What the consumer gets |
|---|---|---|---|
| Decision id O161 (family O, `boundaries` log) | none → record file with front matter `version, id, slug, title, date, who, owner_section: []` | `records.py index` → `boundaries.md`, `decisions_index.md` (regenerated; both hashes updated); `lint_ids`, `lint_records` | one record, one id, valid schema. OK (lints pass) |
| O161's cited owners: "Phase 9's per-object permissions" | none on main → O161 (Q1), plan Q1 | the in-game build mode, whenever it is designed | an owner that doesn't exist: Phase 9 isn't on main, and remote-client's Phase 9 has no permissions item (W1) |
| Phase 3 id OD-C17 (roadmap table row) | none → `docs/roadmap.md` Tier C row | `lint_ids` (row format, unique id), `check_plan.py` (every OD id listed in the plan), `foundations_plan.md` "Not in it yet" | one row, listed in the plan; both checks pass. OK. The row is the only record of a Maxim plan (W9) |
| `foundations_plan.md` line 63 | `…OD-C16;` → `…OD-C16, OD-C17;` | `check_plan.py` | presence satisfied; word budget held (PASS). Merge note: #125 edits the same line to add OD-C18, so whichever merges second resolves by hand to `OD-C16, OD-C17, OD-C18`. OK |
| Roadmap headings (`## …`) | Phase 0–8, "Before the repository goes public", "Standing rules", "Open questions" → plus "Engine components" before "Standing rules" | `lint_markers.phase_sections` (keys on `## Phase N:`; any other `## ` ends a phase); `check_plan.py` ("## Open questions") | the new heading isn't a phase and comes after every phase, so no phase section changes. OK. #124 adds `## Phase 9` before "Before the repository goes public": a nearby edit, but it doesn't conflict |
| Roadmap "Owned already" claims | none → navigation, body standard, the creator-content note, "the remote-play phase" | the third planning session, which reads the roadmap as its input | two of four named owners are unmerged proposals, and the plan's own table marks them "proposed" (W2) |
| Scene format (`scene.py::SCENE`, owner `tile_and_client.md` §1.3) | the repo's hand-written scenes → plus EC1's editor (proposed) | `inputs.py::build`, `Simulation.from_documents`, the intent log header's digests | a second producer, outside the repo, of a format whose rules assume scenes live only in the repo; and content (zones, objects) that v1 refuses (W3) |
| Scenario / script of inputs (owner `tile_and_client.md` §6.2; intent log, `sim_core.md` §14) | `tests/scenarios/alley_exit.yaml` (versioned script with asserts) → plus EC2's "scenario file" (proposed) | the replay test; EC2's harness | a possible second format for the same thing, because EC2 doesn't cite §6.2 or the log (W4) |
| Snapshot channels (`client_rendering.md` §4.2, `contract: snapshot.channels`) | unchanged | EC3 / Q4 (presentation audio) | the plan says "fire channels", but the registered channels are `material region crack temperature_c` plus the fuel tables (W7) |
| Divergence classes (ANALOG, OPEN: `boundaries.md` §4.3–§4.4, `npcs_and_sem.md`) | unchanged → O161 (Q4) and EC3 add "a named player-side divergence" | whoever records the audio divergence | a class with no owner on main; it comes from CC1 on the unmerged #125 (W5) |
| `client_rendering.md` §3.1 (T9) | unchanged | plan §3 "leaves to its owners" | the citation is correct (interpolation allowed, own collision and sent positions forbidden), but it restates the 100 ms number (W6) |
| `tile_and_client.md` §2 (walk grid, A\*, cap, replanning) | unchanged | plan §2 | correct values (0.1 m, 8-connected, 4,800 nodes, `imagine` and `set_material` replans), all restated (W6) |
| D21 (`world_model`) | unchanged | plan EC5 | misread: D21 allows coarsening or sleeping where the outcome is provably unchanged (W8) |
| D33 (`world_model`) | unchanged | plan EC1 | stretched: D33 rules imagined objects at `place`, not authored scenes (W8) |
| `boundaries.md` §6.2, §6.3 (save = checkpoint + log; replay tiers) | unchanged | plan §1 table, EC2 | correct: §6.2:452–453 and §6.3's tier table say what EC2 relies on (tier-1 world bit for bit; a live run reproduces the outcome class only). OK |
| `sim_core.md` §14, `inputs.py` | unchanged | plan §1, EC1 | correct citations. OK |
| B5 (`docs/standards_backlog/B5-performance-budgets.md`), `long_term_features.md` Performance | unchanged | plan EC4, O161 (Q2, Q5), roadmap EC4 | the 0.7 s per `advance(0.5)` at 1.92 × 10⁶ cells matches the source. OK |
| Body standard R2, T6, OD-C11 | unchanged | plan §2 | correct citations. OK |
| Phase 8 seam bullet (O117, R9) | unchanged | plan §2 gap 1, EC5, O161 (Q5), roadmap EC5 | the seam contract exists as a Phase 8 precondition; adding a far-tile policy to it is a proposal for that design. OK |
| Generated indexes | `records.py index` | the next branch to merge a decision | #125 (O159, O160) and #124 (O155) conflict in `decisions_index.md` and in `boundaries.md`'s generated log by design (records_layout §5), and `records.py index` resolves it. OK |
| "Checked at Overdrive `19688e1`" | — | readers | it's an ancestor of HEAD (#109's merge). OK |

## Findings

### W1 SHOULD-FIX: O161's Q1 hands the in-game build mode to an owner that doesn't exist

Location: `docs/design/decisions/boundaries/O161-…md` (Q1); `docs/plans/engine_components_note.md::§4 Q1`.

Defect. O161 is permanent, and it says "an in-game build mode waits for Phase 9's per-object permissions". Phase 9
isn't on main. On `origin/phase1/remote-client` (PR #124), `## Phase 9: Hosted and public servers` mentions no
permissions, editor or build mode (I grepped that section for `permission`, `editor`, `audio` and `EC[0-9]`). The only
text that gives per-object permissions to Phase 9 is the unmerged creator note: CC9 says "Owner: Phase 9's design for
permissions", and its Q7 says "Routed to Phase 9 (CC4, CC9)".

Failure scenario. All three PRs merge, and the roadmap's Phase 9 still has no permissions item. The build mode's
precondition then lives only in two notes and a decision record, and no design or phase is assigned to write it. Or
#125's Q7 is re-ruled, and O161 cites a dependency nobody owns. Either way the trigger never fires and nothing goes red.

Fix (unverified). Have O161 and plan Q1 cite the owner by its real path ("per-object permissions, routed to Phase
9's design by `creator_content_note.md` CC9 / Q7"). Whichever of #124, #125 and #126 merges last should add a
per-object permissions item to Phase 9's section, so the ruling has a live owner.

### W2 SHOULD-FIX: the roadmap calls proposals "owned already"

Location: `docs/roadmap.md::Engine components (across phases; proposed 2026-12-11)`, the "Owned already" bullet.

Defect. The bullet lists "creator scripting and asset import (the creator-content note), and multiplayer netcode
(the remote-play phase)" as owned. On main, `docs/plans/creator_content_note.md` and a Phase 9 section don't exist;
they are PRs #125 and #124, both open. The plan's own §1 table marks all three as "proposed". The roadmap is what the
third planning session reads, and it states a stronger claim than its source does.

Failure scenario. #126 merges first, and the planning session sees creator scripting, asset import and netcode as
placed. If #124 or #125 is reworked or rejected, the roadmap keeps claiming owners that don't exist, and the gap
analysis has a hole that no "gap" bullet shows.

Fix (verified by grep against `origin/main`). Split the bullet: "owned" for navigation (`tile_and_client.md` §2) and
animation (the body standard); "proposed elsewhere" for creator scripting and asset import (PR #125) and netcode
(PR #124, Phase 9). Change the wording when those merge.

### W3 SHOULD-FIX: EC1 adds a second, out-of-repo producer of the scene format without naming the format's rules it breaks

Location: `docs/plans/engine_components_note.md::§3 EC1`; owner affected: `tile_and_client.md::§1.3`,
`src/simcore/core/scene.py::SCENE`.

Defect. EC1's editor "places materials, objects, spawns and zones in metres, and writes the world's documents". Three
contracts outside the hunk are affected, and EC1 names none of them:
1. `tile_and_client.md` §1.3 says scene v0 "is refused by version, never migrated, since scenes are repo-only (step
   3b)". An editor that creators use outside the repository ends that premise. From then on, every scene format bump
   needs a migration (CLAUDE.md, "Every format is versioned … needs a migration or a version bump"), or it strands
   creators' files.
2. Scene v1 refuses zones by path (Phase 2), and there are no "objects" in a scene until `subcell_solids.md` S1's
   store exists. The editor's stated output isn't a valid document of any current version.
3. The editor is a GDScript writer of a format whose only reader is Python. The codebase's pattern for such a pair is
   committed golden fixtures that both sides test against (`client/tests/fixtures/wire/`, `scripts/wire_fixtures.py`).
   EC1 doesn't require one.

Failure scenario. The authoring design is written from EC1 as it stands. The editor ships writing scene v1 with a
zone, and the loader refuses the file. Or a later scene v2 lands under §1.3's no-migration rule, and every creator's
saved room becomes unloadable.

Fix (unverified). EC1 cites `tile_and_client.md` §1.3 and `scene.py::SCENE` as the format's owner, and states three
things for `authoring.md` to resolve: the repo-only premise ends with the editor, so the migration rule is reopened;
zones and objects wait for their scene versions; and a Python/GDScript round trip with committed fixtures. This is
"Mirror" and "Persisted state" in the charter's contract types.

### W4 SHOULD-FIX: EC2's scenario file restates a format that already has an owner

Location: `docs/plans/engine_components_note.md::§3 EC2`; existing owners: `tile_and_client.md::§6.2` and
`sim_core.md::§14` (intent log v0, `src/simcore/host/intent_log.py::INTENT_LOG`).

Defect. EC2's "scenario file holds a world's documents, scripted intents and expectations". `tile_and_client.md`
§6.2 already owns "a versioned script of inputs at apply ticks" with asserts per row (`tests/scenarios/alley_exit.yaml`),
and the intent log already owns intents over ticks together with the documents' digests in its header. EC2 cites
neither.

Failure scenario. `authoring.md` defines a third format for scripted intents at ticks. The exit script and the
harness's scenario then diverge in vocabulary or version, and a fix to one (for example, 5b's action vocabulary v1)
misses the other. That is the "copy that an edit misses" which B36 exists to prevent.

Fix (unverified). EC2 names §6.2's script and the intent log as the formats the harness extends or reuses. Its only
new part is the expectation, an observer over frames, whose owner it then names.

### W5 NIT: "player-side divergence" is a class with no owner on main

Location: `O161` (Q4); `engine_components_note.md::§3 EC3`, `§4 Q4`.

Defect. The divergence classes on main are ANALOG and OPEN (`boundaries.md` §4.3, §4.4, §6.4; `npcs_and_sem.md`).
"Player-side divergence" comes from the unmerged `creator_content_note.md` CC1. O161 rules that presentation sounds are
"recorded as a named player-side divergence", but nothing says where they are recorded or which class they are.

Failure scenario. A client step plays fire crackle and records the divergence wherever it likes, or nowhere. No
check or list holds it, so "removed or matched when the sound field lands" (Q4) has nothing to trigger it.

Fix (unverified). Name the list: CC1's divergence list once #125 merges, or a known gap or backlog row as the record
until then.

### W6 NIT: the plan restates contract values owned elsewhere

Location: `engine_components_note.md::§2` ("a 0.1 m walk grid, an 8-connected A\*", "A\*'s cap is one tile's 4,800
nodes", "Phase 1 replans only on `imagine` and admin `set_material`") and `::§3 What this note leaves to its owners`
("behind a 100 ms buffer").

Defect. Each value is correct today (`tile_and_client.md:162–170`; `client_rendering.md` §3.1). They are restated
rather than linked, which the one-owner rule (B36) forbids.

Failure scenario. 5b's design changes the walk grid or the replan rule, or Phase 9 changes the buffer, as the plan
itself expects. The note, which is the planning session's input, then states the old number.

Fix (verified by reading the sources). Cite the sections and drop the numbers, or mark them "as of 19688e1".

### W7 NIT: "fire channels" doesn't name a channel the wire has

Location: `engine_components_note.md::§3 EC3` ("Fire already reaches the client as channels") and `§4 Q4` ("fire
crackle from fire channels").

Defect. The registered channel contract (`client_rendering.md` §4.2, `<!-- contract: snapshot.channels: material
region crack temperature_c -->`) has no fire channel. Flames are drawn from `temperature_c` and the fuel tables
(`client_objects.md`).

Failure scenario. EC3's client section is written assuming a fire channel, and it either adds one to the wire without
a protocol version step, or finds there is nothing to key the sound on.

Fix (unverified). Say "from `temperature_c` and the fuel tables (`client_rendering.md` §4.2, `client_objects.md`)".

### W8 NIT: two decision citations stretched

Location: `engine_components_note.md::§3 EC5`, `::§3 EC1`.

Defect. EC5 says "World_model D21 rules out coarser far cells". D21 says "a machine's time budget may coarsen or
sleep only regions where the outcome is provably unchanged". That is a condition, not a ban, and it is exactly the
lean in Q5. EC1 cites D33 for the editor's support check, but D33 rules on imagined objects at `place`, once Phase 2's
support lands, not on authored scenes.

Failure scenario. The tile design reads EC5 and rejects a proven-quiescent coarsening that D21 allows. Or
`authoring.md` treats scene support checking as already ruled.

Fix (unverified). EC5: "D21 allows coarsening or sleep only where the outcome is provably unchanged". EC1: "a support
check like D33's, which `authoring.md` rules for scenes".

### W9 NIT: OD-C17 is the only record of a Maxim plan and doesn't cite where that plan lives; no link to OD-C18

Location: `docs/roadmap.md::OD-C17`.

Defect. The row's Status gives the content of the 1.3.6 merge-train session's plan: a theme after 1.4.0 (a 1.5
candidate), paper until then, place re-identification from vision first. It doesn't say where that plan lives: no
Maxim issue, PR, document path or commit. The row also says the plan "needs a vision plan". On #125, OD-C18 is the
Maxim vision line (O159), and neither row cites the other.

Failure scenario. A later upstream-lane run can't check the row against Maxim's `origin/main` (the "Verify claims"
and "Search Maxim" rules), and two Tier C rows about Maxim's vision move independently.

Fix (unverified). Cite the plan's location, or say that it exists only as the session's report to the owner. When the
second of #125 and #126 merges, add "vision: OD-C18" to OD-C17.

## Verdict

No BLOCKER. Every record id and its generated consumer are consistent, and the lints that check them pass. Four
SHOULD-FIX: two make claims of ownership that main doesn't support (W1, W2), and two propose new producers of formats
that already have owners without naming those owners (W3, W4). Five NITs are restatements and stretched citations.
