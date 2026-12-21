# Status pass: Trust boundary (O205)

Lens: Trust boundary. Base e48e5176, pymaxim 1.3.5. Read: `inference_gateway.md` (IG) §1, §6, §9;
`inference_placement.md` (IP) §0, §2.3, §6.2; `npcs_and_sem.md` §5.2, §6.6; `boundaries.md` §5.3, §6.2;
`tile_and_client.md` §2.1, §3.2; `docs/plans/checklists.md` (agents line); `docs/roadmap.md` (co-op design item);
O26, O51, O54, O55, O57; `src/simcore/core/imagination.py`, `src/simcore/adapters/sem/bridge.py`;
`docs/known_gaps/`. Ran nothing: no status here depends on Maxim's behaviour.

## Statuses

| Finding | Severity | Status | Evidence |
|---|---|---|---|
| N-B1 taint's transitive leg covers only hearing | BLOCKER | **fixed** (the rule) | IG §6 "Taint", second bullet: "everything it perceived from NPCs that held them, by any channel, transitively. A string an NPC authors into the world (an imagined-object label, written text) carries its author's taint when the intent applies, and perceiving it transfers that taint." Re-run: A's taint holds G; A's `imagine` applies, so the board's label carries {G}; G leaves; B perceives the label (region names reach Maxim as `entity_name`, `bridge.py`), so B's taint gains G; G never accepted `third_party`, so by "What taint does" B is ineligible and the prompt stays local. The host can compute it: the intent record carries `actor_id` (`boundaries.md` §6.2). Two contract gaps remain beside the rule: where the carried taint is saved (new TB-1) and the generator call that writes the label (new TB-2). |
| D-B1 (delta) taint only through speech | BLOCKER | **fixed** (the rule), same caveat | IG §6 first bullet: "every guest-supplied string the NPC perceived, by any channel: whatever passes `engine.text.player_text` (`npcs_and_sem.md` §6.6 owns that list)". §6.6 lists "display names, imagined-object labels, written text in the world". D-B1's sign is guest-supplied, so the passer-by's taint gains G. But D-B1's scenario runs Monday to Tuesday, which normally crosses a save and load, and the tree does not say a region's author survives one (TB-1). |
| D-S1 clearing rests on agent provenance | SHOULD-FIX | **fixed** | IG §6 "Clearing taint": "clears only when `purge(S)` completes on that NPC". The cost is named in IG §6 "OPEN divergences": "Clearing rests on the agent's purge reach, a lower bound (O26), so a paraphrase or summary that escaped the provenance sets survives a purge." Also "Taint spreads ... and persists until purged", listed in IP §6.2. The finding asked for "a Known gap or OPEN"; this is an OPEN with its home in IG §6. Note: it is a trust-boundary residual (a leak after an imperfect purge), and CLAUDE.md puts those in `docs/known_gaps/`; no file there names it. Not a status change, but the coordinator may want one. |
| C-S4 speaker = actor and session | SHOULD-FIX | **fixed** | O55 (owner, 2026-11-21). IG §6 "Recording consent": "A speaker is the guest's persistent identity (O55): a keypair the guest's client generates on its first join and keeps, whose public half the host records and which the guest proves at the handshake ... Consent, purge and release follow the person across sessions." Re-run: G rejoins, proves the key, accepts the cloud class; consent is recorded for the same speaker the fixer's taint holds, so "What taint does" no longer bars the fixer. O54's release is reachable. The key's wire form is deferred with a home: `docs/roadmap.md`, the co-op design item ("what replaces the per-launch token for a guest ... O55's guest keys or accounts"); today's `hello` carries only `protocol` and `token` (`tile_and_client.md` §3.2). |
| N-N3 (a) purge of an earlier session's words | NIT | **open** | IG §6 now lets S purge "whenever S is connected and proven (O17, O55)", but the provenance a purge reads is still keyed to the session: `npcs_and_sem.md` §6.6 "Memory provenance": "each with its session id and the host's index (TBR-8), so a purge can target one guest in one session"; O26 and the checklist's ATR-S6: "the `purge(actor, session)` kind". `actor_id` is session-scoped ("a rejoin is a new id", `boundaries.md` §6.2; `tile_and_client.md` §2.1). No text maps a speaker's key to the actor ids of its past sessions, so Tuesday's G (actor 12) has no stated way to reach Monday's records (actor 7). Missing: a rule in the provenance owner keying provenance or purge to the speaker O55 defines. Release works (C-S4). |
| N-N3 (b) guest world text outside O26's reach | NIT | **fixed** (stated limit) | IG §6 "OPEN divergences": "A guest's world text keeps re-tainting NPCs until the object is removed, which O26's purge doesn't reach." And "So the owner can unlock a cloud model only by erasing what S said". The contract no longer overclaims. The wording names only "a guest's" text; an NPC-authored label carrying G's taint persists the same way and is not named. NIT. |

