---
version: 1
id: sealed-set-age-unchecked-at-run-time
slug: sealed-set-age-unchecked-at-run-time
title: The age that decrypts the sealed set is not checked against its digest when it runs.
date: '2027-01-01'
kind: trust boundary
gate: 'none: a planted binary reporting the pinned version passes every check built'
closes_at: the first sealed set never committed in the clear
---
**The age that decrypts the sealed set is not checked against its digest when it runs.** `scripts/age_cli.py` refuses
any version but the pin (`ci/age.env`), but a version is what the binary says of itself: a session could plant a binary
where `age_cli` looks for the pinned install (`$AGE`, or under `$HOME/.cache`), and the owner's next scoring run would
hand it the decrypted set. That takes a deliberate attacker, who can read the set from the public history already (gap
`sealed-set-plaintext-in-public-history`), so the check would add nothing today. It belongs with the first sealed set
that was never committed in the clear: then the binary's digest is checked against the pin file's before every
decryption, as the installer checks the download's.
