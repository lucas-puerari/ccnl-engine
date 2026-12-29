"""The whole INAIL indemnity left to the worker (Logistica art. 63 B c. 9).

An injury of Friday 9 January 2026, full pay to 9 April and half pay to
9 September, three and five months.  INAIL pays 60% to day 90 and 75% after it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.injury_models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.ratei.handlers import (
    _above_treatment,
    with_injury_ratei,
)
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.period.results import PeriodResult

_INJURED = date(2026, 1, 9)
_FACTS = {"inail_extra_months_pay", "inail_ferie_pay"}


def _month(
    month: int, ratei: str | None = "12.88", ferie: str | None = "6.00"
) -> PeriodResult:
    return commercio_run(
        WorkInjuryEvent(
            _INJURED,
            date(2026, 12, 31),
            None if ratei is None else Decimal(ratei),
            None if ferie is None else Decimal(ferie),
        ),
        month=month,
        ccnl_id="logistica-trasporto-confetra",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
    )


def _item(result: PeriodResult, name: str) -> Decimal | None:
    return next(
        (i.amount for i in result.pay_items if i.item_id.endswith(f"evt0_{name}")),
        None,
    )


@pytest.mark.parametrize(
    ("month", "ratei", "ferie"),
    [
        (4, "202.86", "94.50"),
        (5, "299.46", "139.50"),
        (9, "86.94", "40.50"),
    ],
    ids=["from-day-91", "half-pay", "to-9-september"],
)
def test_the_parts_of_the_days_inail_is_above(
    month: int, ratei: str, ferie: str
) -> None:
    """12.88 and 6.00 at 75%, on 21, 31 and 9 days."""
    result = _month(month)
    assert _item(result, "inail_ratei") == Decimal(ratei)
    assert _item(result, "inail_ferie") == Decimal(ferie)
    assert not any(
        w.insurer_ratei for w in result.closing_state.accrual.extra_month_windows
    )


@pytest.mark.parametrize("month", [3, 10])
def test_no_part_in_full_pay_or_past_the_treatment(month: int) -> None:
    """In full the employer keeps them; past the eight months INAIL pays the worker."""
    result = _month(month, None, None)
    assert _item(result, "inail_ratei") is None
    assert not _FACTS & {i.fact for i in result.issues}


def test_the_ferie_not_stated_are_named() -> None:
    """One notice, which blocks nothing; the ratei are derived."""
    notices = {i.fact: i for i in _month(5, None, None).issues if i.fact in _FACTS}
    assert notices.keys() == {"inail_ferie_pay"}
    ferie = notices["inail_ferie_pay"]
    assert (ferie.code, ferie.status, ferie.blocks) == (
        "missing_fact",
        CalculationStatus.PROVISIONAL,
        False,
    )
    assert ferie.message == (
        "The CCNL leaves the worker the part of the INAIL indemnity for the ferie on "
        "the days it is above the treatment, and the run does not know it: the "
        "indemnity holds none. State WorkInjuryEvent.inail_ferie_pay, the daily pay "
        "of the ferie in the INAIL base."
    )


def _rules(**update: object) -> InjuryRules:
    work = load_ccnl("logistica-trasporto-confetra").work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    return injury.model_copy(update={"seniority_bands": (), **update})


def _band(rate: str) -> InjuryRules:
    """Return the rules with one band at ``rate`` from the 14th of January.

    Returns:
        The rules.
    """
    return _rules(
        integration_bands=(InjuryIntegrationBand(day_from=5, rate=Decimal(rate)),)
    )


def test_at_the_rate_of_inail_the_indemnity_is_not_above() -> None:
    """Equal is not "maggiore"; a point below is, from the day of the band."""
    rates = load_insured_absence_rates().injury
    days = (date(2026, 1, 13), date(2026, 1, 14), date(2026, 1, 15))
    assert _above_treatment(_INJURED, days, rates, _band("0.60")) == ()
    assert _above_treatment(_INJURED, days, rates, _band("0.59")) == days[1:]


def test_inail_pays_the_parts_of_an_indemnity_not_advanced() -> None:
    """No item and no notice: they are not on the payslip."""
    effect, span = EventEffect(), (date(2026, 1, 13), date(2026, 1, 22))
    with_injury_ratei(
        effect,
        WorkInjuryEvent(_INJURED, span[1]),
        span,
        cast(
            "InsuredTerms",
            SimpleNamespace(
                injury_rates=load_insured_absence_rates().injury,
                pay=SimpleNamespace(monthly=1),
            ),
        ),
        _band("0.50"),
        InsuredPay(Decimal(8), Decimal(700), Decimal(400), 10, Decimal(0)),
        cast("_EventHandlerCtx", None),
        advanced=False,
    )
    assert (effect.items, effect.issues) == ([], [])


def test_the_ratei_are_withheld_later_or_never_paid() -> None:
    """The two rules exclude each other."""
    values = _rules().model_dump() | {"extra_months_withheld": True}
    with pytest.raises(ValueError, match="withheld later or never paid"):
        InjuryRules.model_validate(values)
