"""The ratei in the INAIL indemnity (Autoscuole art. 23 D c. 5).

An injury of 1 July 2026: the day itself and three waiting days, then INAIL at
60% to the 90th day and at 75% after it.  8.39 a day of 13th and 14th.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.absence.insured.injury_models import InjuryIntegrationBand
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.ratei.handlers import with_injury_ratei
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.builders_autoscuole import autoscuole_run

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.period.results import PeriodResult


def _month(
    month: int, last: date, pay: str | None, ferie: str | None = None
) -> PeriodResult:
    june = autoscuole_run(
        PayrollRun.regular(2026, 6), PeriodState.zero(), hired=date(2026, 6, 1)
    )
    injury = WorkInjuryEvent(
        date(2026, 7, 1),
        last,
        None if pay is None else Decimal(pay),
        None if ferie is None else Decimal(ferie),
    )
    return autoscuole_run(
        PayrollRun.regular(2026, month),
        june.closing_state,
        injury,
        hired=date(2026, 6, 1),
    )


def _paid(result: PeriodResult) -> Decimal | None:
    return next(
        (i.amount for i in result.pay_items if i.item_id.endswith("inail_ratei")), None
    )


def _recorded(result: PeriodResult) -> Decimal | None:
    windows = result.closing_state.accrual.extra_month_windows
    return next(w.insurer_ratei for w in windows if w.kind.value == "thirteenth")


@pytest.mark.parametrize(
    ("month", "last", "paid", "recorded"),
    [
        (7, date(2026, 7, 8), "20.14", "10.07"),
        (7, date(2026, 7, 31), "135.92", "67.96"),
        (8, date(2026, 8, 31), "156.05", "78.03"),
    ],
    ids=["four-days", "july", "august"],
)
def test_the_days_inail_pays(month: int, last: date, paid: str, recorded: str) -> None:
    """Four days, 27 days and 31 days of 8.39 at 60%, half for each extra month."""
    result = _month(month, last, "8.39")
    assert _paid(result) == Decimal(paid)
    assert _recorded(result) == Decimal(recorded)


def test_the_waiting_days_are_the_employers() -> None:
    """To the 4th of July INAIL pays nothing: no item, no notice."""
    result = _month(7, date(2026, 7, 4), None)
    assert _paid(result) is None
    assert "inail_extra_months_pay" not in {i.fact for i in result.issues}


def test_above_half_pay_the_ratei_are_the_workers() -> None:
    """November is past the three months, at half pay: the worker keeps it all."""
    result = _month(11, date(2026, 11, 30), "8.39", "5.03")
    assert result.closing_state.accrual.leave.insurer_ferie == 0
    assert _paid(result) is not None
    assert _recorded(result) == 0


@pytest.mark.parametrize(
    ("last", "paid"),
    [(date(2026, 10, 1), "6.29"), (date(2026, 12, 31), "195.07")],
    ids=["ends-with-the-full-pay", "goes-on-at-half-pay"],
)
def test_the_half_pay_days_leave_the_part_recorded(last: date, paid: str) -> None:
    """Three months from 2 July end on 1 October: that day alone is recorded.

    At 75% it is 6.29 and 3.77.  The other 30 days, at half pay, are paid and
    are the worker's: 31 days of 8.39 at 75% are 195.07.
    """
    result = _month(10, last, "8.39", "5.03")
    assert _paid(result) == Decimal(paid)
    assert _recorded(result) == Decimal("3.15")
    assert result.closing_state.accrual.leave.insurer_ferie == Decimal("3.77")


def test_the_ratei_not_stated_are_derived_and_the_ferie_a_notice() -> None:
    """1,509.81 / 170 x 40 / 6 x 2 / 12 = 9.868 a day: 27 days at 60%.

    Half of the 159.86 is of the 13th.  The ferie are named, never derived.
    """
    result = _month(7, date(2026, 7, 31), None)
    assert _paid(result) == Decimal("159.86")
    assert _recorded(result) == Decimal("79.93")
    assert "inail_extra_months_pay" not in {i.fact for i in result.issues}
    notice = next(i for i in result.issues if i.fact == "inail_ferie_pay")
    assert (notice.code, notice.status, notice.capability, notice.blocks) == (
        "missing_fact",
        CalculationStatus.PROVISIONAL,
        "workplace_injury",
        False,
    )
    assert "WorkInjuryEvent.inail_ferie_pay" in notice.message
    assert "for the ferie when they are taken" in notice.message


def test_each_part_is_stated_on_its_own() -> None:
    """The ferie alone: 27 days of 5.03 at 60% are 81.49, taxed as INAIL's."""
    result = _month(7, date(2026, 7, 31), "0", "5.03")
    paid = {i.item_id: i.amount for i in result.pay_items}
    assert paid["2026-07-regular_evt0_inail_ferie"] == Decimal("81.49")
    assert not _paid(result)
    assert result.closing_state.accrual.leave.insurer_ferie == Decimal("81.49")
    assert "inail_ferie_pay" not in {i.fact for i in result.issues}
    without = _month(7, date(2026, 7, 31), "0")
    before = without.closing_state.cash.earnings.taxable
    assert result.closing_state.cash.earnings.taxable - before == Decimal("81.49")


