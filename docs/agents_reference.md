# Commands and layout

The reference half of `AGENTS.md` (O292): how to build, test and gate, and where everything lives. The rules stay in
`AGENTS.md`; this file holds no rule of its own.

## The game

Maxim Overdrive is a cyberpunk RPG set in **Maxim Prime**, where every NPC is a [Maxim](https://github.com/dennys246/Maxim)
agent (`pymaxim`) with a life it actually lived. This repo holds the **world server** (Python, authoritative) and,
from Phase 1, a **Godot 4 client** in `client/` that only draws snapshots and sends intents.

## Commands

```bash
python3.12 -m venv .venv && .venv/bin/pip install -c constraints/py3.12.txt -e '.[dev,maxim]'  # 3.12 or 3.14; both extras
.venv/bin/pytest -x --lf -q tests/test_<module>.py  # the inner loop: the module you touched, only its last failures
.venv/bin/pytest                            # 0.2 m and 0.1 m grids, several minutes; run the module you touched first
MAXIM_OVERDRIVE_ALL_TIERS=1 .venv/bin/pytest  # adds the 0.05 m verification grid (about ten minutes)
MAXIM_OVERDRIVE_GODOT=1 .venv/bin/pytest    # adds the Godot gate fixtures (about a minute; needs Godot)
MAXIM_OVERDRIVE_CHROME=1 .venv/bin/pytest   # adds stage 1c's page tests in the pinned headless Chrome (O198)
scripts/prepush.sh                          # the full gate: lint, types, standards, Godot, every tier, coverage, diff coverage
.venv/bin/python scripts/godot_check.py     # the gate's Godot step alone: pinned version, import, every script loads, client tests
OVERDRIVE_REMOTE=<ssh-alias> .venv/bin/python scripts/remote_gate.py --clone <session>-repo --python <abs python3.14> <branch>  # gate on the mini
```

pytest-testmon is not in the lock: the gate refuses a venv that holds it (`scripts/check_lock.py`), so use it only in a
venv of its own, never for the gate, which must not skip tests. The remote gate keeps its whole log in
`.remote_gate/<branch>.log` (`/` as `+`); `--workers` gives it fewer pytest workers when sessions share the mini. It
gates on 3.14 (O188).

`[maxim]` is optional for running the server, but the gate needs it: mypy checks the SEM bridge against Maxim's own
classes, and `tests/test_sem_compat.py` compares the mirror with whichever pymaxim is installed. The gate runs on the
locked pymaxim; the weekly drift job (`.github/workflows/drift.yml`) runs it against the newest release, and when a
release changes those classes that job turns red: update the mirror then, never pin the release away (O32). Every
worktree needs its own `.venv` (owner, 2026-12-22): a spawned NPC worker imports `simcore` from the venv's install, so
a venv borrowed from another checkout runs that checkout's code, which
`tests/test_agents_worker_seal.py::test_a_worker_runs_the_code_under_test` refuses.

Godot 4.7.2 is installed at `/Applications/Godot.app` (binary: `Contents/MacOS/Godot`); elsewhere set `GODOT`, or
install the pinned build with `ci/install_godot.sh` (CI does). The gate needs it: `scripts/godot_check.py` fails without
it, and its fixture tests (`tests/test_godot_gate_fixtures.py`, `slow`) run Godot under `MAXIM_OVERDRIVE_GODOT=1`; the
gate sets both switches. The golden job runs in Docker: `docker build --platform linux/amd64 -f
ci/godot-golden/Dockerfile -t overdrive-golden .`, then `ci/godot-golden/run.sh` in it (its header has the command); its
result counts only on CI (T12). `scripts/golden_run.py --out <dir> --no-xvfb` draws the same frames on a Mac and runs
the measured checks, advisory.

The gate also needs the pinned Chrome headless shell (`ci/chrome.env`, O198): `scripts/chrome.py` checks it and drives
it over its DevTools pipe. Install it once per machine with `ci/install_chrome.sh
"$HOME/.cache/maxim-overdrive/chrome/<CHROME_VERSION>"`, where the script looks by default, or set `CHROME`; the
remote gate passes `PATH`, `HOME`, `LANG` and `GODOT` but not `CHROME`, so the mini's gate uses its default install.
On a Linux whose AppArmor restricts user namespaces (Ubuntu 23.10 and later), Chrome's sandbox can't start until
`ci/chrome_apparmor.sh install <binary>` grants that one binary a namespace; CI runs it, and so must any such machine.

The gate's sealed-set tests need the pinned age (`ci/age.env`, B95): install it once per machine with
`ci/install_age.sh "$HOME/.cache/maxim-overdrive/age/<AGE_VERSION>"`, where `scripts/age_cli.py` looks by default, or
set `AGE`.

### The sealed set's key

The spec generator's sealed test set (AGENTS.md, "Sealed sets stay unread") is sealed by the owner into one age
archive, `spikes/specgen1b/sealed/test.tar.age`, with its `manifest.json` beside it (owner, 2026-12-30). Only the
owner's two commands read it, each run by the owner in their own terminal and printing counts and digests alone:
`scripts/score_sealed.py` and `scripts/seal_set.py`. No session runs either, and no session can decrypt the archive:

- **The owner's key** is a Secure Enclave key that asks for Touch ID at every decryption and can't leave the Mac
  that made it: `brew install age age-plugin-se`, then
  `age-plugin-se keygen --access-control=any-biometry -o ~/.agents/keys/sealed-se.txt`. That file holds only a
  reference to the enclave's key, so it is no secret, but it decrypts nothing on another machine and nothing
  without the owner's finger. Its `age1se1...` public key is a recipient.
- **The recovery key** is an ordinary age identity encrypted with a passphrase and kept offline, on the external
  drive, for a lost or replaced Mac: `age-keygen | age -p -o <drive>/sealed-recovery.age` (the public key is printed;
  it is the second recipient). Scoring with it asks for the passphrase first:
  `scripts/score_sealed.py --identity <drive>/sealed-recovery.age`, never `age -d` on the file, which prints the key.
- **Sealing**, once, in the sealing branch's worktree (both commands refuse a shell with no terminal, as a
  session's is): `scripts/score_sealed.py --baseline` splits the corpus fixture into the gate's half and the
  set's (`tests/fixtures/imagination/sealed_verdicts.json`), refusing unless the halves make the old fixture; commit
  that, then `scripts/seal_set.py --recipient <age1se1...> --recipient <age1...>` encrypts the set, writes the
  archive and manifest and stages the plaintext's removal, for the owner to commit. It refuses a file in the set that
  git ignores, which its removal would leave in the clear, and a set it could not read back.
- **Scoring**, whenever the validator changes or before a rescore:
  `scripts/score_sealed.py --identity ~/.agents/keys/sealed-se.txt` (Touch ID) checks the archive against its
  manifest and the set's verdicts against their baseline.

This stops an accidental read, by an agent or an ordinary gate run. It is not secrecy: the repository is public and
its history keeps the plaintext (known gap `sealed-set-plaintext-in-public-history`).

## Layout

- `src/simcore/`: the engine, in layers that import only downward (`docs/design/boundaries.md` O24; the contracts are
  `[tool.importlinter]` in `pyproject.toml`): game > host | verify > protocol > adapters > core
- `src/simcore/core/` (the sealed core: no IO, no clock, no `maxim`): `checks.py` (every untrusted number becomes a
  finite float or a whole number there, and every mapping is held to its reader's keys, `known_keys`, or is refused;
  `shown`, the bounded echo; `entity_key`, Maxim's name rule; `identity_key`, no `:`), `refusals.py` (the append-only
  refusal codes every refusal carries), `schema.py` (one declarative schema per data format, the one reader that applies
  it, versions and migrations), `digest.py` (`sha256/c14n-1:` digests), `fields.py` (the field registry: each field's
  declared writers, each input's one resolver; its artifact is `docs/generated/fields.md`), `geometry.py` (where cells
  are: spacing, shape, the micrometre rule), `materials.py` (the material table's types), `readonly.py` (arrays nothing
  can make writable), `limits.py` (`ActionLimits`), `writers.py` (writers as tokens their owners claim, and the gate:
  who may read and write inside the window), `window.py` (the window's lifecycle: one owner, commit or roll back),
  `grid.py` (cells: one array per registry cell field, `region_id` each cell's one owner, read-only at rest, written
  only inside `writing()`), `regions.py` (the region table's rows, the one rule for a region's name, and the next
  row's id), `topology.py` (the one owner of world edits:
  paint, name and destroy requests, applied per batch), `scene.py` (authoring in metres; `constructing`, construction's
  window), `law.py` (what a law is: cadence, reads, writes, `step`), `stepping.py` (the substep loop), `heat.py` and
  `damage/` (the laws, one module each, and damage's load resolvers; no law imports another), `exposure.py`
  (`source_exposure`: which value of each heat source stood each tick), `deposit.py` (where a source's power lands, and
  its caches), `reductions.py` (region readings observers take), `physics.py` (the law tuple and `Physics`, its
  orchestrator, which runs each law as itself and holds each law's caches), `work.py` (the work counters), `intents.py`
  (typed actions, stage-1 parsing and the log record), `frames.py` (published frames and the `Observation` protocol
  observers read), `world.py` (the cell state: the grid, heat sources and the world's window), `simulation.py`
  (`Simulation`, the integer clock, `step` and its one window per tick, frame publication), `world_of_inputs.py`
  (construction from a world's inputs, and a restore's documents checked against its run's), `config.py` (`SimConfig`,
  the truth constants), `tick_digest.py` (the per-tick `sha256/raw-4` digest every `TickReport` carries),
  `checkpoint.py` (a loaded state, which `Simulation.restore` adopts at its own tick), `inputs.py` (a world's
  documents read by their formats, and their `Identity`; not `fields.INPUTS`), `applier.py` (stage 2: the
  only code that applies an action, inside the step's window), `imagination.py` (imagined objects as validated specs
  that become cells), `stimuli/` (the SEM stimulus contract's core half: `lanes.py`, row lanes' keys and per-tick
  digests, `sem_stimuli.md` §5), `acts.py` (action vocabulary v1's body and held acts, stage 1), `lines.py` (`join`,
  `leave` and the agent lifecycle lines), `items.py` and `kindle.py` (items and pilots as tables a window commits),
  `walk.py` (the blocked predicate, sliding, the walk grid and A\*), and `body/` (5b: the body's formats, its store,
  `world.py` the body state a tick drafts, `stage2.py` and `held.py` its acts' stage 2, `motion.py` step 2,
  `paths.py` reach and planning, `part.py` the frame's bodies part, `digest_rows.py` digest members 6, 7 and 9)
- `src/simcore/adapters/`: `loaders.py` (the file gates: material table, action limits, strict YAML, and `DataPath`,
  the only kind of path the game's data locator hands out) and
  `sem/bridge.py` (the membrane's gate half: environment regions as Maxim SEM Entities, reading frames and writing
  through a submit-and-step `Port`; with `simcore.host.agent_worker`, the NPC worker's entry, one of the two engine
  modules that import `maxim`, boundaries §8.1)
- `src/simcore/protocol/`: what the client receives: `tiers.py` (rig profiles as rendering tiers, no physics),
  `encoding.py` (`snapshot` of a published frame, display quantization), `strict_json.py` (the wire's one JSON
  parser: integers below 2⁵³, no repeated keys), `messages.py` (decode and stage 1 of client messages),
  `catalogue.py`, `frame_header.py` and `grammar.py` (the cell frame and its extension rule), `replies.py`
  (`welcome`, `error`) and `registry.py` (its artifact is `docs/generated/protocol.md`); the golden fixtures, which
  the Godot decoders read too, are `client/tests/fixtures/wire/`, made by `scripts/wire_fixtures.py`
- `src/simcore/host/`: the process that owns the world and talks to clients: `tokens.py` (per-launch tokens),
  `sessions.py` (sessions, `TimeAuthority`, `HostOnly`), `server.py` (the WebSocket handshake, boundaries §5.3),
  `intent_log.py` (the intent log's format and its reader; sim_core §14), `log_header.py` (its header),
  `intent_log_v0.py` and `intent_log_v1.py` (older versions' frozen forms and migrations), `lane_chains.py` (the
  log's lane chains), `log_step.py` (a logged tick, stepped, and how it ended), `recorder.py` (`Recorder`, its writer),
  `replay.py` (tier-1 replay: a log against the world its documents build) and `environment.py` (the recording
  environment a header reports)
- `src/simcore/verify/`: the verification harness (`docs/design/verify_harness.md`): convergence studies, agreement
  across grids, bands and splitting. It measures callables and imports nothing from the engine; only tests use it
- `src/maxim_overdrive/`: the game. `data.py` says where its data lives (`data/rigs/`, `data/materials/`,
  `data/world/`) and loads it
- `client/`: the Godot 4.7.2 client (`docs/design/client_rendering.md` §7): `addons/engine/` (the engine half;
  `render/` holds the cell raymarch shader and its inputs, `net/` the wire decoders and `NetClient`), `game/` (this
  game: tiers, palette, cut-away walls), `tests/` (`run.gd` the runner, `unit/`, `load_all.gd`, `support/`, the snapshot `fixtures/`, the golden and
  cut-away scenes and `goldens/`);
  `tools/godot_probes/`: the §9 probes, a separate Godot project rerun on an upgrade (B26); `ci/`: the Godot pin
  (`godot.env`), `install_godot.sh`, the Chrome pin (`chrome.env`), `install_chrome.sh`, `chrome_apparmor.sh` and the
  golden image (`godot-golden/`)
- `scripts/`: `prepush.sh` (the gate), `lint_standards.py` (with one `lint_*.py` module per check, the input sources
  in `lint_inputs.py` and the gate registry's check in `lint_gates.py`, over its rows in `gate_rows.py` and
  `gate_rows_bodies.py`, among them),
  `check_lock.py`, `godot_check.py` (the gate's Godot step), `chrome.py` (the gate's pinned headless Chrome), `golden_run.py` (the golden job), `golden_compare.py` (the golden
  tolerance), `golden_measures.py` (the cut-away, never-colour-alone and tier checks), `client_fixtures.py` (the
  snapshot fixtures) and `digest_numbers.py` (its artifact is `docs/generated/digest_numbers.md`, the numbers digest
  member 5 writes, which `lint_digest_numbers.py` holds against the base); `constraints/`: the lockfiles
- `conftest.py` (the root one) loads `tests/_hypothesis_profile.py`, the one Hypothesis profile every test runs
  under, and refuses a test that leaves it (O193)
- `docs/code_review.md`: the pre-push review charter. `docs/standards_backlog.md`: rules waiting for a check
- `docs/maxim_upstream/`: drafts that belong in the Maxim repo (the Exp 64 pre-registration)
- `docs/lessons_maxim_in_games.md`: what building this game teaches about applying Maxim to games, kept current
