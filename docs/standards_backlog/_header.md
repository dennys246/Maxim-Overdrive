# Standards backlog: rules waiting for a check

Every rule in CLAUDE.md's "Engineering standards" names its guard. A rule that nothing checks yet points here, so
the gap stays visible. Mechanizing a row beats adding a rule. When a row's check lands, cite the check in CLAUDE.md
and set the row's `status` and `done_in`, rather than deleting it. Each row is one record in `docs/standards_backlog/`;
this table is generated from them by `scripts/records.py index`.

