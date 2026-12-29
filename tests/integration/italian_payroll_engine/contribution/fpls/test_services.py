"""The FPLS days of a fixed term and the net of the sickness ceiling.

Maintainer decision of 2026-12-06: 26 days times the share of the calendar
days of the month the employment covers; the sickness (2.22%) and
maternity (0.46%) on the pay above 120 a day are taken off the employer
share, each to cents.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.fpls.services import (
    fpls_days,
    with_minor_ceiling,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.sector.loaders import load_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sector.models import YearRules


@dataclass(frozen=True)
class _Period:
    started_on: date
    ended_on: date | None


def _ctx(
    period: _Period | None,
    contract: object = None,
    sector: TaxSector = TaxSector.SPETTACOLO,
    month: int = 11,
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(year_rules=load_year_rules(2026, sector, 20)),
            request=SimpleNamespace(
                contract_type=FixedTerm() if contract is None else contract,
                period_id=SimpleNamespace(year=2026, month=month),
                employment_period=period,
            ),
        ),
    )


@pytest.mark.parametrize(
    ("period", "month", "days"),
    [
        (None, 11, Decimal(26)),
        (_Period(date(2026, 1, 1), None), 11, Decimal(26)),
        (_Period(date(2026, 11, 16), date(2026, 12, 31)), 11, Decimal(13)),
        (_Period(date(2026, 1, 1), date(2026, 2, 14)), 2, Decimal(13)),
        (_Period(date(2026, 12, 1), date(2026, 12, 31)), 11, Decimal(0)),
    ],
)
def test_the_days_follow_the_employed_share_of_the_month(
    period: _Period | None, month: int, days: Decimal
) -> None:
    """26 x employed / calendar days; none outside the employment."""
    assert fpls_days(_ctx(period, month=month)) == days


@pytest.mark.parametrize(
    ("contract", "sector"),
    [(Permanent(), TaxSector.SPETTACOLO), (FixedTerm(), TaxSector.TERZIARIO)],
)
def test_no_days_outside_the_ceiling(contract: object, sector: TaxSector) -> None:
    """A permanent worker, or a sector without the FPLS ceiling."""
    assert fpls_days(_ctx(None, contract, sector)) is None


def _breakdown() -> ContributionBreakdown:
    return ContributionBreakdown(
        employee=Decimal("346.75"),
        employer=Decimal("1144.86"),
        components=(
            ContributionComponent(
                "ivs_employer", Decimal(3554), Decimal("0.2381"), Decimal(846)
            ),
            ContributionComponent(
                "non_ivs_employer", Decimal(3554), Decimal("0.084"), Decimal("298.86")
            ),
        ),
    )


def _inp(rules: YearRules, days: Decimal | None) -> _AmountsInput:
    return cast("_AmountsInput", SimpleNamespace(rules=rules, fpls_days=days))


def test_the_excess_is_taken_off_the_employer_share() -> None:
    """434 above 3,120: 9.63 + 2.00 off the total and the non-IVS part."""
    rules = load_year_rules(2026, TaxSector.SPETTACOLO, 20)
    result = with_minor_ceiling(_inp(rules, Decimal(26)), _breakdown(), Decimal(3554))
    assert result.employer == Decimal("1133.23")
    assert result.employee == Decimal("346.75")
    assert [c.amount for c in result.components] == [Decimal(846), Decimal("287.23")]


@pytest.mark.parametrize(
    ("sector", "days", "base"),
    [
        (TaxSector.SPETTACOLO, None, Decimal(3554)),
        (TaxSector.TERZIARIO, Decimal(26), Decimal(3554)),
        (TaxSector.LAVORO_DOMESTICO, Decimal(26), Decimal(3554)),
        (TaxSector.SPETTACOLO, Decimal(26), Decimal(3120)),
    ],
)
def test_otherwise_the_breakdown_is_unchanged(
    sector: TaxSector, days: Decimal | None, base: Decimal
) -> None:
    """No days, no ceiling in the sector, no INPS rates, or no excess."""
    breakdown = _breakdown()
    rules = load_year_rules(2026, sector, 20)
    assert with_minor_ceiling(_inp(rules, days), breakdown, base) is breakdown
