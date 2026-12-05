# Field registry (generated)

Generated from `src/simcore/core/fields.py` by `simcore.core.fields.render()`; `tests/test_fields.py`
compares it byte for byte. Edit the code, never this file. The contract is `docs/design/sim_core.md` §6.

| Field | dtype | units | container | saved | digested | default | snapshot channels | writers, in order |
|---|---|---|---|---|---|---|---|---|
| `material` | uint8 | material id | cells | yes | yes | 0 | `material` | topology, construction, loader |
| `original_material` | uint8 | material id | cells | yes | yes | 0 | - | topology, construction, loader |
| `integrity` | float32 | 1 | cells | yes | yes | 0 | `crack` | damage.loads, damage.thermal, topology, construction, loader |
| `temperature` | float64 | degC | cells | yes | yes | 20 | `glow`, `temperature_c` | heat, construction, loader |
| `region_id` | uint16 | region id | cells | yes | yes | 0 | - | topology, construction, loader |
| `regions` | region table | - | table | yes | yes | - | - | topology, construction, loader |

| Input | appended by | resolved by |
|---|---|---|
| `sources` | applier | heat |
| `source_exposure` | simulation | heat |
| `loads` | applier | damage.loads |
