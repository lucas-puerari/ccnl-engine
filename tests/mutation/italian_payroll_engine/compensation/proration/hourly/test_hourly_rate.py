"""What an hour of a selected rate is paid, and the rise of a sub-sector."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from italian_payroll_engine.compensation.hourly.models import HourlyPay
from italian_payroll_engine.compensation.hourly.rate.models import SubsectorRise
from italian_payroll_engine.compensation.proration.hourly.rules import paid_hourly_rate
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_RISE = SubsectorRise(subsectors=("sea",), rate=Decimal("0.20"), provenance=_SOURCE)
_RULE = ("x:hourly_pay.subsector_rise", _SOURCE)


def _request(subsector: str | None, elements: str | None) -> SimpleNamespace:
    return SimpleNamespace(
        employer=SimpleNamespace(subsector=subsector),
        hourly_pay_elements=None if elements is None else Decimal(elements),
    )


@pytest.mark.parametrize(
    ("rate", "subsector", "elements", "rise", "expected"),
    [
        ("10", "sea", None, _RISE, (Decimal("12.00"), (_RULE,))),
        ("10", "sea", "1", _RISE, (Decimal("13.20"), (_RULE,))),
        ("10", "city", "1", _RISE, (Decimal(11), ())),
        ("10", None, None, _RISE, (Decimal(10), ())),
        ("10", "sea", "1", None, (Decimal(11), ())),
        (None, "sea", "1", _RISE, (None, ())),
    ],
    ids=["rise", "elements", "elsewhere", "unstated", "no-clause", "no-rate"],
)
def test_the_hour_paid(
    rate: str | None,
    subsector: str | None,
    elements: str | None,
    rise: SubsectorRise | None,
    expected: tuple[Decimal | None, tuple[object, ...]],
) -> None:
    """The rate and the elements, raised where the clause says so."""
    spec = HourlyPay.model_construct(subsector_rise=rise, provenance=_SOURCE)
    paid = paid_hourly_rate(
        None if rate is None else Decimal(rate),
        _request(subsector, elements),  # type: ignore[arg-type]
        spec,
        "x",
    )

    assert paid == expected


def test_a_rise_needs_rates() -> None:
    """There is nothing to raise in a pay divided by the hours."""
    with pytest.raises(ValidationError, match="a sub-sector rise needs rates to raise"):
        HourlyPay(
            categories=(WorkerCategory.OPERAIO,),
            subsector_rise=_RISE,
            provenance=_SOURCE,
        )
