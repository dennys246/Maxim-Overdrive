# Delta round: Bio-faithful integration (agent line part 4, `phase1/agents-log`)

## What I read and ran

I read `FOLD_DIFF.patch` whole, with the code around it: `core/simulation.py::Simulation.restore` and `_check_tables`,
`core/stimuli/npc_lanes.py` (`bound_rows`, `_check_produced`, `producer_document`), `core/stimuli/lanes.py::count_quanta`,
`core/stimuli/schema.py::validate_bindings`, `core/body/stage2.py::_check_bindings` and `host/replay.py::_Lanes`.
I also read my round-1 report, the README's code-round fold table, lessons 97 and 98, the known gap
`per-npc-site-values-are-not-digested`, O297, `npc_lanes.md` §1, §2 and §7, `boundaries.md` §6.2, and
`checklists.md`'s part 11 save row and its stimulus-laws row. Maxim is the installed pymaxim **1.3.5**: I read
`utils/seeding.py::make_agent_rng` (line 98: `sha256(f"{base_seed}:{agent_id}")`) and grepped the package for an
`agent_id` validation rule. There is none; the only hits are lookups and errors.

I ran everything in `<export>`. `tests/test_agents_log.py` plus `tests/test_records.py` gave 216 passed and 1 failed.
The failure is `test_lint_records_runs_alone_on_this_repository`, which calls `git ls-files`, and the export has no
`.git`. It says nothing about the fold. `lint_markers.check_markers` over `src/` against `docs/roadmap.md` returns `[]`,
so the `TEMPORARY(phase4/agent-save)` marker is listed. I wrote one throwaway probe module, ran it and deleted it. It
had five probes:
- (p1) `restore` with no `tables`;
- (p2) `restore(tables={})` for a body that joined bound, recorded and then replayed;
- (p3) a producer returning three site values for a one-site row;
- (p4) NaN site values;
- (p5) `count_quanta` at ±half a quantum.

## Status of round-1 findings

