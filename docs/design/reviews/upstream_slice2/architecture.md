# OD-C21 to OD-C23 upstream drafts: Architecture review, round 1

**Subject:** as `bio_faithful.md` (the pre-fold tree, `.worktrees/_durable/upstream_slice2/round1_tree.patch`). A
subagent's report, kept as returned, with only layout changed. **Counts:** 4 SHOULD-FIX, 6 NIT; no BLOCKER.

**Ran:** the probes the OD-C12 addition cites (`.worktrees/_durable/slice3_recheck/drive_probe.py`,
`drive_probe_bodytemp.py`) and `_durable/upstream_slice2/slice2_asks_probe.py`, each with the Maxim clone's
`.venv/bin/python -I` at `2f6aeb16` (pymaxim 1.3.6), from a fresh directory, endpoints at `127.0.0.1:9`, fresh
`MAXIM_DATA_HOME` and `HOME`; `scripts/lint_standards.py --base origin/main` (PASS); `records.py claimed --no-fetch
lesson OD-C`; `gh issue view` on #1796 and #1928. **OD-C12's claims hold:** at `thermal` +0.8 both
`recommend_action` and `propose_via_substrate` pick `warm_by_fire` (0.56), as at −0.8, and no `heat` key appears; the
`body_temp` control gives nothing at +0.8; `nac.py:682` maps `"thermal"` to warm, fire, blanket and huddle; §3.3
(line 757) adds `"heat"` and is silent on the raw `"thermal"` entry; output matches the recorded output byte for
byte. `slice2_asks_probe.py` reproduces. No home paths, hostnames or scratchpad paths in the new text.

## SHOULD-FIX

**A1. `legible_refusal_DRAFT.md::§4` and roadmap `OD-C23` ("Who is addressed stays ours (`npcs_and_sem.md` §5.2,
lesson 79)").** Neither source says that. §5.2 makes speech a world input every listener in earshot hears; it doesn't
decide addressing. Lesson 79 says the game needs a contract for who decides "addressed to me", "and Maxim needs the
listener's half", carried "as a Phase 3 question to Maxim's `addressed=` (#1928) and floor-holding (C5) owners". The
brief's premise misreads the lesson. *Failure scenario:* a Maxim reader takes the issue to mean addressee inference is
out of Maxim's scope, and nobody owns the listener's half, the "not heard" case the draft's own §2 shows reading as a
refusal. *Fix (unverified):* "the world delivers speech and shows who heard (O199). Whether the listener judges itself
addressed is lesson 79's open question, not this ask."

**A2. The verdict's first ask has no owner.** The verdict lists four asks; the branch files rows for three. "Know who
is spoken to" has no OD row (none mentions #1928 or `addressed`), and OD-C23 disowns it. *Failure scenario:* the
Phase 3 table reads as covering the verdict, and the addressee question lives only in a lesson's consequence. *Fix
(unverified):* add a row, or say which row or lane owns it. Side note, not chased: #1928 is titled "A non-text tick
erases a typed input…" (closed); lesson 79's citation needs a check before a row cites it.

**A3. Lesson 46's consequence now answers OD-C22 and lesson 82 the opposite way, unamended.** Lesson 46 still asks
"whether speech should be checked against the body's action record"; OD-C22 asks "**not** an output-side speech
checker", and the draft says it "carries lesson 46's question forward" while reversing it. *Failure scenario:* a later
session reads lesson 46 (cited by the roadmap and `bodies.md:366`) and files the rejected ask. *Fix (unverified):* an
`amended:` entry on lesson 46 pointing to lesson 82 and OD-C22; the draft says "replaces".

**A4. The drafts point a Maxim reader at evidence it can't open:** each cites Overdrive-local
`.worktrees/_durable/upstream_slice2/` for its run. *Failure scenario:* Maxim's owner can't rerun "from Maxim". *Fix
(unverified):* put the probe in the issue body, or commit it under `docs/maxim_upstream/`. The OD-C12 addition cites
the same kind of path, which matches review practice but is weaker in a roadmap row.

## NIT

- **A5.** `roadmap.md::OD-C22` restates lesson 46's amended rule; the row should link it. The rule has no
  design-document owner (`bodies.md:366` says "the agent line's"), a gap that predates the branch.
- **A6.** #1796 is pulled into two drafts' answers (C22 Q3, C23 Q4); keep it in C23 and have C22 link it.
- **A7.** `other_agent_model_DRAFT.md::§3 Q4` routes "a value on the other's outcome" to #1807, which asks for value
  keyed to the cause of a relief, a different quantity. *Fix (unverified):* ask whether it belongs in #1807's scope.
- **A8.** Lesson id 82 leaves a hole at 80 (the next held by the slice 3 re-check's worktree); take 80 if no session holds it.
- **A9.** The OD-C12 addition restates the slice 3 re-check's lesson's evidence at length; once that lesson lands, cite it and keep the ask.
  Also: the decisive reason it doesn't bite Overdrive is that `core_temperature` is in °C and `nac.py`'s scoring
  skips any drive value above 1.0 (`if drive_value > 1.0: continue`, near line 2376), verified by reading.
- **A10.** The drafts use Overdrive-internal ids (S2-3, R7, H2, O199, JP1) a Maxim reader can't resolve; gloss them.

**Checked and clean:** the meanwhile sections hold no engine workaround (C21 declared scripted minds; C22's snapshot
is world-supplied input; C23 scripts a refusal and records it); responsibility placement keeps the world
authoritative (A1 apart); C23 asks C5 a scope question without restating its shape; C21 names #1807 and #1810 as
prerequisites without re-asking them; drafts 893 to 1,011 words; lesson 82's format and index pass `lint_records`.
Not reviewed: `embeddable_agent_acceptance_DRAFT.md`, which appeared during the review.

**Verdict:** no blockers; four SHOULD-FIX (A1 to A4) to fold before posting.
