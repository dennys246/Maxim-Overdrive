# Round 1, Determinism and replay

Reader: one independent reader, lens Determinism and replay (`docs/code_review.md`). Read at `e6a0dbc` against
base `19688e1`: `docs/plans/creator_content_note.md` and the two `docs/roadmap.md` edits. Context read at that
commit: `boundaries.md` §6.1–§6.3, `sim_core.md` §9, `ip_and_licensing.md` §4, §6, §7, `inference_placement.md`
§4.2–§4.3, decisions O57, O123, O152, O153, and `src/simcore/core/inputs.py`, `intents.py`, `imagination.py`,
`checks.py`, `scene.py`, `tick_digest.py`, `src/simcore/host/intent_log.py`, `replay.py`.

Totals: 0 BLOCKER, 6 SHOULD-FIX, 4 NIT. Every status is `open`.

## Are the note's determinism claims accurate?

- CC5, "the user's coarseness is client level of detail only; it never moves a site, exposure or reach": accurate,
  and it is D20 restated correctly.
- CC3, "retagging never changes identity": true of `SpecId` (`ip_and_licensing.md` §6 item 1). It is not shown to be
  true of the tick digest, and CC7 makes a verdict read a sidecar field (D3).
- CC7, "the context joins the world's identity (`simcore.core.inputs`)": the right direction. What it costs is not
  stated (D7).
- CC7, "Only the chosen spec, with the context and retrieval results it was chosen from, enters the log (O57's rule
  that replay never re-runs the generator)": O57 is cited for more than it says. O57 needs only the typed spec in the
  record. The added clause puts generator inputs into the world log, and §6.2 keeps them out (D1).
- §3, "CC2 and CC3 are the only items to settle before a freeze": the intent log is already a frozen, versioned format
  (log v0, O123, merged in 6c). CC7 changes its record and header, which is a format bump with a migration (D1, D2,
  D7). That is allowed: O57 says a Phase 6 design that changes the payload amends §6.2. But the note should say it.

## Findings

### D1. SHOULD-FIX: retrieval results and context in the world log are the wrong place

**Where.** `creator_content_note.md` CC7, "Retrieve first", last sentence.

**Failure scenario.** Phase 6's design takes the sentence as written and adds `context` and `retrieval` to the
`imagine` record. Four things go wrong:
1. `intent_record.fields` is a registered contract (`boundaries.md` §6.2) and `read_record` holds a record to
   `_FIELDS` and `_PARAMS["imagine"] = (name, origin_m, primitives)` with `known_keys`. So the change is a record
   `schema_version` bump (`RECORD_VERSION` 0 refuses anything else), new golden fixtures and a migration. It is not
   free.
2. Stage 2 then has two copies of the context: the record's and the world's identity's. If the judge reads the
   record's copy, a hand-made or edited log record carries whatever context passes the judge, and replay reproduces
   that bit for bit. If the judge reads the identity's copy, the record's copy is dead weight that can disagree with
   it, and nothing says which one wins.
