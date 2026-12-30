"""Vetro art. 52: comporto and pay bands by service, operai on net pay.

An operaio hired in 2025 (up to three years of service), sick from 1
January 2026 for 200 days, INPS of the test at 50% from day 4 to day 180:
full pay to day 105, 70% to day 180, 50% from day 181 (INPS having
stopped).  The impiegati have the same bands on the gross pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import Permanent, SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

_CCNL = load_ccnl("vetro-meccanizzato-assovetro")
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: every worker"),),
)


def test_the_operaio_bands_of_the_first_three_years() -> None:
    """Days 2, 105, 106, 180 and 181 of one long episode."""
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    hired = date(2025, 1, 1)
    worker = SicknessWorker(
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        hired_on=hired,
    )
    pay = SickPayRules(
        inps=_INPS, inps_cover=True, ccnl=rules.sickness_rules, worker=worker
    )
    episode = SicknessEpisode("a", date(2026, 1, 1), date(2026, 7, 19))
    span = (episode.started_on, episode.ended_on)
    rates = {
        date.fromordinal(d): (s.inps_rate, s.worker_rate)
        for s in classify_days(episode, span, SicknessHistory(), pay)
        for d in range(s.first.toordinal(), s.last.toordinal() + 1)
    }

    assert rates[date(2026, 1, 2)] == (Decimal(0), Decimal(1))
    assert rates[date(2026, 4, 15)] == (Decimal("0.5"), Decimal(1))
    assert rates[date(2026, 4, 16)] == (Decimal("0.5"), Decimal("0.7"))
    assert rates[date(2026, 6, 29)] == (Decimal("0.5"), Decimal("0.7"))
    assert rates[date(2026, 6, 30)] == (Decimal(0), Decimal("0.5"))


def test_impiegati_take_the_gross_rule() -> None:
    """Group 1 on the gross global pay, group 3 on the net."""
    staff = with_sickness_variant(_CCNL, WorkerCategory.IMPIEGATO, Permanent())
    plain = with_sickness_variant(_CCNL, WorkerCategory.OPERAIO, Permanent())
    assert staff.work_rules is not None
    assert plain.work_rules is not None
    assert staff.work_rules.sickness_rules is not None
    assert plain.work_rules.sickness_rules is not None

    assert (
        staff.work_rules.sickness_rules.net_basis,
        plain.work_rules.sickness_rules.net_basis,
    ) == (False, True)
