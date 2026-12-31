"""Hand checks of residual ABI clauses using existing payroll facts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    DocumentedRefund,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("bancari-abi")


def _run(
    *events: WorkEvent,
    level: str = "3A1",
    month: int = 3,
    run: PayrollRun | None = None,
    **worker: object,
) -> PeriodResult:
    """Set ABI terms for the March payroll.

    Returns:
        The result on the supplied payroll facts.
    """
    worker.setdefault("employment_period", EmploymentPeriod(date(2025, 1, 1)))
    return commercio_run(
        *events,
        ccnl_id="bancari-abi",
        level_code=level,
        month=month,
        run=run,
        employer=None,
        facts=None,
        **worker,
    )


@pytest.mark.parametrize(
    ("level", "code", "monthly", "annual"),
    [
        ("3A2", "monthly_seniority_allowance", "23.71", "308.23"),
        ("1e2A", "monthly_seniority_allowance", "22.35", "290.55"),
        ("1e2A", "residual_seniority_integration", "15.00", "195.00"),
        ("QD3", "preserved_quadro_allowance", "60.00", "780.00"),
    ],
)
def test_caller_supplied_legacy_elements_are_pay(
    level: str, code: str, monthly: str, annual: str
) -> None:
    """A certified allowance enters ordinary pay and the extra month."""
    element = IndividualElement(code, Decimal(monthly))
    with_element = _run(level=level, individual_elements=(element,))
    assert with_element.period_gross - _run(level=level).period_gross == Decimal(
        monthly
    )
    run = PayrollRun.thirteenth(2026, 12)
    paid = _run(level=level, individual_elements=(element,), run=run, month=12)
    ordinary = _run(level=level, run=run, month=12)
    assert paid.period_gross - ordinary.period_gross == Decimal(monthly)
    assert 13 * Decimal(monthly) == Decimal(annual)


def test_a_full_unpaid_month_loses_ferie_and_thirteenth_accrual() -> None:
    """A full March loses 20/12 days and 1/12 of the thirteenth."""
    event = AbsenceEvent(
        date(2026, 3, 1),
        Decimal("162.8"),
        end_date=date(2026, 3, 31),
        no_pay_due=True,
        suspends_accrual=True,
        reason="drug_rehabilitation",
    )
    ordinary, leave = _run(), _run(event)
    plain = ordinary.closing_state.accrual
    suspended = leave.closing_state.accrual
    assert leave.paid_gross == 0
    assert plain.leave.balance(LeaveBucket.FERIE, 2026).accrued_twelfths == 20
    assert suspended.leave.balance(LeaveBucket.FERIE, 2026).accrued_twelfths == 0
    assert (
        plain.extra_month_windows[0].matured - suspended.extra_month_windows[0].matured
        == 1
    )


def test_short_unpaid_suspension_keeps_ferie_twelfth() -> None:
    """Four scheduled days absent in March leave the full 20/12 days of ferie."""
    absence = AbsenceEvent(
        date(2026, 3, 1),
        Decimal("29.6"),
        end_date=date(2026, 3, 5),
        no_pay_due=True,
        suspends_accrual=True,
        reason="drug_rehabilitation",
    )
    result = _run(absence)
    balance = result.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026)
    assert balance.accrued_twelfths == 20


def test_third_work_period_tram_refund() -> None:
    """Two EUR 2.20 fares are repaid; no exemption is assumed."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        False,
        "none",
        documented_refund=DocumentedRefund(
            "third_work_period_expense", Decimal("4.40"), Decimal(0)
        ),
    )
    result = _run(event, level="1e2A")
    (refund,) = [
        item for item in result.pay_items if isinstance(item, TravelAllowanceItem)
    ]
    assert refund.amount == refund.taxable_amount == Decimal("4.40")
    assert refund.exempt_amount == 0


def test_qualifying_part_time_underground_service() -> None:
    """Certified above 3.7 hours a day; 22.2/37 x EUR 45.99 is EUR 27.59."""
    hours = WeeklyHours(Decimal("22.2"))
    full = WeeklyHours(Decimal(37))
    ordinary = _run(weekly_hours=hours, full_time_weekly_hours=full)
    entitled = _run(
        weekly_hours=hours, full_time_weekly_hours=full, roles=frozenset({"sottosuolo"})
    )
    assert entitled.period_gross - ordinary.period_gross == Decimal("27.59")


def test_communicated_apprenticeship_extension_keeps_the_training_rate() -> None:
    """March remains at EUR 2,742.34 x 0.964397 = EUR 2,644.70 if extended."""
    term = EmploymentPeriod(date(2023, 3, 1))
    ordinary = _run(
        employment_period=term,
        contract_type=Apprentice(36, training_ends_on=date(2026, 2, 28)),
    )
    extension = _run(
        employment_period=term,
        contract_type=Apprentice(36, training_ends_on=date(2026, 4, 30)),
    )
    assert ordinary.period_gross == Decimal("2742.34")
    assert extension.period_gross == Decimal("2644.70")


def test_agreed_damage_setoff_reduces_the_final_net_only() -> None:
    """On a certified EUR 90 set-off, gross is unchanged and net loses EUR 90."""
    term = EmploymentPeriod(date(2025, 1, 1), date(2026, 3, 27))
    damage = PersonalWithholding(
        "agreed_damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 27),
        date(2026, 3, 27),
        Decimal(90),
        Decimal(90),
        whole_at_end=True,
    )
    ordinary = _run(employment_period=term)
    settled = _run(employment_period=term, personal_withholdings=(damage,))
    assert settled.period_gross == ordinary.period_gross
    assert ordinary.period_net - settled.period_net == 90


def test_quadro_time_commitment_award_is_employer_stated() -> None:
    """An authorised EUR 180 award adds EUR 180 to March gross."""
    award = BonusEvent(date(2026, 3, 20), Decimal(180))
    assert _run(award, level="QD3").period_gross - _run(level="QD3").period_gross == 180


def test_the_monthly_payday_is_the_stated_cash_date() -> None:
    """A March payroll dated the 27th keeps March competence and EUR 2,742.34."""
    result = _run()
    assert result.payment_date == date(2026, 3, 27)
    assert result.period_id.month == 3
    assert result.period_gross == Decimal("2742.34")
