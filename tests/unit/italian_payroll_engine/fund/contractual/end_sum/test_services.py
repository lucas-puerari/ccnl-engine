"""The sum paid at the end of a worker's short employment (Prevedi, point 3).

An employment of up to three months of a worker hired from 1 October 2025
ends with a gross sum: table A times the months for an impiegato (level 3,
10.40 a month: 31.20 for three months), table B times the ordinary hours for
an operaio (level 2, 0.060876 an hour, rounded to the euro and paid net to the
Cassa Edile: 480 hours give 29.22, 29).  An apprentice gets no sum and a notice.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.fund.contractual.end_sum.services import EndSum, end_sum
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    EmployeeWithholdingItem,
    FixedAllowanceEarning,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.period.context.services import RunContext

_ZERO = Decimal(0)


def _context(
    *,
    start_month: int = 10,
    end_month: int = 12,
    closes: bool = True,
    hourly: bool = False,
    apprentice: bool = False,
    hours: str | None = None,
    earlier: tuple[str, ...] | None = None,
) -> RunContext:
    """Resolve a newly hired construction worker with no prior fund enrolment.

    Returns:
        The run context for the selected employment and hours.
    """
    request = PeriodInput(
        run=PayrollRun.regular(2026, end_month),
        payment_date=date(2027, 1, 10),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment=Employment(
            ccnl_id="edilizia-ance" if hourly else "edilizia-ance-impiegati",
            level_code="2" if hourly else "3",
            category=WorkerCategory.OPERAIO if hourly else WorkerCategory.IMPIEGATO,
            contract_type=Apprentice(months_elapsed=1, track="standard")
            if apprentice
            else Permanent(),
            employment_period=EmploymentPeriod(
                date(2026, start_month, 1),
                date(2026, end_month, 20) if closes else None,
            ),
            weekly_hours=WeeklyHours(Decimal(40)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            paid_into_fund_before=False,
        ),
        facts=PeriodFacts(
            ordinary_hours_worked=None
            if hours is None
            else ContributableHours(Decimal(hours)),
            earlier_ordinary_hours=None
            if earlier is None
            else tuple(map(Decimal, earlier)),
        ),
    )
    return build_context(
        request.calculation_request(), bundled_repository(), bundled_policies()
    )


def test_the_end_sum_joins_the_inps_and_irpef_bases_only() -> None:
    """31.20 more in the INPS and IRPEF bases; the TFR base and the lists stay."""
    old_decision = cast("CalculationDecision", SimpleNamespace(name="old"))
    new_decision = cast("CalculationDecision", SimpleNamespace(name="new"))
    old_issue = cast("CalculationIssue", SimpleNamespace(name="old"))
    new_issue = cast("CalculationIssue", SimpleNamespace(name="new"))
    totals = _EventTotals(
        inps_base=Decimal(1000),
        tfr_base=Decimal(1000),
        irpef_base=Decimal(1000),
        fringe_value=_ZERO,
        fringe_inps=_ZERO,
        fringe_irpef=_ZERO,
        substitute_base=_ZERO,
        decisions=(old_decision,),
        issues=(old_issue,),
    )
    total = EndSum(
        amount=Decimal("31.20"),
        decisions=(new_decision,),
        issues=(new_issue,),
    ).added_to(totals)
    assert total.inps_base == Decimal("1031.20")
    assert total.irpef_base == Decimal("1031.20")
    assert total.tfr_base == Decimal(1000)
    assert total.decisions == (old_decision, new_decision)
    assert total.issues == (old_issue, new_issue)


@pytest.mark.parametrize(("start_month", "months"), [(9, 0), (10, 3), (11, 2)])
def test_monthly_sum_has_a_three_month_cutoff(start_month: int, months: int) -> None:
    """Table A level 3 pays €10.40 per month, through the third month only."""
    ctx = _context(start_month=start_month)
    result = end_sum(ctx)
    if not months:
        assert result == EndSum()
        return
    amount = Decimal("10.40") * months
    assert result.amount == amount
    (item,) = result.items
    assert isinstance(item, FixedAllowanceEarning)
    assert item.allowance_code == "IMPORTO_SOSTITUTIVO_PREVEDI"
    assert (item.quantity, item.amount) == (Decimal(months), amount)
    assert (item.competence_period, item.payment_date) == (ctx.cp, date(2027, 1, 10))
    (entry,) = result.entries
    assert (entry.account, entry.amount) == (AccountKind.CASH_EARNINGS, amount)
    (decision,) = result.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "contractual_fund_end_sum_paid"
    assert decision.rule.endswith(":contractual_fund_contribution.deferral")
    assert decision.source is not None
    assert decision.inputs == {"value": Decimal("10.40"), "quantity": Decimal(months)}
    assert decision.amount == amount
    assert not result.issues


def test_ongoing_employment_has_no_substitute_sum() -> None:
    """Table A pays nothing until the employment closes."""
    assert end_sum(_context(closes=False)) == EndSum()


@pytest.mark.parametrize(
    ("hours", "earlier", "apprentice", "code", "fact"),
    [
        (
            None,
            ("100", "120"),
            False,
            "contractual_fund_end_hours_unknown",
            "ordinary_hours_worked",
        ),
        (
            "140",
            None,
            False,
            "contractual_fund_earlier_hours_unknown",
            "earlier_ordinary_hours",
        ),
        (None, None, True, "contractual_fund_end_sum_not_computed", None),
    ],
)
def test_missing_table_value_or_hours_block_the_sum(
    hours: str | None,
    earlier: tuple[str, ...] | None,
    apprentice: bool,
    code: str,
    fact: str | None,
) -> None:
    """Missing facts and an unpriced apprentice each block a different result."""
    result = end_sum(
        _context(
            hourly=not apprentice, hours=hours, earlier=earlier, apprentice=apprentice
        )
    )
    assert result.amount == 0
    assert not result.items
    assert not result.entries
    assert not result.decisions
    (issue,) = result.issues
    assert issue.code == code
    assert issue.fact == fact
    assert issue.blocks
    assert issue.status is CalculationStatus.INCOMPLETE


@pytest.mark.parametrize(
    ("end_month", "hours", "earlier", "quantity", "amount"),
    [
        (10, "0", None, 0, 0),
        (10, "8", None, 8, 0),
        (10, "9", None, 9, 1),
        (12, "140", ("100", "120"), 360, 22),
    ],
)
def test_hourly_sum_rounds_to_euros_and_accrues_to_the_cassa(
    end_month: int,
    hours: str,
    earlier: tuple[str, ...] | None,
    quantity: int,
    amount: int,
) -> None:
    """Table B level 2: €0.060876 times all hours; €0.49/€0.55/€21.92 → 0/1/22."""
    ctx = _context(end_month=end_month, hourly=True, hours=hours, earlier=earlier)
    result = end_sum(ctx)
    if not amount:
        assert result == EndSum()
        return
    assert result.amount == amount
    earning, accrual = result.items
    assert isinstance(earning, FixedAllowanceEarning)
    assert isinstance(accrual, EmployeeWithholdingItem)
    assert (earning.amount, earning.quantity) == (Decimal(amount), Decimal(quantity))
    assert (accrual.amount, accrual.quantity) == (Decimal(amount), Decimal(1))
    assert accrual.item_id == f"{earning.item_id}_accrual"
    assert (accrual.competence_period, accrual.payment_date) == (
        ctx.cp,
        date(2027, 1, 10),
    )
    gross, cassa = result.entries
    assert (gross.account, gross.amount) == (AccountKind.CASH_EARNINGS, Decimal(amount))
    assert (cassa.account, cassa.amount) == (
        AccountKind.BILATERAL_FUND_EMPLOYEE,
        Decimal(amount),
    )
    (decision,) = result.decisions
    assert decision.inputs == {
        "value": Decimal("0.060876"),
        "quantity": Decimal(quantity),
        "accrual_item": accrual.item_id,
    }
    assert decision.amount == amount
    assert not result.issues
