"""Cooperative agricole art. 63: 80% of a contractual daily wage of EUR 80.

The sick days are paid 0.80 x 80 = 64.00 a day, less the INPS share.  A
five-day illness from Monday 6 July 2026: three waiting days 3 x 64 =
192.00; days 4-5 at 128.00 less INPS 50%: for an OTI the 100.00 it
advances on the pay quota (2600 / 26 = 100 a day), 28.00; for an OTD,
whom INPS pays directly on the same wage, 2 x 40 = 80.00, 48.00.  The
wage is synthetic: no provincial wage is asserted.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.indemnity.models import (
    FixedTermSickLimit,
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.issue.daily_share.rules import reference_issues
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay, episode_pay
from italian_payroll_engine.sickness.pay.reference.rules import (
    reference_wage_days,
    with_reference_wage,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_MONDAY = date(2026, 7, 6)
_WAGE = {2026: Decimal(80)}
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
    fixed_term=FixedTermSickLimit(short_work_days=30, paid_directly=True),
)


def _operai() -> SicknessRules:
    work = load_ccnl("cooperative-consorzi-agricoli").work_rules
    assert work is not None
    return work.sickness_rules_by_category[WorkerCategory.OPERAIO]


def _terms(
    *, fixed_term: bool = False, ccnl: SicknessRules | None = None
) -> SicknessTerms:
    rules = SickPayRules(_INPS, True, ccnl or _operai(), fixed_term=fixed_term)
    return SicknessTerms(
        rules=rules,
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
        fixed_term=fixed_term,
        category=WorkerCategory.OPERAIO,
    )


def _episode(
    length: int,
    *,
    first: date = _MONDAY,
    recognized: bool | None = True,
    wages: dict[int, Decimal] | None = _WAGE,
) -> SicknessEpisode:
    return SicknessEpisode(
        "e",
        first,
        first + timedelta(days=length - 1),
        inps_recognized=recognized,
        contractual_daily_wage_by_year=wages,
    )


def _pay(episode: SicknessEpisode, terms: SicknessTerms) -> EpisodePay:
    pay = episode_pay(episode, (episode.started_on, episode.ended_on), terms)
    assert pay is not None
    return pay


def test_the_bundle_rule_of_the_operai() -> None:
    """80% on the contractual wage, paid by the cassa or the employer."""
    rules = _operai()
    assert rules.carenza_integration_rate == Decimal("0.80")
    assert rules.full_pay_integration_rate == Decimal("0.80")
    assert rules.reference_wage_base is True
    assert rules.extra_legem_fund is True
    assert rules.inps_regime == "agricoltura"


def test_a_permanent_operaio_takes_80_percent_less_the_advanced_share() -> None:
    """192.00 on the waiting days, 128.00 - 100.00 = 28.00 after them.

    A first episode: the history of the terms is empty.
    """
    pay = _pay(_episode(5), _terms())
    assert (pay.inps, pay.carenza, pay.integration) == (
        Decimal("100.00"),
        Decimal("192.00"),
        Decimal("28.00"),
    )


def test_a_fixed_term_operaio_takes_80_percent_less_the_direct_share() -> None:
    """INPS pays 80.00 directly: the employer 192.00 and 128.00 - 80.00."""
    pay = _pay(_episode(5), _terms(fixed_term=True))
    assert (pay.inps, pay.carenza, pay.integration) == (
        Decimal(0),
        Decimal("192.00"),
        Decimal("48.00"),
    )


def test_a_sunday_is_not_a_day_inps_pays() -> None:
    """Monday to Sunday, OTD: Thursday-Saturday 3 x (64 - 40) = 72.00."""
    pay = _pay(_episode(7), _terms(fixed_term=True))
    assert (pay.carenza, pay.integration) == (Decimal("192.00"), Decimal("72.00"))


def test_an_unrecognised_illness_pays_the_employer_part_alone() -> None:
    """No INPS: waiting days 192.00, then (0.80 - 0.50) x 80 x 2 = 48.00."""
    pay = _pay(_episode(5, recognized=False), _terms())
    assert (pay.inps, pay.carenza, pay.integration) == (
        Decimal(0),
        Decimal("192.00"),
        Decimal("48.00"),
    )


def test_an_unknown_recognition_is_integrated() -> None:
    """The clause sets no recognition condition: 192.00 and 28.00."""
    pay = _pay(_episode(5, recognized=None), _terms())
    assert (pay.carenza, pay.integration) == (Decimal("192.00"), Decimal("28.00"))


def test_without_the_wage_no_integration_and_an_issue() -> None:
    """No wage of 2026: nothing on top of INPS, and the fact is named."""
    episode = _episode(5, wages=None)
    terms = _terms()
    pay = _pay(episode, terms)
    assert (pay.carenza, pay.integration) == (Decimal(0), Decimal(0))
    issues = reference_issues(episode, pay, terms)
    assert [(i.code, i.fact) for i in issues] == [
        ("sickness_reference_wage_unknown", "contractual_daily_wage_by_year")
    ]
    assert reference_issues(_episode(5), _pay(_episode(5), terms), terms) == ()


def test_a_year_without_the_wage_leaves_its_segment_unpaid() -> None:
    """Thursday 24 December: waiting days 3 x 64; the days past new year unpaid."""
    episode = _episode(12, first=date(2026, 12, 24))
    terms = _terms(fixed_term=True)
    pay = _pay(episode, terms)
    assert pay.carenza == Decimal("192.00")
    assert pay.integration == Decimal(0)
    codes = [i.code for i in reference_issues(episode, pay, terms)]
    assert codes == ["sickness_reference_wage_unknown"]


@pytest.mark.parametrize(
    ("new_year_wage", "use_calendar", "expected"),
    [
        (Decimal(90), False, Decimal(500)),  # 4 x 80 + 2 x 90
        (Decimal(90), True, Decimal(410)),  # 4 x 80 + 1 x 90 (New Year's Day excluded)
        (None, False, None),
    ],
)
def test_the_wage_of_each_year_counts_its_own_days(
    new_year_wage: Decimal | None, use_calendar: bool, expected: Decimal | None
) -> None:
    """Count payable days from Monday 28 December to Saturday 2 January.

    Without a holiday calendar 4 x 80 + 2 x 90 = 500.
    """
    segment = SickDaySegment(
        date(2026, 12, 28),
        date(2027, 1, 2),
        4,
        SickDayKind.INDEMNIFIED,
        Decimal("0.5"),
        Decimal("0.8"),
    )
    wages = {2026: Decimal(80)}
    if new_year_wage is not None:
        wages[2027] = new_year_wage
    holidays = load_national_holidays() if use_calendar else None
    terms = replace(_terms(), holidays=holidays)
    assert reference_wage_days(segment, wages, terms) == expected


def test_an_impiegato_counts_every_day() -> None:
    """An impiegato is paid every day but a holiday on a Sunday: 7 x 80."""
    segment = SickDaySegment(
        _MONDAY,
        _MONDAY + timedelta(days=6),
        4,
        SickDayKind.INDEMNIFIED,
        Decimal("0.5"),
        Decimal("0.8"),
    )
    terms = replace(_terms(), category=WorkerCategory.IMPIEGATO)
    assert reference_wage_days(segment, _WAGE, terms) == Decimal(560)


@pytest.mark.parametrize(
    "kind", [SickDayKind.BEYOND_COMPORTO, SickDayKind.FIXED_TERM_LIMIT]
)
def test_a_day_the_ccnl_does_not_pay_keeps_its_pay(kind: SickDayKind) -> None:
    """Past the comporto or the fixed-term days: the pay is unchanged."""
    segment = SickDaySegment(
        _MONDAY, _MONDAY, 200, kind, Decimal("0.5"), Decimal("0.5")
    )
    paid = (Decimal(1), Decimal(2), Decimal(3))
    assert with_reference_wage(
        paid, segment, _episode(1), _terms(), excluded=False
    ) == (paid)


def test_an_excluded_worker_or_a_plain_rule_keeps_its_pay() -> None:
    """Excluded worker, or a rule on the pay quota: the pay is unchanged."""
    segment = SickDaySegment(
        _MONDAY, _MONDAY, 4, SickDayKind.INDEMNIFIED, Decimal("0.5"), Decimal("0.8")
    )
    paid = (Decimal(1), Decimal(2), Decimal(3))
    episode = _episode(1)
    assert with_reference_wage(paid, segment, episode, _terms(), excluded=True) == paid
    plain = _operai().model_copy(update={"reference_wage_base": False})
    assert (
        with_reference_wage(paid, segment, episode, _terms(ccnl=plain), excluded=False)
        == paid
    )
    assert with_reference_wage(
        paid, segment, episode, SicknessTerms(), excluded=False
    ) == (paid)


def test_the_integration_is_never_negative() -> None:
    """An INPS share above 80% of the wage leaves no integration."""
    segment = SickDaySegment(
        _MONDAY, _MONDAY, 4, SickDayKind.INDEMNIFIED, Decimal("0.5"), Decimal("0.8")
    )
    paid = (Decimal(100), Decimal(5), Decimal(3))
    assert with_reference_wage(
        paid, segment, _episode(1), _terms(), excluded=False
    ) == (Decimal(100), Decimal(0), Decimal(3))
