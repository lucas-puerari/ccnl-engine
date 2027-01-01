"""Minimum INPS base of a run by qualifica, through the period calculation.

INPS circ. 6/2026 allegato 1, Tabella A: the daily minimum of a qualifica
other than the 58.13 of D.L. 463/1983 art. 7 c. 1 (Agricoltura: impiegato
67.84, dirigente 128.65, operaio 51.70, kept by art. 7 c. 5 from the
adjustment to 58.13).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.minimum_base.notice.services import (
    EXTRA_MONTH_CODE,
    ISSUE_CODE,
)
from italian_payroll_engine.contribution.minimum_base.services import (
    _position,
    _scheduled_days,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import (
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.period.step.services import run_events
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult

_OPERAI = "operai-agricoli-florovivaisti"


def _run(ccnl: str, level: str, **kwargs: object) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl,
            level_code=level,
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=PeriodState.zero(),
            tfr_treasury_fund=False,
            **kwargs,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _minimum(result: PeriodResult) -> tuple[object, object]:
    (decision,) = (d for d in result.decisions if d.capability == "inps_employee")
    return decision.inputs["base"], decision.inputs.get("minimum_base_reason")


@pytest.mark.parametrize(
    ("pattern", "expected"),
    [
        (None, None),
        (WorkPattern(months=frozenset({3})), None),
        (WorkPattern(weekday_hours=tuple(map(Decimal, (0, 0, 0, 0, 1, 8, 0)))), 2),
    ],
)
def test_scheduled_days(pattern: WorkPattern | None, expected: int | None) -> None:
    """An explicit calendar can include Saturdays but exclude Sundays."""
    request = SimpleNamespace(work_pattern=pattern)
    ctx = cast("RunContext", SimpleNamespace(request=request))
    assert _scheduled_days(ctx, (date(2026, 3, 27), date(2026, 3, 29))) == expected


@pytest.mark.parametrize(
    ("pattern", "base", "reason"),
    [
        (None, "178.61", "above_minimum"),
        (
            WorkPattern(weekday_hours=tuple(map(Decimal, (7, 7, 0, 0, 7, 7, 8)))),
            "232.80",
            "raised_to_minimum",
        ),
    ],
)
def test_public_partial_month_reads_the_weekend_schedule(
    pattern: WorkPattern | None, base: str, reason: str
) -> None:
    """Four scheduled days at EUR 58.20 instead of the old six-day bound."""
    result = _run(
        "istruzione-ricerca-aran",
        "ASSISTENTE",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 3, 28)),
        work_pattern=pattern,
    )
    assert _minimum(result) == (Decimal(base), reason)


@pytest.mark.parametrize(
    ("partial", "use_schedule", "scheduled", "absent"),
    [(True, True, 20, 5), (True, False, None, 6), (False, True, None, 6)],
)
def test_only_partial_months_using_the_pattern_count_exact_absences(
    *, partial: bool, use_schedule: bool, scheduled: int | None, absent: int
) -> None:
    """From March 4 there are 20 weekdays; one unpaid week is 5, not 6."""
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2026, 3, 4)) if partial else None,
            work_pattern=WorkPattern(
                weekday_hours=tuple(map(Decimal, (8, 8, 8, 8, 8, 0, 0)))
            ),
            events=(
                AbsenceEvent(
                    date(2026, 3, 9),
                    Decimal(40),
                    end_date=date(2026, 3, 13),
                    working_days=5,
                ),
            ),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    position = _position(ctx, run_events(ctx).totals, use_schedule=use_schedule)
    assert (position.scheduled_days, position.absent.days) == (scheduled, absent)


def test_operaio_agricolo_is_raised_to_51_70() -> None:
    """Area3, March 2026: 991.85 is raised to 26 x 51.70 = 1,344.20."""
    result = _run(_OPERAI, "Area3", category=WorkerCategory.OPERAIO)
    assert _minimum(result) == (Decimal(1344), "raised_to_minimum")


def test_operaio_agricolo_above_51_70_keeps_the_pay() -> None:
    """Area1, March 2026: 1,458.61 + 56.10 of San Giuseppe, above 1,344.20."""
    result = _run(_OPERAI, "Area1", category=WorkerCategory.OPERAIO)
    assert _minimum(result) == (Decimal(1515), "above_minimum")


def test_part_time_operaio_takes_the_hourly_8_94() -> None:
    """20 of 39 hours: 8.94 x 20 x 26 / 6 = 774.80, the 58.13 of par. 5."""
    result = _run(
        _OPERAI,
        "Area3",
        category=WorkerCategory.OPERAIO,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
    )
    assert _minimum(result) == (Decimal(775), "raised_to_minimum")


def test_apprentice_operaio_keeps_the_pay() -> None:
    """Art. 7 c. 5 excludes apprentices as such, whatever the category.

    The Area1 apprentice is paid the 1,458.61 of its area (Allegato 10) and the
    56.10 of San Giuseppe.
    """
    result = _run(
        _OPERAI,
        "Area1",
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(months_elapsed=6),
    )
    assert _minimum(result) == (Decimal(1515), "apprentice_excluded")


def test_unknown_category_of_the_operai_is_undetermined() -> None:
    """51.70 or 58.13: without the category the minimum cannot be fixed.

    991.85 + 38.15 of San Giuseppe.
    """
    result = _run(_OPERAI, "Area3")
    assert _minimum(result) == (Decimal(1030), "category_unknown")


def test_impiegato_agricolo_takes_67_84() -> None:
    """1,686.76 is raised to 26 x 67.84 = 1,763.84."""
    result = _run("impiegati-tecnici-agricoli", "1", category=WorkerCategory.IMPIEGATO)
    assert _minimum(result) == (Decimal(1764), "raised_to_minimum")


def _otd(presence_days: int | None) -> PeriodResult:
    return _run(
        _OPERAI,
        "Area2",
        category=WorkerCategory.OPERAIO,
        contract_type=FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE),
        weekly_hours=WeeklyHours(Decimal(39)),
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
        ordinary_hours_worked=ContributableHours(Decimal(100)),
        presence_days=presence_days,
    )


def test_otd_minimum_counts_the_days_of_presence() -> None:
    """100 hours over 25 days: 1,026.73 is raised to 25 x 51.70 = 1,292.50."""
    assert _minimum(_otd(25)) == (Decimal(1293), "raised_to_minimum")


def test_otd_without_days_names_the_fact() -> None:
    """Below 1,344.20 without the days the minimum misses presence_days."""
    result = _otd(None)
    (issue,) = (i for i in result.issues if i.code == ISSUE_CODE)
    assert _minimum(result) == (Decimal(1027), "presence_days_unknown")
    assert issue.fact == "presence_days"


_READINGS = (
    "no source found says for every employee whether an extra month paid on "
    "its own counts toward the minimum of the month it is paid in: the "
    "amounts shown keep it apart; INPS circ. 196/1995, written for the Fondo "
    "Volo only, counts it there"
)
_LAW = "D.L. 463/1983 art. 7 c. 1; D.Lgs. 81/2015 art. 11 c. 1"


def _turismo(level: str, run: PayrollRun, **kwargs: object) -> PeriodResult:
    """Return a run of 2026 of an impiegato of Turismo Federalberghi.

    Returns:
        The result of the run, from a zero opening state.
    """
    return calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=run.month),
            payment_date=date(2026, run.month, 27),
            run=run,
            ccnl_id="turismo-federalberghi",
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=PeriodState.zero(),
            tfr_treasury_fund=False,
            **kwargs,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _issues(result: PeriodResult) -> list[CalculationIssue]:
    """Return the issues of the result on the minimum base.

    Returns:
        The undetermined minimum and the notice on the extra month.
    """
    codes = {ISSUE_CODE, EXTRA_MONTH_CODE}
    return [i for i in result.issues if i.code in codes]


def test_fourteenth_of_a_low_level_has_a_notice() -> None:
    """Level 7, June: the 14th is contributed on its pay and says why.

    The monthly pay of 1,412.60 is under 26 x 58.13 = 1,511.38.
    """
    result = _turismo("7", PayrollRun.fourteenth(2026, 6))
    (issue,) = _issues(result)
    pay = result.period_gross

    assert _minimum(result)[1] == "extra_month"
    assert issue.code == "inps_minimum_base_extra_month"
    assert issue.capability == "inps_employee"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert not issue.blocks
    assert issue.source is not None
    assert issue.message == (
        f"the INPS base {pay} is the pay of the extra month, not raised to a "
        f"minimum ({_LAW}); in both readings the base of this run is the "
        f"same: {_READINGS}"
    )
    for decision in result.decisions:
        if decision.capability in {"inps_employee", "inps_employer"}:
            assert decision.reason_code == "rates_applied"
            assert decision.amount is not None


def test_ordinary_run_of_the_month_states_its_raise() -> None:
    """Level 7, June: 1,412.60 is raised by 98.78 to 1,511.38."""
    result = _turismo("7", PayrollRun.regular(2026, 6))
    (issue,) = _issues(result)

    assert _minimum(result) == (Decimal(1511), "raised_to_minimum")
    assert not issue.blocks
    assert issue.message == (
        "the INPS base 1412.60 is raised by 98.78 to the minimum 1511.38 "
        f"({_LAW}) and an extra month is paid in the same month; if it "
        "counts toward the minimum, all or part of the raise is not due: "
        f"{_READINGS}"
    )


def test_ordinary_run_of_another_month_has_no_notice() -> None:
    """Level 7, May: raised to 1,511.38, but no extra month is paid."""
    result = _turismo("7", PayrollRun.regular(2026, 5))

    assert _minimum(result) == (Decimal(1511), "raised_to_minimum")
    assert _issues(result) == []


def test_ordinary_run_above_the_minimum_has_no_notice() -> None:
    """Level 5, June: 1,590.27 needs no raise, though a 14th is paid."""
    assert _issues(_turismo("5", PayrollRun.regular(2026, 6))) == []


def test_adjustment_of_a_low_level_stays_undetermined() -> None:
    """Level 7, an adjustment of June: the reading can move the month."""
    result = _turismo("7", PayrollRun.adjustment(2026, 6))
    (issue,) = _issues(result)

    assert issue.code == ISSUE_CODE
    assert issue.blocks


def test_domestic_work_has_no_notice() -> None:
    """Domestic contributions are by the hour: no minimum, no notice."""
    result = _run(
        "lavoro-domestico-non-convivente",
        "A",
        weekly_hours=WeeklyHours(Decimal(20)),
        contributable_hours=ContributableHours(Decimal(80)),
    )
    assert _issues(result) == []
