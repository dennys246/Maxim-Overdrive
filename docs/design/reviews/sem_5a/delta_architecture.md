# Architecture, delta round (the contract round's fold)

Reader: Architecture. Diff: `git diff 551a243~1 551a243 -- . ':!docs/design/reviews/sem_5a/contract_*'`, read
against whole files at 551a243. I only read files, plus one `scripts/lint_standards.py` run (PASS, 0 findings; the
worktree had someone's uncommitted `pyproject.toml` and `tests/test_tooling_config.py` edits, which a docs lint doesn't
read). This is the last round. No BLOCKER found.

## Round-1 statuses (read from the tree)

| Finding | Status | Where checked |
|---|---|---|
| A1 (law swap "keeps goldens green") | **fixed** | `sem_stimuli.md` §5: "A law change is refused by the world part first; `producers` say which lanes it reaches (D13). Adding a row keeps goldens green." The false clause is gone. |
| A2 (equal key, differing chain) | **fixed** | §5: "makes the replay inexact, or is refused if bound", naming the tick and lane. "Inexact" is `replay.py::Replay.exact`, the same bar a tick-digest mismatch fails, and `exact` is already false under a bit-entry environment difference, so the environment downgrade comes for free. The owner ruled it (O191 item 3). |
| A3 (per-NPC lanes vs header entries) | **deferred** | §5: "Per-NPC lanes are keyed on `join` by the step that builds them"; §6.3: "`lanes`, each row lane's key by name". Checklist "Step 5a" lists per-NPC lanes as "not this step's" (the agent line's PR). Trigger: the agent line's PR. The residual (how v1's tick line orders and names lanes the header doesn't list) is D3 below. |
| A4 (toy row can't exist without a body) | **fixed** | O191 item 4; §5's test-only row over probe points; checklist "Digest plants 5a can build": the plant moves the reduction one quantum with `derivation_version` unchanged, so world digests stay equal and only the lane differs. Each plant names its deletion. |
| A5 (lane cost vs 64 MiB) | **fixed** | O191 item 2: one combined 64-hex chain per published line, per-lane chains at least 100 ticks apart. A fixed, small cost (about 75 bytes per published line). The per-NPC cost is measured against `_TICK_LINE_BYTES` before a budget is set (checklist "The agent line's PR"), which has an owner step. |
| A6 (carrier of lane digests) | **fixed** | `sim_core.md` §3's `TickReport` bullet: "each lane's digest (`sem_stimuli.md` §5)"; §5: step 4 digests, "the `TickReport` carries them, and the log chains them". Reduction stays in the core; the host only hashes digests. |
| A7 (F15's `derivation_version` lost) | **fixed** | `boundaries.md` §6.3 "Every version": "and F15's `derivation_version`s as they land, in the world part, refused on mismatch". |
| A8 (judging filled slots; `constants`) | **fixed** | §6.3: "judged through the lane keys holding them, else reported"; "a member that shapes world state then joins the world part". The owner ruled it (O191 item 5). |
| A9 (v0 golden's fate) | **fixed** | Checklist "Step 5a", v0 migration item: `v0/` stays byte-identical as the reading fixture, refused `content_mismatch: registry` on replay, and `v1/` is recorded on CI. The known gap names "the newest directory …, `v1/alley.log` from 5a". `bodies.md` §12's "refusal fixtures" is still true: `_differ` names every differing world key, `vocabulary` among them. |
| N1 (v0 migration stated three times) | **fixed** | `boundaries.md` §6.3 and `bodies.md` §6.1 now cite `sim_core.md` §14. |
| N2 ("v0 log" ambiguity) | **fixed** | `bodies.md` §6.1: "A vocabulary-v0 log". |
| N3 (bound lane "every tick") | **deferred** | The "every tick" wording is gone, and per-NPC lanes are the agent line's. Trigger: the agent line's PR. See D1 for the row-lane half. |
| N4 (O191 `owner_section`) | **fixed** | It names `boundaries.md` §6.3. No `also_in` was added; acceptable. |
| N5 (`vocabulary` key clash) | **fixed** | §6.3: `binding_vocabulary`. |
| N6 (checklist duplicate bullets) | **fixed** | "Step 5b": the `join`/`leave` bullets are merged. "The agent line's PR" cites §6.3 instead of the slot list. |
| N7 (`lanes` filled while `rows` is null) | **fixed** | §6.3: "`lanes`, each row lane's key by name, from the world's rows". |

## Whole-file checks

- **Headings:** `sem_stimuli.md`, `boundaries.md`, `sim_core.md`, `bodies.md`, `checklists.md` and `5b_code.md` have the
  same heading lists at 551a243~1 and 551a243. No section was lost.
- **Word budgets** (`wc -w`; merge base cc227aa / 551a243~1 / 551a243):
  - `sem_stimuli` 5887 / 5886 / 5887
  - `boundaries` 10645 / 10644 / 10644
  - `sim_core` 3756 / 3755 / 3755
  - `bodies` 5390 / 5386 / 5384
  - `contracts` 666 / 666 / **667** (D4)
  - O191 is 362 words.
- **Budget cuts with another owner:**
  - "painless 90 °C wood hurts at 0.4–2.35 s, **D**": checklist line 973 keeps it.
  - §6.2's T4/T5/T11/T12 receipt gates: moved to "The agent line's PR"; §6.3's table still defines them.
  - The 6a hash-time numbers: cited to `reviews/sim_digest/delta_performance.md`.
  - "A guest sending `"actor": 0`" and "a re-ignite at a new radius misses": examples with no dependant.
  - The rerun manifest's exception: same meaning, moved inline.
  - `boundaries.md` §4.4's "(Phase 4)" agrees with §838 and `sem_stimuli.md` §3.3.
- **"SEM vocabulary" out of the world part:** consistent with O191 item 5. It was never a `WORLD_KEYS` member
  (`intent_log.py:128`).
- **The other briefs** (`5b_code.md`, `6_1b_torch_pilot.md`, `chemistry_v1.md`, `imagination_budget.md`) now say "its
  newest directory, `v1/` from 5a". They agree with each other and with `sim_core.md` §12's "a later step re-records
  the newest directory".
- **The known gap `a-region-s-authored-name-reaches-maxim-as-its-entity-s-name`,** cited by the BD3 checklist item,
  exists.

## New findings

### D1 SHOULD-FIX: `sim_core.md::§14` no longer says what an unpublished tick does to the lanes

**What changed:** the old §14 said `lanes` was "null unless published", and old §5 chained "per published tick". The
fold's §14 defines `lanes` only for "a published line" and says "both are null without lanes". It no longer says:

- what `lanes` and `lane_chains` hold on an `unpublished` or `rolled_back` line;
- whether such a tick's `TickReport` digest advances a lane's chain.

The rule survives only in the review README's author note ("an unpublished or rolled-back tick's line carries
`lanes: null`"), which is not a contract.

**Why it matters:** an `unpublished` tick has committed, and step 4 may already have produced its lane digests.

**Failure scenario:** the recorder chains an unpublished tick's digest, because `TickReport` carries it. Replay, which
treats that tick as `unchecked`, skips it. Every later combined chain then differs, so every log with one
publication raise replays inexact. Whichever rule the code picks is frozen into the v1 format fixture without a
design stating it.

**Fix (unverified):** restore one clause at §14, for example "null unless published; only a published tick advances
a chain" (the README's intent). It costs about eight words. `sim_core.md` has one word of slack against the base, so a
cut is needed.

### D2 SHOULD-FIX: `sim_core.md::§5` → `boundaries.md::§6.3`, the law tuple's order rule now points at a narrower statement

**What was cut:** §5 said "The header records the tuple in order, with each law's `name`, `version` and cadence … A
log recorded under another order is refused." It now reads "The header records the tuple in its world part
(`boundaries.md` §6.3)".

**What the pointer reaches:** §6.3's "Every version" bullet only says "each body, need and coupling law's name,
version and cadence in tick order". The physics laws (heat, damage, which are in the tuple today) and the
refuse-on-another-order rule are now stated nowhere in a design. The code still holds them: `intent_log.py` `laws` is
"the law tuple, in order", in `WORLD_KEYS`. So nothing breaks today.

**Failure scenario:** a later edit to the header (5b's body laws, or 6.1's fire laws) reads §6.3 as the owner. It
records only body, need and coupling laws, or drops the order, and no design text contradicts it. The pointer
replaced a contract with a narrower one.

**Fix (unverified):** in §6.3, write "each law's name, version and cadence in tuple order" instead of "each body,
need and coupling law's … in tick order". That saves words. Confirm that "tuple order" and `sem_stimuli.md` §4.1's
tick order agree.

### D3 NIT: `sim_core.md::§14` and checklist "Step 5a": v1's tick line assumes every lane is in the header

**The text:**

- §14 hashes `lanes` "in header order".
- The checklist adds "the reader refuses a lane chain the header doesn't list". That is a reader refusal of the
  format, stated only in a checklist, not at §14 where the reader's other refusals sit.
- `sem_stimuli.md` §5 keys per-NPC lanes on `join`, so they are never in the header.

**Consequence:** the agent line can't log a per-NPC lane under v1 without a format bump. That is A3's concern, now
explicit but not acknowledged anywhere. With 5b already moving to v2 this is cheap.

**Trigger:** the agent line's PR. Either state at §14 that per-NPC lanes enter by a version bump, or move the
reader's refusal to §14.

### D4 NIT: `contracts.md` grew one word against `origin/main`

It went 666 → 667, from "`checklists.md` step 5b names the lifecycle records 5a's half handed it (O177)". It lives
under `docs/design/`, and the README's budget list omits it. If it counts as a design, this breaches "an existing
design doesn't grow". Dropping "(O177)" fixes it (verified by count only).

### D5 NIT: `sem_stimuli.md::§5`, "the row's quantum" and "site key" have no definition

§2.1 names the rounding as part of `valid` ("rounding policy"). No row field is a quantum. A probe row's "site key"
(an NPC row's is `npc_key`) isn't named either.

**Failure scenario:** 5a's test row invents both, and `phase1/agents` defines them again for real rows.

**Fix (unverified):** cite §2.1's `valid`, and say a probe row's site key is its probe index.

### D6 NIT: O191 item 4's "Shipped worlds build no rows" lives only in the decision record

§5 allows "a test-only row's probe points", and the checklist passes them "at construction". No design text or named
check keeps a probe row out of a shipped world.

**Failure scenario:** a shipped construction path takes the seam. The header then lists a lane that the goldens
report on one side only.

**Trigger:** 5a's code. It wants an ownership-style test, or a sentence at §5.

### D7 NIT: two budget cuts in `boundaries.md` dropped citations, not just prose

- `thought_cancelled`'s row lost "(foundations TB2-S7)" along with its example.
- The header's "registry" lost "(from `world_v2.md` §8)".

The rules stand, but their sources are no longer traceable from the owner section. Restoring the two citations costs
about six words.

## Summary

- **Round 1:** 13 fixed, 2 deferred (A3 and N3, both to the agent line's PR), 0 rejected, 0 open.
- **New findings:** 0 BLOCKER, 2 SHOULD-FIX (D1, D2), 5 NIT (D3 to D7).
