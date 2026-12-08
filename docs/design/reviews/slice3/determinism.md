# Slice 3 plan review: Determinism and replay

Lens: Determinism and replay (`docs/code_review.md`, "The situational lenses"), a pre-code design review. Document:
`docs/plans/slice3.md` at `7ff3ecc` (`git diff origin/main...HEAD`, the one new file). Evidence read: CLAUDE.md
(Determinism, Replays, Every format is versioned, Tests are deterministic and fast); `docs/code_review.md`;
`spikes/slice/slice_server/{sim,server,metrics,config,fire,__init__,__main__}.py`;
`spikes/slice/tests/{conftest,test_metrics}.py`; `docs/plans/slice2.md` (§2, §3.5, §3.7); `docs/plans/vertical_slice.md`
§3.7; `docs/design/reviews/slice2/{determinism,rulings}.md`; `docs/plans/next_steps/slice2.md`;
`tests/test_determinism.py` (`SPIKE_HOST`, `MUST_SCAN_SPIKES`, `scanned_files`); `pyproject.toml` (`testpaths`).

Runs: (1) slice 1's `Sim` stepped 300 empty ticks at 0.2 m: 1.0 ms a tick on this machine; (2) a two-directory pytest
experiment for D7 (below). Everything else is read, not run.

**Verdict:** the plan's direction is replay-friendly (one clock, the body inside the same `Sim`, slice 2 copied so its
verdict still replays, a session counts only if it MATCHES). It is not yet buildable without one contract statement:
what decides a dispense and when it reaches the simulation (D1). The rest are SHOULD-FIXes that each cost a sentence or
a test in the plan, most of them because the shift adds timed structure and state that slice 1's replay machinery
doesn't cover by itself.

**Counts:** 1 BLOCKER, 7 SHOULD-FIX, 4 NIT.

Slice 2's determinism review (B1, B2, S1 to S8) is not folded into `slice2.md` on `main` (no rule on when an act is
charged, no revision in the log), and slice 2 isn't built yet. Slice 3 copies whatever slice 2 builds (S3-2, §6), so
where a finding below repeats one of slice 2's, it closes when slice 2's build lands the fix and slice 3 cites it.

## BLOCKER

### D1. `docs/plans/slice3.md::§3.1` (L56-57), `§3.9`: the vending machine moves the player's body on a decision whose inputs and timing are unstated

"The AI can feed the player or refuse to," and each dispense costs rack heat and exposure. This is the first place an
AI act changes the *player's body* (`E` through `G`, `D`), the stores collapse and N1 to N4 are read from. The plan
doesn't say what the AI's feed-or-refuse decision reads, or how a request for food reaches it. The only existing
pattern for a player's request reaching the AI is slice 2's R1: "Words reach it as requests mapped to that set,
logged as data" (`reviews/slice2/rulings.md` R1). If the mapping from words to a request is the voice's model, the
request is produced off the tick thread (`voice.py`, one worker) and arrives at a wall-clock moment.

Failure scenario: the player says "give me a drink" during the quiet minute. The voice worker maps it to `dispense`
1.4 s later; the server hands it to the tree at delivery and logs it beside the lines, which replay ignores
(`server.py::_send_line`, "replay ignores it"). The body's `D` falls in play and not in replay. Since `D` will be in
the digest (D3), the session MISMATCHES and doesn't count. Slice 3's bars need two of three sessions (N1), and the
quiet minute between drills is where eating and drinking happen, so most sessions would carry a dispense. A variant
that MATCHES but is still wrong: the request is applied from the log at replay but re-derived from the `say` text
(re-running the mapping), which breaks under the redaction rule (`next_steps/slice2.md`, redacted `say` text) and
calls a model during replay.

