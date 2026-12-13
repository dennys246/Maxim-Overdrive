# Architecture lens: phase1/windows-ci (c609f82)

Ran: the five touched test modules (102 passed), `scripts/lint_standards.py` (PASS). `git status` clean afterwards.

## BLOCKER
None.

## SHOULD-FIX

**A1. `docs/design/decisions/boundaries/O169-...md` (frontmatter): O169 changes O102's required list but doesn't declare `amends: [O102]`.**
O102's text still says the ruleset "keeps golden and both Linux jobs". O153, which only renamed O102's checks, declared
`amends: [O102]`, so the index shows O102 as "live; amended by O153". O169 adds a fourth required check and declares
`owner_section: []` and no relation, so the generated index still shows O102 as "live; amended by O153" only.
Failure scenario: someone reads O102 (or B49, which cites O102 as the ruling) to learn what gates a merge and gets three
checks. Nothing in O102's index row points them to O169. The same applies, more weakly, to O155 (5), which still says
the D3D11 shader compile "waits for the owner's PC (B40 item 4)". That was already stale after #130, but O169 is the
ruling that replaces it.
Fix (*unverified*): add `amends: [O102]` (and `O155` if the author agrees) to O169's frontmatter, then rerun
`scripts/records.py index`.

**A2. `docs/design/client_rendering.md` §6.5 "CI and machines" and §7.4: the owner section for CI machines doesn't mention the new required machine, and §7.4 now contradicts the gate.**
§6.5 (T12, CR-B3, EX-B3) is the section that lists which machines draw the client and what each one gates: the
required Linux job, the advisory Mac and `golden_run.py`'s command line. After this diff a second required CI machine
exists, and the contract for it (driver, which checks count, goldens not judged) is stated only in O169, the
`golden.yml` comment, `golden_run.py`'s docstring and B40. The section that owns the contract says nothing.
§7.4 still reads "Windows may draw through ANGLE (`fallback_to_angle`); that is still Compatibility". That presents
the fallback as benign. `golden_run.driver_findings` now treats the same fallback as a failure when `opengl3` is asked
for.
Failure scenario: a later change to the CI machines (B40 item 1's move to `main.tscn`, a Godot upgrade, a new tier)
edits §6.5 as the owner and never learns that a Windows job exists or what it gates. Separately, a reader of §7.4
expects a silent fallback to be fine.
Fix (*unverified*): add one line to §6.5 that cites O169 and does not restate it, and qualify §7.4 to say that a
fallback the run didn't ask for is a finding. To respect the word budget, cut the same number of words elsewhere in
§6.5. The literal `--rendering-driver opengl3` command restated in §6.5 could go, which also removes a second copy of
`golden_run.DRAW`.

## NIT

**A3. `scripts/golden_run.py::driver_findings` vs `scripts/golden_compare.py::RENDERER_LINE`: two parsers of Godot's renderer line.**
`golden_compare` owns reading that line (`golden_key`, `re.search` anywhere in a line, Mesa/llvmpipe regex). The new
`driver_findings` reads the same line a second way (`startswith("OpenGL API ")`, then a substring test for `"ANGLE"`).
Failure scenario: a Godot upgrade changes the line's prefix, or a log wrapper prefixes lines. One parser follows the
change and the other doesn't. If `driver_findings` misses, every draw fails with "printed no OpenGL API line", which is
loud, so the risk is churn rather than a silent pass.
Fix (*unverified*): one function that reads the renderer line, owned by one module and used by both.

**A4. `scripts/golden_run.py::main` (`goldens=not args.no_xvfb`): one flag now carries two concerns.**
`--no-xvfb` means both "draw in the current display" and "don't judge the goldens". The new `Display` value groups the
wrapper and the driver, but leaves the judging decision derived from the wrapper. The module docstring now lists the
required Windows job inside the "(the owner's Mac, advisory, and the Windows job)" parenthesis, which reads as if the
Windows job were advisory. CLAUDE.md's Commands paragraph still describes `--no-xvfb` only as the advisory Mac run.
No wrong result today: `golden_compare.golden_key` refuses any non-llvmpipe log on its own, so a run that judged
goldens on ANGLE would still fail loudly.
Fix (*unverified*): reword the docstring parenthesis. Optionally, let judging follow the renderer that `golden_key`
already identifies rather than the wrapper flag.

**A5. `scripts/check_ruleset.py` messages (`ruleset: matches O102 (...)`) and B49's wording name O102 as the list's ruling.**
The list is now O102 + O153 + O169. The comment above `REQUIRED` says so, but the printed verdict and B49 don't.
Cosmetic. Folding A1 makes the chain traceable.

## Checked and found sound
- **Required-checks list:** stated once in `check_ruleset.REQUIRED`. `golden.yml`, O169 and B40 cite it without
  restating it. The tests construct their own fixtures and use `len(REQUIRED)`. The ordering risk (adding
  `windows-shaders` to `main-protection` before merge would block every other PR, because main has no such job) is
  handled: O169 says the owner adds it "when this lands". The nightly `ruleset` job will be red, and will open an
  issue, between merge and the owner's edit. B49 already calls that gap intentional.
- **Godot pin:** the Windows triple lives only in `ci/godot.env`. `test_the_engine_pin_agrees_everywhere` now requires
  its SHA. The platform mapping is stated once, in `install_godot.sh::detect`. `godot_check.find_godot` relies on
  `GODOT`, which the job sets.
- **`godot_env`:** moving APPDATA and LOCALAPPDATA is the right layer, the one spawn helper (CLAUDE.md "Godot only
  through `run_godot` with `godot_env(home)`"). The installer's inline copy of the same variable set predates this
  diff and is pinned by a test.
- **Root cause, not band-aid:** `driver_findings` addresses the measured silent fallback (asked for opengl3, drew
  through ANGLE, exited 0) at the point where every draw passes, and holds every call to it. Its tests cover each call.
- **Roadmap and B40 item 4:** both were updated, and the residual (no GPU vendor driver, no native GL) is named in
  B40, O169 and the roadmap, with a trigger.
