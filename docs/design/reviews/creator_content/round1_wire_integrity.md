# Round 1: Wire integrity

Reader: Wire integrity lens, independent. Diff: `19688e1..e6a0dbc` (`docs/plans/creator_content_note.md` new, two
pointer edits in `docs/roadmap.md`, this directory's README). Read at `e6a0dbc`; peer branch `phase1/remote-client` read
through `git show`. Nothing was changed outside this file.

## What was checked

- `client_rendering.md` §4.1 (extension and bump rule, `welcome`'s contents, tables), O64
  (`decisions/boundaries.md`), `protocol/replies.py::welcome`, `protocol/catalogue.py`,
  `client/addons/engine/net/net_session.gd::_on_welcome`, the wire fixtures (`client/tests/fixtures/wire/`).
- `boundaries.md` §6.2 and §6.3, `host/intent_log.py` (`HEADER`, `ENTRY`, `WORLD_KEYS`, `MAX_LINE_BYTES`),
  `core/intents.py` (`_PARAMS`, `read_record`), `core/inputs.py` (`Identity`, `WorldDocuments`), the v0 replay golden
  `tests/fixtures/replay/v0/alley.log`.
- `ip_and_licensing.md` §6 items 1–6, `subcell_solids.md` §11.2, `imagination.SPEC_KEYS`, `docs/plans/checklists.md`
  "Step 9, save v0" and "Content identity".
- `core/checks.py::identity_key`, `core/converters.py::WireName`, `core/schema.py` (the identity-key converter's
  users).
- `scripts/lint_contracts.py::check_contracts` run over every tracked `docs/**/*.md` at `e6a0dbc`: `[]` (no
  registered contract restated by code span). Prose restatement is B36's, below.
- Phase 9 (O155) on `phase1/remote-client`: `docs/roadmap.md`, `client_rendering.md` §7.5.

## Contract table

The note changes no code, so every row is "proposed"; the effect column is what the proposal would do to each
consumer once built.

| Contract (owner) | Producers (before → after) | Consumers (before → after) | Effect on each consumer |
|---|---|---|---|
| Archetype, item, body and stream keys: `identity_key`, no `:` (`checks.py`; npcs_and_sem §3.4, O40) | loaders via `schema` identity-key converter → CC2 would make them `namespace:name` | Maxim's per-agent stream seed (`f"{npc_key}:{stream}"`), every loader | **Every namespaced key refused** `bad_identity_key`; relaxing the rule reopens O40's seed ambiguity (W1) |
| Wire and log names: `WireName` (O63) | frame headers, log header `ENTRY.name`, law names → CC2/CC8 add creator files and vocabularies | `FrameDecoder` (`name_with_colon.bin`), `Header.read` | A `ns:file` logical name is refused in the log header (W1) |
| Material names in specs and `imagine` params (`ip_and_licensing.md` §6 item 5; `imagination._materials`) | scenes, `imagine` → CC2 "first-party in one reserved namespace" | `judge`, `SpecId` (material is a hashed key), log v0 records | If first-party names change, `alley.log`'s `imagine` (`"material":"wood"`) no longer replays and every `SpecId` changes (W2) |
| Save v0 name lists (checklists "Step 9", "Names, not positions") | step 9 → CC2 restates it as new | save loader | No change beyond the namespace; the note restates an owned item (W2) |
| Spec format v1 (`subcell_solids.md` §11.2) and `SpecId` (`ip_and_licensing.md` §6 item 1) | `imagination.parse` → CC3 adds a sidecar | `SpecId`, the store (§6 item 4), the content-identity tests | Item 1 hashes "every key the spec reader accepts", and checklists test that; an unhashed sidecar contradicts both (W3) |
| `imagine` record params (`boundaries.md` §6.2, `intent_record.fields`; `intents._PARAMS`: `name origin_m primitives`) | host recorder → CC3 description, CC7 context and retrieval results | `read_record` (`known_keys`, refuses extra), replay, `MAX_LINE_BYTES` | Any new param is refused by log v0's reader; needs a record `schema_version` bump; LLM text enters the log (W4, W7) |
| Log header world part (`boundaries.md` §6.3; `inputs.Identity`, `WORLD_KEYS`) | `Simulation.identity` → CC7 adds zone context | `Header.read`, `Identity.differences`, replay goldens | Schema unchanged (a new `content` entry), but every existing log names a different world: refused as a content mismatch (W7) |
| `welcome` (`client_rendering.md` §4.1, `server.messages`) | `replies.welcome` → CC4 adds a decoration map and a fetch slot | `NetSession._on_welcome` (reads three keys, ignores others), `server/welcome.json` golden | No stated extension rule for `welcome` keys; the golden regenerates (W5, W6) |
| Frame tables (`client_rendering.md` §4.1: integer key column, no strings) | encoder → CC4 "optional table" of digests | `FrameDecoder` | A `sha256/c14n-1:` digest is a string; a table can't carry it (W5) |
| Catalogue hash (O64) | `catalogue_hash` | `_on_welcome` refuses any catalogue but the build's | An optional channel is not ignorable across builds in practice (W8) |
| Digest form (`boundaries.md` §6.3, `core/digest.py`, `sha256/c14n-1:`) | `digest` over typed values → CC4/CC8 content-address glTF and PNG bytes | every digest reader | c14n-1 is defined over parsed values, not bytes; bytes need a new scheme prefix (W10) |
| Perceivable attributes (CC1) → SEM rows (`sem_stimuli.md`; header SEM slots) | none → body or object data | SEM bridge, header `sem` slots | New rows bump `STIMULUS_SCHEMA_VERSION`; reported, not refused, by log v0. No finding: owned where built |
| Armature, decoration pass (CC1, CC5) | none → client only | client, goldens | Client-only; new goldens per profile when built. No finding |

## Findings

### W1. BLOCKER: CC2's `namespace:name` is refused by two frozen name rules

- **Where:** `creator_content_note.md` §2 CC2 (and Q6); against `core/checks.py::identity_key`,
  `core/converters.py::WireName`, `core/schema.py` (identity-key converter: "a body's, an archetype's, an item's").
- **Defect:** CC2 proposes `namespace:name` ids for archetypes, items, recipes, object kinds, appearance vocabularies
  and materials. Archetype and item keys are identity keys, which refuse `:` on purpose: Maxim seeds a stream from
  `f"{base_seed}:{agent_id}"` and the agent id is the composite `f"{npc_key}:{stream}"` until Maxim's stream argument
  lands (O40, OD-A7), so a colon in a key makes `("a:b", "c")` and `("a", "b:c")` one stream. `WireName`, which names
  wire grids, tables, channels and the log header's content entries (`intent_log.ENTRY`), is an identity key too, and
  the wire fixture `name_with_colon.bin` holds the client to it.
- **Failure scenario:** step 9 freezes save v0 with `overdrive:street_cop` archetype names as CC2's trigger asks; the
  first archetype loaded through the identity-key converter is refused `bad_identity_key`, or someone relaxes
  `identity_key` to admit it and two NPCs' RNG streams silently collide. A creator pack's data file named
  `acme:doors` is refused in the log header.
- **Fix (unverified):** name the conflict in CC2 and pick a separator the rules admit (`.`, `/`, or a structured
  `{namespace, name}` pair in persisted forms), or route the change through npcs_and_sem §3.4's owner and O40 with
  Maxim's stream argument as the precondition. Either way the note should cite `identity_key` and O63.
- **Status:** open.

### W2. SHOULD-FIX: CC2 skips the frozen intent log and restates step 9's own item

- **Where:** CC2 ("every content vocabulary a save or log persists ... the save's header carrying the name
  dictionary"; "Trigger: before save v0 freezes"); §3 ("CC2 and CC3 are the only items to settle before a freeze").
- **Defect (a):** the intent log v0 froze at 6c, and its `imagine` records carry material names by value
  (`tests/fixtures/replay/v0/alley.log`: `"material":"wood"`). Material names are also hashed into `SpecId`. "First-party
  content in one reserved namespace" doesn't say whether first-party names stay bare. If they change, the v0 replay
  golden no longer replays (`judge` refuses an unknown material) and every `SpecId` moves; the note names no log
  migration or version bump. The deadline is therefore not only save v0: the log is a persisted vocabulary consumer
  that is already frozen.
- **Defect (b):** "the save's header carrying the name dictionary" is already step 9's item ("Names, not positions:
  every index column (`archetype`, `held_item`, `material`) carries a name list in the header, and loading remaps by
  name", `checklists.md`). The note presents it as a proposal without citing it, a second statement of an owned item
  (one owner per contract, B36).
- **Failure scenario:** the planning session schedules CC2 as a save-only change; the build renames first-party
  materials, `alley.log` fails, and the fix is a golden regeneration that §6.3 allows only "on a recorded content
  change" nobody planned.
- **Fix (unverified):** state that bare first-party names stay valid (the reserved namespace is implicit, never
  spelled), so log v0 and `SpecId`s are untouched; cite step 9's item and limit CC2 to what it adds (the namespace).
- **Status:** open.

### W3. SHOULD-FIX: CC3's unhashed sidecar contradicts `SpecId`'s rule and its test, and names the wrong owner

- **Where:** CC3 ("It is not hashed into `SpecId`"; "Owner: spec v1 (6.0b, `fire_solid.md` §5.2)").
- **Defect:** `ip_and_licensing.md` §6 item 1 defines `SpecId`'s content as "every key the spec reader accepts, parts
  included, except the spec's and each part's `name`"; item 3 makes a change to the hashed keys a spec format bump;
  the content-identity checklist writes the test "the hashed key set at every level ... is derived from the readers'
  accepted keys, so a key added to a part schema alone fails a test". A sidecar the spec reader accepts is hashed by
  that rule, so "not hashed" requires amending item 1 (a reviewed contract) and inverting a planned test. The spec
  format's owner is `subcell_solids.md` §11.2 (linked as such from §6), which already defines v1 as
  `{version: 1, name, parts}`, "settled in S0, before 6.0b ships a different v1"; `fire_solid.md` §5.2 owns only the
  fuel part. So "at spec v1" amends a settled format, or the sidecar is v2.
- **Failure scenario:** 6.0b adds `description`/`category`/`tags` to the v1 reader; the checklist's derived-key test
  hashes them, so retagging changes identity (the opposite of CC3's goal); or the test is edited to exclude them and
  item 1 silently no longer says what is hashed.
- **Fix (unverified):** name `ip_and_licensing.md` §6 items 1 and 3 and `subcell_solids.md` §11.2 as the owners to
  amend, and either keep the sidecar outside the spec document (a separate record keyed by `SpecId`) or state the
  exclusion in item 1 the way `name` is excluded.
- **Status:** open.

### W4. SHOULD-FIX: CC3 doesn't say whether the sidecar enters the log, and both answers break a contract

- **Where:** CC3 ("a description (keeping the generator's `intent` sentence)").
- **Defect:** the store is derived within a segment from the scene and the records (`ip_and_licensing.md` §6 item 4;
  `boundaries.md` §6.2 "Derived, never input"). If the sidecar is world state (CC7's retrieval searches placed
  objects by it), it must come from the records, so the `imagine` record carries it: log v0's reader
  (`intents.read_record`, `known_keys` with `_PARAMS["imagine"] = (name, origin_m, primitives)`) refuses the extra
  key, so it is a record `schema_version` bump; and the generator's `intent` sentence is LLM-derived text, which
  §6.2 allows into the log in one place only (`speak`, redacted in bug reports). If it isn't logged, replay can't
  rebuild it and a save would hold state no log explains.
- **Failure scenario:** the generator's sentence lands in `imagine` params; bug reports carry unredacted model text
  the §6.2 rule says never enters, and every v0 log reader refuses the new records.
- **Fix (unverified):** state which: host-side metadata outside the world (never read by `judge` or SEM, never
  checkpointed), or a logged field with a record version bump and a redaction rule added to §6.2 by its owner.
- **Status:** open.

### W5. SHOULD-FIX: CC4's "optional table sent in `welcome`" mixes two carriers, and neither fits the claim

- **Where:** CC4 ("an optional table, a compact id to a content digest, sent in `welcome` like the recipe map. Under
  §4.1's rule that is a registry bump").
- **Defect:** §4.1's bump rule is about a cell frame's `tables` (and channels and grids): "Tables have typed
  columns: column-major, a per-column offset, an integer key column, no strings." A content digest
  (`sha256/c14n-1:<hex>`) is a string, so it can't be a table column. The recipe map is a `welcome` JSON field, not a
  table, and §4.1 states no extension rule for `welcome`'s keys: the client today reads `session`, `role` and
  `catalogue_hash` and ignores the rest (`net_session.gd::_on_welcome`), but nothing contracts that, and §7.5 says
  "Anything unknown is refused loudly". So "registry bump, not protocol bump" is not established for either carrier.
- **Failure scenario:** the build puts the map in `welcome`; a later client hardens `_on_welcome` to refuse unknown
  keys per §7.5, and an older server's `welcome` without the map, or a newer one with it, is refused; or the build
  makes it a table and must invent a string column, a new dtype, which §4.1 says bumps the protocol.
- **Fix (unverified):** say the carrier is `welcome` JSON, and ask §4.1's owner to state `welcome`'s extension rule
  (optional keys ignored, required keys bump the protocol); drop "table".
- **Status:** open.

### W6. SHOULD-FIX: "reserve a versioned, optional fetch slot" reserves nothing

- **Where:** CC4 ("A versioned, optional fetch slot is reserved and not filled"), Q4.
- **Defect:** readers ignore an unknown optional field and refuse an unknown required one (§4.1). An optional slot
  added later costs the same registry bump as one "reserved" now, so the reservation buys nothing, while it fixes a
  name and shape before Q4 decides what a fetch is. If a guest can't draw the world without the bytes, the slot is
  required in meaning, and adding it is a protocol bump whether or not it was reserved. The repository's one
  reservation precedent, `kind: delta`, is coherent because it reserves a value in a closed vocabulary that readers
  refuse (`delta_kind.bin`), not an optional field. "Versioned" adds a version axis no reader checks. The frame
  header refuses unknown keys (`unknown_header_key.bin`), so if the slot ever lands in a frame header it is not
  ignorable at all.
- **Failure scenario:** planning records "fetch slot reserved" as done; Phase 9 then needs the fetch to be required
  for guests, and the reserved optional slot is a dead field next to the protocol bump it didn't avoid.
- **Fix (unverified):** drop the reservation and record the trigger (Q4's ruling) and the cost (an optional `welcome`
  key if a guest can render without it, a protocol bump if not), or reserve a name in a closed vocabulary that
  readers refuse until built, as `delta` is.
- **Status:** open.

### W7. SHOULD-FIX: CC7 puts context in two places, one of them the frozen record

- **Where:** CC7 ("the context joins the world's identity (`simcore.core.inputs`)" and "Only the chosen spec, with
  the context and retrieval results it was chosen from, enters the log").
- **Defect (a):** two copies of the context a verdict reads: one in `Identity` (header `content`), one per
  `imagine` record. A replay whose two copies differ has no stated authority; one owner per input. The record copy
  also changes log v0's frozen record (`_PARAMS["imagine"]`, refused as unknown by `read_record`) and grows
  each line against `MAX_LINE_BYTES` (2²⁰). Retrieval results are read by nothing in the `Simulation`, so §6.2 has
  them as derived or host metadata, not input.
- **Defect (b):** joining `Identity` leaves the header schema unchanged (a new `content` entry, within `ListOf(...,
  64)`), but `Identity.differences` then names every existing log a different world, so `alley.log` and every
  committed replay golden are refused as a content mismatch. §6.3 allows regeneration only on a recorded content
  change; the note names neither that nor an "absent context is empty" rule. `WorldDocuments` also gains a member.
- **Failure scenario:** Phase 6 builds both copies; a retagged zone file replays with header context A and records
  carrying context B, and the judge's verdict depends on which the replay reads.
- **Fix (unverified):** context enters through `Identity` alone (the judge reads it from the world); retrieval results
  go to host metadata or the rerun manifest (§6.3); name the golden re-record or the empty-context default as part of
  CC7's step.
- **Status:** open.

### W8. NIT: "adding one bumps only the registry version" holds for tables, not for channels across builds

- **Where:** §1 "What exists" bullet 4; CC4.
- **Defect:** no registry version exists on the wire today; the effective check is O64's catalogue hash, and
  `_on_welcome` refuses any catalogue but its own build's. An optional channel changes the catalogue, so an older
  client refuses the session at `welcome`. The bullet is §4.1's text, restated in prose (B36), and true for tables
  (outside the catalogue) only. It matters once Phase 9 joins clients and hosts of different builds.
- **Fix (unverified):** link §4.1 instead of restating it, and add "(O64: the catalogue hash binds a client to its
  build)".
- **Status:** open.

### W9. NIT: CC2's reason for compact wire indices is wrong under Phase 9

- **Where:** CC2 ("The wire keeps compact indices, since server and client ship from one commit").
- **Defect:** O155 (Phase 9, `phase1/remote-client`) makes a stranger's host and a guest's client separate installs.
  Compact indices are safe because `welcome` sends the per-session map (material table, archetype and item lists),
  not because of a shared commit.
- **Fix (unverified):** give that reason.
- **Status:** open.

### W10. NIT: content-addressing bytes and many packs touch two header contracts the note doesn't name

- **Where:** CC4 ("a content digest"), CC8 ("content-addressed"), CC2/CC7/CC8 (more data files per world).
- **Defect:** the one digest form, `sha256/c14n-1:`, is over a canonical serialisation of a loaded typed value
  (`boundaries.md` §6.3, `digest.py`); the other scheme in the tree, `sha256/raw-1`, is the tick digest's two-level
  scheme over state (`tick_digest.py`, sim_core §9), not a file-bytes digest. glTF and PNG bytes need a named scheme
  of their own, which readers refuse by name until it exists. And the log header names each data file in `content`, a `ListOf(Nested(ENTRY), 64)` with `WireName`
  names: a world with many creators' packs hits 64, and raising it is a log format change.
- **Fix (unverified):** list both under CC8's importer-gate design as contracts it must change.
- **Trigger if deferred:** CC8's importer-gate design.
- **Status:** open.

## Counts

BLOCKER 1 (W1), SHOULD-FIX 6 (W2–W7), NIT 3 (W8–W10). The roadmap edits are pointers and change no contract.
