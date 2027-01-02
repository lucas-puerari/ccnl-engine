"""Certified therapy may name a different pay basis than ordinary sickness."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.services import hourly_terms

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.integration.models import SicknessRules


def therapy_monthly_pay(ctx: RunContext, rules: SicknessRules | None) -> Decimal | None:
    """Use the monthly components of the hourly quota on certified days only.

    Returns:
        The monthly pay at the worker's hours, or ``None`` for ordinary pay.
    """
    cumulation = None if rules is None else rules.cumulation
    clause = None if cumulation is None else cumulation.excluded_from_counts
    if clause is None or not clause.therapy_on_hourly_basis:
        return None
    if not any(
        isinstance(event, SicknessEpisode) and event.excluded_comporto_days
        for event in ctx.request.events
    ):
        return None
    month = ctx.request.period_id
    terms = replace(hourly_terms(ctx), chain=ctx.regular_chain)
    return terms.base(
        date(month.year, month.month, 1),
        "SicknessEpisode.excluded_comporto_days",
        "sickness",
    ).monthly


def alternate_basis_days(
    monthly_pay: Decimal | None, episode: SicknessEpisode
) -> frozenset[date]:
    """Return the dates whose target uses the separate basis.

    Returns:
        The certified dates of the episode if the clause sets another basis.
    """
    return (
        frozenset()
        if monthly_pay is None
        else frozenset(episode.excluded_comporto_days or ())
    )


def therapy_target(
    monthly_pay: Decimal | None,
    dates: frozenset[date],
    day: date,
    fraction: Decimal,
    ordinary: tuple[Decimal, Decimal],
) -> tuple[Decimal, Decimal]:
    """Return the employer's target for a segment and its cap adjustment.

    Returns:
        The ordinary pair, or the Art. 58 target (without any adjustment from
        the ordinary basis). The statutory amount and deduction are separate.
    """
    if day not in dates:
        return ordinary
    return money(present(monthly_pay) * fraction), Decimal(0)
