"""Daily contractual meal benefits on caller-verified eligible days."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from italian_payroll_engine.run.types import RunKind
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(
    *,
    year: int,
    month: int,
    days: int | None,
    headcount: int = 11,
    level: str = "4",
    ccnl_id: str = "ced-assoced",
    run: PayrollRun | None = None,
    started_on: date | None = None,
    ended_on: date | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(year=year, month=month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=(
                    WorkerCategory.QUADRO
                    if level in {"Q", "QDIR"}
                    else WorkerCategory.IMPIEGATO
                ),
                seniority=new_hire(year),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    started_on or date(year, month, 1), ended_on
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(headcount)),
            facts=PeriodFacts(
                meal_benefit_days=days, regione="IT-25", comune_belfiore="A005"
            ),
        )
    )


def test_daily_meal_benefit_2026() -> None:
    """October 2026: 20 eligible days * EUR 8 = EUR 160, versus EUR 0 undeclared."""
    before = _run(year=2026, month=10, days=None)
    after = _run(year=2026, month=10, days=20)
    welfare = [item for item in after.pay_items if item.kind == "welfare_item"]
    assert sum((item.amount for item in welfare), Decimal(0)) == Decimal("160.00")
    assert not [item for item in before.pay_items if item.kind == "welfare_item"]
    assert after.period_gross == before.period_gross


@pytest.mark.parametrize(("level", "fixed"), [("Q", "258.00"), ("QDIR", "296.00")])
def test_existing_fixed_allowance_and_daily_benefit(level: str, fixed: str) -> None:
    """October 2026: Q/QDIR fixed EUR 258/296 plus 10 days * EUR 8 = EUR 80."""
    result = _run(year=2026, month=10, days=10, level=level)
    assert sum(
        (i.amount for i in result.pay_items if "INDENNITA_FUNZIONE" in i.item_id),
        Decimal(0),
    ) == Decimal(fixed)
    assert sum(
        (i.amount for i in result.pay_items if i.kind == "welfare_item"),
        Decimal(0),
    ) == Decimal("80.00")


def test_meal_benefit_does_not_guess_eligible_days() -> None:
    """Unverified and zero-day months both pay EUR 0.

    Only the unknown count blocks the calculation.
    """
    for days in (None, 0):
        result = _run(year=2026, month=1, days=days)
        assert not [i for i in result.pay_items if i.kind == "welfare_item"]
        issues = [i for i in result.issues if i.fact == "meal_benefit_days"]
        assert len(issues) == (1 if days is None else 0)
        if days is None:
            assert (issues[0].status, issues[0].capability) == (
                CalculationStatus.INCOMPLETE,
                "welfare",
            )
            assert any(
                b.code == "missing_fact" and b.detail == "meal_benefit_days"
                for b in result.blockers
            )


@pytest.mark.parametrize(
    ("headcount", "ccnl_id", "run"),
    [
        (10, "ced-assoced", None),
        (11, "commercio-confcommercio", None),
        (11, "ced-assoced", PayrollRun.thirteenth(year=2026, payment_month=12)),
    ],
)
def test_unknown_days_do_not_block_ineligible_runs(
    headcount: int, ccnl_id: str, run: PayrollRun | None
) -> None:
    """Outside daily entitlement, zero hypothetical EUR 8 vouchers need no day fact."""
    result = _run(
        year=2026, month=12, days=None, headcount=headcount, ccnl_id=ccnl_id, run=run
    )
    assert not [i for i in result.issues if i.fact == "meal_benefit_days"]


@pytest.mark.parametrize(
    ("started_on", "ended_on", "days", "valid_days"),
    [
        (date(2026, 10, 21), None, 12, 11),
        (date(2026, 10, 1), date(2026, 10, 10), 11, 10),
    ],
)
def test_days_cannot_exceed_employed_span(
    started_on: date, ended_on: date | None, days: int, valid_days: int
) -> None:
    """October hire/termination: 11/10 employed days pay EUR 88/80, not EUR 96/88."""
    run = (
        PayrollRun(run_kind=RunKind.TERMINATION, year=2026, month=10)
        if ended_on is not None
        else None
    )
    with pytest.raises(InvalidInputError, match="exceeds employed days"):
        _run(
            year=2026,
            month=10,
            days=days,
            started_on=started_on,
            ended_on=ended_on,
            run=run,
        )
    result = _run(
        year=2026,
        month=10,
        days=valid_days,
        started_on=started_on,
        ended_on=ended_on,
        run=run,
    )
    assert (
        sum(
            (i.amount for i in result.pay_items if i.kind == "welfare_item"), Decimal(0)
        )
        == Decimal(8) * valid_days
    )


def test_unknown_days_on_termination_run() -> None:
    """A terminated worker with unknown days posts EUR 0 and needs the fact."""
    result = _run(
        year=2026,
        month=10,
        days=None,
        ended_on=date(2026, 10, 10),
        run=PayrollRun(run_kind=RunKind.TERMINATION, year=2026, month=10),
    )
    assert not [i for i in result.pay_items if i.kind == "welfare_item"]
    assert any(i.fact == "meal_benefit_days" for i in result.issues)


def test_extra_month_has_no_eligible_voucher_days() -> None:
    """An extra-month run cannot claim EUR 8 * 1 = EUR 8 of vouchers."""
    with pytest.raises(InvalidInputError) as caught:
        _run(
            year=2026,
            month=12,
            days=1,
            run=PayrollRun.thirteenth(year=2026, payment_month=12),
        )
    assert caught.value.feature == "meal_benefit"


def test_no_contract_rate_does_not_guess_a_voucher_value() -> None:
    """A contract without a daily rate cannot guess EUR 8 for one day."""
    with pytest.raises(InvalidInputError) as caught:
        _run(year=2026, month=1, days=1, ccnl_id="commercio-confcommercio")
    assert caught.value.feature == "meal_benefit"


def test_headcount_is_a_strict_threshold() -> None:
    """Ten employees cannot qualify for EUR 8 * 1 = EUR 8 of meal benefits."""
    with pytest.raises(InvalidInputError) as caught:
        _run(year=2026, month=10, days=1, headcount=10)
    assert caught.value.feature == "meal_benefit"


@pytest.mark.census("autorimesse-ic35")
@pytest.mark.parametrize(
    ("year", "month", "amount"), [(2026, 10, "16.00"), (2027, 4, "20.00")]
)
def test_autorimesse_has_no_headcount_threshold(
    year: int, month: int, amount: str
) -> None:
    """Art. 45 ANIASA: 8.00 a day, 10.00 from April 2027, at any headcount."""
    result = _run(
        year=year,
        month=month,
        days=2,
        headcount=3,
        level="C1",
        ccnl_id="autorimesse-ic35",
    )
    welfare = [i.amount for i in result.pay_items if i.kind == "welfare_item"]
    assert welfare == [Decimal(amount)]
