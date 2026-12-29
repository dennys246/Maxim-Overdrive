# Standards backlog: rules waiting for a check

Every rule in AGENTS.md's "Engineering standards" names its guard, in its row of `docs/standards_guards.md`. A rule that
nothing checks yet points here, so the gap stays visible. Mechanizing a row beats adding a rule. When a row's check
lands, cite the check in the rule's row of `docs/standards_guards.md` and set the row's `status` and `done_in`, rather
than deleting it. Each row is one record in `docs/standards_backlog/`; this table is generated from them by
`scripts/records.py index`.

