# Delta round, Wire integrity: the owner-sections fold (ecd0c96..5e9e390)

Read-only, in the `phase1/bodies` worktree. HEAD moved to c0338f9 while I worked: a merge of main (#167, id-claim,
nothing this fold touches) and c0338f9, which rewrites 6.1b brief step 3's writer-row sentence. I reviewed 5e9e390's
diff, plus c0338f9's brief change. `lint_standards.py --base origin/main` at c0338f9: PASS, 0 findings.

## Contracts touched and their readers

| Contract (owner) | Readers checked | Agree? |
|---|---|---|
| `kind_rank`: join 0, agent_ready 1, agent_failed 2, leave 3 (boundaries §6.2) | O201 R3; checklist "Step 5b" l.320 and l.335; bodies §6.1 "Ranks"; tile §3.3 l.179; kinematics §3.4; contracts.md `intent.kinds`; docs_contracts row 2; `intents.py` KIND_RANK (30s only), HOST_COMMAND_RANK 40 | **No:** checklist l.335 (S1). Code is scheduled: O201 R4 (2) adds the kinds |
| Lifecycle lines: key, unstamped, at most one per kind, actor and tick (boundaries §6.2) | O201 R3; checklist l.319–322, l.761 (O184); sem §3.2, §4.5; npcs_and_sem §6.6 `agent_failed(npc, reason)`; bodies §6.2 (rejoin keeps `body_key`) | **No:** the fields and the build case (S3) |
| Digest member 5 includes lifecycle lines (sim_core §9) | O201 R3; checklist l.321; `tick_digest.py` (raw-1, `outcome_row` per applier outcome) | Yes. Code moves to raw-2 in PR (2). The coverage is weak (N1) |
| Skin node over the column's depths; the core keeps its capacity (sem §3.1, O201 R2) | bodies §1, §8.1, §11; checklist 5b "Warmth's plant", SEM laws "Tissue" (0.1/2/10 mm); tile §2.1 table (245 kJ/K) | Words agree. bodies §11's worked numbers don't (N2) |
| §11.1 work split (sem §11.1, O201 R1) | checklist 5b and "The SEM stimulus laws"; bodies §1; boundaries §6.4 body-law row; sem §5 version rules | **No:** the save's body state (S2). Ambient radiation wording (N3) |
| `actions.yaml` version (tile §3.2: v2) | bodies §1, §6.4, §12; tile §7; torch_pilot §6, §10; checklist l.346, l.485; roadmap l.92; 5b_code.md l.44; 6_1b brief | Yes. Roadmap l.92 ("action limits v2") and 5b_code.md l.44 still name the version, but they agree with tile §3.2 |
| Writer row (boundaries §6.4: "the applier: kindle, douse \| `sources`, pilots") | torch_pilot §10; 6_1b brief l.23 (fixed by c0338f9) and l.57 | Mostly. l.57 is stale (N4) |
| O201 (decisions/sem_stimuli, also_in boundaries) | both generated indexes (owner cells §3.1, §11.1 and §6.2); roadmap 5b row; 5b_code.md cut | Yes |

## Findings

**S1, SHOULD-FIX: `docs/plans/checklists.md` "Step 5b", the `join` and `leave` item (l.335).** It still says "a join
and a leave of one actor in one tick apply join, then leave (rank 0, then 1)". `leave` is 3 now. The fold edited
l.320 and missed this line. Failure scenario: PR (2)'s author writes the test from the checklist and asserts
`KIND_RANK["leave"] == 1`. Either the test fails against the code built from boundaries §6.2, or the code is built
to the checklist and `leave` ties `agent_ready` at rank 1. l.320's new "at ranks 1 and 2" also restates the values a
second time (one owner, B36). Fix (unverified): drop the numbers in both lines and link boundaries §6.2. Found by
grepping every `rank` in docs/ outside reviews/.

**S2, SHOULD-FIX: `docs/design/sem_stimuli.md` §11.1, the `tissue_temperature` row.** The fold dropped "the save's
body state" from this row. The commit message doesn't list the removal, and no other row picked it up. §5 still lists
it among the formats that each have a version and a gate row: "the save's body state (the first law)". The "first law"
is now 5b's `tissue.py` (O201 R1), and 5b's checkpoint holds members 6–9 (sim_core §9). The checklist's "Step 5b" has
a save–load plant (l.356) but no format version or gate row for body state. Failure scenario: each step reads §11.1,
finds the format in neither row, and step 9's save ships body state with no version and no gate row. Fix
(unverified): name its step in the 5b row, or in §5 in place of "(the first law)".

