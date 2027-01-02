"""The clause of a home worker and what the run refuses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.home_work.rules import (
    check_home_worker,
    home_work_clause,
    with_home_work,
)
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    BonusEvent,
    LeaveBucket,
    LeaveTakenEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import PaidHolidayDays, WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.builders import EMPLOYER_50

_CCNL = load_ccnl("comunicazione-artigianato-confartigianato")
_ROLE = frozenset({"lavorante_a_domicilio"})
_DAY = date(2026, 3, 10)
_FULL, _HALF = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))
_BONUS = BonusEvent(_DAY, Decimal(100))


def _request(**facts: object) -> PeriodCalculationRequest:
    fields: dict[str, Any] = {"category": WorkerCategory.OPERAIO, **facts}
    return PeriodCalculationRequest(
        employer=EMPLOYER_50,
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=_CCNL.meta.ccnl_id,
        level_code=_CCNL.levels[0].code,
        roles=_ROLE,
        **fields,
    )


def test_the_role_and_the_clause_make_a_home_worker() -> None:
    """Neither alone does."""
    other = load_ccnl("commercio-confcommercio")

    assert home_work_clause(_CCNL, _ROLE) is _CCNL.parameters.home_work
    assert home_work_clause(_CCNL, frozenset({"cassiere"})) is None
    assert home_work_clause(_CCNL, None) is None
    assert home_work_clause(other, _ROLE) is None


def test_the_ccnl_of_a_home_worker_pays_twelve_months() -> None:
    """No thirteenth, no ferie and no holiday on a Sunday beside the 22%."""
    found = with_home_work(_CCNL, _ROLE)
    work = present(found.work_rules)

    assert found.parameters.additional_months.value_at(_DAY) == 12
    assert (work.leave_rules, work.sunday_holidays) == (None, None)
    clause = present(_CCNL.parameters.home_work).provenance
    assert found.parameters.additional_months.periods[0].provenance == clause
    seniority = found.parameters.seniority_increments
    assert (seniority.maximum_count, seniority.provenance) == (0, clause)
    assert seniority.cadence_months == 12
    assert not seniority.amount_by_level
    assert with_home_work(_CCNL, None) is _CCNL


@pytest.mark.parametrize(
    "facts",
    [
        {},
        {"weekly_hours": _FULL, "full_time_weekly_hours": _FULL},
        {"full_time_weekly_hours": _FULL},
        {"paid_holiday_days": PaidHolidayDays(0)},
        {"events": (_BONUS,)},
    ],
    ids=["none", "full-time", "the-week-of-the-firm", "no-holiday", "a-bonus"],
)
@pytest.mark.parametrize("category", [None, WorkerCategory.OPERAIO])
def test_what_goes_with_the_tariffs(
    facts: dict[str, object], category: WorkerCategory | None
) -> None:
    """Nothing is refused."""
    check_home_worker(_request(**facts), category)


@pytest.mark.parametrize(
    ("facts", "field", "words"),
    [
        (
            {"contract_type": Apprentice(months_elapsed=1)},
            "Employment.contract_type",
            "state Permanent or FixedTerm",
        ),
        (
            {"category": WorkerCategory.IMPIEGATO},
            "Employment.category",
            "pay of the operai",
        ),
        (
            {"weekly_hours": _HALF, "full_time_weekly_hours": _FULL},
            "Employment.weekly_hours",
            (
                r"^Employment\.weekly_hours: a home worker has no part time, "
                r"the tariffs pay the work handed back: leave the hours out$"
            ),
        ),
        ({"weekly_hours": _HALF}, "Employment.weekly_hours", "leave the hours out"),
        (
            {"paid_holiday_days": PaidHolidayDays(1)},
            "PeriodFacts.paid_holiday_days",
            "stands for the holidays",
        ),
        (
            {"individual_elements": (IndividualElement("superminimo", Decimal(10)),)},
            "Employment.individual_elements",
            r"HomeWorkFacts\.tariff_pay",
        ),
        (
            {"events": (_BONUS, LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(8)))},
            "PeriodFacts.events[1]",
            "pay them twice",
        ),
        (
            {
                "events": (
                    OvertimeEvent(_DAY, hours=Decimal(2), kind=OvertimeKind.WEEKDAY),
                )
            },
            "PeriodFacts.events[0]",
            "OvertimeEvent rests on the hours",
        ),
    ],
    ids=[
        "apprentice",
        "impiegato",
        "part-time",
        "hours-without-the-full-week",
        "a-holiday",
        "a-superminimo",
        "ferie",
        "overtime",
    ],
)
def test_what_is_refused_says_what_to_state(
    facts: dict[str, object], field: str, words: str
) -> None:
    """The field, and what stands for it.

    Art. 54 point 5 a) names the operai.
    """
    request = _request(**facts)
    with pytest.raises(InvalidInputError, match=words) as raised:
        check_home_worker(request, request.category)
    assert raised.value.field == field
    assert str(raised.value).startswith(field)
    assert raised.value.feature == "base_salary"