## New findings (contract, on text the fold changed)

### TB-1. SHOULD-FIX: IG §6 "Where taint lives" with the second "Taint" bullet

The fold says a world string "carries its author's taint", and the first bullet needs the host to know which world
strings are guest-supplied. "Where taint lives" saves only "Taint", which IG §6 defines as "For each NPC ... the set of
speakers". Nothing says a world string's carried taint, or a region's guest author, is saved. Region names live in the
sealed core's state (`imagination.py`, `grid.py`), which holds no taint, and IG §9's gate covers "the saved consent and
taint state" without naming the per-string part.

**Failure scenario.** Monday, co-op: tainted NPC A imagines the notice board (or G imagines a sign). The host saves and
quits. Tuesday: the host loads and plays alone with Claude opted in. NPC B reads the board. If the build saved only
per-NPC taint, the board carries nothing after the load, B's taint stays empty, and B's prompt with G's words goes to
Anthropic. That is D-B1's and N-B1's leak again, one save later.

**Why SHOULD-FIX, not BLOCKER.** The rule's intent ("carries") is plain, guests do not exist before Phase 5 (O28), and the
saved state is a versioned format, so the fix can land as one contract sentence or a version bump before guests. If the
owner reads "Taint is saved" as per-NPC only and wants it settled before `phase1/agents` fixes the save format, treat it
as BLOCKER-class. The checklist's test line ("taint from every guest-string channel and its clearing by `purge`") has no
save-and-load leg.

### TB-2. SHOULD-FIX: IG §6 "Taint", second bullet ("an imagined-object label ... when the intent applies") with O57

The label exists only after O57's generator writes it, and O57 says that generator is "an LLM caller now ... Its model
calls go through the inference gateway like any host model call (O47)". IP §2.3 applies "the NPC's taint" to a
request, but the generator's call is a host call, IP §2.1's function vocabulary names no generator function, and no text
says which NPC's taint governs it. The fold stamps taint on the result, not on the call that writes it.

**Failure scenario.** After G leaves (single-player, Claude opted in), tainted NPC A decides to imagine a board quoting
G. If A's imagine request carries its words, the generator's prompt holds G's words. With no taint bound to that call,
it may be placed on `third_party`, and G's words reach Anthropic before any NPC perceives the board. Phase 6 (O57 says
"a Phase 6 design that changes the payload amends those sections"), but the taint rule is IG's, now. Missing: a rule
that a host model call made for an NPC is held to that NPC's taint.

## Other channels (asked for N-B1)

- **One NPC reading another's memory, paraphrase, summary.** No such path exists in the tree: one actor per channel,
  memory writes only through the owning NPC's `settle` (`npcs_and_sem.md` §6.6). Cross-NPC flow is perception only,
  which the second bullet covers. Taint is per NPC, not per memory, so paraphrase inside a tainted NPC doesn't escape
  it.
- **A display name an NPC chooses.** The only NPC-authored world string in code is an imagine name, which becomes a
  region name (`imagination.py` `_named`) and reaches agents as `entity_name` (`bridge.py`). It is a label, covered.
  No rename intent exists (`boundaries.md` `record.kinds`).
- **The generator call.** TB-2.
- **The owner as relay.** The owner hears a tainted NPC and retypes the words to another NPC. The owner's text is not
  guest-supplied, so no taint follows. No host-computable rule can see this. Not a finding.
- **Egress that isn't a model.** Bug reports redact only `speak` text by default (`boundaries.md` §6.2, `npcs_and_sem.md`
  §5.2); `imagine` specs, whose names may be guest words, are logged and not redacted. That is outside taint and outside
  N-B1, and older than this fold. Named for the coordinator, not scored here.

## Where producers see the rule

The rule is stated once, in IG §6, as B36 wants. The builder reaches it through the agents checklist
(`docs/plans/checklists.md`, "taint from every guest-string channel"). `npcs_and_sem.md` §6.6's guest-text gate list and
`boundaries.md` §5.3's imagined-objects row carry no pointer to IG §6. The host stamps at apply from the record's
`actor_id`, so the core needs none. Not a finding.

## O205 named open items

None assigned.
