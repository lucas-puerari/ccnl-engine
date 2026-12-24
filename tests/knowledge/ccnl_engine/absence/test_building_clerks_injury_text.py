"""Injury and sickness of the clerks of three building CCNLs, on their texts.

Artisans (text of 20 May 2025, PDF 0c6e4b8d8ade): injury art. 67, sickness
art. 66, medical check art. 87.  Confapi Aniem (text of 15 April 2025, PDF
25828567c377): arts. 67, 66 and 99.  Cooperatives (text of 2000, PDF
99e9fedbcad5): arts. 100, 99 and 24.  The three say the same:

- an injury gives the clerk "dello stesso trattamento previsto in caso di
  malattia", the whole pay for six months, less what INAIL pays ("la
  differenza"), then half (75% for three months above six years);
- "all'impiegato in prova colpito da malattia non compete il trattamento";
- who is out at a medical check without a reason loses the pay whole for ten
  days and by half after them.

Level 5 without scatti is 2,179.29, 2,166.62 and 2,271.20 a month; an hour is a
hundred and seventy-third.  INAIL pays 60%, and 75% from the 91st day.
Its daily base is monthly pay / 173 x 40 / 6 x 14 / 12 for the 13th and 14th.
The employer pays the target less the whole INAIL indemnity, not below zero.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from ccnl_engine.errors import MissingRuleError
from ccnl_engine.events import SicknessEpisode, WorkInjuryEvent
from ccnl_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.ccnl_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult
    from ccnl_engine.events import WorkEvent

_CNA = "edilizia-artigianato-cna"
_CONFAPI = "edilizia-pmi-confapi-aniem"
_COOP = "edilizia-cooperative-ancpl"
_HIRED = date(2025, 5, 1)
_CLERK = WorkerCategory.IMPIEGATO
_WEEK = WorkInjuryEvent(date(2026, 5, 4), date(2026, 5, 8))
_ILLNESS = SicknessEpisode("may", date(2026, 5, 4), date(2026, 5, 29))

pytestmark = pytest.mark.census(
    "edilizia-artigianato-cna",
    "edilizia-pmi-confapi-aniem",
    "edilizia-cooperative-ancpl",
)


def _payslip(
    ccnl_id: str,
    event: WorkEvent,
    *,
    level: str = "5",
    category: WorkerCategory = _CLERK,
    hired: date = _HIRED,
    probation: date | None = None,
    month: int = 5,
) -> PeriodResult:
    operaio = category is WorkerCategory.OPERAIO
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, None, probation_until=probation
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                full_time_week_days=5,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(event,),
                ordinary_hours_worked=(
                    ContributableHours(Decimal(8)) if operaio else None
                ),
            ),
            opening_state=fresh_tax_year(2026),
        )
    )


def _injury(result: PeriodResult) -> tuple[str, str, str]:
    (paid,) = [d.inputs for d in result.decisions if d.capability == "workplace_injury"]
    return str(paid["carenza"]), str(paid["indemnity"]), str(paid["integration"])


def _gross(result: PeriodResult) -> Decimal:
    return result.period_gross - result.unpaid_absence_deduction


@pytest.mark.parametrize(
    ("ccnl_id", "paid"),
    [
        pytest.param(_CNA, ("302.32", "58.79", "41.99"), id="cna"),
        pytest.param(_CONFAPI, ("300.57", "58.44", "41.76"), id="confapi"),
        pytest.param(_COOP, ("315.08", "61.27", "43.76"), id="coop"),
    ],
)
def test_the_injury_is_paid_whole(ccnl_id: str, paid: tuple[str, str, str]) -> None:
    """Hurt on a Monday: three waiting days whole, 40% of the Friday on top.

    Artisans: 2,179.29 / 173 an hour, the waiting days pay 302.32 and
    8 hours give 100.78. INAIL pays 58.79 on Friday; the top-up is 41.99.
    """
    assert _injury(_payslip(ccnl_id, _WEEK)) == paid


def test_a_quadro_is_paid_like_a_clerk() -> None:
    """The quadri take the rules of the impiegati."""
    quadro = _payslip(_CNA, _WEEK, level="6", category=WorkerCategory.QUADRO)

    assert _injury(quadro) == _injury(_payslip(_CNA, _WEEK, level="6"))


@pytest.mark.parametrize(
    ("ccnl_id", "within", "past"),
    [
        pytest.param(_CNA, "0.00", "0.00", id="cna"),
        pytest.param(_CONFAPI, "0.00", "0.00", id="confapi"),
        pytest.param(_COOP, "0.00", "0.00", id="coop"),
    ],
)
def test_past_six_months_the_rate_goes_down(
    ccnl_id: str, within: str, past: str
) -> None:
    """April of an injury of 31 December, then May of one of 15 October.

    In the fourth month even the whole pay is below INAIL (artisans:
    2,179.29 - 2,204.48); from the 15th of April, in the seventh, half
    of the target is below INAIL too, and the firm owes nothing.
    """
    fourth = WorkInjuryEvent(date(2025, 12, 31), date(2026, 4, 30))
    seventh = WorkInjuryEvent(date(2025, 10, 15), date(2026, 5, 31))

    assert _injury(_payslip(ccnl_id, fourth, month=4))[2] == within
    assert _injury(_payslip(ccnl_id, seventh))[2] == past


@pytest.mark.parametrize("ccnl_id", [_CNA, _CONFAPI, _COOP])
def test_an_injury_in_the_probation_keeps_the_pay_of_the_law(ccnl_id: str) -> None:
    """60% of the waiting days (D.P.R. 1124/1965 art. 73) and no top-up."""
    whole = Decimal(_injury(_payslip(ccnl_id, _WEEK))[0])
    result = _payslip(
        ccnl_id, _WEEK, hired=date(2026, 4, 1), probation=date(2026, 6, 30)
    )
    carenza, _, integration = _injury(result)

    assert abs(Decimal(carenza) - whole * Decimal("0.6")) <= Decimal("0.01")
    assert Decimal(integration) == 0


@pytest.mark.parametrize(
    ("ccnl_id", "month", "left"),
    [
        pytest.param(_CNA, "2179.29", "163.76", id="cna"),
        pytest.param(_CONFAPI, "2166.62", "162.81", id="confapi"),
        pytest.param(_COOP, "2271.20", "170.68", id="coop"),
    ],
)
def test_a_sickness_in_the_probation_is_not_paid(
    ccnl_id: str, month: str, left: str
) -> None:
    """Twenty days of 8 hours are 160 of 173: 13 hours of the month are left."""
    ill = _payslip(
        ccnl_id, _ILLNESS, hired=date(2026, 4, 1), probation=date(2026, 6, 30)
    )

    assert _gross(_payslip(ccnl_id, _ILLNESS)) == Decimal(month)
    assert _gross(ill) == Decimal(left)


@pytest.mark.parametrize(
    ("ccnl_id", "left"),
    [
        pytest.param(_CNA, "768.42", id="cna"),
        pytest.param(_CONFAPI, "763.96", id="confapi"),
        pytest.param(_COOP, "800.84", id="coop"),
    ],
)
def test_a_missed_check_takes_the_pay_away(ccnl_id: str, left: str) -> None:
    """Eight working days to the 13th lost, half of the other twelve.

    Artisans: 2,179.29 less 14 days of 100.777.
    """
    missed = SicknessEpisode(
        "may",
        date(2026, 5, 4),
        date(2026, 5, 29),
        missed_check_on=date(2026, 5, 6),
    )

    assert _gross(_payslip(ccnl_id, missed)) == Decimal(left)


@pytest.mark.parametrize("ccnl_id", [_CNA, _CONFAPI, _COOP])
def test_a_missed_check_of_an_operaio_is_refused(ccnl_id: str) -> None:
    """The loss is not computed on the hourly coefficients: not in silence."""
    missed = SicknessEpisode(
        "may",
        date(2026, 5, 4),
        date(2026, 5, 29),
        missed_check_on=date(2026, 5, 6),
    )

    with pytest.raises(MissingRuleError, match="missed medical check"):
        _payslip(ccnl_id, missed, level="2", category=WorkerCategory.OPERAIO)
