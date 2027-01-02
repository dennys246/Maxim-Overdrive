# AGENTS.md

Every coding agent's instructions in this repository, whatever its provider (owner, 2026-12-28, O292). Read it whole:
its last line is `End of AGENTS.md`, and a copy that stops before it was cut off by your tool, so open the file and
read the rest before you act.

Read these first: `docs/architecture.md` (the design and why), `docs/roadmap.md` (phases, exit tests, standing rules)
and `docs/book_to_world.md` (the book-to-world plan).

## First principle: brutal honesty

This comes before every other rule in this file. The owner wants the truth, not comfort, and engineering this
serious depends on it.

- **No sycophancy, no sugar-coating.** Say what is true, including when it's unwelcome, when it contradicts the
  owner, and when it shows your own earlier work was wrong. Don't praise an idea to be agreeable: agree when you
  agree, and say why.
- **Raise a problem the moment you see it.** Tell the owner in plain words what's wrong, how bad it is, and what
  fixing it costs. Never sweep it under the rug: no silent deferral, no burying it at the end of a long message,
  no quietly choosing the smaller fix.
- **Report results exactly as they are.** Failing tests with their output, skipped steps, numbers that came out
  worse than claimed, claims that turned out false. "Done" means done and verified, and anything less is named for
  what it is. A correction of your own earlier claim goes first in a message, not last.
- **Disagree when you disagree.** Give the reasons and the evidence, then do what the owner decides, and record the
  decision.

## Commands and layout

Read `docs/agents_reference.md` before your first command: the install, test and gate commands, the Godot and Chrome
pins, the map of every package and what the game is. Every worktree needs its own `.venv` (owner, 2026-12-22).

## Rules that matter here

- **The verification rule** is stated in `docs/design/world_model.md` §1.1, its one owner; follow it there. Every
  machine simulates one truth; rig profiles are rendering tiers only, with no physics
  (world_model D20). Any new physics ships with a closed-form test, through `simcore.verify` with space and time
  refined apart (`tests/test_heat.py` is the pattern), and a cross-grid test (`tests/test_cross_tier.py`), whose
  scenarios refine space alone at the fixed physics step and are held time-converged (`docs/design/sim_core.md` §11
  bar 2b). If a cross-grid test fails, fix the physics; never loosen the test to pass.
- Author scenes in metres. Keep physics parameters per unit volume. Deposit energy by exact cell average or volume
  overlap, never by whether the cell centre is inside.
- **Reconstruct, decide at the point, integrate upward** (owner: `docs/design/world_model.md` §3). Never apply a threshold or a non-linear law to a cell's
  mean when the outcome depends on structure inside the cell: averaging then thresholding is not thresholding then
  averaging, and the difference grows with the cell size. Reconstruct the sub-cell profile (from neighbours, or a
  surface model sized in metres), evaluate the law on it, and integrate over the cell. Every consumer reads at its
  own scale: NPC sensors as reductions over volumes in metres, zones as integrals, the client at its own level of
  detail; none of them reads "a cell". Fineness is spent where the gradients are. Binary outcomes (breached,
  ignited) keep a band near their threshold however fine the cells are, so they are gated with an outcome margin.
- Thin features must be at least two cells of the coarsest verification grid (0.2 m) thick (fuel objects excepted,
  `docs/design/world_model.md` §1.1).
- The world server is authoritative. The client never computes anything that feeds back into the world; it may add
  purely visual effects.
- The SEM bridge uses Maxim's frozen types (`SensorReading`, `ModulatorResult`, `AffordanceSchema`, `Entity`).
  `simcore/adapters/sem/_compat.py` mirrors the three dataclasses field for field, with the same flags and slots
  (`tests/test_sem_compat.py` holds it to that); without pymaxim there is no `Entity`, and `to_maxim_entity` refuses.
  Don't add fields Maxim doesn't have.
- Imagined objects enter only as `imagine` records, through `simcore.core.imagination.parse` (stage 1) and
  `imagination.judge` (stage 2), which validate them. Never write cells directly from LLM output.
- Actions change cells through `simcore.core.applier`, an imagined object as an `imagine` record whose stage 2 is
  `simcore.core.imagination.judge`. Only `Simulation.step` moves time, as an integer tick (seconds are derived), and
  it owns the write window, one per tick. Every write happens inside the write window, as a writer the field registry
  declares, holding its token. The SEM membrane is handed a port and a frame view, never the simulation, and the
  import contracts and the ownership scans hold it to them.
