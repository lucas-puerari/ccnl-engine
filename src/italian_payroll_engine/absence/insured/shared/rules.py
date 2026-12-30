"""Project shared economic treatment onto the dates of a work injury."""

from __future__ import annotations

from datetime import timedelta
from itertools import groupby
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.injury_models import InjuryIntegrationBand
from italian_payroll_engine.sickness.cumulation.shared.rules import absence_days
from italian_payroll_engine.sickness.window.rules import window_start

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.absence.insured.injury_models import InjuryRules
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

_DAY = timedelta(days=1)


def shared_injury_rules(
    rules: InjuryRules | None,
    sickness: SicknessTerms,
    injury_on: date,
    span: tuple[date, date],
    waiting_days: int,
) -> InjuryRules | None:
    """Use each day's shared window to place the injury into its economic band.

    Keep the single injury's elapsed days as a floor so that its own maximum
    does not restart when its oldest days leave the window. The injury date
    is paid as an ordinary day and does not use a day of the injury bands.

    Returns:
        The unchanged rules without a shared window, or their dated bands.
    """
    sick = sickness.rules
    shared = None if sick is None else sick.ccnl.cumulation
    if (
        rules is None
        or not rules.integration_bands
        or shared is None
        or not shared.share_with_injury
    ):
        return rules
    assert sick is not None
    history = (
        *((e.started_on, e.ended_on) for e in sickness.history.episodes),
        *(
            (first + _DAY, last)
            for first, last in sick.worker.injury_spans
            if first != injury_on
        ),
        (injury_on + _DAY, span[1]),
    )
    bands = tuple((b.starts_on(injury_on), b.rate) for b in rules.integration_bands)

    def rate_on(offset: int) -> Decimal:
        day = injury_on + timedelta(days=offset)
        first = window_start(day, shared.window_years)
        counted = max(offset, absence_days(history, first, day))
        return next(
            rate
            for start, rate in reversed(bands)
            if start <= injury_on + timedelta(days=counted)
        )

    days = range(max(1, (span[0] - injury_on).days), (span[1] - injury_on).days + 1)
    projected = tuple(
        InjuryIntegrationBand(day_from=next(group), rate=rate)
        for rate, group in groupby(days, key=rate_on)
    )
    waiting = tuple(rate_on(offset) for offset in range(1, waiting_days + 1))
    return rules.model_copy(
        update={"integration_bands": projected, "waiting_shares": waiting}
    )
