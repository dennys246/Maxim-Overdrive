# Content identity, delta round: Wire integrity

Scope: the fold's diff, `git diff d34b0e1..92c2a0e` on `phase1/content-identity-review`, with the round-1 findings
W1–W11 (`round1_wire_integrity.md`) checked against the tree at 92c2a0e. Read: `docs/code_review.md` (Design
reviews, Wire integrity), this directory's README (stop rule, O137, fold table), the diff, and to check its claims
`boundaries.md` §6.2–§6.3 (also `git diff 27a36da..92c2a0e`: §6.3 is byte-equal to main's, only §6.2's derived list
moves), `ip_and_licensing.md` §6 at main and at 92c2a0e, `docs/plans/next_steps/6c_intent_log.md`,
`docs/plans/checklists.md` ("Step 7", "Content identity"), `docs/roadmap.md` (Phase 1 bullet, rows 7, 9, Content id),
`client_rendering.md` §4.1, `tile_and_client.md` §2.1, `generation_harness.md` §7 U7/U11 and §8, `subcell_solids.md`
§2.1 and §11.2, and in code `imagination.py` (`SPEC_KEYS`, `parse`, `_placed`), `scene.py` (`BOX`, `SCENE`),
`geometry.py::whole_micrometres`, `fields.py` (`WRITERS`), `checkpoint.py::Checkpoint`, `tick_digest.py` (`SCHEME`),
`topology.py`, `grid.py` (destroy keeps the region entry), `digest.py` (floats by `repr`). Ran: a Python check of
the micrometre rule's order of operations (WD1).

## The contract table (what the fold changed)

| Contract | Producer (round 1 → fold) | Consumer | What the consumer gets now |
|---|---|---|---|
| `intent_log` v0 header: spec version | 6c literal → none (O137 2); spec v1's step adds it with an `intent_log` bump, absent read as v0 | 6c's reader; v1-era reader | no slot at 6c; a defined absent-value rule later |
| header: restored segment's starting digest | "the restored state's digest" (undefined) → removed; §6.3 back to main | 6c's ruling | whatever 6c's owner question rules; the store is caught by the tick digest regardless (WD4) |
| `SpecId` form | world coordinates, `version` hashed → `v<N>:` + c14n-1 of µm, lower-corner frame, N = 0 | content store step, `welcome`, harness §8, IP gate | a defined v0 form; the rounding order is not (WD1) |
| store rows, references, provenance | step 7, "registry tables" → own core step; Topology in the naming batch; writers Topology, construction, loader; `Checkpoint` members; new tick-digest scheme | `Checkpoint`, tick digest, step 7 `welcome`, step 9 save | named writers and checkpoint path; the row's form unstated (WD3); member order deferred |
| provenance creator | `actor_id` → `body_key`, resolved at apply | content store step, step 9 save | a persistent key with no stated source for a bodiless actor or a departed body (WD2) |
| saved `SpecId` | stored, recompute-and-refuse → never stored; rows saved | step 9 loader | nothing to mismatch |
| `generation_harness.md` U7 "item 4", U11 "§6.2" | renumbered → old numbering restored | harness build | item 4 is region identity, item 2 provenance, with an H4 trigger |
| `welcome` region map spec id | unchanged (`client_rendering.md` §4.1) | Godot client | a string; its value is `v0:sha256/c14n-1:<hex>` |

## Round-1 findings: status read from the tree

