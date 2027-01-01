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

from italian_payroll_engine.absence.insured.injury.models import InjuryIntegrationBand
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.ratei.handlers import with_injury_ratei
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.events import WorkInjuryEvent

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms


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
