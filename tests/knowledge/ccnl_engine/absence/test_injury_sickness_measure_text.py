"""A work injury paid by the measures of the sickness, three signed texts.

- Multiservizi (2021, PDF 4a87d6d51d2c, pp. 23-24; the renewal of 13 June 2025
  repeats it), art. 51: operai 100% "dal 2° giorno e fino a guarigione clinica";
  impiegati "non in prova" five months whole and seven at half.
- Telecomunicazioni (2026, PDF 526cb1337fc7, pp. 96 and 98), arts. 36 c. 10 and
  37 c. 3: permanent workers "non in prova", 180 days whole and 185 at half, less
  what INAIL pays the worker.
- Energia e petrolio (2025, PDF 129ad0c91a83, pp. 104-106), arts. 45 and 47: 4, 6
  or 8 months whole by seniority, then half; an impiegato hands INAIL's part over.

Injury of Wednesday 4 March 2026, recovered on the 13th: three waiting days, 5 to
7 March, five paid days and six days of INAIL. The long one is of 9 January. INAIL
pays 60% of the monthly pay / monthly hours x weekly hours / 6, 75% from the 91st
day: more than the half of the pay, which adds nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import NamedTuple

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)

_MULTI = "multiservizi-anip"
_COOPERATIVES = "multiservizi-cooperative-confapi"
_TLC = "telecomunicazioni-asstel"
_ENERGIA = "energia-petrolio-confindustria"
_OPERAIO = WorkerCategory.OPERAIO
_IMPIEGATO = WorkerCategory.IMPIEGATO
_HIRED = date(2025, 1, 1)
_IN_PROBATION = date(2026, 2, 1)


class _Paid(NamedTuple):
    """What a run pays for the injury.

    Attributes:
        waiting: The waiting days.
        inail: The INAIL indemnity.
        top_up: The top-up of the company.
        advanced: Whether the company advances the indemnity.
        issues: The codes of the issues on the injury.
    """

    waiting: str
    inail: str
    top_up: str
    advanced: str
    issues: tuple[str, ...]


def _injury(
    ccnl_id: str,
    level: str,
    category: WorkerCategory | None,
    last: date = date(2026, 3, 13),
    *,
    hired: date = _HIRED,
    contract: Permanent | FixedTerm | None = None,
    hours: str | None = None,
) -> _Paid:
    """Run the month the injury ends in.

    Returns:
        The pay of the injury of 4 March, or of 9 January when ``last`` is
        another day.
    """
    week = None if hours is None else WeeklyHours(Decimal(hours))
    injury_on = date(2026, 3, 4) if last == date(2026, 3, 13) else date(2026, 1, 9)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, last.month),
            payment_date=date(2026, last.month, 27),
            facts=PeriodFacts(events=(WorkInjuryEvent(injury_on, last),)),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    None,
                    probation_until=(
                        date(2026, 7, 31) if hired == _IN_PROBATION else None
                    ),
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                weekly_hours=week,
                full_time_weekly_hours=week,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    paid = {key: str(value) for key, value in decision.inputs.items()}
    return _Paid(
        paid["carenza"],
        paid["indemnity"],
        paid["integration"],
        paid["indemnity_advanced"],
        tuple(i.code for i in result.issues if i.capability == "workplace_injury"),
    )


@pytest.mark.census("multiservizi-anip")
def test_multiservizi_operai() -> None:
    """1,303.50 / 22 = 59.25: 2 days 118.50; 5 days 296.25 - 180.83 = 115.42.

    A week of five days: Saturday 7 March is a waiting day with no pay to lose.
    The same in the probation.
    """
    paid = _injury(_MULTI, "2", _OPERAIO)
    assert paid == ("118.50", "180.83", "115.42", "no", ())
    assert _injury(_MULTI, "2", _OPERAIO, hired=_IN_PROBATION) == paid


@pytest.mark.census("multiservizi-anip")
def test_multiservizi_impiegati() -> None:
    """1,442.86 / 22 = 65.585: 131.17; 327.92 - 200.17 = 127.75.

    Five months end on 9 June: 7 days 459.10 less 9 of INAIL 375.31 = 83.79.
    In the probation the law alone: 60% of 131.17.
    """
    paid = _injury(_MULTI, "4", _IMPIEGATO)
    assert paid == ("131.17", "200.17", "127.75", "no", ())
    assert _injury(_MULTI, "4", _IMPIEGATO, date(2026, 6, 30)).top_up == "83.79"
    probation = _injury(_MULTI, "4", _IMPIEGATO, hired=_IN_PROBATION)
    assert probation == ("78.70", "200.17", "0", "no", ())


@pytest.mark.census("multiservizi-cooperative-confapi")
def test_multiservizi_cooperatives_impiegati() -> None:
    """1,489.83 / 22 = 67.72: 135.44; 338.60 - 206.68 = 131.92.

    The same clause in the renewal of 2025, p. 9.  From May 1,530.93 / 22 =
    69.59: 7 days 487.11 less 9 of INAIL 398.22 = 88.90, unrounded.  The operai
    have no limit: 1,378.50 less 30 of INAIL 1,195.23 = 183.27.
    """
    paid = _injury(_COOPERATIVES, "4", _IMPIEGATO)
    assert paid == ("135.44", "206.68", "131.92", "no", ())
    june = date(2026, 6, 30)
    assert _injury(_COOPERATIVES, "4", _IMPIEGATO, june).top_up == "88.90"
    assert _injury(_COOPERATIVES, "2", _OPERAIO, june).top_up == "183.27"
    probation = _injury(_COOPERATIVES, "4", _IMPIEGATO, hired=_IN_PROBATION)
    assert probation == ("81.26", "206.68", "0", "no", ())


@pytest.mark.census("telecomunicazioni-asstel")
def test_telecomunicazioni() -> None:
    """1,988.75 / 26 = 76.49: 3 days 229.47; 5 days 382.45 - 275.89 = 106.56.

    The 180th day is 8 July: 7 days 535.43 less 8 of INAIL 459.82 = 75.61.
    """
    paid = _injury(_TLC, "C1", _OPERAIO)
    assert paid == ("229.47", "275.89", "106.56", "no", ())
    assert _injury(_TLC, "C1", _OPERAIO, date(2026, 7, 28)).top_up == "75.61"


@pytest.mark.census("telecomunicazioni-asstel")
def test_telecomunicazioni_leaves_two_to_the_law() -> None:
    """A fixed-term worker and one in the probation: 60% of 229.47."""
    law = ("137.68", "275.89", "0", "no", ())
    fixed = FixedTerm(renewals=0)
    assert _injury(_TLC, "C1", _OPERAIO, contract=fixed) == law
    assert _injury(_TLC, "C1", _OPERAIO, hired=_IN_PROBATION) == law


@pytest.mark.census("energia-petrolio-confindustria")
def test_energia_petrolio() -> None:
    """2,701.00 / 26 = 103.885: 3 days 311.65; 5 days 519.423 - 349.846 = 169.58.

    The week is of 37 hours 40. The impiegato has INAIL's part on the payslip.
    """
    paid = _injury(_ENERGIA, "4-1", _OPERAIO, hours="37.67")
    assert paid == ("311.65", "349.85", "169.58", "no", ())
    impiegato = _injury(_ENERGIA, "4-1", _IMPIEGATO, hours="37.67")
    assert impiegato == ("311.65", "349.85", "169.58", "yes", ())


@pytest.mark.census("energia-petrolio-confindustria")
def test_energia_petrolio_by_seniority() -> None:
    """Four months end on 9 May: 8 days 831.08 less 9 of INAIL 655.96 = 175.12.

    Over five years six months: the whole May, 2,701.00 less 2,259.42 = 441.58. In the
    probation the law alone: 60% of 311.65.
    """
    may = date(2026, 5, 31)
    four = _injury(_ENERGIA, "4-1", _OPERAIO, may, hours="37.67")
    assert four.top_up == "175.12"
    six = _injury(_ENERGIA, "4-1", _OPERAIO, may, hired=date(2020, 1, 1), hours="37.67")
    assert six.top_up == "441.58"
    probation = _injury(_ENERGIA, "4-1", _OPERAIO, hired=_IN_PROBATION, hours="37.67")
    assert probation == ("186.99", "349.85", "0", "no", ())
