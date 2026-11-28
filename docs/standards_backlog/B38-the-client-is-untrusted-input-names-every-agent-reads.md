---
version: 1
id: B38
slug: the-client-is-untrusted-input-names-every-agent-reads
title: The client is untrusted input (names every agent reads)
date: unknown
rule: The client is untrusted input (names every agent reads)
lands_with: the first content names from outside this repository (guest text, step 7, or mods)
status: open
---
`schema.Text` refuses controls, format characters, Default_Ignorable fillers and variation selectors, and a name with no letter or digit, but a look-alike from another script ("сrate" with a Cyrillic с) or a run of combining marks still passes, so two regions can look identical to an agent or a player (step 3b(b) delta round 1, Trust D4). Since step 3b(b) delta rounds 3 and 4 a name's words follow IDNA2008 (the `idna` package) and the name NFKC, so compatibility twins, blank letters, Default_Ignorables and joiners outside or at the end of their contexts are refused. What remains: cross-script look-alikes, runs of combining marks (`á` plus 60 acute accents), a joiner inside a word where it renders nothing (Tamil `க்` + ZWNJ + `க`, which RFC 5892's virama rule allows), whole numbers in two digit systems that look alike (`١٢` and `۱۲`, or across a separator, `١ ۲`), and the same-script apostrophe pair `O'Brien` / `O’Brien`, which are two entity keys (folding `’` into `'` is Maxim's name rule, `entity_key`, not ours). Fix: TR39's confusable skeleton held unique beside `entity_key`, from Unicode's `confusables.txt` (a data table the core can't read today, so it arrives through a file gate). Also recorded: the rule follows each Python's Unicode database, so a name using a letter new in Unicode 16 loads on 3.14 and is refused on 3.12 (round 3, R3-7); every shipped name is ASCII.