- Record known gaps (physics, performance or trust boundary) in `docs/known_gaps/`, one file per gap and its one
  owner, with numbers, instead of hiding them; `docs/known_gaps.md` is generated from them.

## Engineering standards

Treat this as a serious engineering project from the first commit. Each rule's guard is its row, under the rule's bold
title, in `docs/standards_guards.md`, naming the check that enforces it, or, for a rule held only by review or attention
today, a row in `docs/standards_backlog/` (one file per row; `docs/standards_backlog.md` is generated), so the gap is
visible. A document is not a check: a rule guarded only by `docs/` must cite a backlog row too.
`scripts/lint_standards.py` fails if a rule loses its guard, and prints how many rules a check enforces and how many
only review holds.

### Fix root causes

- **No band-aids.** Fix the root cause, even when that means stepping back and refactoring. A band-aid is anything
  that hides a symptom: a special case, a swallowed exception, a flag that routes around broken behaviour, a
  loosened tolerance, a fix that has to be repeated at each call site. If the root fix is bigger than the task, stop,
  describe the root cause and the scope of the real fix, and ask. Never quietly pick the smaller fix.
- **The one exemption: a marked, scheduled band-aid.** Allowed only when the plan already has a moment that removes
  it. Mark it in the code as `TEMPORARY(phaseN[/step]): <why, and what the real fix is>`, and list its file under
  that phase in `docs/roadmap.md`. The lint fails on a marker with no reason, an unknown or finished phase, or a file
  the phase doesn't list, so every open band-aid shows in the roadmap. A finding with no code to mark is deferred as
  a backlog row or a known gap instead. A document holds neither markers nor pragmas; it quotes them in a Markdown
  code span or code block.
- **When debugging stalls, audit the layer beneath.** If two explanations for a bad result have died, stop
  generating a third. Check what else changed, and whether the action you commanded actually happened (did the fire
  actually get added, did the message actually arrive) before theorizing about the sensor.

### Testing

- **Every behaviour change ships with its tests in the same commit.** A bug fix starts with a test that reproduces the
  bug and fails.
- **Critical functionality is tested exhaustively, by kind.** Physics: a closed-form test and a cross-grid test.
  Trust boundaries (protocol, intents, `simcore.core.imagination`, every loader): every rejection path, aiming at
  100% branch coverage, and a row in the gate registry. Wire and save formats: a round trip plus committed golden
  fixtures. Determinism: a bit-identical rerun.
- **Coverage only ratchets up.** Branch coverage must stay above `fail_under` in `pyproject.toml`; raise the floor
  when coverage rises, never lower it. Coverage measures `src/` and `scripts/`. Lines changed on a branch must be at
  least 95% covered. A `pragma: no cover` must say why (`# pragma: no cover - <why>`), and reviewers question it.
- **Prove a guard by deleting what it guards.** Before claiming a test protects something, break the mechanism and
  watch the test go red, and say so in the commit message. A test that cannot fail is a BLOCKER.
- **Known-broken behaviour gets a strict red gate,** `pytest.mark.xfail(strict=True)` with a reason and the
  narrowest `raises=`, never `skip`, and never `strict=False`. Without `raises=`, any exception counts as the
  expected failure (a missing module, a renamed function), so the gate can stay green without ever reaching the bar
  it names; a precondition the gate needs raises something other than its `raises=` type. When the fix lands the
  gate flips and must be removed. Warnings are errors.
- **Every outcome bar on physics or NPC behaviour is one of three kinds** (owner, 2026-11-21). Process bars (coverage,
  sizes, word budgets) and determinism (bit-identical) are not. **Verification:** the code solves the equations we
  wrote, against a closed form, an oracle (FDS) or another grid. It is required now and is never a future bar: a miss
  never waits on Maxim, and is a strict red gate plus a Known gap with its numbers, fixed in a named step of this
  repo, which may be a later phase (owner, 2026-11-21, A1 and D1). **Validation:** the equations describe reality,
  against cited data; a miss ships as a Known gap with its numbers. **Perception and learning:** an NPC senses and
  learns the regularity; it may be a future bar. No band ever loosens. A bar written from now on is derived from its
  source's error (a closed form's from the scheme's error at the spacing, an oracle's spread, an experiment's
  scatter), never a round number, and is written before the measurement; older round-number bars are listed in B30,
  and re-deriving one never widens it without the owner's ruling.
