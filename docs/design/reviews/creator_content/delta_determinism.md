# Delta round, Determinism and replay

Reader: the round-1 Determinism and replay reader. Read the fold's diff `00f73a9..7a2546f` only, and set each
round-1 status from `docs/plans/creator_content_note.md` at `7a2546f`, not from the author's claim. Citations the
fold added in this lens were checked at `7a2546f` and base `19688e1`: O40, O57, O63, O123 (`docs/design/decisions/`),
`converters.WireName` (it calls `checks.identity_key`, and its own `bad` list carries `"a:b"`), `sim_core.md` §5.1,
`tile_and_client.md` §1.3, `inference_placement.md` §4.2–§4.3, `ip_and_licensing.md` §6 item 5. The new known gap
(`.po` Plural-Forms) is outside this lens.

Totals: 7 fixed, 2 deferred, 1 fixed with a residual raised below as a new finding (D3). New: 0 BLOCKER,
1 SHOULD-FIX, 3 NIT.

## Round-1 statuses

| Id | Status | Evidence at `7a2546f` |
|---|---|---|
| D1 | fixed | CC7 "Replay": "Retrieval results are not simulation input: they go to the response cache and the rerun manifest, never the world log (D1, A9; §6.2, O57)". Context moved to identity ("in the world's `Identity`, stated once"), so there is one copy. Wording of the manifest's part is loose (N3). |
| D2 | fixed | CC7 "Replay": "the record carries the resolved spec inline, never a catalogue reference (D2) ... Parent spec ids need a record bump." CC9: "a placed object is pinned by `SpecId`; an update is a new spec". The amendment to §6.2's derived list is the record bump's owner's work (Phase 6's design), which is the right place. |
| D3 | fixed, residual open as N1 | CC3: "It is not world state: never in the tick digest, never read by `judge`". Option (a) is chosen and the digest sentence is there. But CC7's context still lists "allowed categories", and the category it would be checked against now lives only in CC3's record (N1). |
| D4 | fixed | CC2 "Form": "`{namespace, name}`, never `namespace:name`, which `identity_key` (O40, Maxim's stream seeds) and `WireName` (O63) refuse". Both citations hold: O40 allows `"npc_key:stream"` as an agent id; `WireName` is built on `identity_key` and cites O63. |
| D5 | fixed | CC2 "Per-world indices": "assigned in sorted id order; a registration during play is a logged record; the name-to-digest dictionary sits in the log header's world part and save v0's header". Two loose ends below (N2). |
| D6 | fixed | CC9: "A grant is checked once at the host's gate and its digest joins the world's identity, never rechecked live in replay (A12, D6)", and the takedown is linked as `ip_and_licensing.md` §7's open question. |
| D7 | fixed | CC7 "Context": "Adding an identity entry is a header version bump with a rule for old logs (O123; W7, D7). Context that changes in play is world state or a logged record." |
| D8 | deferred | To step 5b's design (CC5's trigger). Reason: the outfit-change record kind and the SEM-only attributes' rerun path are mechanism the note rightly leaves there; CC1 already puts any value a law reads into the physical spec ("where a law reads it, insulation or coverage"). The 5b design must say how a mid-session garment change is logged. See also N4. |
| D9 | deferred | To the mechanism-catalogue design (CC6's trigger, slice 2's verdict). The order is fixed in the note ("firing order is sorted by id"), and the Radiant sentence that needed the run seed is gone. Left for that design: mechanism state as a `sim_core.md` §9 digest member. Coupling "only through declared fields" makes that likely but does not say it. |
| D10 | fixed | CC2: "`welcome` carries the map". CC1's limits are client and import checks; nothing in the note makes a decoration bound a stage-2 verdict ("Nothing a law or a receptor reads is a creator-declared label"). |

## New findings in the fold's text

### N1. SHOULD-FIX: "allowed categories" can no longer be checked deterministically

