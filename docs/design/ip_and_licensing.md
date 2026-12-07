# IP protection, content identity and a possible creator marketplace

Status: **section 6 is a reviewed contract** (`reviews/content_identity/`, 2026-12-07). The rest records a research
pass from 2026-11-17 and the owner's agreement with its direction; the IP gate is reviewed before its Phase 6 code.

## 1. Decisions in brief

1. **An IP gate in front of stage 2 (`imagination.judge`)** ships with the LLM caller that feeds it (Phase 6),
   not a marketplace.
2. **Content identity enters before the log, protocol and save freeze** (section 6): cheap now, a migration of
   every save later.
3. **The marketplace is a business decision, not an infrastructure task.** No marketplace code is written until
   players exist and the owner decides to run one. `docs/design/ip_marketplace.md` lists what it would cost.
4. **No DRM.** Creators are protected by where their content lives, by licences and by takedowns, not by encrypting
   content on the player's machine (section 4).

## 2. Why the gate is ours to build

- **The operator is liable for output** (*Getty v. Stability*, UK High Court, 4 Nov 2025). A game that turns LLM
  output into world objects is the operator.
- **Provider indemnities don't cover us:** Anthropic's excludes modified and combined outputs, and a placed spec is
  both.
- **Name blocking fails:** He et al. (ICLR 2025) reproduce Mario from "videogame, plumber".
- **Similar is not safe by default.** Copyright protects expression, not ideas: an energy sword is stock genre; a
  specific hilt, colour code and name are expression (*DC Comics v. Towle*, 9th Cir. 2015). A renamed near-copy is
  the classic infringement.

## 3. The gate

It runs on the spec, before `imagination.judge`, where all imagined content already passes. A rendered-output gate (logo and
character detection) is added only when the game generates images.

1. **A lexicon pass** over name and description, with normalised and fuzzy matching. Sources: Wikidata (CC0)
   fictional characters, franchises and objects with their aliases (P1080, P1441, P8345), plus a curated list of
   famous marks. A hit means "send to the judge", never "block": most marks are ordinary words.
2. **An LLM judge** over the whole spec (name, description, geometry, materials): "is this recognisably an existing
   protected work or brand?" It catches indirect anchoring that a lexicon misses.
3. **Rewrite from the idea, then judge again.** The rewrite starts from the abstract idea ("a plasma blade") and
   builds fresh. It never edits the original's distinctive elements away one by one.
4. **Every verdict goes in the intent log** (refused, rewritten, passed, with the reason), so a replay shows why.
   Judge calls are thought results like any other LLM call: logged, never re-run on replay.
5. **Ground generation in Maxim Prime's own catalogue.** NPC prompts that know the city's brands, corporations and
   gear reach for those first.

What is out of reach: full trademark clearance from USPTO or EUIPO data (too broad, too noisy), and any guarantee
of non-infringement. A lawyer reviews the pipeline before commercial release.

## 4. Protecting creators without DRM

The world server runs on the host player's machine (`docs/design/boundaries.md` §5.3: loopback bind, host
and guest tokens). So the "server-authoritative" guarantee protects the world from the client; it does not hide
anything from the player who owns the machine. Any licensed content the host's server simulates is on the host's
disk, and encryption only moves the key next to it. Second Life's CopyBot (2006) shows the end state.

There is a second, deeper reason. A spec is geometry plus materials, and the snapshot that every client must receive
to draw the world *is* that geometry, sampled at the rig's resolution. Anything a player can see, they can copy at
that resolution. That is the analogue hole, and no transport encryption closes it.

What does protect creators:

| Mechanism | What it protects | Cost |
|---|---|---|
| Content-addressed spec ids plus provenance | Attribution; proving who made what first; spotting re-uploads by hash and by similarity | Low, and it starts now (section 6) |
| **Signatures, not encryption** | A creator signs their spec; the store signs licence grants. The server refuses a licensed spec without a valid grant. A forged or stripped spec fails loudly. | Low to medium |
| Licences plus takedown | The legal remedy, which is what actually deters commercial copying | The marketplace's operational cost (section 5) |
| Store-hosted behaviour | If creators ever supply *code* (scripted behaviour), not just specs, it runs on a studio-run service and never reaches the player | High: a hosted service plus sandboxing untrusted code. Avoid unless it is the product. |

Encryption still has its ordinary job: TLS for every connection that leaves the machine, and encryption at rest for
whatever creator account data we hold. Payment and identity data should be held by a merchant of record or payouts
provider, not by us, which keeps us out of PCI scope.

