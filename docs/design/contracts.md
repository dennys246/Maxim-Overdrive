# Contracts: the registry B36's lint checks

Each row names a contract, the one section that owns it, and its kind. The owner section marks its defining block with
`<!-- contract: <name>: <members> | not: <spans> -->`, and `scripts/lint_contracts.py` fails when the marker and its
text disagree either way, when another block in a design, plan, the roadmap or `architecture.md` holds the row's
"restates at" count of members or the signature, or when a design holds a fold or decision table or a list of rulings
(CLAUDE.md, "One owner per contract"). "Restates at" is how many members one block must hold to count as a copy:
three, or one more than the largest reference outside the owner, whichever is greater (owner, 2026-11-21, round 1
ruling 1). A list counts item by item, plus the members its items lead with, so mentions scattered through a long list
don't add up. Each count above three is justified below, for re-judging. A copy below a row's count, or of a
contract not listed, passes unseen and stays with review (B36). Marker lines don't count toward a design's word budget (round 1 ruling 2).

| Contract | Owner | Kind | Restates at |
|---|---|---|---|
| `thought_failed.reasons` | `design/inference_placement.md` §2.6 | vocabulary | 3 |
| `truncated.reasons` | `design/inference_placement.md` §2.6 | vocabulary | 3 |
| `receipt.kinds` | `design/sem_stimuli.md` §6.2 | vocabulary | 5 |
| `intent_result.outcomes` | `design/tile_and_client.md` §3.3 | vocabulary | 3 |
| `intent.kinds` | `design/tile_and_client.md` §3.2 | vocabulary | 5 |
| `refusal.codes` | `generated/refusals.md` §1 | vocabulary | 8 |
| `record.kinds` | `design/boundaries.md` §6.1 | vocabulary | 5 |
| `intent_record.fields` | `design/boundaries.md` §6.2 | vocabulary | 5 |
| `ordering.key` | `design/boundaries.md` §6.2 | signature | 1 |
| `codec.kinds` | `design/agent_channel.md` §6 | vocabulary | 4 |
| `server.messages` | `design/client_rendering.md` §4.1 | vocabulary | 5 |
| `client.messages` | `design/tile_and_client.md` §3.3 | vocabulary | 4 |
| `agent_failed.reasons` | `design/agent_channel.md` §11 | vocabulary | 3 |
| `codec.errors` | `design/agent_channel.md` §8 | vocabulary | 3 |
| `snapshot.channels` | `design/client_rendering.md` §4.2 | vocabulary | 3 |
| `fuel.objects.columns` | `design/client_objects.md` §3.2 | vocabulary | 6 |
| `fuel.segments.columns` | `design/client_objects.md` §3.3 | vocabulary | 4 |
| `pilot.fields` | `design/torch_pilot.md` §2 | vocabulary | 6 |
| `mind_record.kinds` | `design/npc_inspector.md` §2 | vocabulary | 3 |
| `mind_record.gaps` | `design/npc_inspector.md` §2 | vocabulary | 3 |
| `provenance.tags` | `design/world_model.md` §1.1 | vocabulary | 3 |
| `bodies.ledger_terms` | `design/bodies.md` §8.2 | vocabulary | 3 |

Not registered yet, and why:
- The log header and the tiers are prose and table text, not code-span vocabularies.

The references that set the counts above three (2026-11-21):
- `receipt.kinds` (4, O172 R3): `bodies.md` §5.3, §6.3 and `checklists.md` step 5b name them as refusal codes.
- `intent.kinds` (4): `boundaries.md` §6.2's `kind_rank` ranks the kinds; tile §2.3, §3.1 and §3.3 name the kinds a
  rule or a message carries; `checklists.md` step 5's body motion; `vertical_slice.md` §3's throwaway messages.
- `refusal.codes` (7, 6c): `fire_solid.md` §5.1, §5.3 name gate codes; tile §6.3 asserts five
  stage-2 refusals; tile §3.2's `kindle` names its codes.
- `record.kinds` (4): `checklists.md` step 5b names the lifecycle records 5a's half handed it;
  `sem_stimuli.md` §4.5's lifecycle table; `boundaries.md` §5.3's gate table and §6.2's log-record
  bullets name the kinds they gate or log.
- `intent_record.fields` (4): `boundaries.md` §5.3's client-frames row and §7.3's cognition rule name the timing fields
  they refuse or strip; tile §3.1's pipeline.
- `codec.kinds` (3): `npcs_and_sem.md` §6.3's lane names the calls it serialises.
- `server.messages` (4): tile §3.3's client table names its replies; `checklists.md`
  step 7's fixtures.
- `client.messages` (3): tile §3.1–§3.2 and `checklists.md` step 5 name the move and kindle messages;
  `vertical_slice.md` §3.
- `fuel.objects.columns` (5): `fire_solid.md` §1.1's `objects` table is the FuelStore's storage, a different
  contract whose columns share five names with the wire's.
- `fuel.segments.columns` (3): `client_objects.md` §5.2 gives one display rule per column.
- `pilot.fields` (5): tile §2.2's pilots row is the wire's view of the records, a different contract whose columns
  share five names with them (`actor_id`, `seq`, `region_id`, `object_id`, `end_tick`; TP5); `boundaries.md` §6.2's
  intent record shares three, because the record is keyed by the intent's id.
