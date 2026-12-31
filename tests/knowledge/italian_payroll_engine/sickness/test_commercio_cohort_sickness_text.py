"""Commercio: the sickness of the workers hired by a day (2026 text).

Protocol 2 of the agenzie di scommesse, art. 9 (PDF p. 515): "Il personale
assunto antecedentemente al 1.1.2000, con una anzianità di servizio
superiore a 10 anni conserva il diritto [...] alla conservazione del posto
fino ad un massimo di mesi 10 e alla corresponsione dell'intero trattamento
economico", or the INPS indemnity topped up "al 100% della retribuzione
giornaliera netta".  Ten months of each illness from its first
day: from 1 January to 31 October 304 days, from 1 February to 30 November
303, from 1 March to 31 December 306, from 1 December 2025 to 30 September
304.  The clause does not sum several illnesses: one of January leaves the
303 days of the next.  A relapse on 1 February of an illness of 1 to 10
January has the 304 days of the ten months from 1 January, 10 used: its last
day is the 294th.

Allegato 4 (PDF p. 289), Trieste and Gorizia: "i datori di lavoro
integreranno, per i lavoratori in servizio alla data del 1° ottobre 1976,
l'indennità economica corrisposta dall'INPS, fino a raggiungere il 100%
della retribuzione"; in the province of Trieste, with "anzianità di lavoro
superiore a 10 anni alla data del 1° ottobre 1976", "50% della
retribuzione dal 181° al 270° giorno di malattia".

An illness from 1 January 2026, the rate of each day and whether it is past
the comporto.  The general rule of arts. 190-191: 75% on days 4 to 20, the
job kept for 180 days.  In the betting cohort every day up to 304 is at
100% of the net pay; in Trieste and Gorizia every day up to 180 at 100% of
the gross pay; in Trieste with the longer service days 181 to 270 at 50%.
A documented serious illness keeps the 60 days at 100% of art. 197 (days
181 to 240) in both provinces: point 3 keeps a better treatment, so in
Trieste the 50% runs on days 241 to 270 only.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.agreement.cohort.rules import with_cohorts
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import NoPensionFund, PeriodState, Permanent
from italian_payroll_engine.period.input.services import period_request
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_CCNL = load_ccnl("commercio-confcommercio")
_EPISODE = SicknessEpisode("long", date(2026, 1, 1), date(2026, 12, 31))
_DAYS = (4, 20, 180, 181, 270, 271, 304, 305)


def _rules(hired: date, subsector: str | None, province: str | None) -> SicknessRules:
    """Return the sickness rules of the run of a level 5 worker.

    Returns:
        The sickness rules of the CCNL once the worker's cohort is applied.
    """
    employment = Employment(
        ccnl_id="commercio-confcommercio",
        level_code="5",
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hired, None),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    request = period_request(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=employment,
            employer=replace(EMPLOYER, subsector=subsector),
            facts=PeriodFacts(work_province=province),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )
    work = with_cohorts(_CCNL, request, request.period_id).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    return work.sickness_rules


def _days(
    rules: SicknessRules,
    episode: SicknessEpisode = _EPISODE,
    days: tuple[int, ...] = _DAYS,
    earlier: tuple[SicknessEpisode, ...] = (),
) -> list[tuple[int, Decimal, bool]]:
    """Return the rate of each of ``days`` and whether it is past the comporto.

    Returns:
        ``(day, rate, beyond_comporto)`` of each day.
    """
    treatment = SickPayRules(load_sick_pay_rates(), True, rules).treatment(
        episode, SicknessHistory(earlier)
    )
    rows = []
    for index in days:
        day = treatment(index, episode.started_on + timedelta(days=index - 1))
        rows.append((index, day.rate, day.beyond_comporto))
    return rows


_GENERAL = [
    (4, Decimal("0.75"), False),
    (20, Decimal("0.75"), False),
    (180, Decimal(1), False),
    (181, Decimal(1), True),
    (270, Decimal(1), True),
    (271, Decimal(1), True),
    (304, Decimal(1), True),
    (305, Decimal(1), True),
]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("hired", "days"),
    [
        (
            date(1999, 12, 31),
            [(i, Decimal(1), False) for i in _DAYS[:-1]] + [(305, Decimal(1), True)],
        ),
        (date(2000, 1, 1), _GENERAL),
    ],
    ids=["hired-1999", "hired-2000"],
)
def test_the_ten_months_of_art_9(
    hired: date, days: list[tuple[int, Decimal, bool]]
) -> None:
    """Full net pay for 304 days before 2000, no carenza cut; arts. 190-191 after."""
    rules = _rules(hired, "agenzie_scommesse", None)

    assert _days(rules) == days
    assert rules.net_basis is True
    assert (rules.carenza_by_event is None) is (hired.year < 2000)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("hired", "province", "days", "net"),
    [
        (
            date(1976, 10, 1),
            "IT-GO",
            [(i, Decimal(1), i > 180) for i in _DAYS],
            False,
        ),
        (
            date(1966, 9, 30),
            "IT-GO",
            [(i, Decimal(1), i > 180) for i in _DAYS],
            False,
        ),
        (
            date(1966, 9, 30),
            "IT-TS",
            [
                *((i, Decimal(1), False) for i in _DAYS if i <= 180),
                *((i, Decimal("0.5"), False) for i in _DAYS if 180 < i <= 270),
                *((i, Decimal(0), True) for i in _DAYS if i > 270),
            ],
            False,
        ),
        (date(1976, 10, 2), "IT-TS", _GENERAL, True),
        (date(1966, 9, 30), "IT-UD", _GENERAL, True),
    ],
    ids=["gorizia-1976", "gorizia-1966", "trieste-1966", "trieste-1977", "udine"],
)
def test_the_sickness_of_allegato_4(
    hired: date, province: str, days: list[tuple[int, Decimal, bool]], *, net: bool
) -> None:
    """100% of the gross pay to 180 days, Trieste 50% from 181 to 270."""
    rules = _rules(hired, None, province)

    assert _days(rules) == days
    assert rules.net_basis is net


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("province", "days"),
    [
        (
            "IT-TS",
            [
                (200, Decimal(1), False),
                (240, Decimal(1), False),
                (250, Decimal("0.5"), False),
                (270, Decimal("0.5"), False),
                (271, Decimal(0), True),
            ],
        ),
        (
            "IT-GO",
            [
                (200, Decimal(1), False),
                (240, Decimal(1), False),
                (250, Decimal(1), True),
                (270, Decimal(1), True),
                (271, Decimal(1), True),
            ],
        ),
    ],
    ids=["trieste-1966", "gorizia-1966"],
)
def test_a_serious_illness_keeps_the_sixty_days_of_art_197(
    province: str, days: list[tuple[int, Decimal, bool]]
) -> None:
    """Days 181-240 at 100% (art. 197), then Trieste's 50% to day 270."""
    episode = replace(_EPISODE, serious_illness=True)
    rules = _rules(date(1966, 9, 30), None, province)

    assert _days(rules, episode, (200, 240, 250, 270, 271)) == days


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("first", "earlier", "last"),
    [
        (date(2026, 1, 1), (), 304),
        (date(2026, 2, 1), (), 303),
        (date(2026, 3, 1), (), 306),
        (date(2025, 12, 1), (), 304),
        (
            date(2026, 2, 1),
            (SicknessEpisode("january", date(2026, 1, 1), date(2026, 1, 10)),),
            303,
        ),
    ],
    ids=["january", "february", "march", "over-two-years", "two-illnesses"],
)
def test_the_last_day_of_the_ten_months(
    first: date, earlier: tuple[SicknessEpisode, ...], last: int
) -> None:
    """Each illness ends its own ten months by the calendar."""
    rules = _rules(date(1999, 12, 31), "agenzie_scommesse", None)
    episode = SicknessEpisode("long", first, date(2026, 12, 31))
    inside = (episode.ended_on - first).days + 1 == last
    days = (last,) if inside else (last, last + 1)

    beyond = [past for _, _, past in _days(rules, episode, days, earlier)]

    assert beyond == [False, True][: len(days)]


@pytest.mark.census("commercio-confcommercio")
def test_a_relapse_continues_the_ten_months() -> None:
    """Ten days of January and 294 of the relapse are the 304 days."""
    rules = _rules(date(1999, 12, 31), "agenzie_scommesse", None)
    january = SicknessEpisode("january", date(2026, 1, 1), date(2026, 1, 10))
    relapse = SicknessEpisode(
        "relapse", date(2026, 2, 1), date(2026, 12, 31), relapse_of="january"
    )
    treatment = SickPayRules(load_sick_pay_rates(), True, rules).treatment(
        relapse, SicknessHistory((january,))
    )

    beyond = [
        treatment(10 + n, date(2026, 1, 31) + timedelta(days=n)).beyond_comporto
        for n in (294, 295)
    ]

    assert beyond == [False, True]
