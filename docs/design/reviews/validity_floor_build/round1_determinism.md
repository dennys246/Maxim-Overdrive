# Determinism and replay review, round 1 (validity floor build, 4b4880b)

Reader: Determinism and replay lens. Export: `<export>` (git archive of `4b4880b`); main compared from my own archive
of `origin/main` (`dc460e1`) in `det_main`. Python: `<venv>`, with `PYTHONPATH=src:.` and `PYTHONDONTWRITEBYTECODE=1`.

Result: no BLOCKER, no SHOULD-FIX, 2 NITs. The goldens moved exactly as claimed, and the claim holds for the head
too, not only for the recorded commit.

## Findings

### D1, NIT: `tests/test_replay.py::test_the_v0_golden_reads_and_migrates_but_its_world_is_refused`: the docstring says "each on its own", but the test asserts the two reasons together

**Defect.** The docstring ends "both reasons are named, each on its own". The assertion is one anchored match,
`r"not the log's: content, registry$"`, so the two reasons are asserted together, not each on its own. Brief scope 5
offered two choices: "make it assert the registry reason on its own, or say in the PR why not". The author took
neither in words. The joint anchored match is a sound guard (see below): it goes red if either reason disappears,
and it also goes red if a third reason appears. But the docstring describes a test that doesn't exist, and the brief
still wants the "why not" said in the PR.

**Failure scenario.** A later reader trusts the docstring and believes the registry reason is pinned separately from
chemistry's version. When a future chemistry v3 or registry change moves this message, they "fix" it by loosening
the regex back to `"registry"`, because they think a separate registry-only check still exists. That check never
existed.

**What I ran.** In my export I changed the v0 golden's header chemistry entry from version 1 to 2, so only the
registry reason is left. The test went red ("Regex pattern did not match", actual message `...: registry`). I then
restored the file, and `cmp` against main's copy shows it identical again. A probe script
(`floorreview/det_probe.py`) covered the other side: with the v0 header's `registry` replaced by the current world's,
the refusal reads `...: content`, which the pattern also rejects. So the test can fail if either reason goes away.

**Fix (unverified).** Reword the docstring to "both reasons are named together, in sorted order (`_differ`), so the
test fails if either goes away or another appears", and say in the PR why a registry-only assertion wasn't written.

### D2, NIT: the recording procedure doesn't record its image: `golden7/record.sh`, `golden7/log.txt` (evidence, not tree)

**Defect.** `record.sh` and `log.txt` hold the steps run inside the container. They don't hold the `docker run`
line, so the image tag and the platform (`ubuntu:26.04`, `linux/amd64`) aren't written down by the procedure. The
claim that it was "CI's Linux image" rests on the commit message and on the header the recording wrote. The script
also doesn't run `scripts/check_lock.py`. "The locked stack" rests on `uv pip install -c constraints/py3.14.txt` and
on the printed versions.

**Failure scenario.** A later re-record copies `record.sh` and runs it under a different image tag or without
`--platform`. Nothing in the procedure catches the mismatch. On CI, `test_the_committed_golden_replays_...` does
catch an image or lock mismatch (it asserts no bit entry differs, except `cpu_features`), but only after the push.
This one recording is not affected. The evidence below shows it matches the previous golden's environment entry for
entry.

**What I ran.** I parsed the header of the committed golden and compared it with the lock:
`os: Linux-glibc-2.43`, `machine: x86_64`, `numpy 2.5.5`, `scipy 1.18.1` (these equal `constraints/py3.14.txt`),
`blas: scipy-openblas 0.3.34.237.2`, `python 3.14.4`, and a `cpu_features` digest. Every environment entry equals
main's golden byte for byte: the pretty-printed header diff is the chemistry version line alone. The scratchpad
evidence is also not durable, which matters if the review record cites it.

**Fix (unverified).** Put the `docker run --platform linux/amd64 ubuntu:26.04 ...` line and a `check_lock.py` call
in the recording script, and keep the script and its log with the review record (`_durable`), not only in the
scratchpad.

## What I checked and found sound

1. **The v1 replay golden moved only in its chemistry version.** `tests/fixtures/replay/v1/alley.log` against
   main's file:
   - Both files are 21 lines.
   - Lines 2 to 21 are byte-identical (`cmp` on `tail -n +2`).
   - In the header, pretty-printed and diffed, the only change is `"version": 1` to `"version": 2` in the chemistry
     entry. The digest, the environment, the registry and every other world entry are unchanged.
   - The file ends in a single LF.

   No tick digest moved, so the build changed no physics on the recording environment.

