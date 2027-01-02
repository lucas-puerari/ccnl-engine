"""The ratei in the INAIL indemnity (Autoscuole art. 23 D c. 5).

An injury of 1 July 2026: the day itself and three waiting days, then INAIL at
60% to the 90th day and at 75% after it.  8.39 a day of 13th and 14th.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.injury.integration.rules import worker_rules
from italian_payroll_engine.absence.insured.injury.models import InjuryIntegrationBand
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.ratei.handlers import with_injury_ratei
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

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


@pytest.mark.parametrize(
    "missing",
    [
        "indemnified_days",
        "contractual_treatment",
        "injury_rule",
        "month_pay",
        "recognition",
    ],
)
def test_no_separate_parts_without_covered_days_or_a_clause(missing: str) -> None:
    """The extra parts are neither advanced nor recorded without those prerequisites."""
    span = (date(2026, 3, 5), date(2026, 3, 5))
    event = WorkInjuryEvent(
        date(2026, 3, 1),
        span[1],
        Decimal(12),
        Decimal(8),
        inail_recognized=missing != "recognition",
    )
    slug, level = (
        ("autoscuole-unasca", "4")
        if missing != "contractual_treatment"
        else ("metalmeccanico-federmeccanica", "C3")
    )
    ctx = event_context(
        _req(3, slug=slug, level=level, category=None),
        daily_quota=missing != "month_pay",
    )
    terms = present(ctx.insured)
    rule = None if missing == "injury_rule" else present(present(terms.rules).injury)
    pay = InsuredPay(
        Decimal(1), Decimal(80), Decimal(40), int(missing != "indemnified_days")
    )
    effect = EventEffect()
    with_injury_ratei(effect, event, span, terms, rule, pay, ctx, advanced=True)
    assert not effect.items
    assert not effect.issues
    assert (effect.insurer_ratei, effect.insurer_ferie, effect.irpef_delta) == (
        Decimal(0),
        Decimal(0),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("last", "advanced", "ferie", "days"),
    [
        (8, True, None, 0),
        (9, True, None, 0),
        (10, True, None, 1),
        (11, True, Decimal(8), 2),
        (11, False, Decimal(8), 0),
    ],
)
def test_logistica_advances_the_parts_only_after_inail_exceeds_the_ccnl(
    last: int, ferie: Decimal | None, days: int, *, advanced: bool
) -> None:
    """Art. 63 B cc. 8-10: keep the complete advance only from 10 April onward."""
    span = (date(2026, 4, 8), date(2026, 4, last))
    event = WorkInjuryEvent(date(2026, 1, 9), span[1], Decimal(12), ferie)
    req = replace(
        _req(4, slug="logistica-trasporto-confetra", level="3"),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    ctx = event_context(req)
    terms = present(ctx.insured)
    rule = worker_rules(present(present(terms.rules).injury), terms, event.injury_on, 0)
    pay = InsuredPay(Decimal(0), Decimal(0), Decimal(0), last - 7)
    effect = EventEffect()
    with_injury_ratei(effect, event, span, terms, rule, pay, ctx, advanced=advanced)
    # INAIL pays 75% when the CCNL has fallen to half pay.
    ratei_pay = Decimal(12) * Decimal(".75") * days
    ferie_pay = (ferie or Decimal(0)) * Decimal(".75") * days
    expected = {
        key: value
        for key, value in (
            ("evt0_inail_ratei", ratei_pay),
            ("evt0_inail_ferie", ferie_pay),
        )
        if value
    }
    assert {i.item_id: i.amount for i in effect.items} == expected
    assert {p.source_item_id: p.amount for p in effect.intents} == expected
    assert effect.irpef_delta == ratei_pay + ferie_pay
    assert (effect.insurer_ratei, effect.insurer_ferie) == (Decimal(0), Decimal(0))
    if days and ferie is None:
        (issue,) = effect.issues
        assert (issue.code, issue.fact, issue.blocks) == (
            "missing_fact",
            "inail_ferie_pay",
            False,
        )
        assert "on the days it is above the treatment" in issue.message
        assert issue.capability == "workplace_injury"
    else:
        assert not effect.issues


def test_derived_ratei_are_advanced_on_both_bands_but_kept_only_on_top_up() -> None:
    """Autoscuole art. 23 D cc. 5-6: the half-pay day is not withheld."""
    span = (date(2026, 4, 9), date(2026, 4, 10))
    event = WorkInjuryEvent(date(2026, 1, 9), span[1], inail_ferie_pay=Decimal(0))
    req = replace(
        _req(4, slug="autoscuole-unasca", level="4", category=None),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    ctx = event_context(req)
    terms = present(ctx.insured)
    rule = worker_rules(present(present(terms.rules).injury), terms, event.injury_on, 0)
    pay = InsuredPay(
        Decimal(0), Decimal(0), Decimal(100), 2, topped_up=frozenset({span[0]})
    )
    effect = EventEffect(irpef_delta=Decimal(100))

    with_injury_ratei(effect, event, span, terms, rule, pay, ctx, advanced=True)

    # Level 4: (1,057.07 + 442.41 + 10.33) / 170 * 40 / 6 * 2 / 12
    # gives 9.8680 daily. Advance 60% + 75%; retain only the 60% day.
    (item,) = effect.items
    assert (item.item_id, item.amount) == ("evt0_inail_ratei", Decimal("13.32"))
    assert effect.insurer_ratei == Decimal("5.92")
    assert effect.irpef_delta == Decimal("113.32")
