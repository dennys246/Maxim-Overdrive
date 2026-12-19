# Delta check, fold 2: Trust boundary

Lens: Trust boundary. Tree e5273e32 (merge; the fold's own edits read from `git show --remerge-diff`), pymaxim
1.3.5. Read: the diff's IG §2, §5, §6, §9 hunks; `docs/known_gaps/world-text-taint-is-permanent.md`;
`docs/known_gaps/_header.md`; `records_layout.md` §6 (budget); O54; `fold_status.md` §5; `grid.py` `RegionEntry`.
Ran nothing: no status here depends on behaviour.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| TF-1 | SHOULD-FIX | **fixed** (ruled (a), stated as a Known gap) | IG §6 "Where taint lives" now ends "keyed by its region, which nothing removes today": no promised removal. The OPEN divergence now reads "A world string's carried taint is permanent: no region can be removed today, and O26's purge doesn't reach it (Known gap `world-text-taint-is-permanent`)". It covers every world string, so NPC-authored labels too. The cut sentence ("So the owner can unlock a cloud model only by erasing what S said") was the overclaim. The gap record states the defect ("0 paths remove a carried set", a destroy keeps the row, citing `RegionEntry`, which matches `grid.py:61`) and its consequence ("The owner's unlock path (O54, erase what S said) can't reach world text"). It says why it fails closed. `gate`: "none: no taint or inference code exists yet for a strict red gate to target", a reason. `closes_at`: "unscheduled: it closes when an object can be removed or its text erased, which no step plans yet", a trigger and no step. The header says each gap "names the step that closes it"; 13 of 38 gaps use `unscheduled` the same way, so it keeps to the folder's practice. Format matches the header: one record, `kind: trust boundary`, not in a design. 187 words, under the 400-word gap budget. Re-run: G labels s and leaves; the owner purges G and burns s; the next NPC to perceive s regains G. The tree now says exactly that, and nothing claims otherwise. |
| TF-2 | NIT | **open** | Not touched. `fold_status.md` §5 lists it as "Not folded, the author's call on NITs ... unreachable today", with no trigger. IG §6 still has no union rule for two strings on one region. |
| TF-3 | NIT | **open** (touched) | IG §2 dropped "(*verified* with `env -i`)", which removes the claim of a verification of the wrong library. It still says "neither httpx nor urllib mounts a proxy". For `anthropic` the resolver is anthropic 2.16.0's own `_utils/_httpx.get_environment_proxies` on httpx2, which it doesn't name. The behaviour holds (round 1's probe). `fold_status.md` §5 lists TF-3 as not folded. |

## New findings (this diff's text)

None at contract level.

**Note, not a finding.** The cut sentence also stated a true consequence for NPC-held words ("the NPCs then lose
those memories"). IG §6 now leaves that cost implicit in O54 and "Clearing taint". The gap record still cites "the
owner's unlock path (O54, erase what S said)", which IG no longer states as a path. O54's own text ("Either the
speaker or the save's owner may purge ...; only the speaker may release them") still implies the path, so nothing
contradicts.

## Stop rule

No BLOCKER in this diff's text.