## 5. What a marketplace would cost

Moved to `docs/design/ip_marketplace.md` §3, unchanged.

## 6. Content identity (the contract)

This section owns `SpecId` and the provenance record; the log is `boundaries.md` §6.2–§6.3's, the messages
`client_rendering.md` §4.1's, the spec format `subcell_solids.md` §11.2's. Tests: `checklists.md`, "Content identity".

1. **`SpecId`, by content alone.** A `sha256/c14n-1` digest (`simcore/core/digest.py`) of a spec's typed form after
   stage 1, migrated to the spec format's current version first, so `version` is hashed. Its content is every key
   the spec reader accepts except the spec's `name` and each part's own `name`: two objects that differ only in
   names share an id, so a re-upload is spotted by hash (section 4). Parts are hashed as authored: an imagined
   object's relative to its `origin_m` (placement, not content), a scene region's named primitives in world
   coordinates, so identical scene objects in two places have two ids. One id means the same authored content,
   not the same shape; similarity is section 4's check.
2. **Derived, never input.** No file, message or record carries a `SpecId` that a reader trusts: a stored id is
   recomputed on load and a mismatch refused. A spec format bump re-derives every id without a migration; ids
   from different spec versions are never compared (`generation_harness.md` §8).
3. **The spec store.** The world keeps `SpecId` → content (names left out) and gives each region the `SpecId` of
   the spec that named it, set once, when construction or `imagination.judge` names it: damage never changes it,
   and a destroyed region's entry stays. It is world state, saved, checkpointed and digested per tick as registry
   tables (`sim_core.md` §6), one entry per region at most. **Step 7 builds it,** for `welcome`'s region map.
4. **Provenance and licence: a separate record per placement, not part of the id.** Origin (`authored`,
   `imagined`, later `licensed`), creator actor (none for authored), tick (the record's `apply_tick`, or 0 at
   construction), parent spec ids (always empty in v0: no intent derives one spec from another), and a licence
   reference: `first-party/all-rights-reserved`, the one value, which the reader refuses any other. Two
   placements of one object are one `SpecId` and two records. In v0 every field follows from the scene or the
   `imagine` record, so the log carries none; a field that stops being derivable (a parent, another licence) joins
   its record, versioned, with its first producer. Step 7 builds it with the store. Actor ids are a world's own,
   so priority holds within one world (section 7).
5. **The log** carries neither in the `imagine` record. Its header holds no store or provenance digest: at
   construction the scene's digest covers both, and a restored segment starts from the restored state's digest,
   which covers them as digested tables. It names the spec format's version (`boundaries.md` §6.3).
6. **The spec reader refuses unknown keys** (built: `imagination.SPEC_KEYS`, `boundaries.md` §5.4). A key added
   to the accepted set joins the hashed content in the same change, with a spec format bump.
7. **Never a percept.** A `SpecId` and a provenance record are host metadata. No SEM row, entity field or sensor
   carries them: an NPC learns who made something only by perceiving the act (`boundaries.md` §4.4).
8. **Material ids are not a creator namespace.** `core.yaml`'s ids are permanent `uint8` values; third-party
   materials would get string ids mapped to per-world indices at load, recorded in the save.

## 7. Open questions

- **Takedowns and replays.** Replays are bit-identical and the log refuses changed content. Removing an object
  changes every later state through heat, damage and fire, and can flip later placements between accepted and
  refused. A placeholder that keeps the physics footprint keeps the geometry, and for a physical spec the geometry is
  the expression. Likely answer: a replay is a private record bound to the licence in force when it was recorded,
  not redistributable after revocation. This is a legal question first.
- **Who owns first-party IP** (Denny or RMDig LLC, `docs/roadmap.md` open questions) has to be settled before any
  third-party licensing.
- **Style licensing.** No game platform pays a source creator when their style seeds a generation; the live schemes
  are in music (LANDR, Suno with WMG, Udio with Kobalt). Novel, and it needs an attribution method first.
- **Priority across worlds** needs a persistent creator identity and a timestamp signed at publish (Phase 8).
- **Unverified facts from the research pass:** the Core platform's status, Minecraft's and Bethesda's official
  splits, the DSA small-enterprise exemption, the current 1099-K threshold, and the WIPO Global Brand Database's
  API. No merits ruling yet in *Disney v. Midjourney* or *NYT v. OpenAI*.

## 8. An IP marketplace

Selling IP to be embodied (characters as Maxim agents), not only objects: `docs/design/ip_marketplace.md`.
