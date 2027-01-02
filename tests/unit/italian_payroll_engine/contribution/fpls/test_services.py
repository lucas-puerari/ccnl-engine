"""The FPLS days and the sickness and maternity ceiling of a fixed term.

INPS circ. 6/2026 par. 10.4: 26 days a month; January 2026 has 31 calendar
days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.contribution.fpls.models import FplsMinorCeiling
from italian_payroll_engine.contribution.fpls.services import (
    fpls_days,
    with_minor_ceiling,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, Permanent

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.period.context.services import RunContext

_CEILING = FplsMinorCeiling(
    daily=Decimal(120),
    sickness_rate=Decimal("0.02"),
    maternity_rate=Decimal("0.01"),
)
_INPS = SimpleNamespace(
    fpls=SimpleNamespace(fixed_term_minor_ceiling=_CEILING, days_per_month=26)
)
_BREAKDOWN = ContributionBreakdown(
    Decimal(100),
    Decimal(500),
    (
        ContributionComponent(
            "ivs_employer", Decimal(3000), Decimal("0.1"), Decimal(200)
        ),
        ContributionComponent(
            "non_ivs_employer", Decimal(3000), Decimal("0.1"), Decimal(300)
        ),
    ),
)


def _context(
    contract: Permanent | FixedTerm, period: EmploymentPeriod | None
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(year_rules=SimpleNamespace(inps=_INPS)),
            request=SimpleNamespace(
                contract_type=contract,
                period_id=SimpleNamespace(year=2026, month=1),
                employment_period=period,
            ),
        ),
    )


@pytest.mark.parametrize(
    ("period", "days"),
    [
        (None, Decimal(26)),
        (EmploymentPeriod(date(2025, 1, 1)), Decimal(26)),
        (
            EmploymentPeriod(date(2025, 1, 1), date(2026, 1, 10)),
            Decimal(260) / Decimal(31),
        ),
    ],
    ids=["no-period", "open-ended", "left-on-the-10th"],
)
def test_the_days_follow_the_calendar_days_covered(
    period: EmploymentPeriod | None, days: Decimal
) -> None:
    """26 days times the share of the 31 the employment covers."""
    assert fpls_days(_context(FixedTerm(), period)) == days


def test_a_permanent_contract_has_no_days() -> None:
    """The ceiling is of fixed terms alone."""
    assert fpls_days(_context(Permanent(), None)) is None


def test_the_excess_over_the_ceiling_is_recovered() -> None:
    """3,000 less 120 x 13 = 1,440: 28.80 sickness and 14.40 maternity."""
    inp = cast(
        "_AmountsInput",
        SimpleNamespace(rules=SimpleNamespace(inps=_INPS), fpls_days=Decimal(13)),
    )

    result = with_minor_ceiling(inp, _BREAKDOWN, Decimal(3000))

    assert result.employer == Decimal("456.80")
    assert [c.amount for c in result.components] == [
        Decimal(200),
        Decimal("256.80"),
    ]


@pytest.mark.parametrize("base", [Decimal(1199), Decimal(1200)])
def test_pay_within_the_ceiling_of_its_days_keeps_the_rates(base: Decimal) -> None:
    """10 days at 120 are 1,200: nothing is above them at the limit either."""
    inp = SimpleNamespace(rules=SimpleNamespace(inps=_INPS), fpls_days=Decimal(10))

    cut = with_minor_ceiling(cast("_AmountsInput", inp), _BREAKDOWN, base)

    assert cut is _BREAKDOWN
