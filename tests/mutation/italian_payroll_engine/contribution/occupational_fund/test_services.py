"""An occupational fund on actual pay, with its age limit on the pension share.

The rates are round figures chosen so each share can be checked by hand on a
base of 1,200 (1,000 of monthly pay and 200 of events).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.contribution.occupational_fund.models import (
    OccupationalFund,
)
from italian_payroll_engine.contribution.occupational_fund.services import (
    occupational_terms,
    with_occupational_fund,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.period.context.services import RunContext

_FUND = OccupationalFund(
    pension_employer=Decimal("0.02"),
    pension_employee=Decimal("0.01"),
    injury_employer=Decimal("0.003"),
    injury_employee=Decimal("0.001"),
    tfr_employer=Decimal("0.004"),
    surcharge=Decimal("0.1"),
    pension_until_age=65,
)


def _ordinary(name: str) -> ContributionComponent:
    return ContributionComponent(name, Decimal(1000), Decimal("0.1"), Decimal(100))


def test_each_share_is_posted_on_the_pay_and_events() -> None:
    """Base 1,200, half of it still pensionable.

    Worker: 600 x 1% = 6.00 and 1,200 x 0.1% = 1.20.  Employer: 600 x 2% =
    12.00, 1,200 x 0.3% = 3.60, 1,200 x 0.4% = 4.80, and 10% of all the
    unrounded shares (27.60) = 2.76.  Worker rate: 0.1% + 1% / 2 = 0.6%.
    """
    inp = cast(
        "_AmountsInput",
        SimpleNamespace(
            occupational_fund=_FUND,
            monthly_gross=Decimal(1000),
            event_inps_base=Decimal(200),
            occupational_pension_fraction=Decimal("0.5"),
        ),
    )
    breakdown = ContributionBreakdown(
        Decimal(100),
        Decimal(100),
        (_ordinary("ivs_employee"), _ordinary("ivs_employer")),
    )

    result, rate = with_occupational_fund(inp, breakdown)

    assert [(c.name, c.amount) for c in result.components] == [
        ("ivs_employee", Decimal(100)),
        ("occupational_pension_employee", Decimal("6.00")),
        ("occupational_injury_employee", Decimal("1.20")),
        ("ivs_employer", Decimal(100)),
        ("occupational_pension_employer", Decimal("12.00")),
        ("occupational_injury_employer", Decimal("3.60")),
        ("occupational_tfr_employer", Decimal("4.80")),
        ("occupational_surcharge_employer", Decimal("2.76")),
    ]
    assert (result.employee, result.employer) == (
        Decimal("107.20"),
        Decimal("123.16"),
    )
    assert rate == Decimal("0.006")


def _context(fund: OccupationalFund | None, birth: date | None) -> RunContext:
    seniority = None if birth is None else SimpleNamespace(birth_date=birth)
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(parameters=SimpleNamespace(occupational_fund=fund))
            ),
            worker_category=None,
            request=SimpleNamespace(roles=None, seniority=seniority),
            cp=SimpleNamespace(year=2026, month=1),
            proration=SimpleNamespace(span=None),
        ),
    )


@pytest.mark.parametrize(
    ("fund", "birth", "share"),
    [
        (None, date(1961, 1, 11), Decimal(1)),
        (_FUND, None, Decimal(1)),
        (_FUND, date(1961, 1, 11), Decimal(10) / Decimal(31)),
    ],
    ids=["no-fund", "birth-unknown", "sixty-five-on-the-11th"],
)
def test_the_pensionable_share_of_a_month(
    fund: OccupationalFund | None, birth: date | None, share: Decimal
) -> None:
    """Sixty-five on 11 January 2026: the 10 days before it out of 31."""
    assert occupational_terms(_context(fund, birth)) == share
