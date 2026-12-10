# Documentary surveys

One `<ccnl_id>.json` per CCNL, reviewed against its signed text. A survey is
not generated from bundle capabilities or limitations. `texts` records the
signed edition(s) examined: HTTPS URL, SHA-256 of the source bytes, edition
and signature date. `institutes` lists each applicable economic institute,
variant and clause, with `requirement_ids` linking matching census rows. Each
linked requirement must have an exact collected scenario; unknown or unmapped
clauses are gaps. `exclusions` records out-of-scope institutes with source
clauses and specific reasons (not a substitute for missing implementation).

An empty census needs `perimeter_verified: true` and a nonempty
`perimeter_reason` documenting the text review; this is never inferred from
an empty list. A review of only part of a text must not claim verification.
The Federmeccanica record is an initial, **incomplete** example of an
identified signed edition and a cited institute; its full perimeter has not
been verified, and its row remains open.

`survey-baseline.json` lists contracts missing a survey at introduction.
`--check` rejects newly missing surveys (including removal of an existing
survey). After reviewing a contract, run
`python scripts/completeness/report.py --update-survey-baseline` explicitly;
this command intersects the current missing set with the existing baseline
and cannot add new entries. The baseline may only shrink. Completeness still
requires the survey, census rows, scenarios and all existing gates.
