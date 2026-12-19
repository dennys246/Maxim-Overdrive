# Round 1, Concurrency and lanes

Verdict: the order is a DAG, but the host side of the worker channel (pump thread, barrier, per-park ceiling, outbox) belongs to no part, so part 3's bounds can't be tested before step 7 and the channel format freezes across parts 1, 2, 3, 9 and 11. 2 BLOCKER, 6 SHOULD-FIX, 3 NIT.

"Checklist new N" is a line of `checklists.md` on this branch; the audit's numbers are base numbers (10 lines lower).

## BLOCKER

**C-B1. `audit.md` §3 group D ("Waits on: S7 (host loop, pump, hooks)") and §4 parts 3 and 8: the pump thread, the barrier, the per-park wall ceiling and the per-channel outbox are attributed to step 7, which builds none of them. As a result, part 3's bounds are placed before step 7 even though they need all four.**
- Defect: `7_protocol.md`'s scope (items 1–7) and checklist "Step 7" never mention a pump, a barrier, an agent outbox or the overlap hooks. `grep -rni pump docs` outside reviews finds only `sem_stimuli.md:151` (the design) and checklist new 678 (D14's B5 row). The barrier is `npcs_and_sem.md` §6.3, the ceiling and `hung` are §6.6, and the outbox is `sem_stimuli.md` §4.3. All of them are this line's work, and none of the twelve parts lists them. Part 8's row ("AgentPort, BF3, W7, speech, delivery, coalescing, the overlap gate, D14") leaves them out too.
- Part 3 holds "bounds" (checklist new 673–676). Several of these can't run without host-side machinery:
  - "one that never reads lets the world advance" needs the pump and the barrier releasing the tick.
  - "half a `step_output` is `hung`, nothing merged, matching replay" needs the ceiling, D10's merge (step 7 of the tick) and the log.
  - "a failed NPC's buffer stays empty for 10,000 ticks" needs part 8's delivery buffer.
  - "each lifecycle row gets a crash-injection test" includes `restart`, which opens a log segment (O45), and segments come from step 9.
- `npcs_and_sem.md` §6.6 (DET-S3) also requires every determinism test to exercise "spawned workers, the codec and the barrier's merge". Before part 8 there is no barrier merge.
- Failure scenario: the part 3 session starts before step 7, as the cut allows. Two outcomes:
  - It builds a barrier, pump and ceiling in `simcore/host/` and `simulation.py` while step 7's session is rewriting those same files for the host loop. That is a collision across sessions, and the result is a second host loop.
  - Or it defers the bounds and commits the codec's goldens with no partial-send, `hung` or crash tests. That is C-B2's frozen-before-tested format.
- Fix (unverified): split the bounds.
  - Codec-level items stay in part 3: byte-at-a-time reassembly, a half frame never yielding a message, NaN/±Infinity/`1e400`/`bool` refused, a pickle refused.
  - Host-level items move to part 8: world advance with a non-reading worker, `hung` at the ceiling, the empty failed buffer, crash injection per row (the `restart` row goes to part 11).
  - Name the barrier, pump thread, outbox, per-park ceiling and overlap hooks in part 8's row.
  - Fix group D's "Waits on" to read "S7 (host loop)".

**C-B2. `audit.md` §4 "Why this cut" ("no format freezes across two PRs … the codec in part 3"): the channel's kinds and fields are spread over five parts.**
- `hello` is in part 1 ("C's process half: … `hello`"). It is ATR-N2's codec kind, and it isn't in `npcs_and_sem.md` §6.6's `codec.kinds` contract, which also says "every spawn begins with `load`". A `hello` frame needs the framing, the version and the strict decoder, which are part 3's codec.
- Red-first 3, "the codec refuses a pickle" (checklist new 627), is in part 1 ("red-first 1–3"), which has no codec.
- The versions and gate rows for `welcome` and `step_output` are in group B, part 2 (base 632–633, "binding table, `BoundFrame`, `welcome`, `step_output` (W13)"). `step_output` and `welcome` are channel messages whose kinds part 3 defines.
- The checklist requires ATR-S6's `purge` kind and ATR-S8's snapshot save to be "a test or a fixed codec kind" before part 3 freezes fixtures (new 683–693). Their behaviour lands in part 11.
- `step_output`'s invocation pid and `caused_by` on receipts and frame events are in the codec contract (§6.6). The audit places the efference-copy items (base 747–770, "The codec carries each intent's invocation pid in `step_output`, and `caused_by` on every receipt") in part 9. `Receipt` itself freezes in part 2.
- Failure scenario:
  - Part 1 merges a `hello` frame with its own length prefix and version. Part 3 then either inherits part 1's framing unreviewed as codec design, or changes it, which bumps a format whose fixtures are already committed.
  - Part 9's session reads "the codec carries the pid" as its task and adds a field to the frozen `step_output` and `Receipt`, which needs a version bump and a migration of part 2's and part 3's goldens.