Required (unverified fix): §3.1 states that the AI's dispense decision runs inside `Sim.step` from simulation state
and logged records only; that a request reaches `Sim` only as a logged record at the tick it is applied (a `use` on
the machine, or R1's mapped request written to the log as an intent before the step), which replay reads and never
re-derives; that the machine's cost is charged at the tree's decision, not on any line's delivery; and §5 gains a test
that one scripted shift with a dispense replays to the same digest with a voice that answers at once and one that
times out. Closes if slice 2's build lands R1's logged-request path with that test and §3.1 cites it.

## SHOULD-FIX

### D2. `§3.8` (L133-135), `§3.5` (L101), `§3.6` (L118-119), S3-4: the shift's timings and the body's slowdowns are not pinned to the tick, and the clock scan can't see where they'd be written

S3-4 pins *rates* to the world's tick. The shift adds timed structure the rule doesn't name: a relight "at a scripted
… time", "a quiet minute" between drills, and slowdowns of *actions* ("`strike` and `use` slow" when cold; "speed and
reaction slow" on low O₂). It also never says what ends a drill (the fire out? a fixed duration? the operator?), so
"a quiet minute between them" has no start.

Failure scenarios: (a) the drill boundary or quiet minute is timed in the server loop, the natural home for a
session-structure concern, as wall time; the server dilates time on overruns (`server.py::run` resets the deadline),
so the relight lands on a different tick in play than any tick-counted replay computes. (b) "Reaction slows" is built
as holding an intent in `Server._pending` for some wall time before the step, so the delay is wall-clock in play.
Replay still matches, because the log records the tick the intent was applied, but the rule the player played under
isn't the simulation's, and N2's "relief act in the warning band" timing is measured on it. (c) A drill that ends on
an operator's keypress makes the shift's structure an unlogged input. The clock scan doesn't catch (a) or (b):
`tests/test_determinism.py::SPIKE_HOST` exempts `server.py`, `__main__.py` and `voice.py`, and a copy joins that set
by name (§6).

Fix (unverified): one sentence under S3-4: every timed thing in the shift (relight ticks, the quiet minute, a drill's
end, action delays) is counted in ticks inside `Sim.step` from data and state; a drill ends on a stated simulation
condition; a slowed action is a tick-counted delay applied in `Sim` to an intent logged at its arrival tick, with the
queue in the digest. "Real time" in S3-4 means simulation seconds (tick × 0.1 s), never wall seconds.

### D3. `spikes/slice/slice_server/sim.py::Sim.digest`, `§3.9`, `§5` (L157): MATCHES only covers what the hand-listed digest names, and slice 3 adds a dozen kinds of state

`Sim.digest` packs a hand-written list (body, command, heat, vendor, charges, fuels, sources) and says it is complete
"only because physics runs every tick". Slice 3 adds: `E`, `G`, `D`; the skin node and its water film; room O₂ and
CO₂; the oxygenation node; any hysteresis latch on a felt band; "hitting the wall" and dexterity states; the stall's
stock (items left, burnt); the vending machine's count and the AI's rack and exposure (slice 2); the shift's phase
(drill index, next relight tick, pending delays from D2); and collapse with its cause.

Failure scenario: the skin's water film is left out of the digest. A divergence that only wet the skin in play (the
player stood under the awning gap one tick longer) changes the skin node, dexterity and a later strike's timing; if
those reconverge by the end, or if the film itself is the only difference, the session "MATCHES". §5's "a shift's log
replays bit-identically" can then pass for state it never checks. This is slice 2's S1, made larger.

Fix (unverified): §5 adds a digest-completeness test: perturb each attribute of a finished `Sim` (every dataclass
field reachable from it) one at a time and assert the digest changes; or digest a complete serialization instead of a
list.

### D4. `§3.8` (L134-135), S3-5, `§3.9`: collapse ends the shift, but the plan doesn't say how the session ends, so the sessions N2 most needs may not count

Only a clean close writes `{"end": {"tick", "digest"}}` (`server.py::close`), and `metrics.py` trusts a replay only
against that digest; a crashed or cut-off log "has no digest to compare" and doesn't count. Collapse is new: it can be
built as an exception out of `Sim.step`, a `sys.exit` from the loop, or a frozen body while the server runs on until
the player quits.

