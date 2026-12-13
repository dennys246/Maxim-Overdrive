# Trust boundary review: phase1/windows-ci (c609f82)

Scope: the windows-shaders job in .github/workflows/golden.yml, ci/install_godot.sh (Windows branch, tar extraction),
ci/godot.env's Windows pin, scripts/godot_check.py::godot_env, scripts/golden_run.py::driver_findings, and the
no-personal-details rule over the diff.

## BLOCKER
None.

## SHOULD-FIX
None.

## NIT
1. CLAUDE.md ("Assume other agents are working...") :: description of godot_env. It still says godot_env(home)
   "moves HOME and XDG into the work directory"; it now also moves APPDATA and LOCALAPPDATA. Failure scenario: a
   reader auditing Windows isolation from the rule's text concludes Godot's per-user files land in the real
   %APPDATA% on Windows and either "fixes" it twice or trusts the wrong statement. Fix (unverified): add "and APPDATA
   on Windows" to that clause. Doc drift only; the code is right.

## Checked and clean (with evidence)
- Pinned digest, verified independently. Downloaded SHA512-SUMS.txt and Godot_v4.7.2-stable_win64.exe.zip from the
  4.7.2-stable release into the scratchpad: SHA-512 = 83decd58...2259993, matching SHA512-SUMS.txt; SHA-256 =
  731980f9608d61333e5baf54a2ef17210acc7a538446c0cb9969f002aca1e953, exactly the value in ci/godot.env. The zip holds
  exactly two entries, Godot_v4.7.2-stable_win64.exe and Godot_v4.7.2-stable_win64_console.exe (the pinned BIN), so
  the console wrapper's child exe also comes from the digest-checked archive. Caveat, not a defect: SHA512-SUMS.txt
  is served from the same release as the zip, so the cross-check proves consistency, not independent authenticity;
  this is the same trust-on-first-pin model as the Linux and macOS pins, and the commit's claim is worded accurately.
- Order of operations in install_godot.sh: download over https only (--proto =https), digest check, delete on
  mismatch, then extract. The Windows branch only swaps the extractor; the digest gate is shared code and still runs
  first. Extraction uses an absolute /c/Windows/System32/tar.exe (bsdtar), so PATH can't substitute Git's GNU tar;
  bsdtar refuses .. and absolute members by default, and the archive is pinned anyway. A wrong path fails closed.
- GITHUB_ENV write: $godot is the script's only stdout (curl -s, sha256sum to stderr, tar -x silent, version captured
  into a variable), and the value derives from repository content, not PR metadata. No ${{ }} expression
  interpolates untrusted input (title, branch name, body) into any run step; runner.temp appears only in a with: path.
- Token and triggers: workflow-level permissions contents: read, inherited by windows-shaders (no job override);
  tests/test_client_project.py::test_every_workflow_reads_the_repository_and_nothing_more now names the job, so a
  widened permission or a new job fails a test. Trigger is pull_request (not pull_request_target or workflow_run;
  grep finds neither in any workflow), so a fork PR runs with a read-only token and no secrets, on an ephemeral
  GitHub-hosted runner; the owner's machines never run fork code (O169's reason holds).
- Actions pinned by SHA: checkout 3d3c42e5, setup-python 6d4fd22b, upload-artifact cf430e03 are the same SHAs the
  existing jobs use, and test_every_action_is_pinned_by_sha_at_a_release_that_runs_on_node_24 covers the new job.
  setup-python has no cache: key, so no cache-poisoning path between fork and base runs.
- Artifact: uploads only $RUNNER_TEMP/golden (frames, logs, ΔE images); not the workspace, so .git/config's
  persisted read-only token is not uploaded. golden_run's work dir (Godot's moved home) is a TemporaryDirectory
  inside --out, removed before upload.
- godot_env: on Windows, Python upper-cases os.environ keys, so the APPDATA/LOCALAPPDATA overrides replace, not
  duplicate, the inherited values; Godot's Windows config/data path reads APPDATA and its cache path LOCALAPPDATA, so
  per-user writes land under <work>/home. The same two variables are moved in install_godot.sh's --version call.
  Harmless on Linux and macOS.
- driver_findings fails closed: no "OpenGL API" line is a finding, and a mismatch between the requested and actual
  driver is a finding; this closes the silent ANGLE fallback the commit describes.
- Personal details: grep of every added line for home paths, account names, dash-encoded scratchpad paths,
  Tailscale/hostnames and private address ranges found nothing; the only matches were ".local/share" (XDG default)
  and a Windows build number.
- Tests: PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -p no:cacheprovider on test_client_project, test_godot_check,
  test_workflows, test_golden_run, test_check_lock: 102 passed. git status clean afterwards.

## Pre-existing, out of this diff's scope (context, not findings)
- A pull_request workflow is defined by the PR itself, so a PR can edit golden.yml to make "windows-shaders" pass
  trivially; check_ruleset.py matches required checks by context name only. That is true of every required check
  here and is held by the owner's review before merge, not by this diff.