- Fix (unverified):
  - Move `hello` and red-first 3 into part 3.
  - Move the `step_output` and `welcome` version and gate rows into part 3.
  - In parts 2 and 3, state that pid, `caused_by`, `purge` and snapshot-save are in the first frozen fixtures (pid null until G17), and that parts 9 and 11 add behaviour and tests only.

## SHOULD-FIX

**C-S1. Parts 7 and 9 claim they can start before step 7 or step 9, but they hold save, restore and rerun items.**
- Part 7 (group F, checklist new 708–722) includes:
  - "a branch cache cut at the save point; a held reply across save and load" (a save, so S9 at least)
  - "a rerun that never looks up a request cancelled before landing" (a tier-2 rerun through the logged reply record and the host loop)
  - "taint … its clearing by `purge`" (ATR-S6, which group D′ ties to CS)
- Part 7 starts after part 6 only, marked "yes" for before step 7.
- Part 9 includes "replay ids" (base 767–770): "two runs of one log, restores included" and "the sequencer's high-water seq round-trips through the agent home: save mid-run, load". §1 point 2 of the same audit says the seq high-water "through a save" waits on step 9. Yet part 9 starts after "8, 60b".
- Failure: their sessions can't test these items: silent deferral or an improvised save.
- Fix (unverified): move those items to part 11, or add S9 (and CS for `purge`) to parts 7 and 9.

**C-S2. Part 11 (crash recovery) is gated on step 9, but step 9 saves no agent state.**
- `9_save_v0.md:3` says "agent homes join in Phase 4 (O43)", and `:43` says "Not yours: agent state (save v1, Phase 4)". The audit cites only `9_save_v0.md:33`, which covers segments.
- Crash recovery restores "from the older save" with the double's minted pids past it. The seq high-water lives in the agent home (O43, O44). So the test needs a world save paired with a worker `save`, or save v1.
- Failure: part 11 finds no save that names its agent homes.
- Fix (unverified): state whether the codec's `save`/`load` kinds plus save v0 are enough (and who pairs them), or gate part 11 on save v1 / Phase 4.

**C-S3. §4 "Parts 1, 2 and 6 can run beside each other" and part 1's "meets 5b2 only in `pyproject.toml`": both are false on shared files.**
- Verified with `git diff --stat origin/main...<ref>`. At `f55bfbbc`, 5b PR (2) touches `CLAUDE.md`, `pyproject.toml`, `scripts/gate_rows.py`, `src/simcore/core/refusals.py` and `tests/test_tooling_config.py`. At the current head `89e3f7b8` it also touches `tests/test_determinism.py`.
- Part 1's items edit:
  - `CLAUDE.md` ("Rewrite CLAUDE.md's rule of one `Generator`", new 742)
  - `tests/test_determinism.py` (Philox in `NUMPY_RANDOM_ALLOWED`, line 153; the hash-probe exemption)
  - `scripts/gate_rows.py` and `adapters/loaders.py` (the `data/agents/` file gates)
  - `pyproject.toml` (coverage `patch = ["subprocess"]`, the agents contracts)
