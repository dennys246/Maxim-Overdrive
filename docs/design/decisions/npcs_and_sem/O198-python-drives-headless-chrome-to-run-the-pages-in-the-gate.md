---
version: 1
id: O198
slug: python-drives-headless-chrome-to-run-the-pages-in-the-gate
title: The gate runs stage 1c's pages in a pinned headless Chrome, driven by Python over its DevTools protocol; no node (owner, 2026-12-18).
date: '2026-12-18'
who: owner
owner_section: []
amends:
- O192
---
**The gate runs stage 1c's pages in a pinned headless Chrome, driven by Python over its DevTools protocol; no node
(owner, 2026-12-18).** O192 (1) said node would run the label page's and the panel page's scripts in the gate. The
pages need a DOM, local storage and WebGL (three.js), and node has none of them, so the owner chose between three
builds, each with its costs shown: node driving headless Chrome, node with jsdom and a stubbed WebGL context (npm
packages and a lockfile, and nothing drawn, so it misses the rendering-side defects review 5p found: the strip's
radius, its caster, x-ray), or deferring S6 again. The owner chose headless Chrome. The author then corrected that
recommendation: once Chrome runs the page, node would only send DevTools messages over a WebSocket, and Python
already does that with `websockets`, a locked runtime dependency. The owner chose Python as the driver.

So the gate gains one tool, Chrome, and no node. Chrome is pinned to one version, as Godot is: a Chrome for Testing
build named in one pin file, installed by a script CI runs, and refused by the gate at any other version. The driver
is a script under `scripts/`, held to the same lint, types and coverage as the rest. The pages run headless with
WebGL in software (SwiftShader), so the gate needs no GPU. It is built on its own branch with its own review, and the
coordinator is told before it merges, because every session's gate (this Mac, the mini, CI) will need the pinned
Chrome. As built, the driver speaks DevTools over Chrome's pipe (`--remote-debugging-pipe`), not a WebSocket: no port
opens, and `websockets` isn't used. The owner ruled that the mini keeps the pinned build at its default install, under
the gate user's `~/.cache` ("yes, keep it on the mini", 2026-12-18 UTC).
