"""Choose the agreement's insurer without altering statutory INAIL rates."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.models import InjuryBand, InjuryRates
from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules


def insured_last(injury_on: date, last: date, rules: InjuryRules | None) -> date:
    """Return the last day the insurer is liable.

    Returns:
        The last day of the run or the last day of the agreement's comporto.
    """
    if rules is None or rules.insurer_until_months is None:
        return last
    return min(
        last,
        day_after_months(injury_on, rules.insurer_until_months) - timedelta(days=1),
    )


def injury_rates(base: InjuryRates, clause: InjuryRules | None) -> InjuryRates:
    """Use the insurer bands of the agreement, or unchanged INAIL law.

    Returns:
        The rates applicable to this agreement.
    """
    if clause is None or not clause.insurer_bands:
        return base
    return base.model_copy(
        update={
            "carenza_days": clause.insurer_waiting_days,
            "carenza_rate": Decimal(1),
            "bands": tuple(
                InjuryBand(day_from=band.day_from, rate=band.rate)
                for band in clause.insurer_bands
            ),
            "provenance": clause.provenance,
        }
    )
