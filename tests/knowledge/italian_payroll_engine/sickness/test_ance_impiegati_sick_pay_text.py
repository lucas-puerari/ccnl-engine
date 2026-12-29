"""Edilizia ANCE impiegati: what the sick pay is made of and when it is lost.

Coordinated text of 2025 (PDF 22363708bbe4):

- art. 66 (p. 51), and art. 67 (p. 52) for an injury: the pay is "da calcolarsi
  sugli elementi di cui ai numeri dall'1 al 10 dell'art. 44"; the mensa (11),
  the cash indemnity (12), the caissons and tunnels (13) and the trasporto (15)
  are out of it;
- art. 98 (p. 92): who is out at a medical check without a reason loses the pay
  "per l'intero per i primi 10 giorni e nella misura della metà per l'ulteriore
  periodo, esclusi quelli di ricovero ospedaliero o già accertati da precedente
  visita di controllo".

May 2026 has 21 working days; a day is 8 hours of 173: 117.974 of 2,551.19 at
level 6.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import SicknessEpisode, WorkEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

_HIRED = date(2025, 3, 1)
_ILLNESS = SicknessEpisode("may", date(2026, 5, 4), date(2026, 5, 29))
_CAISSON = "cassone_fino_10_metri"


def _paid(
    *events: WorkEvent,
    ccnl_id: str = "edilizia-ance-impiegati",
    level: str = "6",
    role: str | None = None,
    province: str | None = None,
) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 5),
            payment_date=date(2026, 5, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset() if role is None else frozenset({role}),
                full_time_week_days=5,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events, work_province=province, presence_days=20),
            opening_state=fresh_tax_year(2026),
        )
    )
    return result.period_gross - result.unpaid_absence_deduction


@pytest.mark.census("edilizia-ance-impiegati")
def test_a_month_of_sickness_leaves_out_the_provincial_mensa_and_trasporto() -> None:
    """Milano, level 5: 168 hours of 173 of 160.78 + 90.56 are 244.07 less."""
    whole = SicknessEpisode("may", date(2026, 5, 1), date(2026, 5, 31))

    assert _paid(level="5", province="IT-MI") == Decimal("2813.82")
    assert _paid(whole, level="5", province="IT-MI") == Decimal("2569.75")


@pytest.mark.census("edilizia-ance-impiegati")
@pytest.mark.parametrize(
    ("event", "paid"),
    [
        pytest.param(None, "3923.25", id="no-absence"),
        pytest.param(_ILLNESS, "2654.29", id="sickness"),
        pytest.param(
            WorkInjuryEvent(date(2026, 5, 4), date(2026, 5, 7)), "3732.91", id="injury"
        ),
    ],
)
def test_the_indemnity_of_a_caisson_is_out(event: WorkEvent | None, paid: str) -> None:
    """1,372.06 a month: 160 hours of 173 less, 24 for the days of an injury."""
    events = () if event is None else (event,)

    assert _paid(*events, role=_CAISSON) == Decimal(paid)


@pytest.mark.census("edilizia-ance-impiegati")
@pytest.mark.parametrize(
    ("changes", "paid"),
    [
        pytest.param({}, "2551.19", id="found"),
        pytest.param({"missed_check_on": date(2026, 5, 6)}, "899.56", id="missed"),
        pytest.param(
            {
                "missed_check_on": date(2026, 5, 20),
                "checked_until": date(2026, 5, 8),
            },
            "1489.43",
            id="found-before",
        ),
        pytest.param(
            {
                "missed_check_on": date(2026, 5, 20),
                "hospital_stays": ((date(2026, 5, 4), date(2026, 5, 15)),),
            },
            "1961.33",
            id="hospital",
        ),
    ],
)
def test_a_missed_check_takes_the_pay_away(
    changes: dict[str, object], paid: str
) -> None:
    """Twenty working days, 2,359.48: 8 to the 13th lost and half of 12.

    Found on the 8th, five of the eight are kept; in hospital to the 15th, ten
    are kept and the other ten paid at half.
    """
    episode = replace(_ILLNESS, **changes)  # type: ignore[arg-type]

    assert _paid(episode) == Decimal(paid)


def test_a_ccnl_without_the_clause_refuses_a_missed_check() -> None:
    """The loss is not applied in silence, nor forgotten."""
    episode = replace(_ILLNESS, missed_check_on=date(2026, 5, 6))

    with pytest.raises(MissingRuleError, match="missed medical check"):
        _paid(episode, ccnl_id="commercio-confcommercio", level="4")


def test_the_part_before_the_check_does_not_know_it() -> None:
    """A run closed before the missed check is not reopened by it."""
    episode = replace(
        _ILLNESS, missed_check_on=date(2026, 5, 20), checked_until=date(2026, 5, 8)
    )
    before, after = (
        episode.through(date(2026, 5, 19)),
        episode.through(date(2026, 5, 20)),
    )

    assert (before.missed_check_on, before.checked_until) == (None, None)
    assert (after.missed_check_on, after.checked_until) == (
        date(2026, 5, 20),
        date(2026, 5, 8),
    )


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"missed_check_on": date(2026, 6, 1)}, "a day of the episode"),
        ({"checked_until": date(2026, 5, 8)}, "a later missed_check_on"),
        (
            {"missed_check_on": date(2026, 5, 8), "checked_until": date(2026, 5, 8)},
            "a later missed_check_on",
        ),
    ],
    ids=["outside", "alone", "same-day"],
)
def test_the_days_of_the_checks_are_validated(
    changes: dict[str, object], message: str
) -> None:
    """The days are of the episode, the check that found the worker first."""
    with pytest.raises(InvalidInputError, match=message):
        replace(_ILLNESS, **changes)  # type: ignore[arg-type]
