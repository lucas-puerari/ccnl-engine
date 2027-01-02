"""A chain whose quattordicesima is worth more hours than a month."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.compensation.element.indemnity.rules import (
    extra_months_unpaid,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.fourteenth.models import FourteenthHours
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_LONGER = FourteenthHours(
    hours=Decimal(226),
    month_hours=Decimal(174),
    allowances=("COST",),
    provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
)


def _allowance(
    code: str, value: str, months: int | None = None
) -> tuple[Allowance, Decimal]:
    monthly = {
        "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": value}]
    }
    allowance = Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": monthly,
        "months_per_year": months,
    })
    return allowance, Decimal(value)


#: 1,740 + 17.40 + 174 on all the hours, 100 and 10 (13 payments) by the month.
_CHAIN = MonthlyPayChain(
    base=Decimal(1740),
    seniority=Decimal("17.40"),
    allowances=(
        _allowance("COST", "174"),
        _allowance("PREMIUM", "100"),
        _allowance("EDR", "10", 13),
    ),
    fourteenth_hours=_LONGER,
)


def _amounts(chain: MonthlyPayChain) -> dict[str, Decimal]:
    return {a.code: v for a, v in chain.allowances}


def test_the_quattordicesima_pays_the_hours_on_the_elements_named() -> None:
    """226 / 174 of the base, the seniority and COST; the premium by the month."""
    chain = _CHAIN.for_extra_month(14)

    assert chain.base == Decimal("2260.00")
    assert chain.seniority == Decimal("22.60")
    assert _amounts(chain) == {"COST": Decimal(226), "PREMIUM": Decimal(100)}


def test_a_chain_of_the_quattordicesima_is_not_raised_again() -> None:
    """The clause is spent once applied."""
    chain = _CHAIN.for_extra_month(14)

    assert chain.fourteenth_hours is None
    assert chain.for_extra_month(14) == chain


def test_the_hours_are_rounded_to_the_cent_by_element() -> None:
    """1,325.21 x 226 / 174 = 1,721.2497."""
    chain = replace(_CHAIN, base=Decimal("1325.21")).for_extra_month(14)
    assert chain.base == Decimal("1721.25")


def test_the_tredicesima_is_one_month() -> None:
    """The clause is of the quattordicesima alone."""
    chain = _CHAIN.for_extra_month(13)

    assert (chain.base, chain.seniority) == (Decimal(1740), Decimal("17.40"))
    assert _amounts(chain) == {
        "COST": Decimal(174),
        "PREMIUM": Decimal(100),
        "EDR": Decimal(10),
    }


def test_what_the_quattordicesima_pays_beyond_a_month() -> None:
    """520.00 + 5.20 + 52.00."""
    assert _CHAIN.fourteenth_beyond_month() == Decimal("577.20")
    assert replace(_CHAIN, fourteenth_hours=None).fourteenth_beyond_month() == 0


def test_the_indemnity_of_the_notice_counts_the_hours() -> None:
    """The 10 of the EDR are not in the quattordicesima, 577.20 are more."""
    assert extra_months_unpaid(_CHAIN, Decimal(14)) == Decimal("-567.20")
    month = replace(_CHAIN, fourteenth_hours=None)
    assert extra_months_unpaid(month, Decimal(14)) == Decimal(10)