2. **The recordings are the committed file.** `golden7/out/alley.1.log` and `alley.2.log` are byte-identical to
   each other and to the committed golden. `log.txt` shows "two recordings byte-identical", then
   `GITHUB_ACTIONS=true pytest tests/test_replay.py`: 32 passed, exit 0.

3. **The recording's source equals the head's code.** I diffed `golden7/src` (the git archive of `1c1a8d1`) against
   my export of `4b4880b` over `src`, `data`, `constraints`, `tests` and `pyproject.toml`. The only difference is the
   golden itself, which the run overwrites. `git diff --stat 1c1a8d1 4b4880b -- src data constraints pyproject.toml
   tests content .github` shows only `alley.log`. The merge of main (`dc460e1`, #172) brought nothing under
   `src/data/constraints/tests/fixtures` (the merge-base diff is empty). So recording at `1c1a8d1` holds for the
   head, and the brief's "merge main and re-record again" isn't triggered. No other branch re-recorded the golden.

4. **The header golden was regenerated with `encode_line`.** `tests/fixtures/formats/v1/intent_log_header.json`
   differs from main only in the chemistry entry's version, 1 to 2.
   `test_each_golden_line_is_what_the_writer_writes_and_reads_back[intent_log_header.json]` passes. It asserts the
   file equals `encode_line(GOLDEN[name]())` and reads back through the strict decoder.

5. **The frozen directories are untouched.** `diff -r` against main's archive shows `tests/fixtures/replay/v0/`,
   `tests/fixtures/formats/v0/` and `tests/fixtures/formats/v1/chemistry.yaml` identical, and `git diff --stat
   origin/main 4b4880b` over them is empty.

6. **Version identity: a v1 log is refused, a v2 log replays.**
   - `inputs._entry` builds `Entry(fmt.name, fmt.version, digest(read))`. `Identity.differences` and
     `replay._check_world` (`_differ` over the header's world part, where `content` is the list of entries) compare
     whole entries, so the version is part of the comparison even though it isn't inside the digest.
   - `CHEMISTRY` declares `refused={0: ..., 1: ...}` and no migration. A world is therefore never built from a v1
     file and labelled v2, and the entry's version is always the file's own.
   - The digest staying put is correct: the read document is the same (the cutoff block is unchanged, and the
     component, species, reaction, transition and ramp maps are empty).
   - Probe results: main's v1 golden (chemistry v1) against the branch world gives `content_mismatch` with "the
     replay's world is not the log's: content". The branch's golden against the branch world isn't refused. On this
     arm64 Mac it replays with bit entries differing (`blas`, `cpu_features`, `machine`, `os`, `python`) and its
     first difference is at tick 3, which is the known cross-environment gap and expected. A fresh local recording
     replays exactly (`exact=True`, no environment difference).
   - The refusal reasons come from `sorted(...)`, so the message order is deterministic.

7. **No other committed log pins chemistry v1** apart from the frozen v0 goldens. I grepped for
   `"name":"chemistry"` outside the sealed sets: the only hits are the four golden files and two review reports.

8. **The rate's floor.**
   - `Reaction.rate_per_s` is a pure function: one float comparison (`t_k < self.t_valid_k`), then `math.exp`. It
     uses no RNG, clock, hash or iteration order.
   - No simulation path calls it. `grep rate_per_s src scripts` finds only its definition and the gate row
     `scripts/gate_rows.py`. So it can't move any tick digest yet, which agrees with point 1.
   - `math.nextafter` appears in tests only (`tests/test_fuel_catalogue.py:614`). The `schema.py` uses predate this
     branch.
   - The test bites. Mutating `<` to `<=` turns `tests/test_fuel_catalogue.py` red (1 failed); restored, 106 passed.
   - For 6.1, outside this round: `math.exp` is libm's, so its bits are promised only on one machine. That is the
     project's stated rule, not a defect here.

9. **The deleted `Feeds.largest` and `_fed_first`** were the only order-sensitive float accumulation that left
   (`math.fsum` over sorted keys). Their removal takes a load-time computation away and adds none.

10. **The suites pass.** `tests/test_replay.py tests/test_intent_log.py tests/test_formats.py
    tests/test_determinism.py` in my export: 2803 passed in 55 s. That run includes the hash-seed subprocess test
    and the nondeterminism scan.

Not checked, and only CI can check it: the golden's digest-for-digest replay on GitHub's real runner (`ubuntu-26.04`).
The recording was made under emulation in Docker, and only CI's run counts (T12, O152).
