"""Hand oracle: the apprenticeship percentage on an allowance quoted per hour.

Edilizia ANCE art. 92 (ANCE text of 4 April 2019, sha256 2c1dd751…, p. 7):
the percentages apply to the retribuzione including the "indennità
territoriale di settore" and the "eventuale elemento variabile della
retribuzione", quoted per hour in the provincial tables.  At 72%:

- ITS 1.35 an hour: 1.35 x 0.72 = 0.972, unrounded; 1.40 from April: 1.008;
- a monthly allowance of 160.78: 115.7616 -> 115.76;
- an allowance the percentage does not reduce: unchanged.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.compensation.allowance.rate.rules import (
    apprentice_share,
    scaled_rate,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance

_JANUARY = date(2026, 1, 1)
_MARCH = date(2026, 3, 1)
_APRIL = date(2026, 4, 1)
_PCT = Decimal("0.72")


def _series(value: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_JANUARY, valid_until=None, value=Decimal(value)),
        )
    )


def _its(relevant: bool = True) -> Allowance:
    return Allowance(
        code="its",
        description="indennità territoriale di settore",
        monthly=_series("0"),
        hourly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=_JANUARY, valid_until=_MARCH, value=Decimal("1.35")
                ),
                ValidityPeriod(
                    valid_from=_MARCH,
                    valid_until=_APRIL,
                    gap_kind=SalaryGapKind.MISSING,
                ),
                ValidityPeriod(
                    valid_from=_APRIL, valid_until=None, value=Decimal("1.40")
                ),
            )
        ),
        apprenticeship_pct_relevant=relevant,
    )


def _mensa(relevant: bool = True) -> Allowance:
    return Allowance(
        code="mensa",
        description="mensa",
        monthly=_series("160.78"),
        apprenticeship_pct_relevant=relevant,
    )


def test_scaled_rate_takes_the_factor_on_every_valued_period() -> None:
    """1.35 x 0.72 = 0.972 and 1.40 x 0.72 = 1.008; the gap stays a gap."""
    its = _its()
    scaled = scaled_rate(its, _PCT)
    assert scaled.hourly is not None
    assert scaled.hourly.value_at(_JANUARY) == Decimal("0.972")
    assert scaled.hourly.periods[1].is_gap
    assert scaled.hourly.value_at(_APRIL) == Decimal("1.008")
    assert scaled.monthly == its.monthly
    assert scaled.code == "its"


def test_scaled_rate_leaves_a_monthly_allowance_alone() -> None:
    """No hourly rate: the very same allowance."""
    mensa = _mensa()
    assert scaled_rate(mensa, _PCT) is mensa


def test_a_reduced_hourly_allowance_takes_the_percentage_on_its_rate() -> None:
    """ITS: rate 0.972, the zero placeholder stays 0.00."""
    paid, monthly = apprentice_share(_its(), Decimal(0), _PCT)
    assert paid.hourly is not None
    assert paid.hourly.value_at(_JANUARY) == Decimal("0.972")
    assert monthly == Decimal(0)


def test_a_reduced_monthly_allowance_is_rounded_to_the_cent() -> None:
    """160.78 x 0.72 = 115.7616 -> 115.76, the allowance kept."""
    mensa = _mensa()
    paid, monthly = apprentice_share(mensa, Decimal("160.78"), _PCT)
    assert paid is mensa
    assert monthly == Decimal("115.76")


def test_an_allowance_the_percentage_does_not_reduce_is_whole() -> None:
    """Neither its rate nor its monthly value is touched."""
    its = _its(relevant=False)
    assert apprentice_share(its, Decimal("7.00"), _PCT) == (its, Decimal("7.00"))


def test_the_chain_reduces_the_hourly_rate_of_a_relevant_allowance() -> None:
    """Base 1212.72 x 0.72 = 873.1584 -> 873.16; ITS rate 0.972; mensa whole."""
    chain = MonthlyPayChain(
        base=Decimal("1212.72"),
        seniority=Decimal(0),
        allowances=((_its(), Decimal(0)), (_mensa(relevant=False), Decimal("160.78"))),
    )
    scaled = chain.scaled_for_apprenticeship(_PCT)
    (its, its_value), (mensa, mensa_value) = scaled.allowances
    assert scaled.base == Decimal("873.16")
    assert its.hourly is not None
    assert its.hourly.value_at(_JANUARY) == Decimal("0.972")
    assert its_value == Decimal(0)
    assert mensa.hourly is None
    assert mensa_value == Decimal("160.78")
