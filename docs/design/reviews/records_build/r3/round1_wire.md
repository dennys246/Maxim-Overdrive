# R3 round 1: Wire integrity

Reviewer: Wire integrity lens. Recorded verbatim.

The lens covers whether every fact made it from the old files into the records and generated files, whether readers
refuse what they should, and whether citations still resolve. Trees read: base `825e75c`, old files at `a5cf4bd`,
commit 1 tree `1f22cf52`, commit 2 tree `af9df85f`. The worktree's tracked files equal `af9df85f`
(`git diff --stat af9df85f` printed nothing). I wrote nothing in the worktree. Scratch is `<scratchpad>/r3/wire/`;
the cell-by-cell log comparison is `bin/cmp_logs.py` and its output is `logs_cmp.txt`.

Tests run: `pytest -p no:cacheprovider tests/test_records.py tests/test_records_migrate.py` gave 137 passed.
`scripts/lint_records.py` gave PASS.

### W1 BLOCKER: `commit2_legacy_removed.txt` (D20, T2, O3, O7, O7a) — five "second wordings" dropped as restatements carry ruling text the kept record lacks

§8 says stage 1 puts presentation facts in `legacy` "and only those", and stage 2 drops a cross-listed decision's
second wording because it is "a restatement". I compared every old log row with its §6 rendering, cell by cell. Five
of the nine dropped wordings hold content the kept body does not:
- **D20**, in `client_rendering.md`: "every tier receives the same 0.1 m channels". `world_model/D20-…` says only
  "Rigs become rendering tiers only". This is the client's contract, and it is now gone from the client log.
