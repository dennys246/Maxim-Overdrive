# Determinism and replay, contract round

Diff read: `git diff origin/main...60f2658`, which covers O191 and the contract edit to `sem_stimuli.md` §5, `boundaries.md` §6.3, `sim_core.md` §14, `bodies.md` §6.1 and §12, the checklists, the roadmap and the review README. I read it against the brief `docs/plans/next_steps/sem_5a_half.md`, O152 and O153, and the current code: `intent_log.py`, `recorder.py`, `replay.py`, `simulation.py::identity`, `tests/test_replay.py` and `tests/fixtures/replay/v0/alley.log`. I ran two numpy probes in the worktree's venv, both cited below. I edited nothing.

**Summary:** 1 BLOCKER, 5 SHOULD-FIX, 3 NITs. The chain is well specified in its structure: the seed, the cadence, what a rolled-back tick does and the segment restart. It is not specified to the byte, and the contract never says what a lane mismatch *does* to a replay's verdict.

---

## BLOCKER

### D1. A lane whose key is unchanged but whose chain differs has no stated consequence, so it can pass silently
`sem_stimuli.md::§5` ("Replay compares lanes whose key is unchanged, naming its first differing tick, refuses when a changed lane is one an NPC in the log bound, and reports the rest"); `sim_core.md::§14`.

The policy covers lanes whose **key** changed: unbound ones are reported, bound ones refused. It says nothing about the case lanes exist to catch, where the key is unchanged and the **values** differ. "Compares … naming its first differing tick" says what replay reports, not what the difference means for the verdict.

Today `replay.py::Replay.exact` is `first_difference is None and not unchecked and not bits`. `first_difference` comes from `Ending(status, digest, raised)`, and `sem` is outside `exact` by design (O152 (2)). Lanes are explicitly not a §9 member (`sim_core.md` §9, "Not members"). A build that follows the contract literally can therefore add a per-lane first-difference field and leave `exact` unchanged. The contract is met and nothing fails.

**Failure scenario.** Someone changes a row's reduction (a rounding, a site order, a numpy upgrade inside the lock) without bumping `derivation_version`. The world digest is identical on every tick, because the reduction writes no world state. Each lane chain differs from tick 1. The golden test `test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` asserts only `result.exact` and stays green. An NPC's stimulus has diverged across a replay, and the replay says it is bit-exact. That is the defect per-lane chains were introduced to expose (6c delta, Bio-faithful D3). The bound case is worse: §5 refuses a changed *key* on a bound lane but says nothing about changed *values* under an unchanged key.

**Proposed fix (unverified).** State at §5:
1. A lane with an unchanged key whose chain differs is a replay difference, bound or unbound: the replay is not exact.
2. A lane difference doesn't stop the replay. The world digest's first difference still stops it (`Replay.first_difference`), and lanes are compared on every stepped tick up to and including that one.
3. `Replay` carries each differing lane's first tick by name.

The checklist plant then asserts `exact is False` with a lane named, not only the named tick.

---

## SHOULD-FIX

### S1. The chain's bytes are not specified closely enough for two builds to agree, and no committed fixture pins them
`sem_stimuli.md::§5` ("SHA-256 over the last chain … and its `(npc_key, site index, value)` arrays … (dtype, shape, little-endian bytes, length-prefixed, after rounding)").

These questions are left open:
- **Prefix width and dtype form.** How wide is the length prefix (u32 or u64), and in what form is the dtype written? `sim_core.md` §9 already fixes both for the tick digest (`dtype.str`, u64 little-endian integers, a string as its u64 length and its UTF-8 bytes), but §5 doesn't cite it.
- **Whether `npc_key` is an array at all.** Measured in the venv: `np.array(['ab','c'])` is `<U2`, UTF-32 padded to the longest key (`6100000062000000 6300000000000000`). The hashed bytes of one NPC's key would change when another NPC with a longer key joins.
- **Rounding.** "After rounding": to what quantum, by what rule, and is the result stored as a float or as integer quanta? Measured: `np.rint([-0.4, 0.4])` gives `-0.0, 0.0`, whose bytes differ (`…0080` against `…0000`). Two values that are equal after rounding can therefore hash differently.
- **What a chain step covers.** Are the three arrays concatenated or hashed separately, and in what order? Is the lane key (or the tick) inside the hash?
- **The tick line's text.** In what text form does a tick line carry a chain (64 lowercase hex, like `digest`)? How are an events lane's and a bound lane's names spelled in the `lanes` map, given that `checks.identity_key` forbids `:`?

Every shipped world's tick lines carry `lanes: {}` (O191 (2)), so no golden log exercises a single chain byte. The encoding can drift between builds and no committed fixture will notice. That breaks CLAUDE.md, "Wire and save formats: a round trip plus committed golden fixtures", and §14's "goldens per line kind".