| Finding | Status | Read from the tree |
|---|---|---|
| BF-1 (restore silently unbinds) | **fixed** | `tables` is keyword-only with no default (`simulation.py:127`). p1 raises `TypeError`. `_check_tables` refuses tables without a producer, and tables that an archetype can't hold, as stage 2 would (`test_a_restore_refuses_tables_its_world_would_have_refused_at_their_joins`). This is the fix I proposed. Residual: p2 shows an explicit `tables={}` still unbinds a body that joined bound, and the segment still replays **exact**. Its segment-1 `sem.standing` key is not the join's `2aa77554…`. No check can catch this before the checkpoint carries tables. Part 11's row (`checklists.md:668-671`) now carries the cross-segment test I asked for ("a standing body's bound key equals its join's across the restore"), and the marker plus the Phase 4 roadmap row schedule the parameter's removal. Accepted. |
| BF-2 (per-site values unchecked, undigested) | **fixed in part; rest deferred** | (1) Non-finite site values are refused (`_check_produced`). p4 raises, and the parametrized case covers inf. The length check was not folded: p3 is accepted, three values for one site. (2) The stimulus-laws row (`checklists.md:1167-1169`) now names the per-site row lanes, the length check and the gap's closure. (3) The known gap records the rest, and `npc_lanes.md` §7 points to it. Deferral reason: no real producer exists. Trigger: the stimulus-laws step. Accepted. |
| BF-3 (no-producer test guards a pattern) | **deferred** | Not folded, with my trigger. The stimulus-laws row's "a shipped world builds with this producer, never a test's" (`checklists.md:1166`) covers the shipped-path half once a producer exists. |
| BF-4 (pid's `agent_id` not compared with `body_key`) | **deferred** | Trigger: OD-A18 or G17. Recorded only in the README; see N-2. |
| BF-5 (`run_seed` in the session part) | **deferred** | Trigger: the World's first draw from `run_seed`. Recorded only in the README; see N-2. |
| BF-6 (no lesson) | **fixed** | Lessons 97 and 98 exist and are indexed. Their content: N-1, N-3. |
| BF-7 (no named test for another producer) | **fixed** | `test_a_replay_against_another_producer_or_none_is_refused`, parametrized over another producer and none. It passes and checks `CONTENT_MISMATCH` and the `producer` name. I did not re-run its plant; the parametrization reaches both of probe f's arms. |

## New findings (fold only)

### SHOULD-FIX

**N-1. Lesson 97 misstates what a bound lane certifies, and it reintroduces the error S5 delta D-4 removed from the
design.** `docs/lessons/97-a-bound-lane-certifies-what-the-npc-was-handed-not-how.md` (Evidence) and its copy in
`docs/lessons_maxim_in_games.md`.

The lesson says: "a value one quantum off moves the lane, and a smaller drift, below what the row can resolve, does not."
Both halves are false for `count_quanta` (round, ties to even). `npc_lanes.md` §1, the owner, says so: "two runs' values
may differ by up to one quantum … and a difference of any size can move a count when it crosses a half-quantum edge."

Probe p5 used `core_temperature`, quantum 0.01. It counted `-q/2` and `+q/2`, which are exactly one quantum apart, and
both counted 0, so a one-quantum difference left the lane equal. A drift of 1e-12 across any `k+0.5` edge moves the
count.

**Failure scenario.** The lesson is the evidence base the project cites to Maxim (AGENTS.md, "Record lessons"), and its
Consequence tells a Maxim learning result to cite the lane as "evidence of the input". A Maxim plan sizes an
input-equality bar on "sub-quantum drift never moves the lane". It then reads a lane mismatch from a 1e-12 drift as a
real stimulus difference, or reads equal lanes as proof that the values are within half a quantum of each other, when
they can be up to a full quantum apart.

**Fix (unverified, text only).** Replace the sentence with §1's statement, or link to it: "equal lanes put each value
within half a quantum of one count, so values may differ by up to one quantum, and a difference of any size can move
the count at an edge". Related, and not a fold line: the stimulus-laws row's test "a reduced value one quantum off moves
that NPC's bound lane" must not start at a tie. p5 shows a one-quantum shift from `-q/2` moves nothing.

### NIT

**N-2. The BF-4 and BF-5 deferrals live only in the review README.** `docs/design/reviews/agents_log/README.md` (the
code-round table's last row). Neither has a row at its trigger:
- grep finds no `body_key`/`agent_id` pid check near OD-A18 in `docs/roadmap.md`;
- nothing about `run_seed` moving to the world part appears in `checklists.md` or the roadmap.

**Failure scenario.** When G17 mints pids or the World first draws from `run_seed`, nobody reads a closed review's
README, so the mismatch check and the world-part move are never made.

**Fix (unverified).** Add one clause to the OD-A18 roadmap item and one to the row that introduces World randomness. Or
make each a backlog row, which AGENTS.md prescribes for a finding with no code to mark.

**N-3. Lesson 98's Maxim prediction blames `make_agent_rng`'s composite for the `:` rule, but the ambiguity is the
game's.** `docs/lessons/98-enforce-a-name-rule-where-the-data-enters.md` (Consequence).

`make_agent_rng` hashes `f"{base_seed}:{agent_id}"` with an `int` base seed (`seeding.py:79,98`). An integer's text
has no `:`, so a `:` in `agent_id` alone is unambiguous there. The ambiguity comes from this repo's workaround
`agent_id = "npc_key:stream"` (`npcs_and_sem.md:270`). The rest of the lesson is true of the tree and of pymaxim:
- the `Join` type holds `body_key` to `WireName`, and the reader refuses an older log's join by name (O297);
- Maxim 1.3.5 enforces no `agent_id` rule (grep), so "any name rule Maxim adds" is accurate.

**Failure scenario.** The prediction goes upstream as stated. Maxim's reviewer replies that the composite isn't
ambiguous, and the pushback loses credibility on a point that is really about the game's stream composite.

**Fix (unverified, text only).** Write "(no `:`, since the game composes `npc_key:stream` into `make_agent_rng`'s
`agent_id`)".

**N-4. The known gap gives no numbers, and its `kind` is a stretch.** `docs/known_gaps/per-npc-site-values-are-not-digested.md`.

AGENTS.md asks a gap for "numbers". The record gives zero shipped exposure, which is correct: `test_shipped_worlds_build_no_producer`
holds `producer is None`. But it doesn't size the hole. Per bound row, the number of undigested values is that row's
site-set size on the archetype, and for max pooling (`noci_heat`) a per-site change that leaves the pooled count equal
is invisible.

`trust boundary` is not what this is; it is a replay-certification gap. The vocabulary has no replay kind, which was
noted as S5's N8 and not folded.

The gate text and the closing trigger are right. The stimulus-laws row now builds exactly what closes it (row lanes
over each joined NPC's site sets, and the length check), and the gap's claim that "nothing checks a tuple's length" is
true (p3).

**Fix (unverified).** Add one sentence with the per-row site counts of the v1 archetype's site sets. Leave the kind
until the vocabulary has a replay kind.

## Checked, no finding

- **`bound_rows` ∩ `ROW_NAMES` (Wire B-1).** Narrowing to known rows can't silently drop a binding from a bound key on
  any path that runs. Stage 2 refuses an unknown row (`validate_bindings` → `bindings_invalid`), and so does
  `_check_tables` at restore, through the same function. So a body whose table names a row the world lacks never
  stands. The writer stamps keys first, and that join is refused.
- **O297 against Maxim.** A pre-v3 `join` now opens lanes that replay compares with nothing. That doesn't touch the
  membrane: a v2 join can carry no table (the reader refuses one `bad_shape`), so no NPC gets bound values from a
  migrated join.
- **The `TEMPORARY(phase4/agent-save)` marker.** It names its reason and its real fix (save v1 carries the tables).
  The roadmap lists its file under Phase 4, and the marker lint passes.
- **`npc_lanes.md` §7's two additions** (unpublished ticks, per-site values) are accurate against `replay.py` and the
  gap.
- **SEM frozen types.** No line of the fold touches `SensorReading`, `ModulatorResult`, `AffordanceSchema`, `Entity`
  or `_compat.py`.
- **Maxim change or pushback.** None is needed from the fold.

## Could not verify

- I did not re-run the plants for BF-7's test or for the restore refusal test. I read them and ran them green only.
- `test_records.py::test_lint_records_runs_alone_on_this_repository` can't run in a git-less export. The generated
  lesson and gap indexes were not regenerated here to confirm their hashes. The gate on the real tree does that.

**Counts.** Round 1: BF-1, BF-6 and BF-7 fixed; BF-2 fixed in part with the rest deferred; BF-3, BF-4 and BF-5
deferred; none open. New: BLOCKER 0, SHOULD-FIX 1 (N-1), NIT 3 (N-2 to N-4).
