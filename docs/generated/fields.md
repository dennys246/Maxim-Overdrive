# Field registry (generated)

Generated from `src/simcore/core/fields.py` by `simcore.core.fields.render()`; `tests/test_fields.py`
compares it byte for byte. Edit the code, never this file. The contract is `docs/design/sim_core.md` §6.

| Field | dtype | units | container | saved | digested | default | writers, in order |
|---|---|---|---|---|---|---|---|
| `material` | uint8 | material id | cells | yes | yes | 0 | topology, construction, loader |
| `original_material` | uint8 | material id | cells | yes | yes | 0 | topology, construction, loader |
| `integrity` | float32 | 1 | cells | yes | yes | 0 | damage.loads, damage.thermal, topology, construction, loader |
| `temperature` | float64 | degC | cells | yes | yes | 20 | heat, construction, loader |
| `region_id` | uint16 | region id | cells | yes | yes | 0 | topology, construction, loader |
| `regions` | region table | - | table | yes | yes | - | topology, construction, loader |
| `fuel_objects` | table keyed by object_id u32 | - | fuel table | yes | yes | - | reserved |
| `fuel_segments` | table keyed by (object_id, seg) | - | fuel table | yes | yes | - | reserved |
| `fuel_nodes` | table keyed by (object_id, seg, part, node) | - | fuel table | yes | yes | - | reserved |
| `fuel_contact` | table keyed by (cell, object_id, seg) | - | fuel table | no | no | - | reserved |
| `fuel_pending` | table keyed by object_id u32 | - | fuel table | yes | yes | - | reserved |
| `contact_exchange` | table keyed by (contact component, object_id) | J | exchange | yes | yes | - | reserved |
| `radiant_emitters` | table keyed by (writer law, object_id, primitive id) | W | emitter table | no | no | - | reserved |

| Input | appended by | resolved by |
|---|---|---|
| `sources` | applier | heat |
| `source_exposure` | simulation | heat |
| `loads` | applier | damage.loads |

| Law | may request of Topology |
|---|---|
| damage.loads | destroy |
| damage.thermal | destroy |
