---
version: 1
id: B6
slug: client-standards
title: Client standards
date: unknown
rule: Client standards
lands_with: done locally; pending its first green CI run (flip with the run's link)
status: done in part
done_in: 'PR #9'
---
`scripts/prepush.sh` runs `scripts/godot_check.py`: the pinned Godot (`ci/godot.env`), a fresh import of a copy of `client/` that may create or change nothing outside `.godot/`, a load of every script with every GDScript warning at Error and no directory exempt, and the client tests, each under an outer timeout and failing on any error line, since Godot's exit status means nothing (CR-B1). The runner awaits each test, fails a test that makes no check, and must end on the `client-tests: PASS <n> tests` sentinel with exit 0. `tests/test_client_project.py` reads `project.godot`; `tests/test_godot_gate_fixtures.py` (switch `MAXIM_OVERDRIVE_GODOT=1`, which the gate sets) proves each check by a fixture: parse error, warning as error, runtime error, hang, missing sentinel, failing assertion, a failure after `await`, a test with no check, a non-zero exit after PASS, a nested suite, a null load, an uncommitted `.uid`, a wrong version, the golden scene run headless. CI installs the pinned Godot by SHA-256 on every gate job. Still open: no size tripwires for GDScript (B19 (3)); the engine/game boundary (B25); nothing checks that client code computes nothing that feeds back (review holds it).
