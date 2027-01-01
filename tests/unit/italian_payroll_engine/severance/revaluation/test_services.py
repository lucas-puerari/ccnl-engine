"""Revaluation of the TFR fund at 31 December, through the period calculation.

Art. 2120 c. 4 c.c. (Normattiva, in force from 11-4-1991,
https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:regio.decreto:1942-03-16;262~art2120)
revalues the TFR, "con esclusione della quota maturata nell'anno", at 31
December by 1.5% plus 75% of the yearly increase of the ISTAT FOI index;
c. 5 revalues a fraction of the year at termination.  D.Lgs. 47/2000 art.
11 cc. 3-4 (text in force until 31-12-2026) taxes the revaluation at 17%
and charges the tax to the fund.  ISTAT has not published the December
2026 index: the final branch runs on rules patched with a hypothetical one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.decision.models import (
    CalculationStatus,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import TfrAdvanceEvent
from italian_payroll_engine.inputs import NoPensionFund, TfrFundBalance
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.severance.revaluation.rules import (
    YEAR_END,
    TfrRevaluation,
    revalue,
)
from italian_payroll_engine.severance.revaluation.services import (
    run_tfr_revaluation,
)
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.sector.models import YearRules
    from italian_payroll_engine.severance.revaluation.models import TfrRevaluationRules

_FUND = TfrFundBalance(2025, Decimal("10000.00"))
_HIRED_2020 = EmploymentPeriod(date(2020, 1, 1))
_BUNDLED = BundledKnowledgeRepository()


class _Repository(BundledKnowledgeRepository):
    """Bundled rules with the revaluation of the year replaced."""

    def __init__(self, revaluation: TfrRevaluationRules | None) -> None:
        self._revaluation = revaluation

    def load_year_rules(
        self, year: int, sector: TaxSector, num_employees: int
    ) -> YearRules:
        rules = super().load_year_rules(year, sector, num_employees)
        return rules.model_copy(update={"tfr_revaluation": self._revaluation})


def _bundled_rules() -> TfrRevaluationRules:
    rules = _BUNDLED.load_year_rules(2026, TaxSector.INDUSTRIA, 50).tfr_revaluation
    assert rules is not None
    return rules


def _with_december(december: str, *, months: int = 12, **update: object) -> _Repository:
    """Return the bundled 2026 rules with a hypothetical December index.

    ``months`` keeps the indexes of the first months alone.

    Returns:
        A repository serving them, with ``update`` applied to the rules.
    """
    rules = _bundled_rules()
    index = rules.price_index
    index = index.model_copy(
        update={"december": Decimal(december), "monthly": index.monthly[:months]}
    )
    return _Repository(rules.model_copy(update={"price_index": index, **update}))


@pytest.mark.parametrize("ended", [None, date(2026, 12, 31)], ids=["ongoing", "dec31"])
def test_the_revaluation_carries_its_tax_and_its_net(ended: date | None) -> None:
    """421.10 revalued, 71.59 of tax, 349.51 net; unknown amount, no net."""
    repo = _with_december("103.7")
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 27),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employer=EmployerProfile(headcount=Headcount(50)),
        seniority=new_hire(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=12, year=2026),
        employment_period=EmploymentPeriod(_HIRED_2020.started_on, ended),
        tfr_fund=_FUND,
    )
    revaluation = run_tfr_revaluation(build_context(request, repo, bundled_policies()))

    assert revaluation is not None
    assert revaluation.moment == "year_end"
    assert (revaluation.amount, revaluation.substitute_tax, revaluation.net) == (
        Decimal("421.10"),
        Decimal("71.59"),
        Decimal("349.51"),
    )
    unknown = TfrRevaluation("year_end", "x", CalculationStatus.INCOMPLETE, {})
    assert (unknown.substitute_tax, unknown.net) == (Decimal(0), None)


def test_a_household_charges_no_tax_to_the_fund() -> None:
    """Art. 11 c. 4 D.Lgs. 47/2000: the worker pays the 17%, 71.59, apart."""
    rules = _with_december("103.7").load_year_rules(2026, TaxSector.INDUSTRIA, 50)
    charged, whole = (
        revalue(YEAR_END, Decimal(10000), rules.tfr_revaluation, 2026, taxed=taxed)
        for taxed in (True, False)
    )

    assert charged.amount == whole.amount == Decimal("421.10")
    assert (charged.substitute_tax, charged.net) == (
        Decimal("71.59"),
        Decimal("349.51"),
    )
    assert "worker_substitute_tax" not in charged.inputs
    assert (whole.substitute_tax, whole.net) == (Decimal(0), Decimal("421.10"))
    assert whole.inputs["worker_substitute_tax"] == Decimal("71.59")
    assert whole.inputs["substitute_tax_rate"] == Decimal("0.17")
    assert whole.inputs["substitute_tax"] == Decimal(0)
    assert whole.inputs["net_revaluation"] == Decimal("421.10")

    request = settlement_context(
        month=12,
        ccnl_id="lavoro-domestico-convivente",
        level="A",
        period=_HIRED_2020,
        tfr_fund=_FUND,
    ).request
    result = present(
        run_tfr_revaluation(
            build_context(request, _with_december("103.7"), bundled_policies())
        )
    )

    assert (result.substitute_tax, result.net) == (Decimal(0), Decimal("421.10"))
    assert result.inputs["worker_substitute_tax"] == Decimal("71.59")


def _flat_prices() -> _Repository:
    """Keep the price index flat to isolate the fixed 1.5%.

    Returns:
        A repository with the same index in every month and the prior December.
    """
    rules = _bundled_rules()
    prices = rules.price_index.model_copy(
        update={
            "previous_december": Decimal(100),
            "link_coefficient": Decimal(1),
            "monthly": (Decimal(100),) * 12,
            "december": Decimal(100),
        }
    )
    return _Repository(rules.model_copy(update={"price_index": prices}))


@pytest.mark.parametrize("kind", [RunKind.REGULAR, RunKind.TERMINATION])
def test_a_january_closing_run_uses_one_month_of_revaluation(kind: RunKind) -> None:
    """On 15 January, €1000 x 1.5% / 12 = €1.25 (art. 2120 c. 5 c.c.)."""
    ended = date(2026, 1, 15)
    request = settlement_context(
        period=EmploymentPeriod(_HIRED_2020.started_on, ended),
        tfr_fund=TfrFundBalance(2025, Decimal(1000)),
        run=PayrollRun(kind, 1, 2026),
    ).request

    result = present(
        run_tfr_revaluation(build_context(request, _flat_prices(), bundled_policies()))
    )

    assert (result.moment, result.amount) == ("termination", Decimal("1.25"))
    assert result.inputs["ended_on"] == ended.isoformat()


def test_a_termination_without_employment_dates_has_no_revaluation_amount() -> None:
    """Without the last day, the fraction of the year is unknown."""
    ctx = settlement_context(
        employment_period=None,
        tfr_fund=TfrFundBalance(2025, Decimal(1000)),
        run=PayrollRun(RunKind.TERMINATION, 1, 2026),
    )

    result = present(run_tfr_revaluation(ctx))

    assert (result.moment, result.status, result.reason, result.amount) == (
        "termination",
        CalculationStatus.INCOMPLETE,
        "termination_not_computed",
        None,
    )


def test_a_december_advance_stops_accruing_revaluation_on_payment() -> None:
    """€600 x 1.5% + €400 x 1.5% x 11/12 = €14.50 on 14 December."""
    request = settlement_context(
        month=12,
        period=_HIRED_2020,
        tfr_fund=TfrFundBalance(2025, Decimal(1000)),
        events=(TfrAdvanceEvent(date(2026, 12, 14), Decimal(400)),),
    ).request

    result = present(
        run_tfr_revaluation(build_context(request, _flat_prices(), bundled_policies()))
    )

    assert result.amount == Decimal("14.50")
    assert result.inputs["revaluation_of_advances"] == Decimal("5.50")
