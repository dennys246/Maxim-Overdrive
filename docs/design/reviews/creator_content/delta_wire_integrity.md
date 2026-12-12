# Delta round: Wire integrity

Reader: Wire integrity lens, independent. Diff: `00f73a9..7a2546f` (the note rewritten, one roadmap pointer, the
`.po` known gap and its generated index). Statuses are read from the tree at `7a2546f`, not from the fold's claims.
Base for existing code and documents: `origin/main` `19688e1`. Maxim was not needed. Nothing was changed outside this
file.

## Status of round 1's findings

| Id | Sev. | Status | Evidence at `7a2546f` |
|---|---|---|---|
| W1 | BLOCKER | fixed | CC2 "Form": "`{namespace, name}`, never `namespace:name`, which `identity_key` (O40, Maxim's stream seeds) and `WireName` (O63) refuse". Q6 says the same. |
| W2 | SHOULD-FIX | fixed | (a) CC2: "First-party content keeps its bare names as the implicit first-party namespace, so the v0 log, its golden and every `SpecId` stay valid"; §1 weak point 1 names the frozen log and `SpecId`. (b) CC2's owner is "step 9's 'Names, not positions'", and §1 calls it "the start"; the restated header item is gone. |
| W3 | SHOULD-FIX | fixed | CC3: metadata "live[s] in a record keyed by `SpecId`, outside the spec reader, so §6 items 1 and 3 stand and retagging moves no id". The spec format is no longer amended, so the wrong-owner half falls away. |
| W4 | SHOULD-FIX | fixed | CC3's heading "never an input" and its text "It is not world state: never in the tick digest, never read by `judge`, never a percept, never prompt or NPC text outside O14's gates": host metadata, so no record bump and no LLM text in the log. |
| W5 | SHOULD-FIX | fixed | CC4: "`welcome` has no rule for an added field and §7.5 refuses the unknown, and frame tables carry no strings, so an asset map is a protocol decision taken when built"; the "registry bump" claim is gone, and §4.1 is named as owner. (`client_rendering.md` §7.5 checked at `19688e1`: "Anything unknown is refused loudly".) |
| W6 | SHOULD-FIX | fixed | CC4: "Nothing is reserved now: a slot added later costs the same." |
| W7 | SHOULD-FIX | fixed | CC7: context "in the world's `Identity`, stated once"; "Retrieval results are not simulation input: they go to the response cache and the rerun manifest, never the world log"; "Adding an identity entry is a header version bump with a rule for old logs (O123)". This matches O123 ("arrives later by a version bump and a migration that reads an absent entry as none in this world"), so the golden question is answered by the migration rule. |
| W8 | NIT | fixed | §1's "To build on" no longer restates §4.1's bump rule; no registry-version claim remains. |
| W9 | NIT | fixed | CC2: "`welcome` carries the map (D5, D10, W9)"; the "one commit" reason is gone. |
| W10 | NIT | fixed | CC4's last bullet: "file bytes need a named digest scheme, not c14n-1 or the tick digest's `raw-1`; the header's 64-entry `content` cap limits packs per world". |

Ten fixed, none deferred, rejected or open.

## New findings in the fold's text

### WD1. SHOULD-FIX: a registration during play has no wire carrier, and "sorted id order" renumbers live indices

- **Where:** `docs/plans/creator_content_note.md` §2 CC2, "Per-world indices": "assigned in sorted id order; a
  registration during play is a logged record; ... `welcome` carries the map".
- **Defect:** the fold added mid-play registration and kept `welcome` as the map's only carrier. `welcome` is sent
  once per session (`client_rendering.md` §4.1's message table); the one mid-session map update the wire has is
  `regions`, for the region map only. So a material, archetype or item registered in play reaches the client by no
  message, and adding one is a new member of the registered `server.messages` vocabulary, a protocol change the note
  doesn't name. Separately, "sorted id order" applied to a registration either re-sorts (every index after the new id
  moves, in the `material` cell field the tick digest hashes and in the client's held table) or appends (and then the
  order is not sorted). The note says neither.
- **Failure scenario:** a host registers a purchased `{acme, brass}` material at tick 5000. If indices re-sort,
  `wood` moves from 5 to 6 between two frames; the client, holding `welcome`'s table, draws every wooden cell as the
  wrong material, and a save taken before and a frame taken after disagree on index 6. If indices append, the client
  receives frames with `material` = 12, an id its table doesn't hold, and either refuses the frame or draws an
  unknown id.
- **Fix (unverified):** say that indices are sorted at world start and a registration in play appends (the log
  record fixes its index), and that the client learns it by a new message sent before the first frame that uses it,
  as `regions` is, a protocol decision for CC4's owner (`client_rendering.md` §4.1) at the content-store step.

### WD2. NIT: CC2 and CC9 change the frozen log header without saying it is a version bump

- **Where:** CC2 ("the name-to-digest dictionary sits in the log header's world part"; "a registration during play is
  a logged record"), CC9 ("its digest joins the world's identity"); §3 ("Settle before a freeze: CC2").
- **Defect:** CC7 states the rule (an identity entry is a header version bump with an old-log rule, O123), but CC2's
  dictionary and new record kind and CC9's grant digest change the already-frozen v0 header and record vocabulary
  (`intent_log.ENTRY` names a file by `WireName`, so a `{namespace, name}` pair is also a schema change). §3 frames CC2
  as settling "before a freeze", which reads as save v0 only; the log froze at 6c.
- **Failure scenario:** the content-store step plans CC2 as save-side work and ships a header with the dictionary
  under the v0 version; every v0 reader refuses the new key, or a reader is loosened to accept it.
- **Fix (unverified):** in CC2, cite CC7's O123 rule for the header and name the new record kind as a record version
  bump; CC9 points to the same rule.

### WD3. NIT: the `material` channel is u8, a per-world cap CC4's cap bullet omits

- **Where:** CC4, last bullet (names the header's 64-entry cap, added by the fold).
- **Defect:** the `material` channel is `u8` (`client_rendering.md` §4.1 channel table), so a world holds at most 256
  material ids on the wire, whatever the header allows. With CC2's "no third-party material" this doesn't bind
  today; it binds when Q2 or §8.2 admits creator materials.
- **Failure scenario:** a world with many creators' palettes passes the header cap and the loader, and the 257th
  material has no wire id.
- **Fix (unverified):** add "the u8 `material` channel" beside the 64-entry cap. Trigger if left: the first ruling that
  admits third-party materials.

## Citations the fold added, in this lens

- `client_rendering.md` §7.5 "refuses the unknown": holds at `19688e1` (line 335).
- O123's version-bump rule for new header entries: holds (`decisions/boundaries.md`, O123 part 1).
- Known gap `the-pinned-godot-evaluates-a-po-plural-forms-header-as-code.md`, "reads only its token file and the
  server's frames": holds at `7a2546f`. Outside `client/tests/`, the only file read is
  `net_client.gd` (`FileAccess.get_file_as_string` for the token); the rest are `preload`s of shipped shaders; no
  `.po`, `.translation` or `.csv` exists outside tests, and `project.godot` sets no locale. The oss-security post
  itself was not fetched by this lens (the Trust boundary lens's citation).

## Counts

Round 1: 10 fixed, 0 deferred, 0 rejected, 0 open. New: BLOCKER 0, SHOULD-FIX 1 (WD1), NIT 2 (WD2, WD3). Under the
stop rule no round follows; WD1 folds or the owner rules.
