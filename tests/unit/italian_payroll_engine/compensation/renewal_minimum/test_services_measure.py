"""What the measure of the increment reads: the sub-sector and the tables.

Chimica E3, June 2026: 1,911.29, and 1,837.29 before the renewal of 2025.  The
fibre sector has tables of its own: 1,853.29, and 1,784.29 before.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.renewal_minimum.services import (
    _measured,
    assess_run,
    regular_increment,
    renewal_settlement,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    EmploymentSector,
    PriorYearTaxFacts,
    WeeklyHours,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_JUNE = date(2026, 6, 1)
_CHIMICA = "chimica-farmaceutica-federchimica"
_RINNOVO = load_variable_pay_rules(2026).rinnovo


def _context(
    ccnl_id: str, level: str, subsector: str | None, *, by_piece: bool | None = None
) -> RunContext:
    ccnl = load_ccnl(ccnl_id)
    paid = next(item for item in ccnl.levels if item.code == level)
    own = paid.base_salary_by_subsector.get(subsector or "", paid.base_salary)
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=ccnl,
            level=paid.model_copy(update={"base_salary": own}),
            tctx=SimpleNamespace(competence=_JUNE),
        ),
        request=SimpleNamespace(employer=SimpleNamespace(subsector=subsector)),
        var_pay_rules=SimpleNamespace(rinnovo=_RINNOVO),
        proration=SimpleNamespace(
            hourly=None if by_piece is None else SimpleNamespace(by_piece=by_piece)
        ),
        regular_chain=MonthlyPayChain(
            base=own.value_at(_JUNE), seniority=Decimal(0), allowances=()
        ),
    )
    return cast("RunContext", ctx)


@pytest.mark.parametrize(
    ("by_piece", "increment"), [(False, Decimal("37.00")), (True, None)]
)
def test_only_piece_pay_leaves_the_minimum_increment_unknown(
    *, by_piece: bool, increment: Decimal | None
) -> None:
    """Half of 1911.29 less 1837.29 is 37.00, but not inside a piece tariff."""
    ctx = _context(_CHIMICA, "E3", None, by_piece=by_piece)
    chain = MonthlyPayChain(Decimal("955.65"), Decimal(0), ())
    measured = _measured(ctx, chain, _JUNE)
    assert (measured.minimum, measured.pre_renewal, measured.increment) == (
        Decimal("955.65"),
        Decimal("1837.29"),
        increment,
    )


def _june(income: int, *, hours: int = 40) -> RunContext:
    """Use Federmeccanica C3 after the first tranche, with stated 2025 earnings.

    Returns:
        The June context for assessing and settling the increment alone.
    """
    return build_context(
        PeriodCalculationRequest(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            period_id=PeriodId(2026, 6),
            payment_date=date(2026, 6, 26),
            sector=EmploymentSector.PRIVATE,
            employer=EmployerProfile(headcount=Headcount(20)),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(income)),
            weekly_hours=WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        ),
        bundled_repository(),
        bundled_policies(),
    )


@pytest.mark.parametrize(("hours", "amount"), [(20, "26.59"), (40, "53.17")])
def test_regular_increment_measures_minimum_at_the_workers_hours(
    hours: int, amount: str
) -> None:
    """June renewal: €2211.43 less €2158.26 is €53.17, halved for 20/40 hours."""
    assert regular_increment(_june(20_000, hours=hours)) == Decimal(amount)


@pytest.mark.parametrize(
    ("income", "eligible"), [(32_999, True), (33_000, True), (33_001, False)]
)
def test_renewal_settlement_moves_only_a_taxed_increment_out_of_the_irpef_base(
    income: int,
    *,
    eligible: bool,
) -> None:
    """L. 199/2025 art. 1 c. 7: at most €33000 prior income, €53.17 x 5% = €2.66."""
    ctx = _june(income)
    assessment = assess_run(ctx)
    assert assessment is not None
    result = renewal_settlement(ctx, assessment)
    assert result.renewal is not None
    assert result.inps_base == result.tfr_base == Decimal(0)
    if not eligible:
        assert result.renewal.reason_code == "prior_income_above_ceiling"
        assert result.renewal.amount == Decimal(0)
        assert result.renewal_taxed == result.irpef_base == Decimal(0)
        assert result.entries == ()
        return
    assert result.renewal.reason_code == "renewal_increment_in_minimum_taxed"
    assert result.renewal.amount == Decimal("2.66")
    assert result.renewal_taxed == Decimal("53.17")
    assert result.irpef_base == Decimal("-53.17")
    (entry,) = result.entries
    assert entry.account is AccountKind.SUBSTITUTE_TAX
    assert entry.remittance_code == "1075"
    assert entry.amount == Decimal("2.66")
    assert entry.pay_item_kind == "base_salary"
    assert entry.entry_id.endswith(f"_minimum_{ctx.run_id}")
    assert (entry.competence_period, entry.payment_date) == (ctx.cp, date(2026, 6, 26))