- **A future bar is tracked, never dropped** (owner, 2026-11-21). A perception or learning bar that Maxim can't meet
  yet becomes a strict red gate whose reason names the Phase 3 item (and its issue once filed), a Phase 3 row in
  `docs/roadmap.md` with the trigger that flips it, and evidence that isolates the cause: a separate, passing test
  that what our membrane hands Maxim (the values the bridge emits, on the clock it uses) carries the stimulus, and a
  note in the Phase 3 row citing the Maxim plan or brief that path is driven by. Without both it is our bug. When the
  fix lands the gate flips and the test reruns at the original bar. Verification, determinism and a test's ability to
  fail are never future bars.
- **Property tests for invariants over input spaces** (Hypothesis): physics conservation, protocol round trips,
  validators that never crash on any input.
- **Tests are deterministic and fast.** No sleeps, wall clock, real network beyond localhost, or LLM calls in tests.
  Every Hypothesis test draws fixed examples, under the one profile the root `conftest.py` loads (O193). Mark anything
  over a few seconds `slow` and gate it behind a tier variable.

### Review before push

- **Every branch that changes code gets a pre-push review round:** parallel independent readers, always Executor,
  Architecture and Wire integrity, plus each situational lens the diff triggers (Physics and resolution, Trust
  boundary, Performance, Client and rendering, Bio-faithful integration, Determinism and replay, Concurrency and
  lanes). Findings are BLOCKER, SHOULD-FIX or NIT with a `file::symbol` and a failure scenario. They are folded into
  the same branch before hand-off, with delta rounds after code folds. The hand-off note carries the round summary.
  Charter: `docs/code_review.md`.
- **A design that changes the architecture is reviewed before code,** on its design document, and Bio-faithful
  integration is always one of its lenses. Each lens's findings are kept in `docs/design/reviews/`.
- **A design document holds the contract** (owner, 2026-11-21): quantities, units, sites, cadence, versions, leak
  rules, formats and the interfaces between modules. The test: if another module depends on a value, it is contract
  and stays in the design, where a number may read "measured at step N". A mechanism nothing else depends on and
  only running can check (a test plant's size, a mesh's lifetime) goes to its build step's checklist as a test to
  write, citing the design section it serves. Laws stay simple and swappable behind the contract.
- **One owner per contract** (owner, 2026-11-21). Each contract (a format, interface, closed vocabulary or rule that
  another module depends on) is stated in exactly one section of one design document, its owner. Every other
  document links to that section and never restates it, so an edit can't leave a stale copy behind. Decision tables
  and fold tables are kept in `docs/design/reviews/` and indexes, not inside design documents, so design budgets go to
  contract. When a change touches a contract stated in two places, move it to one owner in the same branch.
- **Review finds; it doesn't design** (owner, 2026-11-21). A finding is a defect and its failure scenario. A fix a
  reviewer proposes is marked verified, with what they ran, or unverified, and the author verifies it before folding.
  A delta round reviews the diff. When a second paper round on a design finds new blockers in text the folds added,
  the rounds stop: with the owner's acceptance, mechanism findings move to the build steps, each deferred by a
  reviewer with its step as the trigger, while contract blockers still fold or the owner overrules them. The charter
  holds the procedure (`docs/code_review.md`).
- **A reviewer, not the author, sets each finding's fold status** (owner, 2026-11-17, O25): `fixed`, `deferred`
  (named, with a reason and a trigger), `rejected` (with a reason) or `open`, read from the tree, not from the
  author's claim. A status the author sets (after the owner decides, say) is marked as the author's. Fold tables
  overstated five times before this rule.
- **Documents have a word budget** (owner, 2026-11-17, O22): an existing design document doesn't grow; a new one is
  at most 6,000 words, a plan at most 2,500, a review report at most 3,000. Generated files have no budget of their
  own; each record family has a per-record budget (`docs/design/records_layout.md` §6). Cut or move text rather than
  raise a limit.
