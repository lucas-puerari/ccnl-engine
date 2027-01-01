"""The INPS minimum of a month not paid in full, on whole runs of March 2026.

Commercio level VII, monthly pay 1,395.89 below 26 x 58.13 = 1,511.38, and
level IV above it.  The days paid are counted from INAIL circ. 25/2026 p. 7
and from the UniEmens technical document pp. 55-56; a month with a benefit of
INPS or INAIL has no minimum (INPS circ. 6/2026 par. 1).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodInput,
)
from italian_payroll_engine.contribution.minimum_base.notice.services import (
    DAYS_CODE,
    EXTRA_MONTH_CODE,
    ISSUE_CODE,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import (
    AbsenceEvent,
    NoticeIndemnityEvent,
    SickLeaveEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    Permanent,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from tests.integration.italian_payroll_engine.period.degraded import (
    DEGRADED,
    DegradedRepository,
    without_daily_quota,
)
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_D = Decimal
_HIRED_16 = EmploymentPeriod(date(2026, 3, 16), None)
_LEFT = EmploymentPeriod(
    date(2025, 1, 1),
    date(2026, 3, 31),
    TerminationCause.RESIGNATION,
    just_cause=False,
)
_LAW = "D.L. 463/1983 art. 7 c. 1; D.Lgs. 81/2015 art. 11 c. 1"
_DAYS = (
    "our reading: six days a week from Monday to Saturday in a month begun or "
    "ended, at most 26; 26 less one for each day of unpaid absence and six for "
    "a whole week; for a part time the hours of the month less those absent; "
    "INPS gives no example of it: read in INAIL circ. 25/2026 p. 7 and in the "
    "UniEmens technical document pp. 55-56"
)
_ON_TOP = (
    "no source found says for every employee whether the ratei of the extra "
    "months, the leave left and the notice count toward the minimum of the "
    "month they are paid in: the amounts shown keep them apart, as an extra "
    "month paid on its own; INPS circ. 196/1995, written for the Fondo Volo "
    "only, counts an extra month there"
)


def _march(*events: WorkEvent, **worker: object) -> PeriodResult:
    """Return the run of March of an operaio, level VII unless ``worker`` says it.

    Returns:
        The result of the run.
    """
    operaio = {"level_code": "7", "category": WorkerCategory.OPERAIO, **worker}
    return commercio_run(*events, **operaio)  # type: ignore[arg-type]


def _minimum(result: PeriodResult) -> tuple[object, object]:
    (decision,) = (d for d in result.decisions if d.capability == "inps_employee")
    return decision.inputs["base"], decision.inputs.get("minimum_base_reason")


def _issues(result: PeriodResult) -> list[CalculationIssue]:
    codes = {ISSUE_CODE, EXTRA_MONTH_CODE, DAYS_CODE}
    return [i for i in result.issues if i.code in codes]


def _absent(day: int, hours: str = "8") -> AbsenceEvent:
    return AbsenceEvent(date(2026, 3, day), _D(hours), working_days=1)


def _sick(first: int, last: int) -> SicknessEpisode:
    return sickness_episode("s", date(2026, 3, first), date(2026, 3, last))


def test_an_unpaid_day_takes_one_of_the_26() -> None:
    """1,379.64 is raised to 25 x 58.13 = 1,453.25, and the notice says so."""
    result = _march(_absent(10))
    (issue,) = _issues(result)

    assert _minimum(result) == (_D(1453), "raised_to_minimum")
    assert (issue.code, issue.capability) == (DAYS_CODE, "inps_employee")
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert not issue.blocks
    assert issue.source is not None
    assert issue.message == (
        "the month is not paid in full: its minimum INPS base is counted on 25 "
        f"days ({_LAW}) and the base is 1453.25; {_DAYS}"
    )


def test_a_hire_is_counted_from_his_first_day() -> None:
    """From Monday 16 March: 14 days, 813.82; one of them absent, 755.69."""
    assert _minimum(_march(employment_period=_HIRED_16)) == (
        _D(814),
        "raised_to_minimum",
    )
    assert _minimum(_march(_absent(25), employment_period=_HIRED_16)) == (
        _D(756),
        "raised_to_minimum",
    )


def test_a_part_month_the_ccnl_does_not_price_has_no_pay_to_raise() -> None:
    """Without a daily quota the pay of the month is not known, nor its base."""
    engine = PayrollEngine(repository=DegradedRepository(without_daily_quota))
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=DEGRADED,
                level_code="3",
                contract_type=Permanent(),
                employment_period=_HIRED_16,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
        )
    )
    (issue,) = _issues(result)

    assert _minimum(result) == (_D(0), "month_pay_unknown")
    assert issue.blocks
    assert "the pay of the month is not known" in issue.message


def test_the_unpaid_hours_of_a_part_timer() -> None:
    """20 of 40 hours, four absent: 8.72 x 82.67 hours = 720.85."""
    result = _march(
        _absent(10, "4"),
        weekly_hours=WeeklyHours(_D(20)),
        full_time_weekly_hours=WeeklyHours(_D(40)),
    )
    (issue,) = _issues(result)

    assert _minimum(result) == (_D(721), "raised_to_minimum")
    assert "is counted on 82.67 hours (" in issue.message


@pytest.mark.parametrize("stated", ["week-days", "pattern"])
def test_the_week_the_caller_states(stated: str) -> None:
    """Monday to Wednesday: three of six days are three, of five are refused."""
    event = AbsenceEvent(
        date(2026, 3, 9), _D(20), end_date=date(2026, 3, 11), working_days=3
    )
    six: dict[str, object] = (
        {"full_time_week_days": 6}
        if stated == "week-days"
        else {
            "work_pattern": WorkPattern(
                weekday_hours=(_D(7), _D(7), _D(7), _D(7), _D(7), _D(5), _D(0))
            )
        }
    )

    assert _minimum(_march(event, **six)) == (_D(1337), "raised_to_minimum")
    refused = _march(event)
    (issue,) = _issues(refused)
    assert _minimum(refused)[1] == "week_partly_absent"
    assert issue.code == ISSUE_CODE
    assert issue.message == (
        "the pay of the month 1269.27 is below the minimum of up to 1511.38 the "
        f"month can have ({_LAW}) and the minimum cannot be fixed "
        "(week_partly_absent): the days of absence of a week of five or less "
        "count one day each or their share of six: the base is 1336.99 on 23 "
        "days or 1278.86 on 22 days; the contributions are undetermined, the "
        "amounts shown are computed on the actual base 1269.27"
    )


def test_a_saturday_asks_for_the_days_of_the_week() -> None:
    """Friday 13 and Saturday 14: one day of a week of five, two of six.

    1,395.89 less 2 / 26 is 1,288.51: 25 days are 1,453.25, 24 are 1,395.12.
    """
    event = AbsenceEvent(
        date(2026, 3, 13), _D(16), end_date=date(2026, 3, 14), working_days=2
    )
    refused = _march(event)
    (issue,) = _issues(refused)

    assert _minimum(refused)[1] == "week_days_unknown"
    assert (issue.code, issue.blocks) == (ISSUE_CODE, True)
    assert issue.fact == "full_time_week_days"
    assert "(Employment.full_time_week_days)" in issue.message
    assert "is 1453.25 on 25 days or 1395.12 on 24 days;" in issue.message
    for days, base in ((5, 1453), (6, 1395)):
        stated = _march(event, full_time_week_days=days)
        assert _minimum(stated) == (_D(base), "raised_to_minimum")


def test_a_pay_between_the_counts_is_refused_with_both_bases() -> None:
    """Pulizia artigianato, three days of a week: 23 days or 22.

    Level 4 is paid between the two minima, level 5 below both.
    """
    event = AbsenceEvent(
        date(2026, 3, 9), _D(24), end_date=date(2026, 3, 11), working_days=3
    )
    pulizia = "pulizia-artigianato-confartigianato"
    fourth = _issues(_march(event, ccnl_id=pulizia, level_code="4"))
    fifth = _issues(_march(event, ccnl_id=pulizia, level_code="5"))

    assert [i.code for i in (*fourth, *fifth)] == [ISSUE_CODE] * 2
    assert "is 1336.99 on 23 days or 1324.80 on 22 days;" in fourth[0].message
    assert "is 1336.99 on 23 days or 1278.86 on 22 days;" in fifth[0].message


def test_hours_in_one_total_can_take_any_day_of_the_month() -> None:
    """Forty hours stated on Monday 2 March: the days they take are not said."""
    event = AbsenceEvent(date(2026, 3, 2), _D(40))
    (issue,) = _issues(_march(event))

    assert issue.blocks
    assert "is 1511.38 on 26 days or" in issue.message
    assert "on 0 days" in issue.message


def test_a_rate_that_takes_almost_the_whole_pay_is_refused_with_the_amounts() -> None:
    """A day at 165.00 an hour leaves 114.83, less than the 141.76 of 25 days.

    The contributions shown are those of the pay, 11.22 on 115.
    """
    event = AbsenceEvent(date(2026, 3, 10), _D(8), hourly_rate=_D(165))
    result = _march(event)
    (issue,) = _issues(result)
    (inps,) = (i.amount for i in result.pay_items if "inps_employee" in i.item_id)

    assert issue.blocks
    assert _minimum(result)[1] == "contributions_above_pay"
    assert (
        "on the base of 1453.25 the contributions of the worker are 141.76, more "
        "than the pay 114.83; AbsenceEvent.hourly_rate 165 on 2026-03-10 takes "
        "1320.00 for 8 hours"
    ) in issue.message
    assert inps == _D("11.22")


def test_a_pay_that_bears_the_contributions_is_raised() -> None:
    """A day at 160.00 an hour leaves 154.83, more than the 141.76."""
    event = AbsenceEvent(date(2026, 3, 10), _D(8), hourly_rate=_D(160))

    assert _minimum(_march(event)) == (_D(1453), "raised_to_minimum")


def test_a_pay_above_every_count_has_no_issue_and_no_notice() -> None:
    """Commercio VI, three days: 1,579.16 less 3 / 26 is 1,396.95.

    It is below the 1,511.38 of a full month and above the 1,336.99 of 23
    days, the most the three days can leave.
    """
    event = AbsenceEvent(
        date(2026, 3, 9), _D(24), end_date=date(2026, 3, 11), working_days=3
    )
    result = _march(event, level_code="6")

    assert _minimum(result) == (_D(1397), "above_minimum")
    assert _issues(result) == []


def test_a_sickness_the_firm_pays_alone_is_paid_time() -> None:
    """9 and 10 March are waiting days: 1,511.38, no benefit and no notice."""
    result = _march(_sick(9, 10))

    assert _minimum(result) == (_D(1511), "raised_to_minimum")
    assert _issues(result) == []


def test_the_waiting_days_leave_the_unpaid_day_out() -> None:
    """The day of absence of the 25 is the only one not paid: 25 days."""
    assert _minimum(_march(_sick(9, 10), _absent(25))) == (
        _D(1453),
        "raised_to_minimum",
    )


@pytest.mark.parametrize("case", ["alone", "unpaid-day", "hire"])
def test_a_month_with_a_benefit_has_no_minimum(case: str) -> None:
    """INPS pays from the fourth day: the exemption covers the whole month."""
    result = {
        "alone": lambda: _march(_sick(9, 20)),
        "unpaid-day": lambda: _march(_sick(9, 20), _absent(25)),
        "hire": lambda: _march(_sick(18, 27), employment_period=_HIRED_16),
    }[case]()

    assert _minimum(result)[1] == "insurer_benefit_paid"
    assert _issues(result) == []


def test_sick_days_nobody_pays_are_refused() -> None:
    """INPS refuses the sickness and Commercio pays no such day."""
    result = _march(replace(_sick(9, 20), inps_recognized=False))
    (issue,) = _issues(result)

    assert _minimum(result)[1] == "days_paid_by_nobody"
    assert issue.blocks
    assert "neither an insurer nor the employer pays" in issue.message


def test_waiting_days_that_miss_a_fact_leave_the_days_open() -> None:
    """A fixed term without the days worked before: who pays is not known.

    With an indemnity of INPS in the amounts shown, the month has no minimum.
    """
    contract = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)

    waiting = _march(_sick(9, 10), contract_type=contract)
    assert _minimum(waiting)[1] == "absence_in_month"
    indemnified = _march(_sick(9, 20), contract_type=contract)
    assert _minimum(indemnified)[1] == "insurer_benefit_paid"


def test_a_sick_pay_the_caller_states_is_refused() -> None:
    """100.00 and no word on who pays the two days."""
    result = _march(SickLeaveEvent(date(2026, 3, 9), _D(20), sick_days=2))

    assert _minimum(result)[1] == "absence_in_month"


def test_a_leaver_is_raised_on_the_month_alone() -> None:
    """1,395.89 rises to 1,511.38, with 1,534.38 of ratei and leave on top.

    1,511.38 + 1,534.38 = 3,045.76; if they counted it would be 2,930.27.
    """
    result = _march(employment_period=_LEFT)
    (issue,) = _issues(result)

    assert _minimum(result) == (_D(3046), "raised_to_minimum")
    assert (issue.code, issue.blocks) == (EXTRA_MONTH_CODE, False)
    assert issue.message == (
        f"the INPS base 1395.89 is raised by 115.49 to the minimum 1511.38 ({_LAW}) "
        "and 1534.38 of ratei, leave or notice are paid on top of it; if they "
        "count toward the minimum, the base is 2930.27 instead of 3045.76: "
        f"{_ON_TOP}"
    )


def test_a_leaver_inside_the_month_has_both_notices() -> None:
    """To Friday 13 March: 11 days, 639.43, and 1,163.25 on top."""
    period = replace(_LEFT, ended_on=date(2026, 3, 13))
    result = _march(employment_period=period)

    assert _minimum(result) == (_D(1803), "raised_to_minimum")
    assert [i.code for i in _issues(result)] == [DAYS_CODE, EXTRA_MONTH_CODE]


@pytest.mark.parametrize(
    ("events", "worker"),
    [
        ((), {}),
        ((_absent(10),), {}),
        ((_sick(9, 10),), {}),
        ((_sick(9, 10), _absent(25)), {}),
        ((), {"employment_period": _LEFT}),
        ((), {"employment_period": _HIRED_16}),
    ],
    ids=["month", "absence", "waiting-days", "both", "leaver", "hire"],
)
def test_a_worker_above_the_minimum_does_not_move(
    events: tuple[WorkEvent, ...], worker: dict[str, object]
) -> None:
    """Level IV, 1,783.75: the base is the pay and nothing is said."""
    result = _march(*events, **({"level_code": "4"} | worker))

    assert _minimum(result)[1] == "above_minimum"
    assert _issues(result) == []


def test_a_termination_run_counts_what_it_pays() -> None:
    """The run that closes the employment pays the month and the end."""
    run = PayrollRun(RunKind.TERMINATION, 3, 2026)
    result = _march(run=run, employment_period=_LEFT)

    assert _minimum(result) == (_D(2907), "raised_to_minimum")
    assert [i.code for i in _issues(result)] == [EXTRA_MONTH_CODE]


def test_a_notice_indemnity_is_paid_on_top() -> None:
    """The notice is pay of days after the month: the raise stays 115.49."""
    paid = _march(NoticeIndemnityEvent(date(2026, 3, 31)), employment_period=_LEFT)
    (issue,) = _issues(paid)

    assert _minimum(paid)[1] == "raised_to_minimum"
    assert "1395.89 is raised by 115.49 to the minimum 1511.38" in issue.message
