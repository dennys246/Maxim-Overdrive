# Agent line, part 0: the agent half accepted, every field settled (`phase1/agents-design`)

Part 0 of the agent line's cut (O228; the cut's one owner is `docs/design/reviews/agents_audit/audit.md` §3). It writes
no code. Every code part of the line builds to the contracts this part accepts, and each format the line freezes takes
its whole field set from here, so no later part adds a field. **Start now:** this part needs no other step. Follow
[`rules.md`](rules.md).

**Your one job:** move the frozen agent half into accepted designs, with every format's field set and every ruling
the code parts wait on, reviewed before any code exists.

## Scope

1. **The agent half accepted** (O204, O202; `checklists.md`, "Design acceptance"): `npcs_and_sem.md` §2–§7, frozen
   at v3.1 by O19, and `boundaries.md` §7, §5.3's agent rows and §8.3. Under S-S2 ("Reopening the frozen agent half",
   `checklists.md`) these sections take errata only until a named trigger fires; this part is the acceptance O204 and
   O202 call for, so read each finding in `docs/design/reviews/npcs_v3_1/` against its frozen text (TB-S5: a finding
   overrides the text it contradicts) and fold them in place. An existing design document doesn't grow (O22): a fold
   replaces or cuts text in its section.
2. **Every format's whole field set**, stated at its one owner (CLAUDE.md, "One owner per contract"):
   - the channel codec's kinds (`npcs_and_sem.md` §6.6 `codec.kinds`): `load`, `hello` (ATR-N2), `step_output` with
     its invocation pid, `purge(actor, session)` (ATR-S6), snapshot save and cancel pending (ATR-S8), and the frame
     per perceiver (ATR-S9), each with its version. The pid's shape is Maxim's frozen `PhysicalEventId`
     (`agent_id`, `session_id`, `seq`, join form `"{agent_id}:{session_id}:{seq}"`; `autonomic_layer.md:325–335` at
     Maxim's fetched `origin/main`), and null stays legal: no Maxim release mints one yet (`EventSequencer` is G17's);
   - `Receipt` (`sem_stimuli.md` §6.2): its kinds, D15's vocabulary with a kind for 5b PR (2)'s `AGENT_DOWN`
     refusal (read `phase1/bodies-state` at its head, or `main` if it merged), `caused_by`, and the key, ruled
     between `(pid, kind)` (§6.2) and `(actor_id, seq)` (`boundaries.md` §6.1) (O204);
   - `BoundFrame` and its lifetime: frame retention per agent (a frame pins about 100 MB at 5×10⁶ cells; owner,
     2026-11-20);
   - the arrival record a worker hands its agent, built on Maxim's `publish_arrival(state, text, *, source=,
     origin=, addressed=)` (`agents/base.py:40`; #1729, #1928; read at Maxim's fetched `origin/main`), so the double
     emits no shape Maxim never will. `origin` is Maxim's closed `InputSource` on its approver axis: `SIM` is in
     `HUMAN_APPROVERS`, and `VOICE` and `UNKNOWN` are voice-gated (`utils/input_source.py`). Map each game speaker
     (the player, another NPC, world narration) to a member and state the trust each mapping grants; if no member
     fits another agent, that is a Phase 3 question to #1729's plan (search Maxim first);
   - the intent log's agent fields: per-NPC lanes, the segment number and `session_id` (O43–O45), named now even
     where part 11 builds their behaviour, stated once at the log format's owner, `sim_core.md` §14; the copies at
     `boundaries.md` §6 and `npcs_and_sem.md` §7 become links to it.
3. **The rulings the code parts wait on:**
   - OD-A20's two red gates redesigned so each can go red (O204; `checklists.md` "Superseded in part by O204");
   - lock-135 A3: §7.3's five import contracts against import-linter 2.17's overlap rule
     (`reviews/lock_135/README.md`);
   - guest text's Unicode pin, or that the log keeps text (`checklists.md`, guest text);
   - whether a refused agent build is a `join` line plus `agent_failed(build)` or its own stamped line
     (`checklists.md`, 5b's tracked items; `boundaries.md` §6.2);
   - D-BF5, the douse Known gap's NPC clause (O209; its trigger is this design);
   
   - Windows NPCs: a Known gap, or a Phase 3 item if the owner wants them before Phase 8.

   Step 7 also edits `boundaries.md` §5.3 in place (`7_protocol.md`): whichever of this part and step 7 merges second
   merges `main` first and re-reads §5.3 against its own edits.
4. **Slice 2's four gaps as Phase 4 bars** (`docs/plans/slice2_verdict.md`, "What the scripted AI could not do"):
   knowing who is addressed (lesson 79: the listener's half is Maxim's), saying only what the body holds (lesson 46),
   a model of another agent, a legible refusal. Phase 1 has no NPCs, so each is recorded by name with Phase 4's
   first NPC as its trigger and the upstream drafts session's row as its Phase 3 item.
5. **The Maxim citations re-read at pymaxim 1.3.5** (`reviews/agents_audit/citations_135.md`): fold the moved ones
   in place, and re-derive the text each changed one carries in the agent half: DET-N5's offset reason (OD-I1 shipped),
   the unused `MachineryClock` and `PerceivedTime` types, D-WC2's no-calendar amendment, credit for refusals (gate
   refusals book none, `tool_dispatch.py:629–636`), `Embodiment.advance` (absent; S4 is a plan row), the internet
   tools' launch cap, `MaximHandle.rest()`, and the pickle path (OD-I3, fixed). Re-check the unverifiable inner-loop
   claim (`agent_loop.py:2172`, now past the file's end) at the release the lock then names.
6. **O82:** this part's first review round sets the reviewer statuses of `reviews/npc_inspector/fold_delta.md`.

**Not yours:** any code; the stepped `think`'s design (Maxim's, cand. B1); the embeddable-agent plan's route into
Maxim (route (b), a Maxim session, in progress); parts 8–11's briefs.

## Files you may touch

`docs/design/npcs_and_sem.md`, `docs/design/boundaries.md`, `docs/design/sem_stimuli.md`, `docs/design/sim_core.md` §14
(the log's agent fields), `docs/design/contracts.md` (in place, each section its own owner), `docs/known_gaps/` (D-BF5,
Windows NPCs), `docs/plans/checklists.md` ("The agent line's PR" and "Design acceptance", as state), `docs/roadmap.md`
(the Agents row, and Phase 3 and Phase 4 rows for items 3 and 4), `docs/design/reviews/npc_inspector/fold_delta.md`
(reviewer statuses only) and `docs/design/reviews/agents_design/`.

## Review

A design review before code (`docs/code_review.md`, "Design reviews"): Executor, Architecture, Wire integrity,
Bio-faithful integration, Concurrency and lanes, Determinism and replay, and Trust boundary. One round, one delta,
then stop ([`rules.md`](rules.md)); per CLAUDE.md, "Review finds; it doesn't design", mechanism findings go to the
code parts' briefs as tests, and contract blockers fold or go to the owner.

## Ids

Ask the coordinating session before minting any id, then mint it as `records_layout.md` §5 says (O200). The
acceptance itself is an owner ruling with its own decision record.

## Exit test

```bash
set -e
test -f docs/design/reviews/agents_design/README.md
for d in npcs_and_sem boundaries sem_stimuli; do   # an existing design doesn't grow (O22)
  [ "$(wc -w < docs/design/$d.md)" -le "$(git show origin/main:docs/design/$d.md | wc -w)" ]
done
kinds=$(grep '^<!-- contract: codec.kinds:' docs/design/npcs_and_sem.md)   # the registered vocabulary
case "$kinds" in *purge*) ;; *) exit 1 ;; esac
case "$kinds" in *hello*) ;; *) exit 1 ;; esac
grep -q 'agent_down' docs/design/sem_stimuli.md
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Then `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
