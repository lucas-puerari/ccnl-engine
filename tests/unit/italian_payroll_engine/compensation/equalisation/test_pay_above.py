"""The pay above the CCNL of the year before, stated by the request.

Federmeccanica art. 13 and Confapi art. 48: the 485 EUR of the elemento
perequativo are reduced "fino a concorrenza" by the pay above the CCNL the
worker received in the year before.  Stated, the run deducts it; not
stated, it reads the individual elements and names the missing fact.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.equalisation.rules import equalisation_outcome
from italian_payroll_engine.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from tests.unit.italian_payroll_engine.compensation.equalisation.test_rules import (
    _CONFAPI,
    _request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def _stated(above: Decimal) -> PeriodCalculationRequest:
    request = _request()
    vars(request)["prior_year"] = PriorYearTaxFacts(pay_above_ccnl=above)
    return request


@pytest.mark.parametrize(
    ("above", "paid"),
    [
        (Decimal(0), Decimal("485.00")),
        (Decimal(100), Decimal("385.00")),
        (Decimal(600), None),
    ],
)
def test_the_stated_pay_reduces_the_element(
    above: Decimal, paid: Decimal | None
) -> None:
    """485 less the pay above the CCNL, never below zero."""
    request = _stated(above)
    events = equalisation_outcome(request, _CONFAPI, RunKind.REGULAR).events
    assert [e.amount for e in events] == ([] if paid is None else [paid])


def test_an_element_excluded_by_any_pay_above() -> None:
    """An element no worker with pay above the CCNL takes: any amount stated."""
    element = _CONFAPI.parameters.equalisation_elements or (
        _CONFAPI.parameters.equalisation_element,
    )
    first = element[0]
    assert first is not None
    excluding = first.model_copy(update={"individual_excludes": True})
    params = _CONFAPI.parameters.model_copy(
        update={"equalisation_element": excluding, "equalisation_elements": ()}
    )
    ccnl = _CONFAPI.model_copy(update={"parameters": params})
    for above, paid in ((Decimal(0), [Decimal("485.00")]), (Decimal(1), [])):
        request = _stated(above)
        events = equalisation_outcome(request, ccnl, RunKind.REGULAR).events
        assert [e.amount for e in events] == paid