- **T2**, in `tile_and_client.md`: "validated intents through the one door, logged". The kept body (client_rendering's)
  has no "one door" and no "logged".
- **O3**, in `npcs_and_sem.md`: "(as refined by O6 and O6a)". The kept body says "Refined by O6", and O3 has no
  relation to O6a.
- **O7**, in `npcs_and_sem.md`: "*Its condition is met: see O7a.*" Nothing in O7's fields says so, and its derived
  status is plain `live`.
- **O7a**, in `npcs_and_sem.md`: "folding the response and its review, then one review round". The kept body says "one
  revision and one review round".

The other four (O4, O5, O6, O31) are true restatements. O5's "additive first" is in the body. O6's "supersedes O2" is
the `supersedes` field.

**Failure scenario:** someone reads `decisions/client_rendering.md` for what the client receives, and the "same 0.1 m
channels" ruling is gone. Decisions are never edited, so nothing brings it back.

**Fix (unverified):** keep each log's own ruling wording where it differs in content, for example as a per-log field
like RL16's `owner_section`. Or the owner rules that these five are restatements, and the commit names them that way.

### W2 SHOULD-FIX: `scripts/lint_records.py::prose_agrees` (deleted) — the "One owner per fact" prose stays, and its check is gone

§4 says that from the presentation commit "the prose is removed and the generated file renders the field". Commit 2
removed only the gap red-gate prose (the seven lines in `commit2_prose_removed.txt`). It removed no backlog status
prose and no `closes_at` prose. It did delete `prose_agrees`, the check that held them together. What remains:
- **Backlog prose that states a status:**
  - in `lands_with`: B11, B21 and B29 ("**done** (…)"), B37 ("**done in part** (…)"), B6 ("done locally; pending…"),
    B7 ("partial (step 2)"), B19 ("(1) done; (2), (3) open; (4) done");
  - in the body: B36 ("**done** for enumerations").
- **Gap bodies that still name their closing step:** `region-breached-…` (step 8a), `physics-runs-slower-…` (step 5a),
  `place-accepts-…` (step 5a).

**What I ran:** an in-memory test, with the B11 record's `status: done` changed to `open`, then the files regenerated
and passed to `check_records`. It reported no finding for B11. The rendered row reads
`| **done** (first green run at cf4020e, all four jobs) | open (first green run at cf4020e, all four jobs) |`. So both
owners of the fact are rendered side by side, they disagree, and nothing refuses it. That row also shows `done_in`
rendered beside `open`, although §4 gives `done_in` only "when not open".

### W3 SHOULD-FIX: `tile_and_client/o23-o24-o31.md::date` and `lessons/11-…::amended` — two dated facts are lost, though a field could hold each

- **O23, O24, O31:** the old Who/date cell was "owner, 2026-11-17/18". The record has `date: unknown`, the legacy
  `who_date` was removed, and the log now renders just "owner". §4 allows `unknown` only "where a source lacks a
  required value", and this source has the value.
- **Lesson 11:** its heading tail ", reworded 2026-11-20" was dropped. RL10's `amended: [{date, why}]` is exactly the
  field for a dated reword, so it is not "a presentation fact no other field holds" (§8 stage 1), even though §8 cites
  it as an example.

**Failure scenario:** `docs/generated/decisions_index.md` and the log can no longer date the O23/O24/O31 row.
Lesson 11 reads as never amended.

### W4 SHOULD-FIX: `tile_and_client/{d20-d25,d26-to-d28,d29-d30,o23-o24-o31}.md::restates` — the restated decision ids survive only in a lowercase slug

The old id cells "D20, D25", "D26–D28", "D29, D30" and "O23, O24, O31" said which decisions each row restates. §4's own
example puts this in `restates` ("today's `D26–D28`, `RT1–4`… Each entry is a decision id, or a repository path").
Each record's `restates` holds only the §0 path. At commit 1 the ids were in `legacy.id_cell`. Commit 2 removed it, so
the relation now exists only as `d26-to-d28` in the slug. `relations()` can't check it: a renumbered D26 leaves this
row pointing nowhere and no lint notices.

**Fix (unverified):** add the ids to `restates` (`[D26, D27, D28, docs/design/world_model.md §0]`) before `legacy`
goes.

### W5 SHOULD-FIX: `scripts/records_hand.yaml::closes_at` (carved-hollow, fires-don-t-consume) — the hand values contradict the roadmap

The hand file's rule is that a step is named only where the gap or `docs/roadmap.md` names one. `docs/roadmap.md:44`
says "the other `ignite` gates close by deletion at 6.1b, the torch pilot (… §9.4, TP6)". `torch_pilot.md` §9.4 lists
the four `ignite` gates and says "Each gate and Known gap then closes by that deletion". Those four include
`test_a_fire_on_a_region_carved_hollow_…` and `test_a_fire_that_has_burned_its_fuel_stops_heating`. The hand values
disagree:
- `a-region-carved-hollow-keeps-its-authored-centroid` says "unscheduled: … no step is named". That is false.
- `fires-don-t-consume-fuel-…` says "Phase 1's fires that go out…", while its sibling ignite gaps (`late-in-a-burn`,
  `fires-diverge`) say 6.1b.

**Failure scenario:** 6.1b deletes the gates as planned. These two records still say the gap is unscheduled or waits
on another item, so the record that must be deleted with its gate's flip isn't.

### W6 SHOULD-FIX: `docs/known_gaps/guest-text-carries-a-bounded-hidden-channel.md` (body; `closes_at` of both O73 gaps) — statements no source makes

- **The body:** "`player_text` refuses every inkless and invisible character it knows of". O61 lets ZWNJ and ZWJ
  through between visible characters. O70 lets runs of up to two characters that draw nothing through. O73 counts "21
  inkless inputs, 19 kept after NFC" among the classes that pass. RL6 says the gap cites O73 for the bound, but this
  sentence contradicts O61, O70 and O73.
- **`closes_at` on both gaps:** they say `phase1/agents` closes them. `checklists.md` step 7 gives that only as the
  bullet's *trigger*. Both records' own `gate` says "no test can close it", and O73 says "for the owner to confirm, or
  to revisit the cap". Naming a closing step that nothing names invents it. The honest value is
  `unscheduled: <reason>`, or the trigger worded as a trigger.

### W7 SHOULD-FIX: commit 2 (`docs/known_gaps/_header.md` and the rest of its diff) — non-presentation changes that neither removal list covers

§8 says commit 2 "is reviewed as presentation only" and "lists each removal". Commit 2 also does four things the
lists don't cover:
- It rewrites `docs/known_gaps/_header.md`. That drops "Moved verbatim from `docs/architecture.md` on 2026-11-22, where
  the list had outgrown a document that must not grow", which is provenance that exists nowhere else. It also widens
  the scope sentence. Neither removal is listed.
- It adds two new records (the O73 gaps).
- It edits `checklists.md`, the roadmap row and the `reason=` strings in `tests/`.
- It rewords the lessons and backlog headers.

The README scopes all of this into commit 2, but the removal lists are the record a presentation-only review is
checked against, and they are incomplete.

### W8 NIT: `docs/known_gaps.md` (`gate: unknown` on 11 gaps) — renders "*Red gate:* unknown" where the tree proves there is none

Every strict xfail in `tests/` is enumerated: seven gaps have gates, and no other xfail names a gap. For the other
eleven, absence is provable, so §4's `none: <reason>` applies and "unknown" misstates it. This is the same standard
the owner set for backlog statuses ("set what the tree proves").

### W9 NIT: `records_index.py::decision_row` (the qualifier) — `PH2-S2 (ruled re-ruled)`

RL18's template "ruled <qualifier>" garbles `re-ruled`. The old cell read "PH2-S2, re-ruled".

### W10 NIT: `tests/test_act_validation.py::test_the_fiercest_allowed_fire_…` (`reason=`) — still says "differs by up to 0.19"

The `reason=` now names its gap, and the gap's body says "peaks at 0.259 (…the 0.19 recorded before was stale)". The
text predates R3, but R3 rewrote this string.

### W11 NIT: `tests/test_records.py::test_every_gaps_red_gate_names_its_gap_and_every_named_gap_exists` — doesn't tie a reason's gap to that gap's `gate`

A strict xfail whose reason names gap X passes whether X's `gate` is that test, another test, or `unknown`. The check
is one-directional: every gate names its gap, but not every named gap names this gate. Found by reading the code.

### W12 NIT: `scripts/records_hand.yaml` (header comment) — two claims don't hold

- "Titles are each row's or bullet's own opening words". The sem_stimuli titles for D5, D6, D7, D9, D11, D13, D15 and
  D12 come from `sem_stimuli.md` and its reviews; D7's and D9's come only from `reviews/sem_stimuli/` (bio_faithful S2,
  architecture). I checked each and they are faithful, but their provenance is misdescribed.
- "A backlog status fills only a row whose prose states none". B6, B7 and B19 state one in `lands_with`.

### W13 NIT: CLAUDE.md, "Record lessons as they're learned"

After the change, "This file is the seed of an engine's documentation" follows `docs/lessons/` (a directory) and a
parenthesis. The referent is ambiguous. The brief's text doesn't cover that sentence, which was left as it was.

## Checked and sound

- **CLAUDE.md:** the four §8 (RL5) wordings, and the "A record id names one record" replacement, word for word against
  `docs/plans/next_steps/4_records_build.md` (the owner's amendment). Every Guard name exists:
  `lint_ids.py::check_decisions`, `::check_lessons`, `::check_roadmap_ids`, `lint_guards.py::check_guards` and
  `lint_records.py::generated`.
- **Lessons:** the generated file equals the old one apart from the marker, the header sentence, the new Index and
  lesson 11's tail. All 44 headings and bodies are unchanged.
- **Backlog:** all 48 rows keep their first four cells byte for byte. B23 and B24 have three cells and render "—".
- **Backlog hand statuses and `done_in` against the tree:**
  - PR #9 added `godot_check.py`, `golden.yml` and `golden_run.py`.
  - PR #31 added `golden_measures.py`.
  - PR #4 added `check_plan.py`; PR #58 added `lint_paths.py`.
  - PR #57 added the wire fixtures and `test_host.py` on its own branch.
  - PR #44 added `test_laws.py`.
  - `scene.py` still has two `mask` methods; `render_stage.gd` and `flame_particles` remain.
- **The other decision cells:** every other cell of every log is unchanged, or reworded only as "live; amended by …"
  or as a slug id, both listed. `amended_by_external` carries every "docs-contracts ruling N".
- **The sem_stimuli hand titles** against `sem_stimuli.md` lines 24, 39, 74, 293, 320 and 452, and against the
  reviews.
- **Gap facts:**
  - Kinds are reasonable against RL6.
  - The `closes_at` values for `late-in-a-burn` and `fires-diverge` (6.1b, TP6), `region-breached` (8a),
    `physics-runs-slower` (5a, B5) and `no-convection` (Phase 2) match the roadmap or the gap's own text.
  - Each gap's gate equals the xfail test whose `reason=` names its slug.
  - The prose removed from the seven gaps duplicated only the gate.
- **The O73 gaps' numbers:** about 551 bits for "hi!", 138 bits per further character, and "a bit or two" per visible
  character, as in O73 and RL6.
- **Moved files:** `foundations_plan.md`'s §4 table became the §6 sentence. Briefs 2, 3 and 5 point at the record
  directories. No Markdown link anchors into a moved file.
