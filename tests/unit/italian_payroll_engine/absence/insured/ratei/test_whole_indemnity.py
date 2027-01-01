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

from italian_payroll_engine.absence.insured.injury.models import (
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
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.events import WorkInjuryEvent

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_INJURED = date(2026, 1, 9)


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
