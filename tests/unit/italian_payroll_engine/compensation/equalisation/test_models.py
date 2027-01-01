"""An equalisation element is paid in one month: a fixed one or after a platform."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.compensation.equalisation.models import (
    EqualisationElement,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_PROVENANCE = RuleProvenance(status=ProvenanceStatus.ASSUMED)


def _element(**month: object) -> EqualisationElement:
    return EqualisationElement.model_validate({
        "code": "x",
        "yearly": Decimal(100),
        "provenance": _PROVENANCE,
        **month,
    })


@pytest.mark.parametrize("month", [{"paid_in_month": 6}, {"platform_month": 7}])
def test_one_of_the_two_months_is_stated(month: dict[str, int]) -> None:
    """The run that pays it follows from either."""
    element = _element(**month)

    assert (element.paid_in_month, element.platform_month) == (
        month.get("paid_in_month"),
        month.get("platform_month"),
    )


@pytest.mark.parametrize("month", [{}, {"paid_in_month": 6, "platform_month": 7}])
def test_neither_or_both_months_are_refused(month: dict[str, int]) -> None:
    """The element would have no month, or two."""
    with pytest.raises(ValidationError, match="paid_in_month or platform_month"):
        _element(**month)
