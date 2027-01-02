"""Full-year run: standard calendar derived from the CCNL, then its changes.

Without ``calendar_override`` the engine runs the calendar the CCNL grants.  A custom
calendar is accepted only as a ``CalendarOverride`` with a domain reason; an
override that drops or lowers a CCNL extra month raises ``InvalidInputError``.
``payment_dates`` moves the day a run is paid on, and leaves the run as it is.
``plan_payments`` lists the payments of a plan before computing them, and
``calculate_next_period`` computes them one at a time from the last state.
"""

from datetime import date

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    PayrollEngine,
)
from italian_payroll_engine.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
    WorkCalendar,
)
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()


def year_request(
    calendar: CalendarOverride | None = None,
    payment_dates: dict[str, date] | None = None,
) -> CompetenceYearPlan:
    """Build a Commercio level 4 input for 2026.

    Returns:
        The year input, with ``calendar`` as the optional override and the
        days of ``payment_dates``, by run id.
    """
    return CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        calendar_override=calendar,
        payment_dates=payment_dates or {},
    )


# Standard calendar: tredicesima in December, quattordicesima in June.
result = engine.calculate_competence_year(year_request())

print(f"Annual gross:        {result.annual_gross}")
print(f"Annual net:          {result.annual_net}")
print(f"Annual employer cost:{result.annual_employer_cost}")
print(f"Runs computed:       {len(result.period_results)}")

for r in result.period_results:
    run_label = r.run.run_id if r.run else str(r.period_id)
    print(f"  {run_label:30s}  gross={r.period_gross}")

# Quattordicesima paid with the July salary: Commercio accrues it from July to
# June, so the run stays the one of June and only its day moves.
july = {"2026-06-fourteenth": date(2026, 7, 27)}
moved = engine.calculate_competence_year(year_request(payment_dates=july))
assert moved.annual_gross == result.annual_gross
print(f"Runs with the quattordicesima paid in July: {len(moved.period_results)}")

# Dropping the quattordicesima is rejected whatever the reason.
only_thirteenth = CalendarOverride(
    calendar=WorkCalendar.from_additional_months(2026, 13),
    reason=CalendarOverrideReason.PAYMENT_MONTH,
    note="attempt to skip the quattordicesima",
)
try:
    engine.calculate_competence_year(year_request(only_thirteenth))
except InvalidInputError as exc:
    print(f"Rejected: {exc}")

# The payments the plan makes, in payment order, before computing any.
payments = engine.plan_payments(year_request())
print(
    "Payments:", ", ".join(f"{p.run_id}@{p.payment_date}" for p in payments[:3]), "..."
)

# One payslip at a time: each run opens on the state the previous one closed.
first = engine.calculate_next_period(year_request())
second = engine.calculate_next_period(year_request(), first.closing_state)
assert [first.run, second.run] == [r.run for r in result.period_results[:2]]
assert second.period_net == result.period_results[1].period_net
print(f"Next payslips: {first.period_id}, then {second.period_id}")