- **`scripts/prepush.sh` must print `prepush: PASS <sha>` for the exact commit handed over.** It refuses a dirty
  tree (`ALLOW_DIRTY=1` checks work in progress but says the result doesn't count). Rerun it after every fold.

### Game engineering

- **Determinism.** The same scene, grid spacing and intents give bit-identical state on one machine. Across machines
  only the outcome class is promised, as across grid spacings. The world's randomness, when it arrives, comes from
  one seeded `numpy.random.Generator` owned by `World`; every NPC stream is keyed by stable identity from the same
  run seed, never by spawn order, as `docs/design/npcs_and_sem.md` §3.4, its one owner, says. Time
  comes from `Simulation.step`'s integer tick, never the wall clock. No builtin `hash()` in the simulation.
- **Replays are first-class.** The intent log plus the scene, the data files and the grid spacing reproduce any
  session's world, bit for bit on the recording environment; the agents need a tier-2 rerun
  (`docs/design/boundaries.md` §6.2, §6.3). It is the bug report, the regression test and the save format's backbone.
- **Every format is versioned:** wire protocol, saves, scene files and every data file. Readers refuse versions they
  don't know, loudly. Old fixtures stay committed, and a format change that breaks one needs a migration or a version
  bump.
- **The client is untrusted input.** Every intent is validated at the protocol layer. Malformed input gets an error
  reply, never a crash or a half-applied change. The server binds to 127.0.0.1, refuses any handshake carrying an
  `Origin` header, and requires the per-launch token (owner: `docs/design/boundaries.md` §5.3). Imagined and authored geometry is validated where primitives
  are made. Only the file gates read input, and nothing unpickles.
- **Performance has budgets, measured, not guessed:** turn time and snapshot size per profile, with a regression gate.
  Optimize only from a profile.
- **Client standards (Godot).** The engine version is pinned (4.7.2), and an upgrade is its own branch. GDScript is
  fully typed, with typed-GDScript warnings as errors. Visuals come from snapshot channels, not art. State is never
  shown by colour alone (cracks also change shape and shading, glow also changes brightness).
- **Exit tests are automated where they can be:** a scripted scenario plus golden screenshots per profile, then a
  human playtest. Goldens are recorded only in the Linux CI image; the Windows job is held to them (O169).
- **Dependencies are locked** (owner, 2026-11-18, O32, O33): Python 3.12 or later; the gate and CI install from
  `constraints/py<version>.txt`, and the gate refuses an environment that differs from it. A scheduled job runs the
  gate unpinned, so upstream drift shows on a schedule instead of turning every branch red; its failure means
  regenerate the lock or update the SEM mirror, never loosen a test. Only that job may skip the check. Both lockfiles
  resolve one numerical stack, and replay goldens are recorded on it; a regeneration that splits them is a decision.
- **Data and assets.** Tunables live in `data/` YAML, not code, and every data file loads and validates in a test.
  Every non-code asset is listed with its source and licence before it is committed. Never commit the Steamworks SDK,
  licensed third-party assets or `.env` files.

### Code

- **Lint, format and type-check clean:** ruff (rules in `pyproject.toml`), and mypy strict on `src/` and
  `scripts/` with test bodies checked too.
- **No silent exception swallows.** Catch the narrowest type, and handle it by reporting or re-raising. A handler
  that quietly returns a fallback is a swallow too.
- **Separation of concerns; no god functions.** Every module, class and function has one job and one reason to
  change. A function either decides or does; orchestration reads as a short list of named steps, and each step lives
  where its concern lives. Once the boundaries design lands, packages import only downward through its layers. No
  check can see a mixed concern, so review holds this and the size tripwires below only catch its symptoms; the
  layers are checked, and so are the writers.
- **Flow runs one way: declared, ordered writers, and one resolver per input kind** (owner, 2026-11-21). Inputs
  never write outcomes, every write to a field is declared, every input kind (each kind of damage, say) resolves in
  one law, and laws couple only through fields. The contract is stated in `docs/design/sim_core.md` §5.1, its one
  owner; follow it there.
- **Size tripwires.** Hard limits in `src/` and `scripts/`: a 40-line function body (code lines: the docstring,
  comments and blank lines don't count), a 500-line module and 12 public methods per class, properties included
  (`[tool.maxim_overdrive.size_limits]`). Ruff caps cyclomatic complexity at 10, plus branches, returns and
  statements, in `tests/` too (tests waive only the statement count). Code that reaches a limit is split along a
  responsibility, never cut at the line count, and never silenced with a `noqa` or a ruff config. The limits only
  tighten; the ratchet compares with the base branch, and until the base carries the table the lint says it has
  nothing to compare.
- **Push invariants into types.** A collaborator that must be passed is a required keyword-only parameter, so
  forgetting it is a `TypeError`, not a silent no-op. Prefer frozen dataclasses for anything that crosses a wire or
  is persisted.
- **A fix ships with a caller.** New code with no caller on the shipped path is capability, not a fix. A claim about
  what works is measured on the shipped path, and the commit says where.

### Working

- **Branches and commits.** Work on `phaseN/<step>` branches with clear, signed commits. Never bypass signing or
  hooks. A session may push its own `phaseN/<step>` branch to keep that branch's draft PR current (owner, 2026-11-17).
  It never pushes `main`, never force-pushes, never pushes another session's branch, and never merges: the owner
  reviews and merges.
  **When signing fails** (the passphrase prompt timed out or was cancelled), try once more: the first attempt often
  only raises the prompt. If the second fails too, stop and ask the owner to answer the prompt; they're probably in
  another window. Don't retry beyond that, and don't change the GPG cache settings. Keep working on anything that
  doesn't need a commit, and say what's waiting.
- **CI reruns need the owner's go** (owner, 2026-12-28, O292). No session reruns any workflow, by `gh run rerun` or
  from GitHub's site, even after a capacity cancel: it reports the cancel and waits.
- **Stack dependent branches with GitHub alone** (owner, 2026-12-19, O238). A branch built on another unmerged
  branch is created from it, and its PR's base is that parent branch, so the PR shows only its own diff. No stacking
  tool (Graphite, git-town, `gh stack`): they restack by rebase and force-push. A child takes a moved parent by
  merging it in, never by rebase. When the parent merges, the child retargets its PR to `main`
  (`gh pr edit <n> --base main`), merges `origin/main` and regenerates any conflicting index with
  `scripts/records.py index`. A stacked parent merges with a merge commit, never squash or rebase, or its child's
  history no longer matches. Stack only real dependencies; independent work branches from `main`.
- **Assume other agents are working in this repository right now.** Several sessions run at once, so each one works
  only in its own worktree, on its own branch: `git worktree add .worktrees/<name> -b phaseN/<step>`. The main
  checkout is the owner's and stays on `main`; no session edits, commits or runs the gate there, and none touches
  another session's worktree, branch or files. Git state that worktrees share is shared: never a bare `git stash` or
  `git stash pop` (set work aside with a WIP commit on your own branch), and never prune, delete, reset, rebase or
  force-move a branch or worktree you didn't create. Before deleting or overwriting anything, look at it: it may be
  another session's work in progress. Never `pip install` into a venv another worktree uses: an editable install
  points it at one checkout, so it would change what every session imports. Make your worktree its own `.venv`
  instead. Nothing a session runs may collide with another's: tests and tools write only inside their worktree or
  pytest's `tmp_path`, never to a fixed temp path or the home directory; servers in tests bind port 0; in `tests/`
  and `scripts/` a process is started only at the sites `tests/test_isolation.py::ALLOWED_SPAWNS` names, in any
  spelling (aliases, `os.system`, `os.exec*`, `asyncio` subprocesses), each with an explicit environment, and Godot
  only through `godot_check.run_godot` with `godot_env(home)`, which moves HOME, XDG and APPDATA into the work
  directory; and tests run git only through `tests/_gitutil.py`, so an inherited `GIT_DIR` can't point them at someone else's
  repository.
  The gate refuses `main` and the main checkout; only GitHub Actions, whose clone is fresh, is exempt, and its PASS
  line says so.
- **Sealed sets stay unread** (owner, 2026-12-18; written here by O292). The spec generator's sealed test set (its
  test labels and test runs, under `spikes/specgen1b/`) is never read, listed, searched, diffed, opened, exported or
  decrypted, in the working tree or at any commit, unless the owner says so in the turn: one read spoils it for good.
  Every search, and every git command that prints file content (grep, diff, log with patches, show), excludes the
  tree: `rg -g '!spikes/specgen1b'`, `grep -r --exclude-dir=specgen1b`, or a git pathspec `-- . ':!spikes/specgen1b'`.
  Only the owner's two commands read it, `scripts/score_sealed.py` and `scripts/seal_set.py`, which the owner runs
  from their own terminal and which print counts and digests alone; the gate's corpus check skips it, and once sealed
  it is an archive only the owner's keys decrypt, one behind Touch ID, one offline (`docs/agents_reference.md`, "The
  sealed set's key"). The committed `.ignore` keeps rg-based tools out of its folders.
- **One instructions file** (owner, 2026-12-28, O292): `AGENTS.md` alone, read by every provider. No `GEMINI.md`,
  `.cursorrules`, `.rules`, Copilot instructions file or other `CLAUDE.md` anywhere in the tree, since a tool that finds
  one reads it instead of `AGENTS.md`, or beside it. Claude Code reads `CLAUDE.md` in place of `AGENTS.md`, so the root
  keeps one holding the single line `@AGENTS.md`, which imports this file, and nothing more. The file stays under its
  byte ceiling and ends with its marker; reference text moves to `docs/agents_reference.md`, never a rule.
- **Keep Maxim untouched from here.** Anything that needs a Maxim change goes under Phase 3 in `docs/roadmap.md` and
  follows Maxim's own process, which depends on the kind of change: a sub-plan or a change to Maxim's `src/` gets a
  three-lens review before its PR opens (Maxim `CONTRIBUTING.md`); a new experiment gets a pre-registration, a
  four-lens design review and a ledger entry (Maxim `CLAUDE.md`). Game runs never go on Maxim's results ledger.
- **Run Maxim when integration needs it** (owner, 2026-11-22). When a design, lesson or pushback depends on what
  Maxim does, fetch its `origin/main` and run its code (its tests, a backend, a probe) rather than inferring from its
  documents, and cite the run: the version or commit, what ran, and the result. Run it from its own clone or worktree
  with its own venv, never one another session uses, and never commit, push or edit Maxim's tree. A run makes no
  outward request it didn't intend: point every client's fallback endpoint at a closed local port first.
- **Push back on Maxim where the game shows it's wrong.** Guiding Maxim through a real application is a pillar goal
  of this project. When the game's evidence contradicts a Maxim plan, decision, default or assumption (a clock, a
  deferred trigger, a recorded rationale), propose the change in Maxim. Name the decision you're arguing against,
  bring the evidence from here (numbers, a failing scenario, a review finding), and go through Maxim's own process.
  Never work around it in this repo, and never stay quiet because the decision was recorded. Each proposal is an
  item under Phase 3 in `docs/roadmap.md`, with its draft in `docs/maxim_upstream/` when it needs one.