**Failure scenario.** The 5a build hashes `npc_key` as `<U` and the agent-line build hashes UTF-8 with a u64 length prefix. Every v1 log recorded with a toy or real lane then reports every lane differing from tick 1. Under D1's fix that is a spurious failure; without it, the signal is noise.

**Proposed fix (unverified).** Name §9's encoding conventions as the chain's: `npc_key` as a u64 length plus its UTF-8 bytes, values as int64 quanta of the row's declared quantum, a u64 site index, and the step defined as `chain_t = SHA-256(chain_{t−1} ‖ members)`. Commit a format fixture: a fixed toy lane, its arrays over three ticks, and their chain hex.

### S2. `producers` is unreachable in replay, so "an unbound row's law swap keeps goldens green" cannot hold
`sem_stimuli.md::§5` (the lane key, and "Adding a row, or an unbound row's law swap, keeps goldens green"); `boundaries.md::§6.3` ("each body, need and coupling law's name, version and cadence … in the world part, refused on mismatch"); `docs/plans/checklists.md` (Step 5a, the digest plants).

Every `(law, version)` in a lane's `producers` is also in the world part's `laws`, which `replay.py` refuses before any tick (`CONTENT_MISMATCH`). The brief says the same at item 5: "a changed law version can't serve: the world part refuses it first". A replay can therefore never reach a lane whose key changed only by `producers`.

A law swap also changes the world digest. The law writes the fields the row reads, and those are digested cell fields (§9 member 1), so the golden fails at `first_difference` or is refused outright. The sentence "an unbound row's law swap keeps goldens green" is false under the merged world-part rule. Only "adding a row" and a `derivation_version` bump are reachable.

Two plants are weaker than they look:
- **The two-hop producer plant** ("a toy producer two hops upstream bumped alone changes the row's key") can only be a unit test of the key computation. It never exercises replay.
- **The one-quantum plant** ("a toy law change … requiring a first differing tick named by the per-tick lanes") can't show that the lanes name anything if the toy law writes a digested field. The world digest names the same tick, so the test passes with lanes ignored, and a test that cannot fail is a BLOCKER by the charter.

**Proposed fix (unverified).**
- Strike "or an unbound row's law swap" from §5, or say that `producers` serves the agent home's lane keys (D13) rather than replay.
- In the checklist, make the one-quantum plant change a value the world digest does not see: a non-digested field the toy row reads, or the row's reduction. Then assert both `first_difference is None` and the lane's named tick.

### S3. Whether the v0 golden still *replays* after 5a is undecided, and the regeneration path would overwrite it
`boundaries.md::§6.3` ("A v0 log (O123) migrates"); `bodies.md::§12` ("6c's and 5a's goldens (`v0/`, `v1/`) … stay committed"); `checklists.md` (Step 5a).

The world part includes `registry`, which is `digest({"fields": [asdict(f) …], "inputs": …})` (`simulation.py::identity`). The 5a checklist reserves `contact_exchange` and `radiant_emitters` "in the registry", and the lane keys need a row's `derivation_version`. If either lands as `FIELDS` entries or as new `Field` attributes, the registry digest moves. Then `v0/alley.log` migrates and reads, but replay refuses it with `content_mismatch: registry`, so it stops being replayable.

`test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` then goes red. The repair the file offers, `test_replay.py`'s `__main__`, rewrites `GOLDEN`, which is the `v0/` path, with a v1 log. That would destroy the fixture §12 says stays committed. No 5a checklist item records the `v1/` golden that `bodies.md` §12 attributes to 5a. Only the brief's exit test mentions a re-record, without a path.

**Failure scenario.** The 5a author runs `python tests/test_replay.py` on a Mac to fix the red test. `v0/alley.log` becomes a macOS-recorded v1 log. `test_the_golden_is_the_scripted_session_recorded_on_linux` catches the machine, but on CI the "old golden still replayable" property is gone with no record of it.

**Proposed fix (unverified).** State in the 5a checklist:
- whether 5a moves the registry digest;
- if it does, that `v0/` stays byte-identical and is tested as "migrates and reads" (and refused by `registry` on replay);
- that `v1/` is recorded on CI's ubuntu-26.04 image (O152 (4), O153 (2));
- that the regeneration entry point writes to the current version's directory.

### S4. The v0→v1 migration is under-defined at three points
`boundaries.md::§6.3`; `sim_core.md::§14` ("a v0 log migrates to v1, its slots and tick lines with no lanes").

