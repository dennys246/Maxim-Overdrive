# Slice 2: the fire drill, as a spike (`phase1/slice2`)

The second thin cut (`docs/plans/slice2.md`), started now beside step 6 as throwaway spike code (O115), with the
door cut until K1 lands after step 5b. It asks one question by playing: does a shared threat with conflicting stakes
make the player spend heat, and make an NPC and an AI worth dealing with? Follow [`rules.md`](rules.md).

**More than one session.** Building and the playtests run over weeks, on the owner's time. If your session ends
before the exit test passes, commit what you have on the branch and hand back; a fresh session from this brief
continues on the same branch. The PR opens when the exit test passes.

## First: fold the plan, and ask for the time-box

`docs/plans/slice2.md` still reads "draft for review". The owner's rulings R1 to R9
(`docs/design/reviews/slice2/rulings.md`, filed as O117) were never folded into it, although the rulings page says
they were: S2-1 still says `src/` is untouched (R2 changed it), and there is no window (R5) and no pain point (R4).
Your first commit folds them, within the plan's 2,500 words, and shows the owner the diff:
- R2's door needs K1 in `src/`, which lands after 5b: the door is cut (the plan's §7 already allows it), and the
  room's air loses heat through the fan alone;
- R4: heat by default, pain above a pain point below the trip;
- R5: a glass window drawn transparent, opaque to R2's ray, with a cut-away camera;
- R1 and R3 as the rulings page says;
- R9: §9's items now live in the roadmap (the premise section, Phase 5 and Phase 8), so §9 shrinks to pointers;
- S2-6's time-box is proposed, not ruled. Ask the owner to set it, then write it down.

## Scope

`docs/plans/slice2.md`'s §3 to §8 as folded: the space, the room's node, the rack, `use`, the scripted AI with its
voice, exposure, telemetry, the lane's tests (§5), three playtests and the verdict note
(`docs/plans/slice2_verdict.md`, at most 1,000 words, the owner's words quoted). §6 leaves open whether slice 2
extends `spikes/slice/` or copies it to `spikes/slice2/`; ask the owner with the fold. The recommendation is to
copy: slice 1's verdict replays stay reproducible, and its replay golden in `main`'s gate stays untouched. A copy is
wired into the gate by name: `pyproject.toml`'s `testpaths` and per-file ignores, `scripts/prepush.sh`'s ruff paths,
`tests/test_determinism.py::SPIKE_HOST` for host modules that read the clock, and `tests/test_isolation.py`'s
`ALLOWED_SPAWNS` if it starts a process. A copied server joins `SPIKE_HOST`'s exempt modules, which is B47's
trigger for the general scan, unless its tests never reach the wall clock: carry slice 1's
`spikes/slice/tests/conftest.py::_no_real_pacing` guard into the copy, so B47 stays waiting. A copy also takes its
own names: package `slice2_server`, test helper `slice2_pacing`, test files `test_slice2_*.py` and log version
`slice2-log-1`, with a test that each spike's tests import their own package. Copied under slice 1's names, test
collection fails; with only the test files renamed, each conftest puts its own spike first on `sys.path`, and one
spike's tests run the other's server code while the gate stays green (shown by experiment in #113's review, Wire
integrity W1 and Determinism D7). A golden that then fails invites rebuilding slice 1's replay golden.

- **Playtests on the Mac mini,** in your own clone with its own venv and a Godot import, as step 5's brief did. Never
  commit the mini's hostname or address. Keep every session log you cite outside the clone before deleting it
  ([`rules.md`](rules.md), clean-up), as slice 1's are kept.
- **One tuning change per play session,** recorded with its reason.
- **Players:** R7 rules that the first fresh player plays slice 2, whose fire drill is the objective O112 waited
  for. Ask the owner who the fresh players are before session 2; session 1 may be the owner's.
- **Slice 1's playtest logs, redacted and committed (O139, O140; `docs/plans/playtest_data_note.md` §5):** a redaction
  command in the slice server beside `replay` and `metrics`, replacing each `say` intent's text and each vendor line's
  text (`{"line": {"text": …}}`, which can quote the player: the vendor's prompts carry the player's words) with the
  placeholder `x` repeated to the same length (the note's §3); on the
  mini, every log's `replay` and `metrics` output identical before and after redaction; the redacted logs committed
  under `spikes/slice/playtest_logs/` with their own `SHA256SUMS` and the commit each replays on; the originals on the
  owner's external drive (ask the owner to confirm they are there before anything on the mini is deleted); and a line
  in `spikes/slice/README.md` saying where a session's log goes when it ends. Slice 2's own logs follow the same rule.
- A line from the voice never becomes an act, for the AI as for the vendor (§3.5).

**Not yours:** any `src/` change (K1 is its own step after 5b, `kinematics.md` §7.1); the Phase 3 asks the verdict
names (they go to the upstream lane); the roadmap's §9 items (filed by the planning PR).

## Files you may touch

`spikes/slice2/` (new; or `spikes/slice/`, if the owner rules to extend it), `spikes/slice/` for the redaction command,
its test, `playtest_logs/` and the README line, the gate wiring above
(`pyproject.toml`, `scripts/prepush.sh`, `tests/test_determinism.py`, `tests/test_isolation.py`, for the spike's
entries only), `docs/plans/slice2.md`, `docs/plans/slice2_verdict.md` (new), `docs/roadmap.md` (row 10's slice 2 sentence and
the next-steps table's slice 2 row only), `docs/design/reviews/slice2_build/`.

## Review

Executor, Architecture, Wire integrity, Client and rendering, and Determinism and replay (a session counts only if its
replay MATCHES). One round, one delta, then stop ([`rules.md`](rules.md)).

## Reserved ids

O133 to O136, lesson numbers 58 and 59, B62 and B63 (O116).

## Exit test

```bash
set -e
V=docs/plans/slice2_verdict.md
test -f $V && test "$(wc -w < $V)" -le 1000
test "$(grep -c 'replay MATCHES the recorded end' $V)" -ge 3   # three trusted replays, each report quoted
for h in H1 H2 H3 H4; do grep -qE "^[-*#| ]*\**$h[,:*]" $V || { echo "no item for $h"; exit 1; }; done   # each its own item
git diff --quiet origin/main -- src
test -f spikes/slice/playtest_logs/SHA256SUMS
(cd spikes/slice/playtest_logs; shasum -c SHA256SUMS >/dev/null)
.venv/bin/python - <<'PY'   # every say and vendor-line text is redacted, not merely hashed
import glob, json, sys
logs = sorted(glob.glob("spikes/slice/playtest_logs/*.jsonl"))
bad = [] if logs else ["no logs"]
for path in logs:
    for n, raw in enumerate(open(path), 1):
        rec = json.loads(raw)
        texts = [i.get("text", "") for i in rec.get("intents", []) if isinstance(i, dict) and i.get("type") == "say"]
        if isinstance(rec.get("line"), dict):
            texts.append(rec["line"].get("text", ""))
        bad += [f"{path}:{n}" for t in texts if not t or set(t) != {"x"}]
sys.exit("\n".join(bad) if bad else 0)
PY
.venv/bin/python scripts/lint_standards.py >/dev/null
```

Then `prepush: PASS <sha>` and all five CI jobs read. The verdict is the owner's: write down what the owner says,
not your reading of it.