| Id | Status | Evidence |
|---|---|---|
| W1 BLOCKER | **fixed** | 6c's brief Scope 3 and the checklist's 6c item no longer write a spec version; `boundaries.md` §6.3 "Every version" no longer lists the spec format (byte-equal to main); O137 2 and the checklist's spec v1 item give the slot one producer, the step that declares the `Format`. |
| W2 SHOULD-FIX | **deferred** (trigger: the step that builds spec v1's `Format`; reason: no version exists before it, so no 6c log or golden is at stake). Residual for that step: "reads an absent value as v0" implies v0 logs stay readable, but the checklist doesn't say whether a v0 log's `imagine` records are migrated or refused by the v1 reader; that step states it. |
| W3 SHOULD-FIX | **fixed** for this design. The undefined value is gone from §6.3, and item 4 no longer leans on a header slot: the store joins the tick digest, so a restore from a different store diverges at the first digest line whatever 6c rules. What identifies a restored state is 6c's own owner question (see WD4). |
| W4 BLOCKER | **fixed** as stated: item 2's creator is `body_key` (O137 4), never `actor_id`. New holes in the replacement are WD2. |
| W5 SHOULD-FIX | **fixed**: item 1 "Ids are computed, never stored by a world file; comparing ids of two versions is refused"; step 9's checklist saves rows, references and records, "never a `SpecId`". |
| W6 SHOULD-FIX | **deferred** in part (trigger: the content store step). Fixed: the writer (Topology in the naming batch, rolled back with it; writers match `fields.WRITERS`), the checkpoint (checklist: "`Checkpoint` members, restored equal"), Step 7's pointer to "Content identity". Deferred, mechanism: the digest member and its order, safe because a new scheme name refuses older logs rather than misreading them (but see WD5 on its owner), and the `NameRegion`/`Paint` request field. Still missing: a pointer from checklist "Step 9" to "Content identity" (roadmap row 9 says only "open, not started"); NIT, folded into WD5's fix. |
| W7 SHOULD-FIX | **fixed**: item 1 states the v0 form (unversioned, every accepted key at every level minus names, µm, lower-corner frame) and that a scene region is its one named primitive in that form; scene and spec share one primitive reader (`scene.BOX`/`primitives_from_data`), so "that form" is one form. The rounding order is WD1. |
| W8 SHOULD-FIX | **fixed**: numbering restored (main's 1–5, a new 6), so U7's item 4 is region identity and U11's §6.2 is provenance; item 2 and the checklist's H4 item give shipped props an origin before the first ships. |
| W9 NIT | **deferred** (README: third planning session's sweep). Unchanged in the tree, e.g. `long_term_features.md` "the spec `place` accepts". |
| W10 NIT | **fixed**: item 1 scopes "never stored" to world files; `welcome` carries computed ids (checklist Step 7). |
| W11 NIT | **deferred** (trigger: S1, README). |

## New findings (text the fold added)

### WD1 SHOULD-FIX: the micrometre rule's order of operations is unstated, and the invariance it promises fails at ties

Anchor: `ip_and_licensing.md::§6 item 1` ("whole micrometres (nearest, ties to even), translated so the parts' joint
lower corner is the origin, so placement, float noise and the split between `origin_m` and the parts never change an
id"); `checklists.md::Content identity, the content store step, SpecId`.

Defect. Item 1 doesn't say whether coordinates are rounded and then translated by the integer lower corner, or
translated in floats and then rounded. Both are consistent with the text and they give different ids, and neither
keeps the promise at a half-micrometre tie. `imagination.parse` accepts any finite float (no `whole_micrometres` on
spec coordinates, unlike `scene.py` and `grid.py`), so ties and near-ties are reachable from LLM output.
- Round, then translate: two parts at 0 and 23.4565 mm give `[0, 23456]`; the same object with the split moved by
  1 µm into the parts gives `[0, 23457]`. Ran in Python: `[round(x*1e6) ...]` before and after a 1e-6 m offset
  printed `[0, 23456] [0, 23457]`. The split changes the id.
- Translate, then round: `0.1234565*1e6` is `123456.5` but `(0.1234565-0.1)*1e6` is `23456.499999999993`, so the same
  geometry reached by a different float path rounds differently: float noise changes the id.
The checklist asks for both "a tie at half a micrometre rounds to even" and "moving the split ... keeps one id"; a
test author who puts the tie on a moved split finds the two tests contradict each other.

Failure scenario. The content store step implements one order, `generation_harness.md` §8's "one implementation" is
used by the harness and the IP gate, but the step-7 `welcome` goldens freeze ids from whichever order was picked.
An NPC (or a player's client) re-imagining a crate with `origin_m` carrying a different share of its offsets gets a
second `SpecId` for the same content, so the re-upload check (section 4) misses, and the provenance priority (item 2)
treats it as a new object. Changing the order later moves every id, which is what this review exists to avoid.

Proposed fix (unverified as design, verified as to the defect): state the order (each coordinate rounded to µm in
the spec's own frame, then the integer lower corner subtracted), and either scope the invariance to coordinates off
half-µm ties or make stage 1 hold spec lengths and positions to whole micrometres within the 1 nm allowance
`geometry.whole_micrometres` already uses, which removes ties.

### WD2 SHOULD-FIX: the `body_key` creator has no stated source for a bodiless actor, and step 9's test fails once a creator's body is gone

Anchor: `ip_and_licensing.md::§6 item 2` ("creator (the acting body's `body_key`, `tile_and_client.md` §2.1, resolved
at apply; none for authored)"); `checklists.md::Content identity, Step 9` ("a saved provenance record's `body_key`
resolves to a body in the save"); `tile_and_client.md::§2.1 Identity`, `::§2.2` (the actor table: integer keys, no
strings).

Defect. `tile_and_client.md` §2.1 defines `body_key` as what "save v0 maps each body to"; the live actor table has no
string column, so "resolved at apply" names a lookup no world table holds today, and the content store step is
ordered before step 7 but not after 5b, which builds bodies. Item 2 has a creator for an embodied actor and for
authored content only: an `imagine` from an actor with no body (a host command at `kind_rank` 40, a guest, an NPC
lane before bodies) has no defined creator, and "none" would make it indistinguishable from authored. And provenance
outlives bodies: a crate stays after its maker's body is removed, so a save's body table can lack the key.

Failure scenario. A player imagines a crate, then their body despawns or dies; step 9 writes a save whose provenance
record names a `body_key` absent from the save's bodies, and the checklist's invariant makes the save writer or
reader refuse every save of that world. Or the content store step lands before 5b, has no `body_key` to write, and
writes the actor id as a placeholder, which is W4 again under another name, frozen by save v0.

Proposed fix (unverified): state the creator for a bodiless actor (a distinct value, not "none"), order the content
store step after the step that gives bodies their keys, and make step 9's test "every `body_key` is one the world
has issued" (kept in the save's key table even after the body is gone) rather than "resolves to a body in the save".

### WD3 SHOULD-FIX: the store row's form, which save v0 freezes, is unstated

Anchor: `ip_and_licensing.md::§6 item 4` ("The world keeps each placed spec once (store rows)"); `checklists.md::
Content identity, Step 9`.

Defect. Round 1's text said the store keeps content "names left out"; the fold dropped that and says only "each
placed spec once". Two placements with different names (spec or part names) or different origins share one id and
so one row, which means the row can hold neither placement's names nor its frame unambiguously, but item 4 doesn't
say what the row holds: µm in the lower-corner frame (the hashed form), or the first placement's metres and names.
Step 9 saves rows and recomputes nothing from a stored id, so the row is what every later `SpecId` is computed
from.

Failure scenario. The content store step keeps the first placement's typed `Imagine` (metres, names, `origin_m`) as
the row. A second placement with other part names maps to that row; after a save and load, `region_geometry` (S1,
keyed by `primitive` name, W11) and the row disagree on part names, and recomputing from metres reintroduces WD1's
float path on load. Save v0 has frozen the column by then.

Proposed fix (unverified): state that a row is the hashed form (µm, lower-corner frame, no names), so recomputing
its id on load is exact, and that names and placement live on the region and its provenance record.

### WD4 NIT: the 6c checklist test is vacuous if 6c's owner question reserves the segment slot

Anchor: `checklists.md::Content identity, 6c` ("a planted change to any checkpoint member changes whatever the header
uses to identify a restored state"); `6c_intent_log.md::First, a contract question` and `::Scope 3`.

The brief asks the owner whether the root id and segment are carried or reserved in v0. If reserved, the header
identifies no restored state and the test has nothing to plant against; it passes by construction. Nothing in this
design breaks (the tick digest catches a wrong store at the first tick, W3), so the test should say "if v0 carries
a restored-state identity", or name the tick-digest check as the guard when it doesn't.

### WD5 NIT: item 4 adds a tick-digest scheme without naming its owner

Anchor: `ip_and_licensing.md::§6 item 4` ("They join the tick digest under a new scheme name"); `sim_core.md::§9`
(owner, per `tick_digest.py`'s docstring).

The README says the member list is `sim_core.md` §9's, amended by the content store step, but §6 doesn't say so; a
content-store session reading §6 alone could state the new scheme's members in `ip_and_licensing.md`, a second owner
(B36). One clause ("`sim_core.md` §9 states the scheme and its members") fixes it; add the missing "Step 9" pointer
to "Content identity" in the same edit (W6 residual).

## Freeze readiness after the fold

- **`intent_log` v0 (6c): ready as far as content identity goes.** No slot, no `imagine` field, no undefined digest;
  the spec version arrives with a bump and an absent-is-v0 rule. What identifies a restored state is 6c's own ruling
  (WD4 is a test wording, not a blocker).
- **Protocol v0 (step 7): shape ready**; the values `welcome` goldens freeze depend on WD1's order being stated
  before the content store step.
- **Save v0 (step 9): not ready.** WD2 (the creator column's source and lifecycle) and WD3 (the row's form) are both
  columns save v0 freezes; both are text fixes to item 2 and item 4, due before the content store step, not
  before 6c.

No BLOCKER: nothing here stops 6c, and the three SHOULD-FIXes bind the content store step and step 9, both after it.

## Counts

Round 1: W1, W3, W4, W5, W7, W8, W10 fixed; W2, W6, W9, W11 deferred; none open or rejected.
New: 0 BLOCKER, 3 SHOULD-FIX (WD1, WD2, WD3), 2 NIT (WD4, WD5).