- Part 6 edits `loaders.py`, `gate_rows.py`, `lint_inputs.py`, `pyproject.toml` (the transitive import set), `tests/test_determinism.py` (the injected clock) and the isolation scan (`NO_PROXY`).
- Part 2 edits `pyproject.toml` (`agents-reads-body-frames`), `CORE_PUBLIC_SURFACE` and `MEMBRANE_SURFACE` in `tests/test_tooling_config.py` (which 5b2 also edits, lines 379–385), `refusals.py` (the receipt map), and `gate_rows.py`.
- `gate_rows.py` is 461 lines on main (421 after 5b2's split); `loaders.py` 363; the limit is 500.
- Failure: three parallel sessions add rows; the later ones cross 500 and each split the module differently, a forced re-merge, not a text conflict.
- `ALLOWED_SPAWNS` exempts `src/` (`test_isolation.py:408`), so it is no collision unless a test spawns directly.
- Fix (unverified): in §4, list each parallel part's shared files, and pre-assign the splits: `gate_rows_agents.py`, plus a loaders split that part 1 lands first, or part 6 after it.

**C-S4. The audit reads 5b PR (2) at `f55bfbbc`, but `phase1/bodies-state` is now `89e3f7b8`.**
- `89e3f7b8` is "Fold PR (2)'s review round (O224 R1–R10)", 2026-12-19 09:13, 67 files.
- It adds the refusal `AGENT_DOWN` ("an act from an actor whose agent failed and hasn't readied since") and edits `core/lines.py`, `host/recorder.py`, `simulation.py`, `gate_rows.py` and `tests/test_determinism.py`.
- Why it matters: part 2's refusal-to-receipt map (D15's closed `receipt.kinds` has no `agent_down`), part 3's crash rows ("on 5b2's `agent_failed`") and part 9's settle invariant (each pid settles once, with a typed refusal receipt carrying it) all depend on what a failed agent's intents become.
- Failure: crash-row and settle tests miss `agent_down`'s path.
- Fix (verified sha, mapping unverified): re-read at the current head and name `agent_down`'s receipt kind and the part that tests it.

**C-S5. Part 4 ("before step 7: yes") and step 7 change the intent log's header and format at the same time.**
- Part 4 covers "per-NPC lanes and their format bump; the header slots filled".
- Step 7's item 3 says "the header records `protocol` as a world key, so the replay golden is re-recorded".
- Nothing orders them. Step 7 starts after 5b's code, 6.0b, CS and the budget; part 4 after part 2 and 5b2. So they can overlap.
- Failure: both take the next log version or re-record one replay directory; the second renumbers a version with goldens.
- Fix (unverified): order part 4 against step 7, or carry step 7's "next unused version, never a number used" rule into part 4's brief.

**C-S6. Held-thing rows: §4 says "part 2's held-thing rows after 5b PR (3)", but names no part that carries them.**
- `5b_code.md:70–71` (O174): the rows' stimulus model "lands with the self-state receipts in `phase1/agents`, so no receipt ships before its sense".
- Part 2 freezes D15's self-state kinds (`hands_full`, `empty_handed`, …).
- Delivery doesn't start until part 8, so no NPC receives a receipt early. But the rows' delivery belongs to no part after part 2 merges.
- Failure: part 8 delivers self-state receipts with no row behind them, against checklist new 633–635's plant.
- Fix (unverified): assign the held rows to a named part after 5b PR (3) and before part 8, or to part 8 itself.

## NIT

**C-N1. Two items are assigned twice.**
- OD-EA7's step-and-park (base 659) is in group C (part 3's worker checks, 654–662) and in group G (part 5).
- `_offline` (base 692) is in C's latch (689–696, part 1) and in G (part 5).
- Fix: give each one part.

**C-N2. Two parallel parts need the same injected-clock seam.**
- `hung` at the per-park wall ceiling (C-B1's part 8) and the gateway's ceilings and cooldowns (part 6, running beside 3 and 7) both need a wall clock. Tests ban clock and sleep (`test_determinism.py`), and D2-N1 asks for structural tests.
- Without a named owner, two sessions each build one.
- Fix (unverified): name the part that owns the seam.

**C-N3. The DAG is acyclic, but two table entries are ambiguous.**
- Checked: no external step (7, 9, 5b's code) waits on an agent part.
- Part 11's "Starts after: S9, CS, 9": the bare "9" could mean part 9 or step 9.
- The order sentence "then 3, 4 and 7, then 5, then 8 to 11" leaves out that 8 also waits on S7, and that 9 and 10 can run beside each other.
- Fix: write "part 9", and add S7 to the order sentence.
