---
version: 1
id: a-second-machine-plays-with-the-host-token-over-a-tunnel
slug: a-second-machine-plays-with-the-host-token-over-a-tunnel
title: A second machine plays with the host token, over a tunnel that only its user keeps on loopback.
date: '2026-12-11'
kind: trust boundary
gate: 'none: no strict red gate in tests/ names this gap (added 2026-12-11, O155)'
closes_at: step 7's launcher and pre-hello cap with Phase 4's guest gates for trusted guests; Phase 9's design beyond them
---
**A second machine plays with the host token, over a tunnel that only its user keeps on loopback.** O155 (3) lets a
second machine reach a host through `ssh -N -L 127.0.0.1:<port>:127.0.0.1:<port>`. Three things in it are held by the
player, not by a check. (1) **The token is the host's.** No launcher issues the guest tokens `simcore.host.tokens`
can mint (up to 8), so the one token a second machine can hold carries host-only time authority (`boundaries.md`
§5.3). It leaves the host machine by hand, inside the ssh session; on Windows a file's 0600 mode means nothing to
NTFS, so the environment variable is the private way there. (2) **The forward is only as narrow as its command.**
`-g`, `GatewayPorts` or a listen address other than `127.0.0.1` opens the forward to every peer on that network. The
host still sees each connection from `127.0.0.1`, so the bind no longer limits who connects. The token still decides
who joins, and a peer without one never takes a session slot (`Sessions.open` checks the token before the cap), but
any peer can open unbounded connections before `hello`, each held up to the hello deadline (5 s), since the cap on
them is deferred (`docs/plans/checklists.md`, step 7). (3) **Every user of the second machine**
reaches its loopback forward, as every local program reaches the host's port.
