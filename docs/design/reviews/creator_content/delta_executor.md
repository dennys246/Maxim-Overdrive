# Delta round, Executor lens: the fold `00f73a9..7a2546f`

Read: `git diff 00f73a9 7a2546f` (the note rewritten, one roadmap sentence, the new known gap and its generated index).
Statuses are set from the note at `7a2546f`, not from the fold's claims. Existing code and documents were read at
`origin/main` `19688e1` with `git show`/`git grep`; Maxim at `b96c6bc09` (`<maxim clone>`, read-only). The
oss-security post was fetched again on 2026-12-11.

Result: 6 fixed, 1 open (a NIT); new findings 0 BLOCKER, 0 SHOULD-FIX, 2 NIT.

## Round-1 findings

| Id | Sev | Status | Evidence at `7a2546f` |
|---|---|---|---|
| X1 | SHOULD-FIX | fixed | CC3: metadata "live[s] in a record keyed by `SpecId`, outside the spec reader, so §6 items 1 and 3 stand and retagging moves no id". It no longer contradicts `ip_and_licensing.md` §6 item 1, and the wrong owner (`fire_solid.md` §5.2) and the passed trigger are gone; "No freeze waits on it" replaces the trigger, which is true for a record outside the hashed content. One residue is new finding N1 |
| X2 | SHOULD-FIX | fixed | CC4: "`welcome` has no rule for an added field ... and frame tables carry no strings, so an asset map is a protocol decision taken when built"; "Nothing is reserved now". §4.1's table rule is no longer applied to a `welcome` field. One residue in the added reason is N2 |
| X3 | SHOULD-FIX | fixed | §1: "The client already composites a mesh pass with the cell raymarch: fuel objects (`client_objects.md`). The shipped scene draws no actors; capsules exist only in the test stage." True: `fuel_pass.gd` is MultiMesh instances "composited with it by the depth buffer"; CC1 cites "a depth-composited pass like the fuel pass" |
| X4 | NIT | fixed | §1: "Its closed spec reader is built (`imagination.SPEC_KEYS`); `SpecId`, the store and provenance are not." |
| X5 | NIT | fixed | CC8: "the client reads only its token file and the server's frames, through no resource or translation loader". `git grep` for `FileAccess`, `ConfigFile`, `ResourceLoader`, `TranslationServer` outside `client/tests` finds only `net_client.gd:36`, the token file |
| X6 | NIT | fixed | §5 cites `docs/maxim_upstream/person_reid_DRAFT.md` with no branch |
| X7 | NIT | open | §1 weakness 5 now reads "A feature under two cells of the grid is lost". Still overstated: `place` keeps every cell whose centre the object covers (the known gap: it "refuses only an object that covers no cell centre"), so a feature one to two cells thick always keeps at least one cell across its thickness; it is quantized, not lost. Only a feature thinner than one cell can vanish, which is the measured case (0.04 m at 0.2 m and 0.1 m). Author's call; my trigger: the planning session reading weakness 5, or this sentence's next edit. Wording (unverified): "A feature under one cell can vanish and one under two voxelizes differently per grid: ..." |

## New findings in the fold's text

### N1 (NIT): CC3 puts the description outside the spec reader, but the code comment that guards `SPEC_KEYS` says a description goes in and is hashed

**Where:** `docs/plans/creator_content_note.md::CC3`.

`src/simcore/core/imagination.py`, above `SPEC_KEYS` at `19688e1`: "A new one (a description, provenance, a licence)
is added here and to the content its id hashes, as one list (docs/design/ip_and_licensing.md, section 6)." CC3 says
the description is "outside the spec reader" and that "§6 items 1 and 3 stand", which is true of the contract, but it
does not say that this comment is the one piece of the tree that directs the opposite. (Provenance and licence are
already outside the id by §6 item 2, so the comment is stale on those too.)

**Failure scenario:** the catalogue's design ships the separate record; a later builder adding the generator's
`intent` sentence to imagined specs follows the comment beside the code they are editing, adds `description` to
`SPEC_KEYS`, and every retag then changes `SpecId`, the outcome CC3 rules out. Nothing in the note or the tree flags
the conflict.

**Fix (unverified):** one clause in CC3: "`imagination.py`'s comment above `SPEC_KEYS`, which names a description as a
future hashed key, is corrected by whichever step builds the record."

