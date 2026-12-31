"""Apply a common sickness and injury comporto without changing INAIL pay."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.injury.models import InjuryIntegrationBand
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.sickness.history.models import INJURY_RECORD_PREFIX
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

_ZERO = Decimal(0)


def _rates(
    year: YearTreatment, span: tuple[date, date]
) -> tuple[InjuryIntegrationBand, ...]:
    start = year.episode.started_on
    first = max(1, (span[0] - start).days)
    last = max(first, (span[1] - start).days)
    bands: list[InjuryIntegrationBand] = []
    for index in range(first, last + 1):
        day = start + timedelta(days=index)
        treated = year.day(index + 1, day)
        rate = _ZERO if treated.beyond_comporto else treated.rate
        if not bands or bands[-1].rate != rate:
            bands.append(InjuryIntegrationBand(day_from=index, rate=rate))
    return tuple(bands)


def injury_comporto(
    rules: InjuryRules | None,
    event: WorkInjuryEvent,
    span: tuple[date, date],
    sickness: SicknessTerms,
    waiting_days: int,
) -> tuple[InjuryRules | None, SicknessEpisode | None, tuple[CalculationIssue, ...]]:
    """Use the sickness table and, if elected, record the injury in its history.

    At five years or less the aggregate allowance is 8 x 30 = 240 days;
    with 230 days used it covers 10 more. Disability raises 240 to 360,
    and oncology doubles it to 480. A qualifying EUR 100 day with EUR 60
    of INAIL receives EUR 40 more; beyond the limit it receives none.

    Returns:
        Injury rules with adjusted top-up, a history record when aggregated,
        and the notice if the common record is not complete.
    """
    sick = sickness.rules
    if rules is None or not rules.shared_comporto or sick is None:
        return rules, None, ()
    start = event.injury_on
    kind = event.serious_illness_kind
    diagnosis = kind if kind in rules.comporto_extensions else None
    episode = SicknessEpisode(
        f"{INJURY_RECORD_PREFIX}{start.isoformat()}",
        start,
        span[1],
        serious_illness_kind=diagnosis,
    )
    aggregate = sick.ccnl.comporto_calendar_year or bool(sick.ccnl.comporto_windows)
    if aggregate:
        sickness.history.check(episode, span[0])
    recorded = episode if aggregate else None
    if not rules.integration_bands or not (aggregate or diagnosis):
        return rules, recorded, ()
    year = sick.year(episode, sickness.history)
    if year is None:
        return rules, recorded, ()
    bands = _rates(year, span)
    waiting = tuple(
        _ZERO if treated.beyond_comporto else treated.carenza_rate
        for index in range(1, waiting_days + 1)
        for treated in (year.day(index + 1, start + timedelta(days=index)),)
    )
    rule = rules.model_copy(
        update={"integration_bands": bands, "waiting_shares": waiting}
    )
    issues = (
        (
            CalculationIssue(
                code="injury_comporto_history_unknown",
                message=(
                    "Earlier injury or sickness may use the common comporto; "
                    "certify the combined history from "
                    "OpeningBalances.sickness_known_from."
                ),
                status=CalculationStatus.PROVISIONAL,
                capability="workplace_injury",
                fact="sickness_known_from",
                blocks=False,
            ),
        )
        if year.history_reach
        else ()
    )
    return rule, recorded, issues
