"""INPS circ. 6/2026 par. 10: the FPLS bases and solidarity above the massimali.

A worker enrolled by 1995 paid 24,000 a month has a daily pay of 923.08
(over 26): the band from 892.01 caps the IVS base at 892 a day, 23,192 a
month, and the 808 above it pay 2.50% employer and 3% worker (20.20 and
24.24).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.fpls.models import (
    FplsDiscontinuousWorkers,
    FplsRules,
)
from italian_payroll_engine.contribution.fpls.rules import (
    fpls_ivs_base,
    solidarity,
    with_fpls_discontinuity,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.sector.loaders import load_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.sector.models import YearRules


def _rules() -> FplsRules:
    inps = load_year_rules(2026, TaxSector.SPETTACOLO, 10).inps
    assert inps is not None
    assert inps.fpls is not None
    return inps.fpls


_FPLS = _rules()


@pytest.mark.parametrize(
    ("base", "expected"),
    [
        (Decimal(20000), Decimal(20000)),
        (Decimal(24000), Decimal(23192)),
        (Decimal(50000), Decimal(46384)),
    ],
)
def test_enrolled_by_1995_take_the_daily_massimale_of_their_band(
    base: Decimal, expected: Decimal
) -> None:
    """Up to 892 a day nothing changes; above, the band's massimale x 26."""
    assert fpls_ivs_base(base, base, ceiling_applies=False, rules=_FPLS) == expected


def test_enrolled_after_1995_keep_the_yearly_massimale() -> None:
    """The yearly massimale already capped the base."""
    capped = fpls_ivs_base(
        Decimal(24000), Decimal(5000), ceiling_applies=True, rules=_FPLS
    )
    assert capped == Decimal(5000)


def test_the_excess_pays_the_solidarity() -> None:
    """808 above the base: 3% worker, 2.50% employer."""
    parts = {
        c.name: c.amount for c in solidarity(Decimal(24000), Decimal(23192), _FPLS)
    }
    assert parts == {
        "fpls_solidarity_employee": Decimal("24.24"),
        "fpls_solidarity_employer": Decimal("20.20"),
    }


def test_no_excess_no_solidarity() -> None:
    """A base within the massimale pays none."""
    assert solidarity(Decimal(3000), Decimal(3000), _FPLS) == ()


def _year() -> YearRules:
    """Build show-business rules with rates per category.

    Returns:
        The 2026 rules with one permanent and one fixed-term category rate.
    """
    year = load_year_rules(2026, TaxSector.SPETTACOLO, 10)
    assert year.inps is not None
    inps = year.inps.model_copy(
        update={
            "employer_rate_by_category": {WorkerCategory.OPERAIO: Decimal("0.30")},
            "employer_fixed_term_rate_by_category": {
                WorkerCategory.OPERAIO: Decimal("0.32")
            },
        }
    )
    return year.model_copy(update={"inps": inps})


def test_the_discontinuity_joins_every_employer_rate() -> None:
    """D.Lgs. 175/2023 art. 7: 1% on each rate, additional NASpI replaced."""
    year = _year()
    inps = year.inps
    assert inps is not None
    assert inps.fpls is not None
    assert inps.fpls.discontinuity is not None
    regime = inps.fpls.discontinuity
    idis = regime.employer_rate
    workers = FplsDiscontinuousWorkers(categories=frozenset({WorkerCategory.OPERAIO}))

    result = with_fpls_discontinuity(
        year, workers, WorkerCategory.OPERAIO, None, FixedTerm()
    )

    rates = result.inps
    assert rates is not None
    assert rates.employer_rate == inps.employer_rate + idis
    assert rates.employer_rate_by_category == {
        WorkerCategory.OPERAIO: Decimal("0.30") + idis
    }
    assert rates.employer_fixed_term_rate_by_category == {
        WorkerCategory.OPERAIO: Decimal("0.32") + idis
    }
    assert result.fixed_term_additional_rate == regime.fixed_term_additional_rate
    assert result.fixed_term_additional_rate_provenance == regime.provenance


def test_a_subsector_admits_whatever_the_category() -> None:
    """A worker of an admitted employer subsector takes the regime."""
    year = _year()
    workers = FplsDiscontinuousWorkers(subsectors=frozenset({"cinema"}))

    result = with_fpls_discontinuity(year, workers, None, "cinema", FixedTerm())

    assert result != year


def test_rules_without_the_regime_are_unchanged() -> None:
    """A sector with no discontinuity contribution adds none."""
    year = _year()
    assert year.inps is not None
    assert year.inps.fpls is not None
    fpls = year.inps.fpls.model_copy(update={"discontinuity": None})
    plain = year.model_copy(
        update={"inps": year.inps.model_copy(update={"fpls": fpls})}
    )
    workers = FplsDiscontinuousWorkers(all_fixed_terms=True)

    assert with_fpls_discontinuity(plain, workers, None, None, FixedTerm()) is plain