### N2 (NIT): "§7.5 refuses the unknown" is unqualified and does not describe a `welcome` field

**Where:** `creator_content_note.md::CC4`, first sentence.

The section is `client_rendering.md` §7.5 ("Connecting"), not named as such. Its sentence is "The order is the
handshake (boundaries §5.3), then `snapshot`. Anything unknown is refused loudly", about message order. The shipped
client does the opposite for a `welcome` key: `net_session.gd::_on_welcome` reads `session`, `role` and
`catalogue_hash` and keeps the message as-is, so an added key is ignored today. The conclusion CC4 draws (the asset
map is a protocol decision taken when built) stands without this reason.

**Failure scenario:** the session deciding protocol v0 reads CC4 as saying a new `welcome` field breaks every shipped
client, so it budgets a protocol bump that §4.1 never asked for, or it assumes the client already refuses unknown
`welcome` keys and doesn't write that rule.

**Fix (unverified):** "`welcome` has no stated rule for an added field (`client_rendering.md` §4.1; the client
ignores unknown keys today, `net_session.gd::_on_welcome`), and frame tables carry no strings, ..."

## Citations the fold added, checked

| Claim | Checked at | Verdict |
|---|---|---|
| `{namespace, name}` because `identity_key` (O40) and `WireName` (O63) refuse `:` | `checks.py::identity_key` docstring (no `:`, Maxim's `make_agent_rng` seed, O40); `converters.py::WireName` calls `identity_key`, `bad` includes `"a:b"` | true |
| Material names are hashed into `SpecId`; v0 log's `imagine` records name materials | ip §6 item 1 (every accepted key but `name`; primitives carry materials) | true |
| Step 9's "Names, not positions" | `checklists.md:541`, under "Step 9, save v0" | true |
| B38's look-alike trigger | B38: `lands_with` "the first content names from outside this repository" | true |
| O14's gates; O57; O123 header bump; O155 unmerged | the decision files; O123 says entries arrive "by a version bump and a migration" | true (O155 as round 1) |
| Header's 64-entry `content` cap | `intent_log.py:141`, `ListOf(Nested(ENTRY), 64)` | true |
| Tick digest is `raw-1`; content digests are `c14n-1` | CLAUDE.md layout; `sim_core.md` §9 via `generation_harness.md:278` | true |
| `boundaries.md` §5.3, §5.4, §6.2, §6.3, §8.2; `sim_core.md` §5.1; `tile_and_client.md` §1.3, §3.2; `kinematics.md` K2; ip §4, §7 | section headings and K2 at line 32 | all exist |
| lesson 24, `sem_stimuli.md` §7.4 (an appearance vocabulary is a label) | lesson 24 (a true read-out can be an oracle); §7.4 (`perceivable` defaults false; table constants never are) | supports it |
| M11 (a sight channel) | `sem_stimuli.md:475`, "M11, M12 vision, touch, smell channels" | true |
| OD-C16 (recognition) | `roadmap.md:358` | true |
| Maxim `b96c6bc09`: `decisions/nac.py`, `cybernetic_arm.yaml` (`proprioception` at line 24), `imagination/trigger.py`, `embodiment/component_index.py`, `thalamic_relay.md` "body schema" as a relay destination | `git ls-tree` and `git show` at `b96c6bc09` | files exist; content claims are the Bio-faithful lens's |
| Known gap: Godot 4.1.0–4.7.2, Plural-Forms through `Expression` to `bytes_to_var_with_objects`, attacker GDScript, unpatched when posted | the openwall post, refetched (it says "Runtime-confirmed on the official 4.7-stable export"; fix PRs unmerged at posting) | true as "reported"; today's patch state not checked |
| Known gap: no `.po`, `.translation` or `.csv` under `client/` | `git ls-tree -r client` at `19688e1` | true |
| Note within the 2,500-word plan budget | `wc -w` at `7a2546f`: 2,498 | true, with 2 words to spare |
| Roadmap sentence | names the note's owners and triggers and its §6 questions; restates no contract | true |

**Not checked:** CC8's "`GLTFDocument` with a base path reaches `ResourceLoader` (verified at `4.7.2-stable`)" and
CC5's VRChat and Cluster bone counts (Client and rendering lens; outside the tree).
