# Leaves of a public employee

Use these rules for leave paid by a public administration. For example, the administration restores the applicable share of parental leave pay.

Back to [absence and termination events](work-rules-events.md).

For public employees, the administration pays maternity, parental leave and
permits rather than claiming an INPS indemnity (D.Lgs. 151/2001 art. 2 c. 2).
The engine deducts absent days and restores the share paid under the
applicable law or agreement. `work_rules.insured_absence.employer_paid` holds one clause for each leave: maternity, paternity,
parental, sickness of a child, violence, L. 104/1992, marriage (fifteen consecutive days) and the ten hours a
year of L. 106/2025 (whole: our reading; the caller keeps the count of the year). The daily rests of the first
year are hours of work for the pay (art. 39 c. 2).

| Leave | Paid | Pension | TFS or TFR | Credit fund and life insurance |
|---|---|---|---|---|
| Paid whole | the share of the clause, 100% | on what is paid | whole | whole |
| Parental, after the first days | 80% or 30% (art. 34) | on what is paid | on the whole pay | on the whole pay |
| Parental or sickness of a child, no pay | nothing | none | none | on the whole pay |
| Extraordinary (art. 42 c. 5) | the last fixed pay, within the ceiling | on what is paid | none | on what is paid |

A day without any pay leaves the TFS and TFR base: INPS messaggio 2968/2020 keeps only the days at a reduced
pay in it, and the rest is our reading. Where no clause says what a day without pay takes off, the days that
lose pay have the notice `public_leave_day_unsettled`. The first days of parental leave use up the months at
80%. The extraordinary leave is set by the law and needs no clause; its last pay holds the rateo of the 13th,
and the ceiling is the yearly total less the pension contributions of the administration
(`extraordinary_leave.yearly_totals`). For the sickness of a child the `AbsenceEvent` of reason
`child_sickness` states `child_born_on` and `child_paid_days_before`; each is a `missing_fact` when absent.
The violence leave lasts 90 working days, or the `max_days` of the clause (120 in Istruzione e Ricerca). The
days at 80% or 30% are paid on the fixed pay: where `parental_base_pay` states more, the notice
`public_leave_statutory_floor` names what the indemnity of the law could add. A leave without a clause posts
nothing and is `incomplete` (`public_leave_clause_unread`): the parental leave and the sickness of a child in
the Forze di polizia.

Hours of leave need the hourly base of the agreement. Hours paid whole change nothing in the month, so without
a verified base the run stays payable: it posts no line, has the notice `public_leave_hours_paid_whole` and
its decision states `hours_not_priced` in place of an amount. Hours paid in part, or not paid, block the run
(`parental_hours_underived` and the like).
