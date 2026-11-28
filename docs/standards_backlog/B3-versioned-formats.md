---
version: 1
id: B3
slug: versioned-formats
title: Versioned formats
date: unknown
rule: Versioned formats
lands_with: Phase 1 step 7 (`phase1/protocol`, wire fixtures); saves are B4 at step 9
status: done in part
done_in: 'PR #57'
---
Golden wire fixtures under `tests/fixtures/wire/`, decoded by the Python tests and by the GDScript client tests, so both sides prove they read the same bytes. Unknown protocol versions are refused at the handshake. Imagined specs have no version of their own: the protocol message or intent-log record that carries one is versioned, so a change to the keys a spec may carry (`simcore.core.imagination.SPEC_KEYS`) is a protocol and intent-log version bump, with an old replay refused for its version rather than misread.
