---
version: 1
id: B12
slug: assets-and-data
title: Assets and data
date: unknown
rule: Assets and data
lands_with: Phase 1 step 8 (the shipped scene)
status: done in part
done_in: 'PR #2'
---
Every file under `data/` loads and validates in a test (materials, rigs, scenes, world config), so a malformed data file fails pre-push rather than at launch. Partly in place: `data/world/actions.yaml` loads strictly with every rejection path tested, every number in every loader goes through `checks.finite_real` or `checks.whole_number`, and `tests/test_act_validation.py::test_no_data_file_writes_a_number_as_a_string` catches YAML 1.1's `1.0e7`-is-a-string trap. Every loader also has a closed schema at every level through `checks.known_keys`, which refuses an unknown key and names a missing required one (rig files, the material table and each material, action limits and each section, scenes and each primitive by kind, imagined specs), and reads YAML through `config.read_yaml`, which refuses repeated keys; each refusal is tested in `tests/test_validation.py`, and a Hypothesis test holds `Scene.from_dict` to a ValueError on any JSON-shaped input. Since step 3b part (b) each format is one declarative schema with one reader (`simcore.core.schema`), physical ranges included (a material's density and heat capacity positive, conductivity non-negative), and `tests/test_formats.py` generates every field's rejection tests from it. Still open: files no reader owns yet (scenes ship with step 8's `content/`). Format versions for these files are B21.
