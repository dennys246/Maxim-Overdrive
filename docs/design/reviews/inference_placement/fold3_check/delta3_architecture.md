# Delta 3 check, Architecture lens (O239, records, budgets)

Lens: Architecture. Tree 88b8f778 (merge of e5273e32 and main b8091651), <worktree>. I reviewed the fold's own edits
(`fold3.diff`) and left out the `fold1_check/` and `fold2_check/` copies. Ran
`.venv/bin/python scripts/lint_standards.py` on 88b8f778: `lint_standards: PASS (0 finding(s)); rules enforced by a
check: 25, held only by review (backlog): 26`, rc 0. The tree was clean.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| O239, the missing-model start check deferred to part 6 | process | deferred (recorded, with a reason and a trigger) | Format: `docs/design/decisions/inference_gateway/O239-the-missing-local-model-start-check-goes-to-part-6.md` follows §3 and §4 (id and slug equal the file name; quoted date; `who`; `owner_section` `{log: inference_gateway, path: docs/design/inference_gateway.md, cell: §4}`; a bold lead as its title). `who: owner` is right: it quotes the owner, "ready to sign, and let it go to part 6". **Reason:** "IG has no hook for it: a gateway's `ready` says nothing about whether its server holds the declared model, and no `error` code names a missing model". **Trigger:** "part 6 starts. Its first commit states the start check and its `error` code in `inference_gateway.md` §3–§4, for review, before code that relies on them." IG §4 (Lifecycle) is a fair owner section for a start check. NIT: the record says the text will land in §3–§4 but names §4 alone as its owner section. |
| `decisions_index.md` merge conflict | process | fixed | The remerge diff shows the conflict on the seal line, which is the duplicate-id detector working as designed. The committed file is the regenerated form: O239 is in id order, and the lint's `generated()` check passed. No O236 to O238 records sit in the inference logs, and the lint finds no duplicate id. |
| `docs/plans/checklists.md:700` | note (not this fold's file) | open, routed | It still reads "A missing local model with guests present refuses the session at start (typed, shown in the client)". It sits under a heading that cites `inference_placement.md` and `inference_gateway.md`, so it reads as if IG defined the check. O239 now records that IG does not. `fold_status.md` §6 says the line is routed by the coordinator to the audit session's part 6 brief, which is not this fold's file. I am only noting it here. |
| IG §3 cut (the worker codec's restatement) | process | fixed | The cut sentence restated `npcs_and_sem.md` §6.6, which owns those rules at line 708: "length-prefixed frames, each a versioned, closed-schema JSON object ... with size budgets checked before allocation". IG §3 still points there. Other documents cite IG §3 for the cancel, slot, bounds, `open` and `ready` rules, none of which were cut. |
| Word budgets | process | fixed | `wc -w` against e48e5176: IP 4,615 → 4,610; IG 2,486 → 2,486 (equal; N2-W1's added sentence is paid for by the §3 cut); `npcs_and_sem.md` 15,804 → 15,803. None grows. |

## New findings

None at BLOCKER or SHOULD-FIX in text this diff added. The IG §5 reorder (N2-W1) and the "first match wins" rule are
the Wire lens's to check.
