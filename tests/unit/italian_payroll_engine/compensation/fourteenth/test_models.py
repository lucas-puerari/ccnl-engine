"""A quattordicesima of more hours than a month, or by the size of the firm."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.fourteenth.models import (
    FourteenthHours,
    HeadcountMonths,
    months_for,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.allowance.models import Allowance

_SOURCE = RuleProvenance(status=ProvenanceStatus.ASSUMED)


def _hours(hours: int, month: int = 174) -> FourteenthHours:
    return FourteenthHours(
        hours=Decimal(hours),
        month_hours=Decimal(month),
        allowances=("CONTINGENZA",),
        provenance=_SOURCE,
    )


def _months(value: str) -> TimeSeries:
    period = ValidityPeriod(
        valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(value)
    )
    return TimeSeries(periods=(period,))


def test_the_pay_of_the_month_is_raised_to_the_hours() -> None:
    """174.00 a month of 174 hours is one euro an hour: 226.00."""
    assert _hours(226).raised(Decimal(174)) == Decimal(226)


@pytest.mark.parametrize("hours", [174, 173])
def test_the_hours_exceed_those_of_a_month(hours: int) -> None:
    """One of a month, or shorter, needs no clause of its own."""
    with pytest.raises(ValidationError) as refused:
        _hours(hours)

    (error,) = refused.value.errors()
    assert error["msg"] == (
        "Value error, the hours of the quattordicesima exceed those of a month"
    )


@pytest.mark.parametrize(
    ("code", "individual", "covered"),
    [("CONTINGENZA", False, True), ("IAR", False, False), ("merit", True, True)],
)
def test_the_allowances_paid_on_all_the_hours(
    code: str, individual: bool, covered: bool
) -> None:
    """Those named and the elements of the worker."""
    allowance = cast("Allowance", SimpleNamespace(code=code, individual=individual))
    assert _hours(226).covers(allowance) is covered


_TEN, _FORTY, _MORE = _months("13.35"), _months("13.5"), _months("14")
_BANDS = (
    HeadcountMonths(up_to=10, months=_TEN),
    HeadcountMonths(up_to=40, months=_FORTY),
    HeadcountMonths(months=_MORE),
)


@pytest.mark.parametrize(
    ("headcount", "months"),
    [(1, _TEN), (10, _TEN), (11, _FORTY), (40, _FORTY), (41, _MORE), (None, None)],
)
def test_the_first_size_that_holds_the_firm(
    headcount: int | None, months: TimeSeries | None
) -> None:
    """The limit is inside its band; a size not known has none."""
    assert months_for(_BANDS, headcount) == months


def test_a_firm_above_every_size_keeps_the_agreement() -> None:
    """Without an open band, and without bands at all."""
    assert months_for(_BANDS[:2], 41) is None
    assert months_for((), 5) is None
