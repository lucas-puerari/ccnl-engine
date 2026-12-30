"""University short strike, delegated dues, awards and operative pay."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
    march_run,
)

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_CATEGORY = WorkerCategory.IMPIEGATO


def test_short_strike_only_deducts_hours_not_a_day() -> None:
    """2008 art. 17 p. 14: two hours, not a whole day's pay.

    2026 B2 p. 19: Collaboratori 23,399.88 / 12 = 1,949.99;
    hourly divisor 156: 1,949.99 / 156 = 12.4999; two hours = 25.00.
    """
    plain = march_run(_ID, "COLLABORATORE", _CATEGORY)
    strike = march_run(
        _ID,
        "COLLABORATORE",
        _CATEGORY,
        AbsenceEvent(
            date(2026, 3, 10),
            Decimal(2),
            hourly_rate=Decimal("12.50"),
            reason="strike",
            no_pay_due=False,
        ),
    )
    # The 25.00 strike deduction also lowers the reduction by 25 * .80 * .025.
    assert strike.period_gross - plain.period_gross == Decimal("0.50")
    assert [i.amount for i in strike.pay_items if i.kind == "absence_deduction"] == [
        Decimal("25.00")
    ]


@pytest.mark.parametrize(
    ("hours", "rate"),
    [("2", "51.64"), ("1", "5.16")],
    ids=["outside_hours", "during_hours"],
)
def test_training_award_from_reported_hours(hours: str, rate: str) -> None:
    """2008 art. 54(9) p. 43: 25.82/hour outside, 20% = 5.164 inside.

    One inside hour rounds 5.164 to 5.16; the university reports its award
    after determining the teaching hours and any locally raised rate.
    """
    plain = march_run(_ID, "COLLABORATORE", _CATEGORY)
    award = march_run(
        _ID,
        "COLLABORATORE",
        _CATEGORY,
        BonusEvent(date(2026, 3, 12), Decimal(rate)),
    )
    assert Decimal(hours) * (
        Decimal("25.82") if hours == "2" else Decimal("5.16")
    ) == Decimal(rate)
    assert award.period_gross - plain.period_gross == Decimal(rate)


@pytest.mark.parametrize("code", ["retained_transfer_pay", "intersector_excess"])
def test_transfer_retains_reported_non_absorbable_difference(code: str) -> None:
    """2008 art. 57(3),(6) pp. 44-45: keep the previous salary.

    Former monthly salary 2,008.31 less 2026 Collaboratori table B2
    monthly 1,949.99 = 58.32, kept after transfer without absorption.
    """
    plain = march_run(_ID, "COLLABORATORE", _CATEGORY)
    kept = march_run(
        _ID,
        "COLLABORATORE",
        _CATEGORY,
        elements=(IndividualElement(code, Decimal("58.32"), absorbable=False),),
    )
    assert gross_before_public_tfr(kept) - gross_before_public_tfr(plain) == Decimal(
        "58.32"
    )
    assert [i.amount for i in kept.pay_items if code in i.item_id] == [Decimal("58.32")]


def _period(
    *, month: int, run: PayrollRun | None = None, delegated: bool = False
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id=_ID,
            level_code="COLLABORATORE",
            union_dues_from=date(2026, 2, 1) if delegated else None,
            union_dues_amount=Decimal("19.82") if delegated else None,
            run=run,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def test_delegated_monthly_union_dues() -> None:
    """2008 art. 13(1)-(4) p. 13: monthly quota set by the union.

    Delegation effective February: 19.82 from regular March net, not gross.
    """
    plain = _period(month=3)
    signed = _period(month=3, delegated=True)
    assert signed.period_gross == plain.period_gross
    assert signed.period_net == plain.period_net - Decimal("19.82")


def test_thirteenth_salary_uses_thirteen_monthly_table_payments() -> None:
    """2025-2027 art. 8 p. 7, B2 p. 19: 23,399.88 / 12 = 1,949.99.

    The twelfth-month table rate is also the thirteenth payment, not a
    thirteenth of the published twelve-month annual salary.
    """
    thirteenth = _period(month=12, run=PayrollRun.thirteenth(2026, 12))
    assert [
        i.amount for i in thirteenth.pay_items if i.kind == "base_salary_earning"
    ] == [Decimal("1949.99")]


def test_ateneo_allowance_collaboratori_2026_and_2027() -> None:
    """2025-2027 art. 10 p. 8, B3 p. 20: 2,265.97 / 12 = 188.83.

    2022-2024 B3: 2,187.17 / 12 = 182.26 in 2026, not the
    superseded 2019-2021 E2.3 2,053.97 / 12 = 171.16.
    """
    march = march_run(_ID, "COLLABORATORE", _CATEGORY)
    next_year = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2027, month=3),
            payment_date=date(2027, 3, 27),
            ccnl_id=_ID,
            level_code="COLLABORATORE",
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(next_year, PeriodResult)
    for result, amount in ((march, "182.26"), (next_year, "188.83")):
        assert [
            i.amount
            for i in result.pay_items
            if i.kind == "fixed_allowance_earning" and "IND_ATENEO" in i.item_id
        ] == [Decimal(amount)]
