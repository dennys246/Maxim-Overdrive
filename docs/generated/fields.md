# Field registry (generated)

Generated from `src/simcore/core/fields.py` by `simcore.core.fields.render()`; `tests/test_fields.py`
compares it byte for byte. Edit the code, never this file. The contract is `docs/design/sim_core.md` §6.

| Field | dtype | units | container | saved | digested | perceivable | default | writers, in order |
|---|---|---|---|---|---|---|---|---|
| `material` | uint8 | material id | cells | yes | yes | no | 0 | topology, construction, loader |
| `original_material` | uint8 | material id | cells | yes | yes | no | 0 | topology, construction, loader |
| `integrity` | float32 | 1 | cells | yes | yes | no | 0 | damage.loads, damage.thermal, topology, construction, loader |
| `temperature` | float64 | celsius | cells | yes | yes | no | 20 | heat, construction, loader |
| `region_id` | uint16 | region id | cells | yes | yes | no | 0 | topology, construction, loader |
| `regions` | region table | - | table | yes | yes | no | - | topology, construction, loader |
| `debris_pool` | table keyed by material id | - | pool | yes | yes | no | - | topology, loader |
| `air_fill` | kg and J | - | pool | yes | yes | no | - | topology, loader |
| `fuel_objects` | table keyed by object_id u32 | - | fuel table | yes | yes | no | - | reserved |
| `fuel_segments` | table keyed by (object_id, seg) | - | fuel table | yes | yes | no | - | reserved |
| `fuel_nodes` | table keyed by (object_id, seg, part, node) | - | fuel table | yes | yes | no | - | reserved |
| `fuel_contact` | table keyed by (cell, object_id, seg) | - | fuel table | no | no | no | - | reserved |
| `fuel_pending` | table keyed by object_id u32 | - | fuel table | yes | yes | no | - | reserved |
| `contact_exchange` | table keyed by (contact component, object_id) | J | exchange | yes | yes | no | - | reserved |
| `radiant_emitters` | table keyed by (writer law, object_id, primitive id) | W | emitter table | no | no | no | - | reserved |

| Unit | meaning |
|---|---|
| `-` | no unit: a table or record whose rows or members carry their own |
| `1` | dimensionless |
| `ratio` | a fraction from 0 to 1 |
| `flag` | 0 or 1: false or true |
| `id` | an identifier into a table the document or the catalogue names |
| `material id` | an index into the material table |
| `region id` | an index into the region table |
| `index` | a 1-based index into a list a document or welcome declares, 0 for none |
| `celsius` | degrees Celsius |
| `K` | kelvin |
| `K, quantity` | a ramp's points: kelvin, then the quantity's own unit |
| `J` | joules |
| `J/K` | joules per kelvin: a heat capacity |
| `J/kg` | joules per kilogram |
| `J/kg reactant` | joules per kilogram of a reaction's reactant |
| `J/mol` | joules per mole |
| `J/(kg K)` | joules per kilogram per kelvin: a specific heat |
| `J/(m3 K)` | joules per cubic metre per kelvin: a volumetric heat capacity |
| `W` | watts |
| `W/K` | watts per kelvin: a conductance |
| `W/(m K)` | watts per metre per kelvin: a thermal conductivity |
| `W/(m2 K)` | watts per square metre per kelvin: a heat transfer coefficient |
| `W/K per L/min` | watts per kelvin per litre a minute: a conductance carried by a flow |
| `m` | metres |
| `m2` | square metres |
| `m/s` | metres a second |
| `1/m` | per metre |
| `mm` | millimetres |
| `um` | micrometres |
| `mrad` | milliradians |
| `cielab_hundredths` | a CIELAB (D65) coordinate in hundredths |
| `s` | seconds |
| `1/s` | per second |
| `kg` | kilograms |
| `kg/kg` | kilograms per kilogram: a mass fraction |
| `kg/kg reactant` | kilograms per kilogram of a reaction's reactant |
| `kg/m3` | kilograms per cubic metre |
| `kg/m3 of bulk` | kilograms per cubic metre of a fuel's bulk volume |
| `g` | grams |
| `L` | litres |
| `L/min` | litres a minute |
| `g/min` | grams a minute |
| `g/s` | grams a second |
| `K/s` | kelvin a second |
| `1/K` | per kelvin |
| `L/min per K` | litres a minute per kelvin: a flow's gain on a temperature signal |
| `g/min per K` | grams a minute per kelvin: a mass flow's gain on a temperature signal |
| `W/K2` | watts per kelvin squared: a heat rate's gain on a product of two temperature signals |
| `atoms` | a count of atoms |
| `characters` | a count of characters |
| `nodes` | a count of nodes |
| `objects` | a count of objects |
| `primitives` | a count of primitives |
| `segments` | a count of segments |
| `ticks` | a count of ticks |

| Input | appended by | resolved by | ended by |
|---|---|---|---|
| `sources` | applier, body.held | heat | applier, body.held, body.stage2, body.motion |
| `source_exposure` | simulation | heat | - |
| `loads` | applier | damage.loads | - |
| `pilots` | body.held | heat | body.held, body.stage2, body.motion |

| Law | may request of Topology |
|---|---|
| damage.loads | destroy |
| damage.thermal | destroy |
