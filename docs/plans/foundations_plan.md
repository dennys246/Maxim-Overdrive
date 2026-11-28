# Foundations plan: from here to the first visible tile

Where things stand, what comes next, what is open. `scripts/check_plan.py` checks that every decision, Phase 3 id and open
question is present (not true) and the 2,500-word budget. Source: the review in `docs/plans/reviews/`;
`reviews/fold.md` maps each finding to where it went and keys the ids; `checklists.md` holds the steps' items.

## 1. Status

Each step's status at `v0.1.0` is the roadmap's ("Phase 1 at `v0.1.0`"), and so are the
next steps (O79). Security findings stay private.

## 2. The order: tile first (D26)

Phase 1's exit is the roadmap's (`docs/roadmap.md`, Phase 1, "Exit").

| # | Step | Blocked by | Owner | First action | Done when | Extra lenses | Closes |
|---|---|---|---|---|---|---|---|
| 0a | A `.venv` per worktree | nothing | each session | `python3 -m venv .venv && .venv/bin/pip install -e '.[dev,maxim]'`; record `pip show pymaxim` | the gate runs with no `PYTHON=` | none | shared-venv hazard (B20) |
| 0b | Owner answers §5's open questions | nothing | owner | read §5 | done 2026-11-17, bar copyright | none | |
| 0c | Send `erratum_1.md` | nothing | owner | — | sent 2026-11-18 | none | |
| 0d | Tile spec: `tile_and_client.md` (world) and `client_rendering.md` (Godot), each ≤ 6,000 words (O31) | nothing | this line | draft it | its review folded and accepted | Bio-faithful, Client, Physics | |
| 1 | The merge line, per `docs/merge_notes.md` on `phase1/realtime-design`: act-validation into realtime-design, then standards, then design-v2; merge, never rebase (O21). Until it lands, `phase1/standards:CLAUDE.md` governs. This line's items: `checklists.md` | 0a | owner merges; each session does its branch's items | read the notes | CI's `prepush` passes on each merge commit; `main` carries the four branches | per merge | |
| 2 | Godot skeleton in `client/`: 4.7.2 pinned, typed GDScript, warnings as errors, `godot_check.py` in the gate, a Linux CI golden job | 1 (PR #1 on `main`) | this line | `client/project.godot` | deletion fixtures go red; the golden job passes | Client and rendering | B6 |
| 3a | `phase1/boundaries`, structure only: the engine package `simcore`, 3–4 layers (O24), import contracts | 1 | this line | split `scripts/lint_standards.py` into one module per check first | no behaviour change; import-linter in the gate | Determinism | B19 (1), B19 (4) |
| 3b | `phase1/gates`, scoped to what the tile calls: frames as copies, validating constructors, the gate registry, the write window as a dev check (O8) | 3a | this line | `simcore` gate registry | every gate's rejection paths tested | Trust boundary, Determinism | |
| 4 | `phase1/verify`, slim: refine space and time separately; heat retrofitted; the resolution rule becomes the verification rule (D20) | 3b | this line | the harness | heat's order-of-accuracy test passes for the right reason | Physics and resolution | |
| 5a | `phase1/sim-clock` (O34): `Simulation`, tick (T3), 0.1 m truth, law list, field registry, intent log | 4, 3b | this line | a composition note | bit-identical replay; CPU time measured | Physics, Determinism, Performance | B2, B5 |
| 5b | `phase1/bodies`: bodies, `move`/`move_to`, vocabulary v1 | 5a | this line | the actor table | replay of a movement script | Determinism, Wire | |
| 6 | Fire as the ladder (2026-11-20; D30, T13, T17 superseded by `fire_model.md`, `fire_solid.md`): 6.0a data files after 5a and `subcell_solids.md` S0, 6.0b fuel objects, 6.1 the solid (R0, R1), 6.2–6.4 long term (fallback, 2026-11-20); fits within cited ranges, graded held out | 5a (6.0a), 5b | this line | flip `tests/test_cross_tier.py::test_a_fire_that_has_burned_its_fuel_stops_heating` red-first (6.1) | each rung's gates at three grids (tile §6.3); R0–R2.5 time-boxed, else the fallback | Physics, Determinism, Bio-faithful | fire burnout gap |
| 7 | `phase1/protocol` v0: `client_rendering.md` §4.1's and `tile_and_client.md` §3.3's messages, versioned; `boundaries.md` §5.3's handshake; shared fixtures (O59, O60, O61, O62, O63, O64, O65, O66, O67, O68, O69, O70, O71, O72, O73, O74); guest-join red gate | 5b, 6 (6.0b), 2, 0d | this line | `client/tests/fixtures/wire/` | both readers pass the fixtures | Wire, Trust, Concurrency, Determinism | B3, B14 |
| 8 | The tile: the alley, movement, the client drawing snapshots, the cell shader and the fuel-object pass (never colour alone; `client_objects.md`), golden screenshots per tier | 6, 7, 0d | this line | the alley scene | the exit scenario passes automatically, then a playtest | Client and rendering, Physics | B7 |
| 9 | Save v0: grid, scene, actor and pilots tables | 8 | this line | save fixture | round trip, golden save | Wire, Determinism | B4 |
| 10 | Heat-debt prototype (D28): the slice (VS5), before 8; then clinic (D27) | 2 | this line | `spikes/slice/` | verdict by 2026-12-18: fun or not, and why; before `spikes/slice/` is deleted, `src` coverage measured with and without its tests; `src` tests first if it drops | Client and rendering | |

**In parallel, off the path:**
- **The LLM spike (O20):** a throwaway `spikes/llm/` script, no Maxim: latency, tokens, cost, NPCs per local
  model (`docs/design/research/llm_spike.md`).
- **The agent line, as tests (O19),** against the scripted double behind the real worker channel, after steps 5a and 7: types,
  codec, `data/agents/` gates; the worker channel; `AgentPort`, the double, the membrane. Red-first tests:
  1. a hash probe in the worker's first frame (`-I` ignores `PYTHONHASHSEED`);
  2. the worker's environment (`npcs_and_sem.md` §6.6), probed, with a planted real-home read;
  3. the codec refuses a pickle;
  4. resume at the modelled landing tick, with a state digest that can go red;
  5. credit shares at two step rates, a strict red gate against pymaxim;
  6. a tool's duration comes from the host in world time, never `tool_dispatch.py:1419`'s wall clock.

  It owns the thinking lane (npcs §6.2) and stays in Phase 1 (O19). Checklist: `checklists.md`.
- **Real NPCs** wait for Maxim's stepped `think` (O15a, O29).

**Deferred to Phase 2 (D26, D29):** zones and vents, combustion per zone, pyrolysis, phase change, CSG, the lab. Save with agents: Phase 4. The clinic: §5.

## 3. Maxim (`origin/main` f0b1cea4)

**Status:** each id's is the roadmap's Phase 3 (O76): OD-I1, OD-I2, OD-I3 (absorbing OD-A13), OD-I4, OD-I5, OD-I6, OD-I7,
OD-I8.

**Exchanged:** `erratum_1.md` sent 2026-11-18 (OD-A20, OD-A21; OD-A19 withdrawn). Maxim's answer
(`response_4.md`): 1.4.0 planned March–May 2027; the world-seam front gate accepted.

**Phase 3 ids, by where Maxim put them** (detail: `docs/plans/reviews/maxim_side.md` §1):
- Tier A: OD-A1 (#1361), OD-A20 (declined), OD-A21 (#1361 Q1), OD-A2, OD-A3, OD-A4, OD-A8 (A3); OD-A5 (split with #1361); OD-A7 (A2, a gate item after 1.4.0); OD-A12 (A1,
  with #984); OD-A11, OD-A17 (A4, behind the front gate).
- Tier B: OD-A10, OD-A14, OD-A15 (B1, B3); OD-A16, OD-A18 (B2, #1150).
- Tier C: OD-H2 (C2), OD-H4 and OD-H5 (C5), OD-H6 (C3, disagreeing), OD-H1, OD-HX1, OD-HX5 (cautions).
- Not in it yet: OD-C11 (proposed, tile §9), OD-A6, OD-A9, OD-H3, OD-X1, OD-X2; OD-B1, OD-B2, OD-B3, OD-B4, OD-B5, OD-B6, OD-B7 (Exp 64a's
  prerequisites), OD-B8, OD-B9, OD-B10, OD-B11, OD-B12, OD-B13; OD-C1, OD-C2, OD-C3, OD-C4, OD-C5, OD-C6, OD-C7,
  OD-C8, OD-C9, OD-C10, OD-C12, OD-C13, OD-C14, OD-C15, OD-C16; OD-A22; OD-I9, OD-I10, OD-I11, OD-I12, OD-I13,
  OD-A23, OD-A24, OD-A25.
- Exit tests: OD-WC1, OD-EA4, OD-EA5, OD-EA6, OD-EA7, OD-EA9, OD-EA10, OD-EA11, OD-EA12, OD-EA14, OD-EA15, OD-EA16.

## 4. Decisions

Every decision, with its title, owning design and derived status, is in `docs/generated/decisions_index.md`,
generated from the decision records (`docs/design/records_layout.md` §6).

## 5. Open questions

### Open: boundaries §12
1. O23 (`simcore`).
2. O23.
3. O23.
4. O23.
5. O23.

### Open: world_model §12
1. D27.
2. D27.
3. D27.

### Open: npcs_and_sem §12.1
1. O14; the OS sandbox deferred to before guest sessions (O30).
2. O18.
3. O30.
4. O30.
5. O30; the slow tail and filler propensity after the LLM spike.
6. O16.
7. O17, with O26's mechanism.

### Open: tile §9
None: T14, T15, T16 and T18 decided.

### Open: client §10
None (T8–T12).

### Open: roadmap
1. Turn length: settle in the tile spec (0d).
2. The world server as a pip dependency of Maxim: Phase 3.
3. Copyright holder: still the owner's call.

**Still open elsewhere:** Windows NPCs before Phase 8 (`checklists.md`); whether F-S9's exit-test line is Phase 3's
checklist (`fold.md`).

## 6. Risks

- **Designing forever:** about 372,000 words against under 1,700 lines of code (`reviews/skeptic.md`). Answer:
  O22, tile first, O19.
- **Timing on a shared machine:** load passes 20 with concurrent sessions, so budgets gate CPU time, the minimum
  of N runs, never wall time (SEQ-S10).
