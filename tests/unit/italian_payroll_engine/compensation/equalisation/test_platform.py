"""The guarantee element paid some months after a platform was presented.

Industria turistica, renewal of 21 December 2024, art. 24: "con la
retribuzione relativa al settimo mese dalla presentazione della piattaforma".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.models import EqualisationElement
from italian_payroll_engine.compensation.equalisation.rules import equalisation_outcome
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.inputs import BonusEvent, WelfareEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_TURISMO = load_ccnl("turismo-federalberghi")
_BASE = _TURISMO.parameters.equalisation_element


def _element(**fields: Any) -> EqualisationElement:  # noqa: ANN401
    assert _BASE is not None
    values = {
        "code": "GUARANTEE",
        "yearly": Decimal(140),
        "platform_month": 7,
        "part_time_proportional": True,
        "provenance": _BASE.provenance,
        **fields,
    }
    return EqualisationElement(**values)


def _outcome(
    presented: date | None,
    paid: PeriodId,
    element: EqualisationElement,
    options: dict[str, str] | None = None,
) -> list[tuple[type, Decimal]]:
    ccnl = _TURISMO.model_copy(
        update={
            "parameters": _TURISMO.parameters.model_copy(
                update={"equalisation_element": element}
            )
        }
    )
    request = SimpleNamespace(
        prior_year=PriorYearTaxFacts(),
        period_id=paid,
        level_code="4",
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
        individual_elements=(),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        employer=SimpleNamespace(
            second_level_premium=False,
            second_level_elements=(),
            options=options or {},
            subsector=None,
            platform_presented_on=presented,
        ),
    )
    outcome = equalisation_outcome(
        cast("PeriodCalculationRequest", request), ccnl, RunKind.REGULAR
    )
    return [
        (type(e), e.amount)
        for e in outcome.events
        if isinstance(e, (BonusEvent, WelfareEvent))
    ]


@pytest.mark.parametrize(
    ("presented", "paid", "owed"),
    [
        (date(2026, 2, 10), PeriodId(2026, 9), True),
        (date(2026, 2, 10), PeriodId(2026, 8), False),
        (date(2026, 2, 10), PeriodId(2026, 10), False),
        (date(2026, 2, 10), PeriodId(2027, 9), False),
        (date(2025, 5, 31), PeriodId(2025, 12), True),
        (date(2025, 6, 1), PeriodId(2026, 1), True),
        (date(2025, 6, 1), PeriodId(2025, 1), False),
        (date(2025, 12, 1), PeriodId(2026, 7), True),
        (None, PeriodId(2026, 9), False),
    ],
)
def test_paid_once_with_the_seventh_month(
    presented: date | None,
    paid: PeriodId,
    owed: bool,
) -> None:
    """The month of the platform plus seven, of that year alone; none without it."""
    expected = [(BonusEvent, Decimal("70.00"))] if owed else []
    assert _outcome(presented, paid, _element()) == expected


@pytest.mark.parametrize(
    ("welfare_yearly", "amount"), [(None, "70.00"), (Decimal(200), "100.00")]
)
def test_the_welfare_option_gives_the_element_or_its_own_amount(
    welfare_yearly: Decimal | None, amount: str
) -> None:
    """No welfare amount in the clause: the same sum, in welfare."""
    element = _element(employer_option=True, welfare_yearly=welfare_yearly)
    options = {"guarantee_element": "welfare"}

    assert _outcome(date(2026, 2, 10), PeriodId(2026, 9), element, options) == [
        (WelfareEvent, Decimal(amount))
    ]


@pytest.mark.parametrize("fields", [{"platform_month": None}, {"paid_in_month": 6}])
def test_one_way_to_find_the_month(fields: dict[str, int | None]) -> None:
    """A fixed month or the months after a platform, one of the two."""
    with pytest.raises(ValidationError, match="paid_in_month or platform_month"):
        _element(**fields)