3. Retrieval results are generator inputs, like prompts. §6.2 keeps those out of the world log ("prompts, raw LLM text
   and tool-call text stay out"), and their home for a tier-2 rerun is the response cache and the rerun manifest
   (`inference_placement.md` §4.2–§4.3). Bug reports leave the response cache out by default because it holds players'
   conversations. Bug reports carry the log (`INTENT_LOG` is `held_by_others=True`), so retrieval results logged there
   bypass that exclusion.
4. A retrieval result list (candidate specs, scores, embedding floats) is bounded by nothing in the note, and the log's
   line budget (`MAX_LINE_BYTES` 1 MiB) is sized for one spec.

**Tier 2 is also unserved.** A rerun re-runs agents (`boundaries.md` §6.3's tier table), so an agent that imagines
reaches the host's retrieval again. Retrieval over an index whose contents or tie order changed gives another
candidate, and the rerun diverges. The rerun manifest needs the catalogue index's digest, and the cache needs the
retrieval responses, as it holds LLM responses.

**Fix (unverified).** Reword: "Only the chosen spec enters the world log, as O57 says. The context it was judged
against is world identity (D7). Retrieval results, embeddings and prompts go to the generation audit and the response
cache, and the catalogue index's digest goes to the rerun manifest (`inference_placement.md` §4.3), so neither replay
nor rerun re-runs retrieval."

### D2. SHOULD-FIX: a retrieved variant makes provenance an input, which §6.2 says it never is

**Where.** CC7, "offers a variant of an existing asset ... the way USD's variant sets work".

**Failure scenario.** (a) A variant derived from catalogue spec P gets provenance with parent `[P]`
(`ip_and_licensing.md` §6 item 2, "parent spec ids (empty in v0)"). §6.2 lists provenance as "derived, never input"
within a segment: replay recomputes it from the scene and the records. Only the host's retrieval knows P, though, so
it can't be derived. Either the record carries the parent ids (a record bump, and an amendment to §6.2's derived list
and §6 item 2), or replay recomputes provenance with an empty parent list and the provenance rows in the tick digest
(§6 item 4) differ from the live run's at the variant's tick.
(b) If the design follows USD literally, the record names a base asset and a variant selection rather than the
resolved spec. Replay then has to read the catalogue, which is in no header, and a creator's later update to the base
asset changes the replayed object.

**Fix (unverified).** In CC7, say that the record always carries the resolved spec inline and never a catalogue
reference. A parent spec id the generator chose is an input carried in the record, by a record version bump that amends
§6.2's derived list, with `ip_and_licensing.md` §6 as its owner. The same rule answers "a creator updates an asset":
content is pinned by `SpecId`, never by catalogue name.

### D3. SHOULD-FIX: the judge would read a sidecar field that sits outside identity and can be retagged

**Where.** CC3, "It is not hashed into `SpecId`, so retagging never changes identity", together with CC7: zones carry
"allowed categories", and "Stage 2 (`imagination.judge`) gains deterministic refusals".

**Failure scenario.** A zone allows category `furniture`. A spec tagged `furniture` is imagined there and accepted.
The creator later retags it `fixture` in the catalogue. CC3 makes retagging free precisely so that it changes nothing.
On replay, if the judge reads the category from the catalogue, the verdict flips to refused, so the region is never
painted, every later heat and damage state differs, and the replay fails at that tick's digest. That is the flip CC7
itself warns against, through a door CC3 opens.

**Second gap.** The note doesn't say whether the sidecar is world state. `ip_and_licensing.md` §6 item 4 puts the
placed-spec store in the tick digest (`sim_core.md` §9 owns the members). If the sidecar is kept on the store row, a
retag during a session changes the digest with no logged record. If it isn't kept there, it isn't world state at all,
and no verdict may read it.

**Fix (unverified).** Pick one rule and state it in CC3. Either (a) the sidecar is host catalogue data, never world
state and never read at stage 2, and CC7's judge checks only fields of the spec itself (its materials); or (b) the
sidecar fields a verdict reads (category) are copied into the logged record at stage 1, so the verdict reads the
recorded value, a retag later changes nothing in the world, and the Trust lens asks who may set that value. Either way,
add one sentence: the sidecar is not a tick digest member.

### D4. SHOULD-FIX: `namespace:name` is refused by the identity-key rule, which exists for determinism

**Where.** CC2, "a `namespace:name` id ... archetypes, items, recipes, object kinds".

**Failure scenario.** Archetypes and items are identity keys today: `scene.py` `SPAWN` reads `archetype` and
`holding` with `Identity()`. `checks.identity_key` refuses `:`, and every `WireName` is built on it: header entry
names, content entry names, table and channel names. I ran
`identity_key('ns:steel_door', 'x')`, and it raised `Refused ... no ':'`. The rule is a determinism rule. Maxim's
`make_agent_rng` seeds `sha256(f"{base_seed}:{agent_id}")`, and until its stream argument lands the agent id is
`"npc_key:stream"` (`npcs_and_sem.md` §3.4, O40), so a `:` makes two distinct streams share one seed. If CC2 is adopted
as written, either the rule is relaxed and stream seeds can collide, or every namespaced id is refused at the gate.

**Fix (verified that the collision exists; the alternative is unverified).** Choose a separator that isn't `:` (for
example `namespace/name` or `namespace.name`, checked against `WireName`'s printable-ASCII rule), or make relaxing the
rule depend on Maxim's stream argument landing and cite O40. Prior art's `:` is Minecraft's convention and buys nothing
here.

### D5. SHOULD-FIX: the per-world index map needs a deterministic assignment rule, and it belongs in the log's identity

**Where.** CC2, "the save's header carrying the name dictionary, so a per-world index never outlives its world", and
`ip_and_licensing.md` §6 item 5, which it extends.

**Failure scenario.** Material indices land in the `material` cell field, which the tick digest hashes as raw bytes
(`sim_core.md` §9 member 1). Suppose a host assigns per-world indices in the order its packs were installed or
enumerated from disk. Then two hosts given the same documents build bit-different grids. The physics is identical, but
the digests differ, and replay reports a first difference that is only a numbering. Or, if the map is built once and
held, a mid-session purchase that registers a new material takes the next index in arrival order, which nothing
records. CC2 names only the save header. The intent log is the replay format, and it rebuilds from documents
(`replay.py`), so the map, or the rule that derives it, has to be fixed by the world part of the log's header too.

**Creator updates.** A dictionary of names to indices alone doesn't pin content. `creator/steel_door` at version 3 and
at version 4 are one name. The dictionary has to map each name to a content digest (`SpecId` for specs, the document
digest for data), so an update is a new digest and an old log keeps replaying the old one.

**Fix (unverified).** In CC2, say three things. Indices are assigned by a function of the world's identity alone
(sorted namespaced id). A registration during a session is a logged record, applied in key order. And the dictionary
maps names to digests and enters the world part of the log header as one content entry (one digest), so it doesn't take
one of the `content` list's 64 entries per pack.

### D6. SHOULD-FIX: signed licence grants and takedowns against a replay are not addressed

**Where.** CC8, "content-addressed, creator-signed, with a store-signed licence grant", and §3, which lists what the
note doesn't change but not the open conflict in `ip_and_licensing.md` §7 ("Takedowns and replays").

**Failure scenario.** (a) The server "refuses a licensed spec without a valid grant" (§4). If stage 2, or the replay's
document build, checks a grant's revocation or expiry, it reads a live service or the wall clock, and replay must call
nothing live (§6.2). A replay a week later refuses the spec that was accepted live, and the run diverges. (b) The note
logs licensed specs inline in `imagine` records (CC7) and in logs that bug reports carry. A takedown that strips them
from a log breaks replay at that tick. A takedown that removes a licensed pack document makes the world unbuildable, so
replay refuses with `content_mismatch`. That is loud, which is correct, but it is a replay lost, and §7 names it as a
legal question still open.

**Fix (unverified).** In CC8, add: a grant is checked once, at the host's gate before anything is logged, and its
result (the grant's digest) joins the world's identity. Stage 2 and replay never re-check it against a live service or
a clock. And in §3, link `ip_and_licensing.md` §7's takedown question as unchanged and still open, noting that CC7 and
CC8 make it concrete: inline licensed specs in logs that others hold.

### D7. NIT: "the context joins the world's identity" is a header bump, and static and mutable context differ

**Where.** CC7, "Checked, not only prompted".

**Failure scenario.** Header v0's `content` is a `ListOf(Nested(ENTRY), 64)`, so the schema has room for a zone
context entry. But `WorldDocuments` is a closed dataclass, and O123 rules that later entries "arrive later by a version
bump and a migration that reads an absent entry as none in this world". Without that migration, every v0 log is
refused with `content_mismatch` by a build that has added the entry. Separately, the note calls context "typed world
data" read through a gate, which is static input. Zones in this setting will change faction during play. A faction
change is then world state (a declared writer, a tick digest member) or a logged control record. It is not a document.
If it is modelled as a document reloaded during play, the judge reads a value the log can't explain.

**Fix (unverified).** One sentence: context is a static input in the header's world part by a header bump and a
migration (O123), and any change during play is a logged record that writes a declared field. The trigger is Phase 6's
design.

### D8. NIT: perceivable attributes (CC1 layer 2) and purchased outfits need a stated log path

**Where.** CC1's table, "body-instance or object data through a loader"; CC5's garments.

**Failure scenario.** An insulation or coverage value an engine law reads is physics input: if it is loaded from a
pack but not in identity, replay on a host with another pack version diverges silently in heat. A colour class is a SEM
input: it changes no world bit but changes a tier-2 rerun. A player changing outfit mid-session is an input with no
record kind (§6.1's table has none), so a rerun cannot reproduce what NPCs saw. §6.3 already says bodies ride `join`
records; mid-session changes need their own kind.

**Fix (unverified).** CC1: "attributes a law reads join world identity or ride the body's `join` record; SEM-only
attributes are covered by the SEM slots and the rerun manifest; a change during play is a logged record kind."
Deferred-able to step 5b's design.

### D9. NIT: composed mechanisms add digest members, and Radiant-style filling needs the run seed

**Where.** CC6.

**Failure scenario.** A latch, charge store or trigger volume has state. That state must be a tick digest member,
which means a `sim_core.md` §9 scheme change, or a replay passes a tick whose latch differs. "Like Skyrim's Radiant
aliases filled from typed conditions": Radiant picks among matching candidates at random. Here randomness has to come
from the world's one seeded generator (CLAUDE.md, Determinism), and the run seed isn't in header v0 (O123 defers it).
Two creators' mechanisms that fire in one tick also need an order: the data file's list order is in identity, so it is
deterministic, but it should be stated, sorted by id, as §6.2 does for named collections.

**Fix (unverified).** Defer to the mechanism-catalogue design (CC6's trigger) with these three as its determinism
checklist.

### D10. NIT: the wire indices and decoration bound, as they touch replay

**Where.** CC2, "The wire keeps compact indices, since server and client ship from one commit"; CC1/CC4, the
decoration bound.

**Failure scenario.** Per-world indices for third-party content are not known from the commit, so the client must
receive the map, in `welcome` like the recipe map. The stated reason is false for creator content (Wire's call). And
`welcome`'s digest table (CC4) isn't in the intent log, so a visual replay of a session (a bug-report video) can't pin
which decoration bytes were drawn. If the decoration bound in CC1 were ever enforced at stage 2 rather than in the
client's render pass, mesh bytes would decide a verdict and would have to join identity.

**Fix (unverified).** CC2: "the wire carries the per-world map in `welcome`". CC1: "the bound is client-side and never
a stage-2 verdict". Recording `welcome`'s table beside a log is a Phase 9 or bug-report item, not now.

## One line each

- D1 SHOULD-FIX CC7: logging "context and retrieval results" puts generator inputs in the world log, bumps the record,
  makes two copies of context and serves tier 2 badly; the log holds the spec only.
- D2 SHOULD-FIX CC7: a retrieved variant's parent id is an input that §6.2 calls derived; the record carries the
  resolved spec and parent ids, pinned by `SpecId`.
- D3 SHOULD-FIX CC3×CC7: the judge reading "allowed categories" from a retaggable sidecar flips verdicts on replay;
  the sidecar's tick digest status is unstated.
- D4 SHOULD-FIX CC2: `namespace:name` is refused by `identity_key` (ran it), whose `:` ban protects Maxim RNG stream
  seeds.
- D5 SHOULD-FIX CC2: the index assignment order and the name-to-digest pinning are unstated, and the dictionary is
  needed in the log header, not only the save.
- D6 SHOULD-FIX CC8/§3: a live check of grants breaks replay, takedowns versus inline licensed specs are not linked
  to `ip_and_licensing.md` §7.
- D7 NIT CC7: joining identity is a header bump plus migration (O123), and context that changes mid-session is state
  or a control record.
- D8 NIT CC1/CC5: physical attributes need identity, SEM ones the rerun manifest, an outfit change a record kind.
- D9 NIT CC6: mechanism state is a digest member, alias filling needs the run seed that header v0 lacks, and the order
  is sorted by id.
- D10 NIT CC2/CC4: the per-world map must go over `welcome`, and the decoration bound must never be a stage-2 verdict.