- **Search Maxim before proposing to it.** Before any proposal, ask or design that depends on what Maxim has or plans,
  read Maxim's `origin/main` (fetched, never its stale working tree) for the topic: `docs/plans/`, `DECISIONS.md`,
  the relevant `src/` and the open plans' scopes. The proposal cites what was found, or says "searched, nothing
  found" with the terms searched. An ask that duplicates a plan Maxim already has becomes a question to that plan,
  not a new item.
- **Record lessons as they're learned.** Whenever the work teaches something about putting Maxim into a game (a
  finding, a measurement, a pushback, a design reversal), add or update an entry in `docs/lessons/`, one file per
  lesson (`docs/lessons_maxim_in_games.md` is generated from them), in the same commit as the work that taught it,
  with its evidence and its consequence. Don't save lessons for a session's wrap-up: a lesson that lives only in a
  conversation is lost. This file is the seed of an engine's documentation and the evidence base for pushbacks to
  Maxim.
- **A record id names one record** (owner, 2026-11-23, O200): ids are minted, their collisions detected and
  renumbered as `docs/design/records_layout.md` §5, its one owner, says, and indexes regenerated as its §6 says;
  follow them there.
- **No personal details in the tree.** The repository is public, and so are CI's logs. No file holds a path under a
  home directory (`/Users/<name>`, `/home/<name>`, a session scratchpad's dash-encoded `-Users-<name>-`), a local
  account name, a hostname or a private address; the public GitHub account and the authorship name are not private.
  Write `<home>`, `<scratchpad>`, `<owner>` or a path relative to the repository.
- **Engine choices get a one-line why** in the code or the commit (scene tree, node types, shaders, GDScript vs C#),
  for a team learning Godot.
- **Teach game engineering as you go.** The owner is learning game development from the start, and knows software
  engineering and machine learning well. In every reply, explain the game-engineering concepts the work touches, in
  depth and from first principles, including the everyday ones a game developer takes for granted: the game loop
  and fixed timestep, level of detail, streaming, collision, rendering passes and shaders, netcode and
  authoritative servers, save systems, asset pipelines, simulation stability. Say what the concept is, why games
  do it that way, and what it costs or trades off, and tie it to what it means here. Don't explain general software
  or ML.

## Licensing

Code is Apache-2.0; story, characters, lore, art and audio are all rights reserved (`ASSETS_LICENSE.md`), apart from
the proof-of-concept slice in `content/poc/`, which is CC BY 4.0 and holds no canon (O151).

End of AGENTS.md