**S3, SHOULD-FIX: the lifecycle line's fields, `docs/design/boundaries.md` §6.2 against `npcs_and_sem.md` §6.6.**
§6.2 keys a lifecycle line "with the joined `actor_id`, unstamped". O201 R3 says the line carries §6.6's `npc`, the
`body_key`. §6.6 writes it as `agent_failed(npc, reason)`, with no `actor_id`. A rejoin keeps its `body_key` under a
new `actor_id` (bodies §6.2), so `body_key` can't recover the key. Failure scenario: a reader or the recorder takes
the line's fields from §6.6 and has to map `body_key` to `actor_id`. After a rejoin in one log that map is ambiguous,
and the reader picks the wrong actor or refuses a valid log.

The build case is also open. sem §4.5's table gives "`join` … or `agent_failed(build)`", and the agent-line item
(checklist l.761, O184) says the refused join "consum[es] its `actor_id`". The text doesn't say whether a build
refusal is a `join` line plus an `agent_failed` line, or an `agent_failed` line in place of the `join`. In the
second reading the line is stamped, against "unstamped", and there is no "joined" actor to key it by.

Fix (unverified): §6.2 lists the lifecycle line's fields (tick, `actor_id`, `npc`, plus `reason` for `agent_failed`)
and states the build case. The build case can be deferred with `phase1/agents` (checklist "The agent line's PR") as
its trigger, since 5b's joins carry a null table.

**N1, NIT: sim_core §9 member 5 and checklist l.321.** Member 5 hashes only the index, the refusal number and the
effects for each line. A lifecycle line contributes a row with no effects, so changing a line's actor or reason
leaves the digest unchanged. Only adding or dropping a line moves it, which is the checklist's plant. "In digest
member 5" therefore protects how many lines there are, not what they say. Nothing tests the "at most one" rule
either: there is no plant in which the recorder or reader refuses a second `agent_ready` for one actor in one tick,
which would tie keys. Say both in the checklist item.

**N2, NIT: bodies §11's worked numbers no longer describe the 5b body.** The worked example's 13.3 kJ/K skin is
about 1.8 m² × 2 mm × ρc of about 3.7 MJ/m³K. O201 R2 and checklist l.359 size the skin as area × the deepest depth.
With the checklist's column (deepest depth 10 mm, the depths marked **M**), that is about 65 kJ/K, leaving the core
about 180 kJ/K, and the skin–core time constant grows several-fold. My arithmetic is unverified against cited data.
The bar formula stands; the derived figures (6.3 × 10⁻⁴ K against 1.5 × 10⁻³ K; 264 s and 19,500 s) need
re-deriving at build, before measuring (B30). The Physics lens should judge whether a 10 mm "surface" node is meant.

**N3, NIT: O201 R1 and sem §11.1's 5b row.** Both now say "radiation from a point source". The superseded R1 said
"against the fixed ambient and a point source", and the checklist's 5b item keeps "radiation to the fixed ambient
with the exact secant coefficient". The new wording reads as if ambient radiation left 5b. Fix (unverified): write
"to the fixed ambient and from a point source".

**N4, NIT: the writer-row readers.** 6_1b brief l.57 still says "`boundaries.md` §5's writer table"; the table is in
§6.4. c0338f9 fixed only l.23. torch_pilot §10 says "`kindle`'s row keeps only pilots", but the row is "kindle,
douse". It doesn't say what becomes of `douse`'s half when `sources` retires. The commit message also cites
"torch_pilot §11" for this table, which is §10 (§11 is Rulings).

**N5, NIT: checklist "The SEM stimulus laws", "The core and thermoregulation" and "Sinks".** These keep their full
test text (the stand-in steady state, the ledger hour, the plant, cross-tier, the secant coefficient) while "Step
5b"'s new "Warmth's plant" item restates the same tests. The pointer ("its tests are Step 5b's") helps, but two
lists of one test set can be closed separately. Cut the SEM-laws copies down to their sources (the ranges and the
**M** citations).

## Claims checked

- The commit's file list matches the diff. I did not recount the word budgets.
- "One owner for actions.yaml's version": holds. Every reader in the diff links tile §3.2.
- "The checklist's lifecycle line is keyed as join is": holds at l.320 but not at l.335 (S1).
- "Scope gaps closed": not quite. S2 is a gap the fold opened, and it was unlisted.
- Code (`intents.py`, `intent_log.py`, `tick_digest.py`) disagrees with nothing that isn't scheduled in O201 R4 (2).

No BLOCKER: every finding is a stale reader or an under-specified field, fixable in text before PR (2)'s code.
