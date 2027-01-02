"""The runs that revalue no fund, and the fund a revaluation asks for."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.inputs import EmploymentPeriod, TfrFundBalance
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.severance.revaluation.rules import _rate
from italian_payroll_engine.severance.revaluation.services import (
    _moment,
    run_tfr_revaluation,
    tfr_revaluation_decisions,
    tfr_revaluation_issues,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.severance.revaluation.models import (
        TfrRevaluationRules,
    )

_OPEN = EmploymentPeriod(date(2020, 1, 1))


@pytest.mark.parametrize(
    ("kind", "month", "ended"),
    [
        (RunKind.REGULAR, 3, None),
        (RunKind.REGULAR, 3, date(2026, 4, 20)),
        (RunKind.ADJUSTMENT, 12, date(2026, 12, 20)),
    ],
    ids=["ongoing", "before_closing_month", "december_adjustment"],
)
def test_a_month_of_an_employment_in_force_revalues_nothing(
    kind: RunKind, month: int, ended: date | None
) -> None:
    """Only December and the closing run do."""
    ctx = settlement_context(
        month=month,
        period=EmploymentPeriod(_OPEN.started_on, ended),
        run=PayrollRun(kind, month, 2026),
    )

    assert run_tfr_revaluation(ctx) is None
    assert tfr_revaluation_decisions(ctx) == ()
    assert tfr_revaluation_issues(ctx) == ()


def test_the_fund_held_by_inps_is_not_revalued_here() -> None:
    """DPCM 20 dicembre 1999 art. 1 c. 6."""
    ctx = SimpleNamespace(
        request=SimpleNamespace(public_end_of_service=PublicEndOfService.TFR_INPS),
        run_kind=None,
    )

    assert _moment(cast("RunContext", ctx)) is None


def test_a_fund_not_stated_is_asked_at_the_end_of_the_year() -> None:
    """The December run names the fund of the year before."""
    ctx = settlement_context(month=12, period=_OPEN)

    (issue,) = tfr_revaluation_issues(ctx)

    assert issue.blocks
    assert (issue.code, issue.fact, issue.status, issue.capability) == (
        "tfr_fund_unknown",
        "tfr_fund",
        CalculationStatus.INCOMPLETE,
        "tfr_revaluation",
    )
    assert "31 December 2025 is not stated" in issue.message
    assert "end of 2026" in issue.message


def test_a_stated_fund_raises_no_issue() -> None:
    """Even an empty one."""
    fund = TfrFundBalance(2025, Decimal(0))
    ctx = settlement_context(month=12, period=_OPEN, tfr_fund=fund)

    assert tfr_revaluation_issues(ctx) == ()


def _rules() -> TfrRevaluationRules:
    return present(load_year_rules(2026, TaxSector.INDUSTRIA, 20).tfr_revaluation)


@pytest.mark.parametrize(
    ("loaded", "year"), [(False, 2026), (True, 2027)], ids=["none", "other_year"]
)
def test_without_the_rules_of_the_year_there_is_no_rate(
    loaded: bool, year: int
) -> None:
    """The index of another year does not serve."""
    assert _rate(_rules() if loaded else None, year, None) is None


@pytest.mark.parametrize(
    ("monthly", "month", "index"),
    [
        (("101",), 1, "101"),
        # Past the published months only December has its own index.
        (("101",), 12, "104"),
        (("101",), 2, None),
    ],
)
def test_the_increase_of_a_month_reads_its_index(
    monthly: tuple[str, ...], month: int, index: str | None
) -> None:
    """Index x coefficient / December before - 1."""
    prices = _rules().price_index.model_copy(
        update={
            "monthly": tuple(Decimal(v) for v in monthly),
            "december": Decimal(104),
            "previous_december": Decimal(100),
            "link_coefficient": Decimal(1),
        }
    )

    expected = None if index is None else Decimal(index) / 100 - 1
    assert prices.month_increase(month) == expected


def test_a_december_not_published_has_no_increase() -> None:
    """Neither the month nor the year."""
    prices = _rules().price_index.model_copy(
        update={"monthly": (Decimal(101),), "december": None}
    )

    assert prices.month_increase(12) is None


def test_the_rate_of_part_of_a_year() -> None:
    """Art. 2120 c. 5: nil for no month, unknown without the index.

    One month at an index 1% up: 1.5% / 12 + 75% x 1% = 0.875%.
    """
    rules = _rules()
    prices = rules.price_index.model_copy(
        update={
            "monthly": (Decimal(101),),
            "previous_december": Decimal(100),
            "link_coefficient": Decimal(1),
        }
    )
    rules = rules.model_copy(update={"price_index": prices})

    assert rules.fraction_rate(0) == Decimal(0)
    assert rules.fraction_rate(1) == Decimal("0.00875")
    assert rules.fraction_rate(2) is None