**Where.** `creator_content_note.md`::CC7 "Context" ("era, faction, style tags, a material palette, allowed
categories") and "Checked" ("`judge` gains deterministic refusals over that document only, never over CC3's tags"),
against CC3 (the category lives in CC3's record, which is "never read by `judge`").

**Failure scenario.** Phase 6's design implements the zone's allowed-categories refusal. The zone's list is in the
context document, but the imagined spec's category is not a spec key (CC3 keeps it out of the spec reader) and not
in the record (CC7 carries only the resolved spec). The only place it exists is CC3's retaggable record. The
implementer reads it there, and round 1's D3 returns: a retag flips the verdict on replay and the run diverges at
that tick's digest. Or the implementer drops the check and the note's listed capability is silently not delivered.
The fold's "never over CC3's tags" covers tags but says nothing about the category, which CC3 lists separately.

**Fix (unverified).** One of: (a) drop "allowed categories" from CC7's context, leaving refusals over what the spec
itself carries (materials against the palette, size); or (b) state that the category a verdict reads is copied into
the logged `imagine` record at stage 1 (a record bump, same as parent ids), so the verdict reads the recorded value
and CC3's record stays out of the world. Either is one sentence in CC7.

### N2. NIT: "sorted id order" and "a registration during play" conflict, and the pair has no stated order

**Where.** `creator_content_note.md`::CC2 "Per-world indices" and "Form".

**Failure scenario.** (a) A name registered mid-session sorts between two existing names. Sorted assignment would
renumber live indices already in cell fields or records; append assignment breaks "sorted". A save written after the
registration then rebuilds its dictionary in sorted order on load and assigns other indices than the live run did, so
the loaded world's raw-byte digest members differ from the continued session's. (b) `{namespace, name}` with
first-party names "bare, as the implicit first-party namespace" has no stated sort key: whether the implicit
namespace sorts as the empty string or as a named one decides every index. (c) The dictionary in "the log header's
world part" is a header bump (as CC7 says for context), and the header's `ENTRY.name` is a single `WireName`, so a
pair does not fit it as is.

**Fix (unverified).** For the content-store step: indices are sorted at world build and appended in log order after;
the save stores the map, not just the names; the pair sorts by (namespace bytes, name bytes) with the implicit
namespace defined; the header addition cites O123's bump-and-migration rule.

### N3. NIT: retrieval results do not go to the rerun manifest

**Where.** `creator_content_note.md`::CC7 "Replay" ("they go to the response cache and the rerun manifest").

**Failure scenario.** `inference_placement.md` §4.3's manifest holds digests (functions, placement, each segment
cache), not results. A designer reading the sentence puts candidate lists in the manifest, which is then neither
bounded nor redacted like the cache. What a rerun needs in the manifest is the catalogue index's digest, recorded and
reported, so a rerun against a changed index is visible.

**Fix (unverified).** "Retrieval responses go to the response cache; the catalogue index's digest goes to the rerun
manifest (§4.3)."

### N4. NIT: the per-placement binding is "saved world state" but not said to be logged

**Where.** `creator_content_note.md`::CC1 "The per-placement binding ... is declared, saved world state with an
owner section, never perceived (A4)."

**Failure scenario.** A player rebinds an outfit during a session. The save holds the new binding; the intent log
holds no record of the change. Replaying the log to that point and loading the save disagree on the binding. No world
bit differs today (decoration is never perceived and no law reads it), so the tick digest passes, but a bug-report
replay draws the wrong decoration, and if the binding is a digest member (as "world state" suggests under `sim_core.md`
§9) the digest fails.

**Fix (unverified).** Add "changed only by a logged record", or say it is client-session state outside the digest.
Trigger: the decoration-pass design, beside D8's step 5b item.

## One line each

- N1 SHOULD-FIX CC7×CC3: "allowed categories" has no deterministic source once CC3's record is never read by `judge`.
- N2 NIT CC2: sorted assignment versus mid-session registration, the pair's sort key, and the header bump are unstated.
- N3 NIT CC7: the rerun manifest holds the index digest, not retrieval results.
- N4 NIT CC1: the binding is saved world state with no stated log path.