Failure scenarios: (a) collapse raises, the server writes `crashed`, and every collapse session is excluded, which
biases the verdict towards sessions with no collapse while N2 asks the player to explain every collapse. (b) The body
freezes but the server keeps stepping until the owner presses Ctrl-C; the session still matches, but its minutes
include dead time, and N3's Overdrive seconds per minute is diluted by an amount the operator chose. (c) Two causes
cross on one tick (low O₂ and the heat trip): the logged cause is whichever the code checks first, undeclared, and the
interview's "names the cause" is compared with an arbitrary label.

Fix (unverified): collapse is a state `Sim` sets inside the tick, with a cause chosen by a stated precedence, in the
digest; the server stops after that whole tick and closes cleanly, so the end record carries the digest; metrics read
the cause by replay. Week 2's fixture (D6) includes one collapse.

### D5. `§3.9` (L139-140), `§2` N2 and N4: stores and band crossings logged beside the intents are a second copy nothing checks

"Slice 2's log, plus every store, band crossing, relief act (with its band) and store scale." vertical_slice §3.7's
rule is that derived values are read by replaying the log, not stored twice; slice 2's S2 raised the same point.
MATCHES checks only the end digest.

Failure scenario: the server logs band crossings from `client_state` after the step, while metrics compute N2 ("a
relief act … while its need is in the warning band") from the logged crossings. A band threshold is retuned in the
data between two sessions; the logged crossings are on the old threshold while the replay runs the meta's data, or
the logging site reads a display-quantized store (`view.py`). N2 then passes or fails on numbers the replay never
produced, and the verdict can't say which copy it used.

Fix (unverified): state that N1 to N5 are computed by replay (`metrics.Observer`), and either drop the per-tick store
records or keep them as a per-tick checksum that replay compares tick by tick (which would also locate a divergence,
something the end digest can't do).

### D6. `§4` week 2 (L147), `§5`: the week that lands the shift, collapse and the vending machine has no replay exit, and the committed fixture can't reach the new state at play scale

Week 1's exit carries "replay MATCHES". Week 2's is "the owner plays one shift end to end", although week 2 lands the
three parts most likely to break replay (D1, D2, D4). Slice 1's committed fixture is 200 scripted ticks
(`test_metrics.py::_build_fixture`) and asserts the replay *reaches* its events (kindle, strike, douse). At faithful
sizes `E` empties only after about 24 minutes of held Overdrive (§3.3), and a shift is three drills plus two quiet
minutes, so a fixture at play data either runs long or never reaches a band, a relight, a dispense or a collapse.
Cost, measured: slice 1's `Sim` steps an empty tick in 1.0 ms here (300 ticks), so a 15-minute shift is about 9,000
ticks, roughly 10 s before fire load: affordable only as a `slow` test.

Fix (unverified): week 2's exit adds a committed shift fixture built on a test data set carried in its meta (scaled
stores, a short drill schedule; rates unchanged, per S3-4) that reaches each band crossing, a relight, a dispense,
wet skin and a collapse in a few hundred ticks, and asserts it reached them, as `test_the_committed_session_log_still_replays`
does.

### D7. `§6` (L161-162), S3-2: a third copy named `slice_server` makes one slice's tests run another's code, and the fixture comment invites overwriting slice 1's golden

*Verified.* Each spike's `conftest.py` does `sys.path.insert(0, <spike>)` at collection, and every copy's package is
`slice_server`. I built two directories `a/` and `b/`, each with a package `pkg` and such a conftest, both in one
`testpaths`, and ran pytest: `a`'s test imported `b`'s package (`AssertionError: b`; 1 failed, 1 passed). With
`spikes/slice/tests`, `spikes/slice2/tests` and `spikes/slice3/tests` in `testpaths`, every slice's tests import the
last-collected copy.

Failure scenario: slice 1's committed fixture is replayed against slice 3's `Sim` and goes red. Its comment says "If
the change is meant, rebuild the log with `_build_fixture`", so a builder rebuilds it, and slice 1's replay golden now
records slice 3's code; S3-2's reason for copying ("so slice 2's verdict still replays") silently fails. Separately,
copies share `LOG_VERSION`'s `slice-log-N` namespace, so a slice 2 log handed to slice 3's reader at an equal number is
reported as a MISMATCH instead of refused by name. Slice 2's S3 raised both; the slice 2 brief's gate wiring doesn't
cover them.

Fix (unverified): the copy renames its package (`slice3_server`) and its log version (`slice3-log-1`), keeps slice 2's
fixture committed and refused by name, and §6 says so.

### D8. `§4` week 3 (L148), `§2`: sessions played across tuning changes have no recorded revision, so the inclusion rule can be applied after the numbers

Week 3 is "tuning (scales first) and three playtests". Scales in YAML are safe: the log's meta carries the data files
(`metrics.py::log_meta`, `config.raw`), and a replay reads them. But the meta records `config.FILES` only. The scene
(`alley.py`, code), the material table and action limits (`data.materials()` read live), band logic and any rule
change are code, and `RULES_VERSION` is bumped by hand. Slice 1 already lost a session this way (slice 2 review, B2).

Failure scenario: session 1 is played, a code-side fix to the skin node lands, sessions 2 and 3 are played. At the
verdict session 1 MISMATCHES on head; whether it is replayed at its old revision or dropped is decided after its N1
result is known.

Fix (unverified): pre-register in §2 that a session is judged on the revision it was played on; record that commit,
a clean-tree flag and hashes of the scene, material table and action limits in the meta; every slice 3 tunable (store
sizes and scales, bands, item energies, rain and night values, the drill schedule) lives in a file in `config.FILES`.

## NIT

### D9. `§3.1` (L58): rain and night must carry no randomness and no time of day

Rain at the awning gap should be a constant data rate gated by geometry, and night a constant air temperature, never
the machine's clock. If rain is ever stochastic, it draws from one seeded `numpy.random.Generator` with its seed in
the meta (CLAUDE.md, Determinism). The client may draw random raindrops: purely visual.

### D10. `§3.8` (L133-134): a scripted relight target may be burnt out

`Fire.kindle` refuses a burnt-out fuel (`fire.py:120`). The world's damage carries over, so drill 2's scripted object
may be gone, and drill 2 silently doesn't happen. Deterministic either way, but the data should give an ordered
fallback list (a YAML list, not a mapping's or set's order), and the relight's refusal should be a logged event.

### D11. No different-hash-seed replay of the slice's `Sim`

`test_runs_in_processes_with_different_hash_seeds_agree` runs `src`'s simulation, not a slice's. Slice 3 adds
name-keyed state (needs, stock items, causes); a set of item names iterated to pick the next item to burn or dispense
would differ across processes. One subprocess replay of the shift fixture under two `PYTHONHASHSEED`s would catch it
(slice 2's N1).

### D12. S3-4 (L18): "written beside it in the data file and the log" names two copies of the scale

The meta already carries the data file, so the scale is in the log once. A separate scale record is a derived copy;
replay should read only the meta's, or check the two are equal.

## Answers to §10 from this lens

- **Q1:** keep S3-2. Folding the body into slice 2 changes slice 2's `Sim`, so its verdict sessions would MISMATCH on
  any head after the fold, the loss slice 1 already had.
- **Q2:** keep the shift as the replay unit. Needs that persist across sessions make session N's replay depend on
  session N-1's end state; that needs a checkpoint named by digest in the next log's meta (as `simcore.core.checkpoint`
  does for the engine), which the slice doesn't have.
- **Q3:** a revival is replay-safe only as a rule `Sim` applies in the tick. Ending the shift (D4) is simpler.

## Checked and found sound

- One `Sim` holds the body across drills, so carry-over needs no save format (§3.8).
- The chain (§3.2) adds no new heat source and runs inside `heat_debt.step`, already in the tick and the digest.
- Store scaling in YAML is reproduced by replay through the meta's data (`test_a_replay_runs_on_the_data_the_session_was_played_on`),
  provided D8's file list holds.
- No Maxim agent runs (§9), so no Maxim call can reach the world in slice 3.
- `start_after_auth` (`__main__.py`, default on) makes tick 0 the player's join, so a drill schedule in ticks lines up
  with the player's minutes in play and in replay.
