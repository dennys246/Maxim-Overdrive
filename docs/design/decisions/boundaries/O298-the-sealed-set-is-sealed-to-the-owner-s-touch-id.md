---
version: 1
id: O298
slug: the-sealed-set-is-sealed-to-the-owner-s-touch-id
title: The sealed set is sealed to the owner's Touch ID and a recovery key, and the gate skips it (owner, 2026-12-30).
date: '2026-12-30'
who: owner
owner_section:
- log: boundaries
  path: AGENTS.md
  cell: Working, "Sealed sets stay unread"
amends: [O292]
---
**The sealed set is sealed to the owner's Touch ID and a recovery key, and the gate skips it (owner,
2026-12-30).** B95's brief put three questions to the owner, who ruled, through the coordinator, "agreed with your
recommendations on all five", five items across sessions, three of them B95's:
- **The key** is a Secure Enclave key (`age-plugin-se`) that asks for Touch ID at every decryption, plus an ordinary
  age identity encrypted with a passphrase and kept offline for recovery. This amends O292's key clause, which read
  "encrypt the sealed spec-gen set with a key agents can reach and clear notes on how it is read": a key in
  `~/.agents/` would be one `cat` from any session, so the owner, told of the reversal, ruled "keep the key Touch ID
  only, carry on", and to the coordinator, "agreed, carry on". Agents can read how the set is read
  (`docs/agents_reference.md`, "The sealed set's key"), but only the owner's hand decrypts it.
- **The corpus check** (option (b)): the gate's corpus test never sees a sealed spec, on any machine or on CI, and the
  key never goes to GitHub. Only `scripts/score_sealed.py`, which the owner runs, judges the set's calls, against a
  baseline the owner's `--baseline` run splits from the old fixture, refusing unless the two halves make it. Option
  (a), the key as an Actions secret, kept CI's coverage but would put the key on GitHub and could print a sealed spec
  into a public log.
- **The freeze**: if `freeze.check()` fails once the set is sealed, the work stops for an O111 ruling rather than a
  fold. Stage 1b's manifest pins only its 28 root code files and the test prompts' hash (the prompts live outside the
  tree), so moving the test labels and runs should change none of it.
Consequences: the owner runs both commands in their own terminal, since a session must never read the set; `age` is
pinned (`ci/age.env`) and installed on CI and the mini; and the set's plaintext stays in public history (known gap
`sealed-set-plaintext-in-public-history`). **Sealed** (2027-01-01): the owner's `--baseline` split the fixture (gate
22,769 calls, sealed 3,277), then `seal_set.py` sealed 16 files to both keys (archive sha256 `bb187b7e...`).
`freeze.check()` passed with the folders gone (28 files match), so O111 needs no amendment. Scored with each key
(Touch ID, then the recovery passphrase), the archive matched the baseline both times.
