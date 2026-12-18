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

| Unit | meaning |
|---|---|
| `-` | no unit: a keyed table, whose rows carry their own |
| `1` | dimensionless |
| `material id` | an index into the material table |
| `region id` | an index into the region table |
| `index` | a 1-based index into a list a document or welcome declares, 0 for none |
| `flag` | 0 or 1 |
| `degC` | degrees Celsius |
| `K` | kelvin |
| `J` | joules |
| `J/K` | joules per kelvin: a heat capacity |
| `J/(kg K)` | joules per kilogram per kelvin: a specific heat |
| `J/(m3 K)` | joules per cubic metre per kelvin: a volumetric heat capacity |
| `W` | watts |
| `W/K` | watts per kelvin: a conductance |
| `W/(m2 K)` | watts per square metre per kelvin: a heat transfer coefficient |
| `W/K per L/min` | watts per kelvin per litre a minute: a conductance carried by a flow |
| `m` | metres |
| `m2` | square metres |
| `mm` | millimetres |
| `um` | micrometres |
| `mrad` | milliradians |
| `cielab_hundredths` | a CIELAB (D65) coordinate in hundredths |
| `s` | seconds |
| `kg` | kilograms |
| `g` | grams |
| `L` | litres |
| `L/min` | litres a minute |
| `g/min` | grams a minute |
| `K/s` | kelvin a second |
| `g/s` | grams a second |

| Input | appended by | resolved by |
|---|---|---|
| `sources` | applier | heat |
| `source_exposure` | simulation | heat |
| `loads` | applier | damage.loads |

| Law | may request of Topology |
|---|---|
| damage.loads | destroy |
| damage.thermal | destroy |
