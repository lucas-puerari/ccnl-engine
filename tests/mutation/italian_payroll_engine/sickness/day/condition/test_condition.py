"""A sick day before the service the CCNL asks, and the short illnesses.

INPS rules of the tests: three waiting days, no cover.  The CCNL pays 65%,
the first two days only from an illness of nine days (Proprietari di
fabbricati art. 106).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import Literal

import pytest

from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.condition.rules import (
    day_conditions,
    in_probation,
    starts_after_probation,
)
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.entitlement.models import (
    SicknessEntitlement,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory

_ZERO, _RATE, _STAY = Decimal(0), Decimal("0.65"), Decimal("0.60")
_MONDAY = date(2026, 3, 2)
_WITHIN = CcnlDay(beyond_comporto=False, rate=_RATE, carenza_rate=_RATE)
_BEYOND = CcnlDay(beyond_comporto=True, rate=_RATE, carenza_rate=_RATE)
_THREE_MONTHS = SicknessEntitlement(service_months=3)


def _rules(
    entitlement: SicknessEntitlement | None = None,
    *,
    hired: date | None = None,
    probation: date | None = None,
    min_days: int | None = None,
) -> SickPayRules:
    return SickPayRules(
        inps=load_sick_pay_rates(),
        inps_cover=False,
        ccnl=SicknessRules(
            carenza_integration_rate=_RATE,
            full_pay_integration_rate=_RATE,
            hospital_employer_share=_STAY,
            after_probation=True,
            entitlement=entitlement,
            carenza_min_days=min_days,
        ),
        worker=SicknessWorker(hired_on=hired, probation_until=probation),
    )


@pytest.mark.parametrize(
    ("day", "expected"),
    [(date(2026, 3, 9), (True, _ZERO)), (date(2026, 3, 10), (False, _STAY))],
)
def test_a_stay_before_the_service_is_not_paid(
    day: date, expected: tuple[bool, Decimal]
) -> None:
    """Hired on 10 December 2025: the right starts on 10 March."""
    rules = _rules(_THREE_MONTHS, hired=date(2025, 12, 10))
    assert day_conditions(rules, _WITHIN, day, hospital=True) == expected


def test_the_probation_holds_with_the_service_done() -> None:
    """Either condition leaves the day out, with or without the other."""
    hired = date(2020, 1, 1)
    trial = _rules(_THREE_MONTHS, hired=hired, probation=_MONDAY)
    assert day_conditions(trial, _WITHIN, _MONDAY, hospital=True) == (True, _ZERO)
    after = _MONDAY + timedelta(days=1)
    assert day_conditions(trial, _WITHIN, after, hospital=True) == (False, _STAY)
    alone = _rules(probation=_MONDAY)
    assert day_conditions(alone, _WITHIN, _MONDAY, hospital=True) == (True, _ZERO)


@pytest.mark.parametrize(
    ("scope", "apprentice", "reached"),
    [
        (True, False, True),
        (True, True, True),
        ("apprentices", True, True),
        ("apprentices", False, False),
        (False, True, False),
    ],
)
def test_whom_the_probation_reaches(
    scope: bool | Literal["apprentices"], apprentice: bool, reached: bool
) -> None:
    """UNEBA art. 22 names the apprentices alone."""
    rules = _rules(probation=_MONDAY)
    rules = replace(
        rules,
        ccnl=rules.ccnl.model_copy(update={"after_probation": scope}),
        worker=replace(rules.worker, apprentice=apprentice),
    )

    assert starts_after_probation(rules) is reached
    assert in_probation(rules, _MONDAY) is reached
    assert in_probation(rules, _MONDAY + timedelta(days=1)) is False


def test_no_share_off_a_stay_or_past_the_comporto() -> None:
    """The hospital share needs a stay within the comporto."""
    rules = _rules()
    assert day_conditions(rules, _WITHIN, _MONDAY, hospital=False) == (False, _ZERO)
    assert day_conditions(rules, _BEYOND, _MONDAY, hospital=True) == (False, _ZERO)


@pytest.mark.parametrize(
    ("entitlement", "days", "unpaid"),
    [
        (SicknessEntitlement(short_unpaid_days=2), 8, 2),
        (SicknessEntitlement(short_unpaid_days=2), 9, 0),
        (SicknessEntitlement(service_months=3), 8, 3),
        (None, 8, 3),
        (None, 9, 0),
    ],
)
def test_the_unpaid_days_of_a_short_illness(
    entitlement: SicknessEntitlement | None, days: int, unpaid: int
) -> None:
    """Two when the CCNL says two, else the whole waiting period of three."""
    last = _MONDAY + timedelta(days=days - 1)
    segments = classify_days(
        SicknessEpisode("a", _MONDAY, last),
        (_MONDAY, last),
        SicknessHistory(),
        _rules(entitlement, hired=date(2020, 1, 1), min_days=8),
    )
    nothing = sum(
        (s.last - s.first).days + 1 for s in segments if s.worker_rate == _ZERO
    )
    assert nothing == unpaid
    assert {s.worker_rate for s in segments} - {_ZERO} == {_RATE}
