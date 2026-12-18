# Round 1, Wire integrity lens (phase1/design-acceptance at a660b28)

Reviewer: an independent reader, read-only, sealed paths excluded. Verbatim.

**Checked and correct.**
- **Generated indexes:** `.venv/bin/python scripts/records.py index` regenerated 16 files from 477 records, and `git status` stayed clean.
- **Paths:** every cited path exists: the foundations_v1 `delta1_*.md` and `fold_audit.md`; `inference_placement/fold_check.md` and `check_other_lenses.md`; `generation_harness/owner_rulings.md` and `fold2.md`; `research/specgen_spike/stage1b_results.md`; `fire_solid/fold.md`; `bodies/fold4.md` and `fold3_status.md`; `content_identity/README.md`; both known-gap slugs.
- **Ids:** every cited id resolves to the right thing:
  - DD-B1, DD-B2, DTB-B1, Architecture B1 and B2, Wire B1 and B2, TB2-S9, Wire S10;
  - X1, Architecture B1, Physics B2, B3 and B4, BM-2, B67;
  - N4 (open in `check_wire_integrity.md`), N-B1, `tile_and_client.md` §3.3;
  - NS7;
  - DE8, DD-S1, DD-N2, Wire S6, N2 and N3, D1-C-S3, D1-C-N3 (all seven "Trigger: 5b's code" in `fold3_status.md`), D-BF4, D-BF5, BF-S1, OD-C20;
  - E2, E3, A2, A4, W2, W6, W9, W11, T6, T9, D1, BF4, BF5.
- **Cross-references:**
  - the receipt keys (`sem_stimuli.md` §6.2 `(pid, kind)` against `boundaries.md` §6.1 `(actor_id, seq)`) are as stated;
  - `fire_solid.md` §7's assignments match O208;
  - the fold has 98 rows, all `open`;
  - ecca3a4 is the merge of #81;
  - O82 says "This acceptance".
- **Brief gates:** the 6.0b and 6.1 brief gates name checkable conditions: a merged pass that changes `fold.md`'s statuses, and a recorded ruling.

## BLOCKER

**B1. The new triggers aren't wired where sessions read them.** The places: `docs/roadmap.md` (the next-steps table: rows 6.0b, 6.1, 7 and Agents), and the "Start when" lines of `docs/plans/next_steps/7_protocol.md` and `agent_line.md`.
- The roadmap says the next-steps table owns order and triggers. Its 6.0b row still reads "after 5b's code and the budget step", and its 6.1 row "after 6.0b, chemistry v1 and the Floor's build". Neither carries O208's or O203's gate, so the table and the two edited briefs now disagree.
- The table has no row for the three new pieces of work: the `fire_solid` status pass, the reviewer's draft for the `world_model` round-1 ruling, and the `boundaries` status pass. A coordinator scheduling from the table never launches them. The 6.0b and 6.1 gates then stall with nothing to clear them, because the checklist rows alone schedule nothing.
- The owner's "boundaries before step 7" (O202) is in no step 7 gate: neither the table row for 7 nor the brief's start line has it. A step 7 session starts once 5b's code, 6.0b, the store and the budget step have merged, which can happen before any reviewer has set the O202 statuses. It would then build on, and rewrite, `boundaries.md` §5.3 (brief line 78) while that world half is not accepted.
- `agent_line.md` has the same gap for O205 ("before `phase1/agents`' code").
- Fix (unverified): add a table row for each pass; add the gates to the 6.0b, 6.1, 7 and Agents rows; add O202 to `7_protocol.md`'s and O205 to `agent_line.md`'s start lines.

## SHOULD-FIX

**S1. `docs/design/ip_marketplace.md::§5` (line 94): "The licence reference in `ip_and_licensing.md` §6 holds one value today, `first-party/all-rights-reserved`".**
- That restatement was deferred as T6, but this branch has made it false, and the branch edited the same file's status line without fixing it.
- Failure: a marketplace design takes §5's grant-record rule at its word and refuses `CC-BY-4.0`.
- Fix (unverified): make §5 a link to §6 item 2 now. That is cheaper than waiting for T6's trigger, and the restatement is already wrong.

**S2. The licence rule's consumers weren't updated: `docs/plans/checklists.md::"Content identity"` (line 548) and `docs/plans/next_steps/content_store.md` (item 3, line 30).**
- Line 548 still reads "§6 item 2 gains a licence value for it first", which O211 has now done.
- The content store brief and the checklist test at line 536 hand every authored placement `first-party/all-rights-reserved` unconditionally. They don't say that an authored placement sourced from `content/poc/` carries `CC-BY-4.0`.
- Failure: the content store step writes and tests the wrong licence for the first PoC object, and a later session finds the checklist item still open and re-adds a value that already exists.

**S3. `docs/design/ip_and_licensing.md::§6 item 2`: "`CC-BY-4.0` under `content/poc/` … a reader refuses others" has no reader that can check "under `content/poc/`".**
- No code, data file, schema, test or `contracts.md` marker reads licence today (grep over src/, scripts/, tests/ and data/).
- The record's fields (origin, creator, tick, parents, licence) carry no source path. Step 9's save reader (checklist line 543) can refuse unknown values, but it cannot check provenance.
- Failure: a save claiming `CC-BY-4.0` on a non-PoC imagined object passes the reader. Saves are "checked for form, not proven", so the condition binds the writer only.
- Fix (unverified): either state in item 2 that the path condition binds the writer (the content store) and the reader checks only the vocabulary, or give the record a source the reader can check.

## NIT

- **`decisions/npcs_and_sem/O204`:** G2b's trigger is "Maxim #1361's answer", but `roadmap.md:253` records that answer as already given (Maxim's owner, 2026-11-19: #1361 does not widen G2b; OD-EA12 is ours, tied to S3b shipping). The trigger may name an event that has already happened. Verify against `agent_draft_v3/check.md`.
- **O213 and `realtime_lanes_coop.md`'s status line:** they list §2.2, §4.1, §4.3, §5 and §7 as standing. But `roadmap.md:269` cites that document's "row 10", which sits in §6 (line 296), as a live action ("read against this answer in those documents' next session"). §6 is missing from the list.
- **`reviews/design_acceptance/survey.md` line 1:** "No record is written yet." It is committed alongside O202–O213, so it now reads as stale. Mark it as the pre-ruling snapshot.
- **O203:** "Round 1 … has no fold", but `reviews/world_model/fold.md` exists. It is v2's fold table moved from the design, not a round-1 fold, and a reader could confuse the two. Say so in a clause.
