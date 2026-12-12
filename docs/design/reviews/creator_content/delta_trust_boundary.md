# Trust boundary review, delta round: phase1/creator-content-note (00f73a9..7a2546f)

Reviewer: Trust boundary lens, round 1's reader, read-only. Statuses read from the tree at `7a2546f`. Checked:
`npcs_and_sem.md` §6.6 and O14 gate 5, `boundaries.md` §5.3–§5.4, B38, `phase1/remote-client` at `8077153`, and
`client/` (no `.po`, `.pot`, `.mo`, `.csv` or `.translation`; no translations in `project.godot`). "Unverified" marks
reasoning I did not run; I did not browse the oss-security post.

## Status of round 1's findings

| Finding | Status | Evidence at `7a2546f` |
|---|---|---|
| S1 host side of transfer | fixed | CC4: "guest requests are untrusted input to the host: fetch by advertised digest only, rate-limited, never a licensed asset to a guest without a grant"; the false "Phase 9 budgets the transfer" claim is replaced by "Phase 9's bandwidth item covers frames only, an open item for its design" (true at `8077153`). The budget item is tracked only in this note; see D4 |
| S2 decoded and aggregate budgets | fixed | CC8: "budgets on decoded quantities before allocation: pixels from the PNG header, triangles, accessors, per-world totals (S2, `boundaries.md` §5.4)"; "every external `uri` refused"; "an allow-list of glTF extensions" covers Draco and meshopt. Residual on `data:` URIs and JPEG: D3 |
| S3 codecs still run | fixed | CC8's heading no longer claims "never by Godot's loader"; "Godot's codecs still run on stranger bytes, so the design weighs transcoding in a Python gate". The choice is rightly left to the importer gate's design |
| S4 content text reaching prompts | fixed; residual deferred | CC3: metadata is "never prompt or NPC text outside O14's gates", which covers descriptions, the kept `intent` sentence and tags, on the precedent of `ip_and_licensing.md` §6 item 6. CC7's context is "read through a gate" and "zone tags reach NPCs neither as percepts nor as prompt text". Deferred to Phase 6's design (CC7's owner), trigger that design: author provenance on content strings, and whether retrieval hands the generator descriptions or only tags and spec ids. These are mechanisms of the named gate |
| S5 creator tuning vs §8.2 | fixed for CC6 | CC6: "A mechanism ships with the parameter ranges its cross-tier tests cover with outcome margin; the host's loader refuses values outside them"; Q3 matches. The fold's new Q2 text reopens the same contradiction elsewhere: D1 |
| S6 composition cost | fixed | CC6: "Cost is bounded: per-world counts, a per-tick budget, one tick per hop, an objective cadence (S6, B14)"; firing order sorted by id |
| S7 namespace charset and owner | fixed | CC2: "Namespaces are a closed ASCII charset bound to the creator's signing key, firing B38's look-alike trigger" (B38's `lands_with` names "content names from outside this repository … or mods": checked) |
| S8 RCE recorded only in the note | fixed (record); the check is mis-assigned | `docs/known_gaps/the-pinned-godot-evaluates-a-po-plural-forms-header-as-code.md` exists and is in the generated index, with `closes_at` at the upgrade. The asked check is handed to "the upgrade branch", and the note does not link the record: D2, D5 |
| N1 "loads no outside file" | fixed | CC8: "the client reads only its token file and the server's frames, through no resource or translation loader" |
| N2 B8 is a repo manifest | fixed | The B8 manifest row is gone from CC8; signed, content-addressed items and store grants stand in for it |
| N3 texture-faked state, strangers' art | fixed in part (author's call) | CC1: "state cues draw after decoration, and decoration has no emissive channel"; import checks against never-by-colour-alone with adversarial fixtures; a coverage floor. Not taken: decoration from packs a guest doesn't hold being opt-in. Trigger: the decoration-pass design (CC1's owner) |
| N4 grant, key and copy limits | fixed in part (author's call) | CC8: grants "that name the holder", "key rotation and revocation stated", "Decoration gives every viewer a full copy". Not stated: (c) the host is the only verifier, and (e) a holder's purchases are disclosed to the host. Trigger: the importer gate's design. (e) grows with CC9's new text: D6 |

Counts: 9 fixed (S8 for the record only), S4 fixed with residual deferred, N3 and N4 fixed in part (author's
call). None open or rejected.

## New findings in the fold's text

**0 BLOCKER, 2 SHOULD-FIX, 4 NIT.**

### D1 (SHOULD-FIX). §3 says §8.2's split is unchanged while Q2 recommends amending it

**Location:** `docs/plans/creator_content_note.md` §3 ("Unchanged: … §8.2's split") against §6 Q2 ("this amends
§8.2 so content sets them within engine ranges"), CC1 ("that crosses §8.2's split (Q2)") and CC2 ("No third-party
material while §8.2 keeps physical columns engine-only").
**Failure scenario.** The owner rules Q2 as recommended. The planning session reads §3's "Changes, if Q1 and Q2 rule
so" list, which omits §8.2, and its "Unchanged" list, which names it, and plans no §8.2 amendment, no loader row and no
range gate for optical columns. Content from a stranger's pack then sets physical columns (reflectance, emissivity)
that a sight row turns into percepts, with no engine-owned range named. CC2's "no third-party material while §8.2
keeps physical columns engine-only" also flips silently: once content sets optical columns, a creator material is a
physical row from outside the repository.
**Fix (verified by reading the four sentences; the wording is unverified).** Move §8.2 to §3's "Changes, if Q2 rules
so", say that the amended columns are refused at the loader outside engine-owned verified ranges (as CC6's tunables
are), and tie CC2's material bullet to Q2's ruling.

### D2 (SHOULD-FIX). The new known gap assigns its only guard to the branch that makes the guard unnecessary

**Location:** `docs/known_gaps/the-pinned-godot-evaluates-a-po-plural-forms-header-as-code.md`, last sentence
("Nothing checks that the client holds no translation; that check is the upgrade branch's"), with `gate: 'none …'`.
**Failure scenario.** A localization step, or the first pack loader, adds a `.po` or `.csv` under `client/`, or a
`locale/translations` entry in `project.godot`, before a patched Godot ships. Nothing in the gate fails; the gap's
`closes_at` ("before the client loads any translation") is a condition no check fires. The upgrade branch would
add the check exactly when it stops mattering.
**Fix (unverified).** This branch is paper-only, so: reassign the check to a backlog row (Client standards) whose
trigger is the first branch that adds a translation or an outside-file loader to `client/`, and cite that row in the
gap. The check itself is a one-line test in `tests/test_client_project.py` refusing `.po`, `.pot`, `.mo`, `.csv`
and `.translation` under `client/` and any translations entry in `project.godot`, removable by the upgrade branch.

### D3 (NIT). CC8's decoded budget names only the PNG header; GLB images and `data:` URIs slip past

**Location:** CC8, "every external `uri` refused" and "pixels from the PNG header".
**Failure scenario.** glTF core allows `image/jpeg` images, and a GLB may embed an image or buffer as a base64
`data:` URI, which is arguably not "external". A pack ships a JPEG whose header declares 16384 × 16384 inside a GLB:
it passes a PNG-header check and decodes to 1 GiB. (glTF core types recalled, not rechecked.)
**Fix (unverified).** "Every `uri`, external or `data:`, refused; buffers from the GLB binary chunk only; every
embedded image's declared dimensions read from its header (PNG, or JPEG if allowed) before decode." Deferrable to the
importer gate's design; trigger: the first non-first-party asset.

### D4 (NIT). The transfer budget is an open item with no row outside this note

**Location:** CC4, "no budget covers the transfer … an open item for its design".
**Failure scenario.** Phase 9 lives on an unmerged peer branch, whose bandwidth bullet covers frames only
(checked at `8077153`). Unless the planning session carries it, Phase 9's design never sees it.
**Fix:** the planning session records it as a Phase 9 row, or the note asks it to in §6. Trigger: the third planning
session.

### D5 (NIT). CC8 restates the gap's facts instead of linking its record

**Location:** CC8, first paragraph (the post's date, URL and "Godot 4.1.0–4.7.2, unpatched when posted").
**Failure scenario.** A follow-up post widens the affected range or announces a fix; the gap file is updated and the
note's copy goes stale, which is what one owner per record prevents.
**Fix (verified the link target exists):** replace the facts with a link to the gap's slug.

### D6 (NIT). A holder-naming grant's digest in the world's identity links a player across shared logs

**Location:** CC9, "its digest joins the world's identity", read with CC8's "grants that name the holder".
**Failure scenario (unverified reasoning).** The identity travels in log headers, so in shared bug reports and
replays; one grant digest in two worlds' logs links the same holder: N4(e) widened from the host to any log reader.
**Fix (unverified):** state what joins the identity (the spec's digest and a licence state, not a per-holder grant)
or put grant digests under §6.2's bug-report redaction. Trigger: the importer gate's design.

## Not findings

The roadmap edit stops claiming rulings exist; correct. The gap's mechanism (`Expression` reaching
`bytes_to_var_with_objects`) is attributed to the post, unverified here, which is the right register.