@pytest.mark.parametrize("name", ["inail_extra_months_pay", "inail_ferie_pay"])
@pytest.mark.parametrize("value", [Decimal(-1), 8])
def test_the_pay_stated_is_an_amount(name: str, value: object) -> None:
    """Below zero or not a decimal is refused by name; zero is a statement."""
    day = date(2026, 7, 1)
    with pytest.raises(InvalidInputError) as raised:
        WorkInjuryEvent(day, day, **{name: value})  # type: ignore[arg-type]
    assert raised.value.field == f"WorkInjuryEvent.{name}"
    stated = WorkInjuryEvent(day, day, **{name: Decimal(0)})  # type: ignore[arg-type]
    assert getattr(stated, name) == 0


@pytest.mark.parametrize(
    ("bands", "ratei"),
    [
        ((), "162"),
        ((InjuryIntegrationBand(day_from=10, rate=Decimal(0)),), "36"),
    ],
    ids=["all-july", "to-the-tenth"],
)
def test_an_indemnity_inail_pays_itself_is_recorded(
    bands: tuple[InjuryIntegrationBand, ...], ratei: str
) -> None:
    """No item of the company, but the part to withhold, while the top-up runs.

    10 a day at 60%: 27 days are 162, the 6 days from the 5th to the 10th 36.
    """
    work = load_ccnl("autoscuole-unasca").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    rules = work.insured_absence.injury.model_copy(update={"integration_bands": bands})
    july = (date(2026, 7, 1), date(2026, 7, 31))
    event = WorkInjuryEvent(*july, Decimal(10), Decimal(0))
    rates = load_insured_absence_rates()
    terms = SimpleNamespace(
        rates=rates,
        injury_rates=rates.injury,
        pay=SimpleNamespace(monthly=Decimal(1700), extra_months=2),
        hourly_divisor=Decimal(170),
        weekly_hours=Decimal(40),
    )
    topped_up = frozenset(july[0] + timedelta(days=n) for n in range(31))
    pay = InsuredPay(
        Decimal(0), Decimal(0), Decimal(0), 27, Decimal(1), topped_up=topped_up
    )
    effect = EventEffect()
    with_injury_ratei(
        effect,
        event,
        july,
        cast("InsuredTerms", terms),
        rules,
        pay,
        cast("_EventHandlerCtx", None),
        advanced=False,
    )
    assert (effect.items, effect.issues) == ([], [])
    assert (effect.insurer_ratei, effect.insurer_ferie) == (Decimal(ratei), Decimal(0))
