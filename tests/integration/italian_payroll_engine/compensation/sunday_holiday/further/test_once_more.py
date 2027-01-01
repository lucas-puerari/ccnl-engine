"""The days paid once more on the payslip (Portieri art. 79 c. 4 and its note).

An A3 hired in the year has 1,359.32 a month, 52.2815 a day (26).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.sunday_holiday import services
from italian_payroll_engine.pay_item.models import FixedAllowanceEarning
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies, calculate_period
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_PORTIERI = "portieri-fabbricati-confedilizia"
_FURTHER = "further_holiday_2026-06-regular"


def _june(*rest_days: str) -> PeriodResult:
    request = replace(_req(6, slug=_PORTIERI, level="A3"), holidays_as_permit=rest_days)
    return calculate_period(
        request, repo=BundledKnowledgeRepository(), resolver=bundled_policies()
    )


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(
    ("rest_days", "days", "paid"),
    [
        ((), "2026-06-04,2026-06-29", "104.56"),
        (("06-29",), "2026-06-04", "52.28"),
    ],
    ids=["both", "one-with-a-rest-day"],
)
def test_the_former_festivities_of_june(
    rest_days: tuple[str, ...], days: str, paid: str
) -> None:
    """Corpus Domini and 29 June 2026: a day each, unless a rest day is given."""
    result = _june(*rest_days)

    (line,) = (i for i in result.pay_items if i.item_id == _FURTHER)
    assert isinstance(line, FixedAllowanceEarning)
    assert line.amount == Decimal(paid)
    assert line.quantity == len(days.split(","))
    assert line.source.startswith("Festività retribuita in più: Art. 79")
    (found,) = (d for d in result.decisions if dict(d.inputs).get("days") == days)
    assert found.amount == Decimal(paid)


def test_no_day_without_a_daily_quota(monkeypatch: pytest.MonkeyPatch) -> None:
    """A CCNL whose divisor the engine does not apply pays none of them."""
    monkeypatch.setattr(services, "day_divisor", lambda *_: None)

    assert _FURTHER not in {i.item_id for i in _june().pay_items}
