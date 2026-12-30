"""Calzaturiero: short operaio sickness and retroactive full pay."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.episode_extension.rules import (
    disability_limit,
    disability_window,
)
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms


@pytest.mark.parametrize(
    ("days", "waiting", "insurer", "employer"),
    [
        (3, "150.00", "0", "0"),
        (10, "150.00", "300.00", "240.00"),
        (20, "300.00", "750.00", "750.00"),
    ],
)
def test_operaio_short_sickness(
    days: int, waiting: str, insurer: str, employer: str
) -> None:
    """At EUR 100/day, excluding Sundays: 3 x 50 + 6 x 90 or 18 x 100."""
    work = load_ccnl("calzaturiero-assocalzaturifici").work_rules
    assert work is not None
    ccnl = work.sickness_rules_by_category[WorkerCategory.OPERAIO]
    inps = InpsSickPayRates(
        carenza_days=3,
        bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
        annual_max_days=180,
        coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
    )
    terms = SicknessTerms(
        rules=SickPayRules(inps, True, ccnl),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
        category=WorkerCategory.OPERAIO,
    )
    first = date(2026, 7, 6)
    episode = SicknessEpisode("short", first, first + timedelta(days=days - 1))
    paid = episode_pay(episode, (episode.started_on, episode.ended_on), terms)
    assert paid is not None
    assert (paid.carenza, paid.inps, paid.integration) == tuple(
        Decimal(value) for value in (waiting, insurer, employer)
    )


@pytest.mark.census("calzaturiero-assocalzaturifici")
def test_certified_disability_extends_both_comporto_limits() -> None:
    """The signed clarification prints 455, although 394 + 60 is 454."""
    work = load_ccnl("calzaturiero-assocalzaturifici").work_rules
    assert work is not None
    ccnl = work.sickness_rules_by_category[WorkerCategory.OPERAIO]
    window = ccnl.comporto_windows[0]
    extended = disability_window(window, True, ccnl.disabled_comporto_days)
    assert extended is not None
    assert extended.comporto_days == 455
    assert (
        disability_limit(ccnl.max_duration_days, True, ccnl.disabled_comporto_days)
        == 455
    )
    assert (
        disability_limit(ccnl.max_duration_days, False, ccnl.disabled_comporto_days)
        == 394
    )