1. **A non-null v0 slot.** The v0 schema accepted a `lanes` digest (and `rows` and others). "Null slots read as no lanes" doesn't say what a v0 header with a non-null `lanes` becomes. Dropping it silently is exactly a changed lane accepted without a word. It should be refused (`bad_shape`), since no writer ever produced one.
2. **"No lanes" on a tick line.** On a migrated tick line, "no lanes" can mean `{}` or `null`. §14's v1 rule is `null` unless published. A migrated published line should be `{}` and the others `null`, or a migrated log's lines fail v1's own rule.
3. **The line-identity rule.** The reader holds each line to being "the one line its value writes" (`read_log`: `encode_line(header.document()) != first`). `Header.document()` stamps the *current* version. A migrated line can't equal its re-encoding at v1, so a straightforward build either refuses every v0 log or drops the identity check. The contract should say that identity is checked at the line's own version, before migration.

### S5. The set of lanes on a tick line, and where an NPC set comes from, are not stated
`sem_stimuli.md::§5` ("none without an NPC"); `sim_core.md::§14`.

Chains exist only for lanes with NPCs, so the keys in a tick line's `lanes` map vary from tick to tick, and the reader has no rule for them. If a lane present in the log is missing on the replaying side, or the reverse, and the comparison iterates one side's map, the missing lane is never compared. That is a silent acceptance path beside D1. Rule needed: the reader refuses a chain for a lane the header doesn't list, and replay treats a set mismatch at any tick as a difference.

Related: the contract doesn't say that a lane's NPC set and sites come only from logged records (5b's `join`) or the world's documents. At 5a the toy row needs an NPC from somewhere. If a test injects it by a hook, a value that isn't recorded reaches the log's chains, and a replay from the log alone can't reproduce them.

**Proposed fix (unverified).** One clause in §5: a lane's NPC set is the world's, as logged records build it, and nothing else; the toy row's NPC comes from its scene document.

---

## NIT

- **N1. A transient lane difference can go unattributed.** `sem_stimuli.md::§5` ("per published tick"). A lane difference that occurs only at an unpublished tick is first visible at the next published tick, as `unchecked` already says for the world digest. Say so, so "first differing tick" isn't read as exact there. Also say who owns the chain: the host's writer and reader (zeros when a `Recorder` opens a segment) or the core (zeros at construction and `restore`). A `Recorder` opened on a simulation that has already stepped, without a restore, gives a nonzero starting chain in the core version.
- **N2. Non-law writers are excluded from the closure without saying so.** `sem_stimuli.md::§5` (producers). The closure counts laws only. Non-law writers (the applier, topology, construction) are excluded, which is safe because their behaviour is versioned in the world part (`vocabulary`, `registry`, `scene`). State it, so a reader doesn't add them.
- **N3. The tick line has no size bound.** `recorder.py::_TICK_LINE_BYTES` is a constant, but the tick line now grows with its lane count. §14's 1 MiB line cap bounds lanes per tick at roughly 1 MiB ÷ (64 hex + name + punctuation). Name the bound, or the writer's refuse-before-logging check can't be exact.

---

## Checked, nothing found

- **Seed and cadence.** The chain starts from 32 zero bytes at each segment's start and advances only on published ticks. Unpublished and rolled-back lines carry `lanes: null`, parallel to `digest`. Both sides take the decision from the same `Ending.status`, which is compared first, so they agree on which ticks advance. This is deterministic.
- **Restore.** The chain isn't in the checkpoint (§9 lists the checkpoint's contents without it) and restarts per segment. A segment's replay from `restore` reproduces it without new checkpoint state.
- **The tick digest scheme.** Lanes are not §9 members, so 5a doesn't touch the scheme (`sha256/raw-1` stays until 5b's `raw-2`), and the v0 golden's tick digests are unaffected by the lanes.
- **Interaction with `first_difference`.** It is not contradicted, only unstated (D1). Since `exact` excludes `sem`, a reported change of an unbound key keeps goldens green, as O152 (2) and O191 (3) intend.
- **The refuse side.** It is correctly deferred to the agent line ("The agent line's PR" item), with its plant. Until then nothing can be bound, so nothing should be refused. No stand-in binding contract is introduced.
- **The vocabulary chain.** v0 and v1 logs keep vocabulary 0. After 5b's v2, `Header.read`'s vocabulary check refuses both after migration (`bodies.md` §6.1, `sim_core.md` §14). This is consistent across all three documents.
- **Golden recording.** The brief's exit test and `bodies.md` §12 keep golden recording on CI's Linux image. No text in the diff permits a Mac recording. See S3 for the gap in the path.
- **The producers closure.** Over declared reads and writes at any cadence, it is well defined as a fixpoint on fields. Cross-tick cycles (a law that reads and writes temperature) are harmless, and the closure needs no tick order. See S2 and N2 for its reach.
- **Values that aren't recorded.** None reaches the world: the lanes are read-only digests of published frames, and `Simulation` never reads `lanes`, dilation or the environment. One path reaches the log (S5).
