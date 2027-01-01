"""The conditioned provincial elements and the shares the employer states.

Milano, level 2 operaio, March 2026, 160 hours and 20 days of presence:
EVR 46.40 (0.29 an hour), mensa 200.00 (10.00 a day), trasporto 96.40.
The EVR, the mensa and the trasporto are owed on a condition of the
employer (Edilizia ANCE parameters.territorial_conditions): paid in full
with a notice, or at the share the employer states.  The mensa of a site
worker is exempt up to 5.29 a day (TUIR art. 51 c. 2 lett. c): of the
gross 2,702.89, 105.80 leaves the INPS base, 2,595.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.meal.site.rules import (
    site_meal_exempt,
)
from italian_payroll_engine.employment.fact.province.validators import (
    condition_issue,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.territorial.element.rules import shared
from italian_payroll_engine.variable_pay.loaders import _site_meal

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(category: WorkerCategory | None, conditions: tuple[object, ...]) -> RunContext:
    ccnl = SimpleNamespace(
        meta=SimpleNamespace(territorial_family="edilizia-industria"),
        parameters=SimpleNamespace(territorial_conditions=conditions),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=ccnl, tctx=SimpleNamespace(competence=date(2026, 3, 1))
            ),
            request=SimpleNamespace(
                work_province="IT-MI",
                level_code="2",
                employer=SimpleNamespace(territorial_shares={}),
            ),
            worker_category=category,
            repo=bundled_repository(),
        ),
    )


def test_a_worker_of_no_known_category_is_told_of_every_category() -> None:
    """Unknown category: the EVR of both categories is named once."""
    condition = SimpleNamespace(code="evr", condition="the verification")
    issue = condition_issue(_ctx(None, (condition,)))

    assert issue is not None
    assert "elements evr of IT-MI" in issue.message
    assert "evr: the verification" in issue.message


def test_a_ccnl_without_conditions_is_not_noticed() -> None:
    """No condition declared, no notice."""
    assert condition_issue(_ctx(WorkerCategory.OPERAIO, ())) is None


def test_a_fund_rate_is_never_noticed() -> None:
    """A condition on a fund rate code names nothing."""
    condition = SimpleNamespace(code="ape", condition="none")

    assert condition_issue(_ctx(WorkerCategory.OPERAIO, (condition,))) is None


def test_without_the_cap_of_the_year_nothing_is_exempt() -> None:
    """A tax year without the site meal cap exempts nothing."""
    mensa = SimpleNamespace(code="mensa")
    ctx = SimpleNamespace(
        var_pay_rules=SimpleNamespace(site_meal=None),
        contract=SimpleNamespace(
            ccnl=SimpleNamespace(parameters=SimpleNamespace(site_meal_codes=("mensa",)))
        ),
        chain=SimpleNamespace(allowances=((mensa, Decimal(100)),)),
        request=SimpleNamespace(site_presence_days=10, presence_days=10),
        worker_category=WorkerCategory.OPERAIO,
    )

    assert site_meal_exempt(cast("RunContext", ctx)) == Decimal(0)


def test_a_share_keeps_the_precision_of_an_hourly_rate() -> None:
    """0.29 x 0.5 = 0.145, not rounded; a share of one or none is the series."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal("0.29")
            ),
        )
    )

    assert shared(series, Decimal("0.5")).value_at(date(2026, 3, 1)) == Decimal("0.145")
    assert shared(series, Decimal(1)) is series
    assert shared(series, None) is series


@pytest.mark.parametrize(
    "shares",
    [
        {"evr": Decimal("1.01")},
        {"evr": Decimal(-1)},
        {"evr": 0.5},
        {"EVR": Decimal("0.5")},
        {"evr": Decimal("NaN")},
        ["evr"],
    ],
    ids=["above_one", "negative", "float", "upper_code", "nan", "not_mapping"],
)
def test_an_invalid_share_is_rejected(shares: object) -> None:
    """Shares are Decimal from 0 to 1 by lower snake case code."""
    with pytest.raises(InvalidInputError, match="territorial_shares"):
        EmployerProfile(
            headcount=Headcount(10),
            territorial_shares=shares,  # type: ignore[arg-type]
        )


def test_a_year_without_the_site_meal_section_has_no_cap() -> None:
    """The section is optional in the yearly rules."""
    assert _site_meal(None) is None
