# The agent line: audit and cut (`phase1/agents-audit`)

The agent line is `phase1/agents` (the roadmap's Phase 1 bullet; `checklists.md`'s "The agent line's PR (after steps 5
and 7)"; `foundations_plan.md`'s "the agent line, as tests", O19): the agent foundations, against the scripted double
behind the real worker channel, with real Maxim a strict red gate until it ships the embeddable agent contract. Its
checklist section is about 200 lines (red-first tests, the SEM contract's agent half from `sem_stimuli.md` §11.1, the
worker's checks, receipts, the overlap gate, guest text's agent-side triggers, content identity's BF4 and BF5), larger
than step 5a's PR 4b, which measured 2,000 to 2,500 lines and was cut in three (O113). **Start when the SEM 5a half has
merged** (O223: this audit runs before step 7; each code part keeps its triggers, and the audit marks what waits on
step 7 or 5b's code); if it hasn't, stop and tell the owner. Follow [`rules.md`](rules.md).

**Your one job:** measure the agent line and cut it into steps a session each can finish, so the owner can approve the
cut and each part gets a brief. This step writes no code.

## Scope

1. **The audit,** in `reviews/planning_step6/audit.md`'s form: each checklist item's files, its estimated lines and
   tests, what it depends on, and which items share a contract and must land together. Read the tree at your base, not
   the checklist's claims: items may have landed with steps 5b, 7 or the SEM 5a half.
2. **The items whose trigger is this line,** confirmed present in the checklist or added as state: the design acceptance
   items O202, O204 and O205 give it (each part brief that writes code starts only after O205's status pass has merged
   leaving no BLOCKER the owner hasn't ruled on; O204's OD-A20 gate is redesigned before it is written); the inspector's
   §1–§4 tests and its D2-S6 and D2-N2 (O84); guest text's Unicode pin and its ink measure (step 7's deferrals), the
   `TEMPORARY(phase1/agents)` port in `src/simcore/adapters/sem/bridge.py` (`execute` only parses, checks the bound
   actor and appends to the stepping agent's outbox), frame retention per agent (about 100 MB a grid at 5×10⁶ cells),
   content identity's BF4 (purge from a provenance record's `body_key`) and BF5 (before the line lets an NPC imagine,
   probe Maxim's teardown tagging by running it, B44, search its plans and `DECISIONS.md`, and file a Phase 3 item if it
   discounts a world-real object; premise re-read at Maxim `20230c227`: `nac.py:2122`, `sim_teardown.py:770`), 6c's BF3
   for the agent port (`observed_tick` is the tick of the frame pinned at the agent's last `step`, `npcs_and_sem.md`
   §7.3, a required keyword on that path), the SEM 5a half's handed-on items (the bound lane's key and §5's
   refuse-on-bound branch with its plant; the header's `BoundFrame`, receipt and stimulus-schema versions and its
   `rows`, `vocabulary` and `id_maps` slots), and the lock-135 review's agent-record trigger.
3. **The cut,** each part with its trigger, its files and the contracts it settles, and the order, proposed to the
   owner. Then one brief per approved part, in this folder, in `rules.md`'s form.
4. **What it needs from Maxim:** each Phase 3 item it waits on, read at Maxim's fetched `origin/main` and run where a
   claim depends on behaviour (CLAUDE.md, "Run Maxim when integration needs it").

**Not yours:** any code; Phase 4's NPCs.

## Files you may touch

`docs/design/reviews/agents_audit/` (the audit and its review), `docs/plans/next_steps/` (the parts' briefs),
`docs/plans/checklists.md` ("The agent line's PR", as state), and `docs/roadmap.md` (the agent line's rows, and a Phase
3 item for BF5 if its probe finds one).

## Review

Executor, Architecture, Bio-faithful integration and Concurrency and lanes. One round, one delta, then stop
([`rules.md`](rules.md)).

## Ids

The owner's ruling on the cut needs a decision id: mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
test -f docs/design/reviews/agents_audit/audit.md
ls docs/plans/next_steps/ | grep -qE '^agents_'      # one brief per approved part
[ "$(wc -w < docs/design/reviews/agents_audit/audit.md)" -le 3000 ]
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Then `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
