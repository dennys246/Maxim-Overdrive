---
version: 1
id: sealed-set-plaintext-in-public-history
slug: sealed-set-plaintext-in-public-history
title: The sealed set's plaintext stays in the public repository's history.
date: '2026-12-30'
kind: trust boundary
gate: 'none: no test can see a reader of git history or of GitHub'
closes_at: 'unscheduled: only a history rewrite, which the project never does, would close it'
---
**The sealed set's plaintext stays in the public repository's history.** B95 seals the spec generator's test set
into one age archive that only the owner's keys decrypt (`docs/agents_reference.md`, "The sealed set's key"),
but every commit before the sealing commit holds the test labels and test runs in the clear, on GitHub too, since the
repository is public. Removing them would take a history rewrite and a force-push, which the project never does. So
the archive stops an accidental read, by an agent or an ordinary gate run, and nothing more: a deliberate reader
gets the set from any older commit. Copies outside the repository are outside B95 as well, and each is the owner's
to keep or clean: the durable copy of the test prompts, the mini's copies from the final test, and the owner's C2
test output.
