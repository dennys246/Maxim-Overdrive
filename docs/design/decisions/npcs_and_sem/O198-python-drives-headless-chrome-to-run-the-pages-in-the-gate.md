---
version: 1
id: O198
slug: python-drives-headless-chrome-to-run-the-pages-in-the-gate
title: The gate runs stage 1c's pages in a pinned headless Chrome, driven by Python over its DevTools protocol; no node (owner, 2026-12-18 UTC).
date: '2026-12-18'
who: owner
owner_section: []
amends:
- O192
---
**The gate runs stage 1c's pages in a pinned headless Chrome, driven by Python over its DevTools protocol; no node
(owner, 2026-12-18 UTC).** O192 (1) said node would run the label page's and the panel page's scripts in the gate. The
pages need a DOM, local storage and WebGL (three.js), and node has none of them, so the owner chose between three
builds, each with its costs shown: node driving headless Chrome, node with jsdom and a stubbed WebGL context (npm
packages and a lockfile, and nothing drawn, so it misses the rendering-side defects review 5p found: the strip's
radius, its caster, x-ray), or deferring S6 again. The owner chose headless Chrome. The author then corrected that
recommendation: once Chrome runs the page, node would only send DevTools messages over a WebSocket, and Python
already does that with `websockets`, a locked runtime dependency. The owner chose Python as the driver.

So the gate gains one tool, Chrome, and no node. Chrome is pinned to one version, as Godot is: a Chrome for Testing
build named in one pin file, installed by a script CI runs, and refused by the gate at any other version. The driver
is a script under `scripts/`, held to the same lint, types and coverage as the rest. The pages run headless with
WebGL in software (SwiftShader), so the gate needs no GPU. Every session's gate will need the pinned Chrome, so the
coordinator is told before it merges. As built, the driver speaks DevTools over Chrome's pipe
(`--remote-debugging-pipe`), not a WebSocket: no port opens, and `websockets` isn't used. The owner ruled that the
mini keeps the pinned build at its default install, under `~/.cache` ("yes, keep it on the mini", 2026-12-18 UTC).
The owner accepted the macOS build the mini runs as trust on first use ("yes, accept the mini's Chrome as pinned",
relayed, 2026-12-18 UTC): its SHA-256 in `ci/chrome.env` is the author's own measurement of the first download;
Google publishes no checksums for Chrome for Testing, so none was compared, and the binary carries only an ad hoc
signature. The pin proves later installs match that download, not that it was genuine. The Linux pin, which only CI
installs, was measured the same way, and the owner accepted it on the same terms ("yes, accept the Linux pin too",
2026-12-18 UTC).
