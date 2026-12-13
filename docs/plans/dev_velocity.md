# Development velocity: where the time goes and what to change (plan, 2026-12-12)

**What this is.** The owner asked how to speed up development: first a debug mode for playtests (speed, comments,
hotkeys), then anything else that would accelerate the work. Four read-only audits ran in parallel on `91120b1`: the
gate and CI, the review and records process, the client's iteration loop, and the simulation, content and NPC loop.
This plan carries their measurements, proposes what to build now, and puts four decisions to the owner. It rules
nothing; each decision becomes a decision record in the step that carries it out.

## 1. Where the time goes

Process costs hours, the gate costs minutes, and missing tools cost whole spikes. Figures marked † were rechecked by
the author against the tree; the rest come from the audits' reads of git history and CI logs.

**Review and records** (the last 60 merged PRs, #72–#132, 2026-11-24 to 2026-12-12):
- Median time from a PR's opening to its merge is 1.8 h. The long ones waited on people (hand-labelling, playtests),
  not on process.
- 120 of 275 non-merge commits (44%) are review reports or folds. Sampled branches spent 1 to 3.5 h of a 2 to 7 h span
  in a round and its deltas (#110, #112, #129, #132).
- `docs/design/reviews/` holds 77 directories, 12 MB, 1.65 M words†, against 9,702 lines of Python in `src/`†.
  Across the 60 PRs, review reports added 49,008 lines; `src/`, `client/` and `scripts/` added 8,546.
- About 19 of the 60 PRs changed no code and ran full rounds. The 2,313-word engine components note (#126) drew 26,764
  words of review: six lenses, then six again in the delta, though `docs/code_review.md` asks a delta to read only
  the folded lenses.
- Branches merged main into themselves 54 times†. The files those merges reconciled: `docs/roadmap.md` 27 times, the
  generated decisions index 20, a generated decisions log 8, the generated lessons file 7.
- Six commits only corrected hand-counted review counts; two renumbered ids that collided across branches.

**The gate** (CI run 49060218350 on main, the required `prepush (ubuntu-26.04, 3.12)` job):
- The gate step took 13 min 45 s. pytest took 780 s of it (95%): 6,143 passed and 9 xfailed, every tier, under
  `--cov`, in one process†. The standards lint took 29 s, mypy 7.5 s, the Godot check 6 s, everything else under a
  second together.
- pytest on the other jobs: 630 s (Ubuntu 3.14), 717 s (macOS 3.12), 357 s (macOS 3.14). Each prepush workflow took 17
  to 24 min of wall time over the last 30 runs. The golden workflow takes about 2 min and is never the critical path.
- The gate does no repeated work: one pytest run feeds both coverage and diff-cover.
- **A stale figure.** The note that a gate on the Mac mini takes about 2 min dates from 2026-11-21, when the suite was
  far smaller. Nobody has measured it since.

**Missing tools:**
- No headless way to run a scene and read results. Six physics spikes under `spikes/physics/` (about 8,700 lines)
  each built their own harness, queue and analysis; none imports `simcore`.
- No live client yet: `client/game/main.tscn` is one empty `Node3D`† and `simcore/host/server.py` has no entry
  point†. The game client is step 8 and protocol v0 is step 7. Seeing a shader change today means
  `scripts/golden_run.py`: about 30 to 60 s, from fixed cameras.
- A new golden can only come from CI's artifact: push, wait, download, copy, commit.
- The native-GL draw on the Windows PC that B40 asks for after each shader edit is rebuilt by hand every time; its
  script lives only on the PC.

## 2. Build now: no guarantee changes

Each item is a branch of its own unless noted, through the usual gate and review.

**V1. Profile the suite, then run it in parallel.**
- First, `--durations=30` on the gate's pytest line, so the next cut comes from a profile. No one can say today
  which modules hold the 780 s.
- Then pytest-xdist (`-n auto --dist loadgroup`), the Godot fixture tests pinned to one worker by `xdist_group`
  because their session fixture imports a project. The tests are already isolated for concurrent sessions
  (`tmp_path`, port 0, `tests/test_isolation.py`), which is what makes this cheap.
- Expected: 780 s to about 250 to 350 s on CI's 4 vCPU, 7 to 9 min off every required check; more on the mini's 12
  cores. **Unmeasured:** the branch measures before and after with one method, and reports the result as it is.
- Before relying on it, one run in shuffled order, to expose a hidden dependence on test order.
- Cost: a new dev dependency is a lock move (O32, B66): both lockfiles, the drift job, and the tooling tests that parse
  `scripts/prepush.sh`. Coverage merges across workers, so the floor and diff coverage mean what they meant.

**V2. The inner loop and the mini gate.**
- Write the inner-loop command into CLAUDE.md's Commands: `pytest -x --lf -q tests/test_<module>.py` at the default
  tiers; pytest-testmon for local use only, never in the gate, because it skips tests.
- `scripts/remote_gate.py` keeps the full log in the worktree instead of printing only its last 40 lines, so a
  failure deep in pytest's output isn't lost. Re-measure the mini's gate time and correct the stale figure.
- Profile `scripts/lint_standards.py` (29 s, now the largest step after pytest) before touching it.

**V3. Structured review findings, generated tables.**
- Each finding is a front-matter block: id, severity, `file::symbol`, status, and who set the status. A script
  generates each review README's tables and counts, and the fold commit's summary.
- It **strengthens** B23 (O25): whether a reviewer, not the author, set a status
  becomes checkable by script. Cost: one to two days; it extends
  `scripts/records.py` and `docs/design/records_layout.md`, so it takes that design's review lenses.

**V4. The roadmap as records.** `docs/roadmap.md` (13,464 words) becomes one file per `OD-` item and phase row, with
a generated index, as decisions and lessons already are. It removes the most frequent merge conflict. It extends the
existing guarantee and gives nothing up. Cost: one to two days, the same records machinery.

**V5. Owner questions before round 1.** A design branch collects its open questions for the owner in one batch before
its first review round. Rulings now arrive mid-round and each becomes its own commit and decision record (#123 drew
three within two hours). One line in `docs/code_review.md`; it saves an owner round-trip per design branch.

**V6. A headless scenario runner, a scene check, then sweeps.**
- `scripts/run_scenario.py`: build a world with `Simulation.from_documents`, step N ticks with scripted records,
  write one JSONL line per tick (region reductions, the bridge's instrument values, the `WorkCounters` every
  `TickReport` carries, the tick digest). It is a caller and changes no determinism; with the `Recorder` it can also
  write a log that replay checks. Its numbers are never a bar: physics it informs still ships with its closed-form
  and cross-grid tests. About 300 lines.
- A scene check: load a scene, build it at 0.2, 0.1 and 0.05 m, print the cell counts per region and every refusal.
  It carries §5's refusal. About 100 lines plus the refusal's tests and gate row.
- Sweeps over data files: each arm writes changed copies of the YAML and goes through the file gates, so it is a new
  run with its own document identity. **Every arm runs at 0.2 m and 0.1 m and reports whether the outcome class
  agrees**; tuning at one grid would break D20. Data is tuned freely; laws are not. About 150 lines.
- Profiling: the runner prints the work counters; a cProfile flag lives in the script, never in the clockless core.

**V7. Client tools that need no server.**
- A fixture viewer: a scene under `client/tests/` that loads the committed snapshot and fuel fixtures and switches
  tier, debug pass, yaw and cut-away while running, from parts `RenderStage` already has. 30 to 60 s per look
  becomes seconds, from every angle. About 150 to 250 lines of typed GDScript. Whether Godot 4.7.2 reloads a saved
  shader in a running scene is unverified: a probe in `tools/godot_probes/` settles it before anyone promises it.
- `scripts/update_goldens.sh`, already specified (`docs/design/client_rendering.md` §6.5) and assigned to step 8:
  render in the CI image locally. Under emulation on an Apple-silicon Mac it will be slow; the mini may suit it
  better. Measure first.
- `scripts/windows_draw.py`: the B40 native-GL draw as one command, its host taken from the environment as
  `OVERDRIVE_REMOTE` is, so no host name enters the tree. The owner must still be logged in on the PC.

## 3. Decisions for the owner: each gives something up

**A. Review effort scales with the diff.**
- What: a documents-only plan or note gets three lenses (Executor, Architecture, and its single most relevant
  situational lens) instead of every triggered lens. Delta rounds read only the lenses whose findings folded; the
  charter already says so and recent branches didn't do it, so that half is enforcement, not change. Lens reports
  capped near 800 words.
- Gives up: the rule that every triggered lens reads every design, and that Bio-faithful integration always reads
  one. Designs that change the architecture would keep their full set; this is for plans and notes.
- Recommendation: yes. 11.6 words of review per word of note, mostly SHOULD-FIX and NIT, is spending that buys little.

**B. A merge driver regenerates generated indexes.**
- What: `.gitattributes` routes each generated index through `scripts/records.py index` when branches merge.
- Gives up: CLAUDE.md's "that conflict is the detector" for id collisions. The collision itself is still caught:
  `scripts/lint_ids.py` fails on a duplicate decision id, lesson number, backlog row or roadmap id.
- Recommendation: yes, after V4. Collisions are detected twice today, and one detector costs a manual merge each time.

**C. Full review reports leave the tree.**
- What: the structured findings from V3 stay in the repo; the full lens reports go to the PR or an external archive.
- Gives up: the full reports in the repo ("Design reviews" in `docs/code_review.md`), `grep` over past reasoning, and
  the practice of committed reviews citing durable evidence beside them.
- Recommendation: leaning yes, and genuinely the owner's call. The reports are the project's audit trail, 170 times
  the size of `src/`; the findings and fold commits carry most of what a later reader needs, not all of it.

**D. A bot merges main into open branches.**
- What: a GitHub Action merges main into open `phaseN/` branches and regenerates indexes; the session reruns the gate.
- Gives up: the rule that nothing but a branch's own session touches it. The Action would be a new actor needing the
  owner's sign-off.
- Recommendation: not yet. Decide after V4 and B land; they may remove most of the need.

## 4. Requirements for the step 7 and step 8 plans

These need the host loop and the game client, so they are written into those steps' plans rather than built ahead of
a protocol that isn't frozen:
- **Time controls.** Pause, resume and the scale presets are designed (`docs/design/client_rendering.md` §3). Add a
  host-only single step while paused: one tick, or ten with a modifier. It changes nothing a replay reads, because
  the scale only changes how often the host calls `Simulation.step`.
- **Tick-keyed notes.** A `note` client message carrying text, the tick the client was showing (one sample behind the
  host, so it is sent, not inferred), the camera pose and tier, and what the pick (§5.6) finds under the cursor. The
  host appends it to a versioned sidecar beside the intent log and never reads it into the simulation. Notes stay out
  of the intent log, whose records are replay content. A one-key mark is a note with no text. Notes are playtest
  data: the playtest data decision applies (redacted copies only in the repo).
- **Jump to a note.** A replay opens a log, lists its notes, replays to a note's tick and restores its camera.
- **A bundle key** that packs the log, its documents, notes and screenshots: the bug report the standards ask for.
- **Debug keys** on the F row, because the letters are gameplay (F kindles; W, A, S, D, Q, E move and turn), as
  InputMap actions. Gameplay reads `_unhandled_input`, so a focused note box takes the keys first; opening it stops
  movement as focus loss does.
- **Debug is granted by the host,** by a launch flag that refuses debug requests, never by the client's build type;
  the client is untrusted, and with multiplayer coming (O155) the inspector's views follow
  `docs/design/npc_inspector.md` §5. Release exports strip the debug UI.
- **One launch command** that writes the 0600 token file `NetClient.token_from_environment` already reads.
- **Replay to frames:** a replayed log written out as snapshots the fixture viewer (V7) scrubs.

## 5. A gap found on the way

CLAUDE.md's rule that a thin feature be at least two cells of the 0.2 m grid thick (`docs/design/world_model.md`
§1.1) is checked nowhere†. `scene.py`, `geometry.py` and `imagination.py` do not test thickness, no test does, and
no backlog row or known gap names it; fuel recipes have a minimum slab thickness, but fuel objects are the rule's
exemption. Exposure is small today (one authored scene) and grows with content. The fix is
a refusal where primitives are made, for authored and imagined geometry, with every rejection path tested and a gate
row. V6's scene check carries it. Until that lands, a backlog row should name the gap.

## 6. Rejected

- **Reloading data into a running server.** There is no dev server yet, and a reload that kept the state would put two
  sets of documents under one log identity, which breaks tier-1 replay. Rerunning from tick 0 with V6 is the
  honest form.
- **Re-tuning from a checkpoint.** Branching actions from tick T works in memory today. Restoring with different
  documents needs a parent-run link in the log header (`docs/design/boundaries.md` §6), a contract change with its
  own design review. Revisit if a warm-up proves long, measured.
- **An inference cache that calls the model on a miss.** It would be a fourth mode where
  `docs/design/inference_placement.md` §4.2 allows three. Real NPCs arrive in Phase 4; a deterministic fake backend
  serves NPC work until then.
- **Weakening the gate for speed:** coverage on 3.14 only, the 0.05 m tier off PRs, testmon in the gate.
- **A scenario picker, faster headless client tests, a cached golden image, a committed notebook:** nothing to pick
  from yet; not profiled; not the critical path; a local notebook can import V6.

## 7. Order

1. V1's profile flag and V2, cheap and independent; then V1's xdist branch, with the lock move.
2. The owner's rulings on A, B and C.
3. V3 and V4 on the records machinery, then B.
4. V5 with A, in `docs/code_review.md`.
5. V6, carrying §5's refusal, and V7, alongside the work they serve.
6. §4 into the step 7 and step 8 plans when those are written.
