"""Monthly allowances of the civil police, from the decrees of each triennium.

Agente with less than 17 years of service: no functional seniority allowance.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")
_HIRED = date(2020, 1, 1)


def _run(
    run: PayrollRun,
    level: str = "AGENTE",
    *roles: str,
    since: date = _HIRED,
    events: tuple[WorkEvent, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 23),
            employment=Employment(
                ccnl_id="forze-polizia-ordinamento-civile",
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(since),
                seniority=SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(roles),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
        )
    )


def _role_pay(role: str, level: str, years: int) -> Decimal:
    since = date(2026 - years, 1, 1)
    month = PayrollRun.regular(2026, 9)
    return (
        _run(month, level, role, since=since).period_gross
        - _run(month, level, since=since).period_gross
    )


@pytest.mark.parametrize(
    ("year", "level", "since", "gross"),
    [
        pytest.param(2026, "AGENTE", _HIRED, "2419.05", id="agente-2026"),
        pytest.param(2027, "AGENTE", _HIRED, "2468.60", id="agente-2027"),
        pytest.param(2026, "AGENTE", date(2006, 1, 1), "2540.58", id="agente-20-years"),
    ],
)
def test_the_pensionable_allowance_is_paid_every_month(
    year: int, level: str, since: date, gross: str
) -> None:
    """D.P.R. 226/2026 art. 4 pp. 30-31: 617.52 from 2026 and 648.56 from 2027.

    1,801.53 + 617.52 = 2,419.05; 1,820.04 + 648.56 = 2,468.60; with the
    functional seniority allowance of 17 years 2,419.05 + 121.53 = 2,540.58.
    """
    result = _run(PayrollRun.regular(year, 9), level, since=since)
    assert result.period_gross == Decimal(gross)


def test_the_thirteenth_month_holds_the_pensionable_allowance() -> None:
    """L. 34/1984 art. 3: "va corrisposta anche sulla tredicesima mensilità".

    D.P.R. 226/2026 art. 3 c. 1 p. 30: the new stipends have effect on the
    thirteenth.  A whole year of service: 1,801.53 + 617.52 = 2,419.05.
    """
    result = _run(PayrollRun.thirteenth(2026, 12))
    assert result.period_gross == Decimal("2419.05")


def test_the_allowance_is_out_of_the_end_of_service_base() -> None:
    """D.P.R. 226/2026 art. 3 gives the effect on the buonuscita to stipends.

    Declared reading: the base is the stipend alone, 1,801.53 / 13.5 = 133.45.
    """
    result = _run(PayrollRun.regular(2026, 9))
    (accrual,) = (i for i in result.pay_items if i.item_id.startswith("tfr_"))
    assert accrual.amount == Decimal("133.45")


@pytest.mark.parametrize(
    ("role", "level", "amount"),
    [
        ("bomb_disposal", "AGENTE", "100.00"),
        ("uopi_operator", "AGENTE", "50.00"),
        ("dog_handler", "AGENTE", "50.00"),
        ("police_negotiator", "AGENTE", "50.00"),
        ("prison_negotiator", "AGENTE", "50.00"),
        ("prison_unit_commander", "ISPETTORE", "100.00"),
        ("commissariat_head", "COMMISSARIO", "100.00"),
        ("bilingual_a", "COMMISSARIO", "227.91"),
        ("bilingual_b", "ISPETTORE", "189.94"),
        ("bilingual_c", "AGENTE", "151.97"),
        ("bilingual_d", "AGENTE", "136.85"),
        ("nocs_operator", "AGENTE", "114.00"),
        ("nocs_operator", "ISPETTORE", "171.72"),
        ("nocs_operator", "COMM_CAPO", "316.46"),
        ("flight_duty", "AGENTE", "220.00"),
        ("flight_duty", "SOVRINTENDENTE", "215.00"),
    ],
)
def test_the_allowance_of_a_duty_is_added_to_the_month(
    role: str, level: str, amount: str
) -> None:
    """Monthly amounts of the decrees, out of the thirteenth month.

    D.P.R. 57/2022 art. 20 p. 42; D.P.R. 53/2025 artt. 11-15 pp. 49-50; D.P.R.
    51/2009 art. 12 c. 3 p. 17 and table 2 p. 38.

    NOCS, D.P.R. 57/2022 art. 13 p. 40: half the table, as the pensionable
    allowance is the larger of the two (L. 505/1978 art. 1): 228.00 / 2 =
    114.00; 343.44 / 2 = 171.72; 632.91 / 2 = 316.46.
    """
    month, extra = PayrollRun.regular(2026, 9), PayrollRun.thirteenth(2026, 12)
    with_role, without = _run(month, level, role), _run(month, level)
    assert with_role.period_gross - without.period_gross == Decimal(amount)
    assert _run(extra, level, role).period_gross == _run(extra, level).period_gross


@pytest.mark.parametrize(
    ("level", "years", "amount"),
    [
        ("ASSISTENTE_CAPO", 20, "130.00"),
        ("ASSISTENTE_CAPO_5A", 26, "105.00"),
        ("SOV_CAPO", 30, "100.00"),
        ("ISP_SUP_8A", 30, "75.00"),
    ],
)
def test_the_flight_supplement_follows_rank_and_service(
    level: str, years: int, amount: str
) -> None:
    """D.P.R. 51/2009 table 2 p. 38: +17, +25 and the two steps of a rank."""
    assert _role_pay("flight_duty", level, years) == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "years", "amount"),
    [
        ("ASSISTENTE_CAPO", 20, "225.69"),
        ("ASSISTENTE_CAPO_5A", 26, "245.32"),
        ("SOV_CAPO", 30, "291.23"),
        ("ISP_SUP_8A", 30, "326.27"),
    ],
)
def test_the_nocs_allowance_grows_with_the_service(
    level: str, years: int, amount: str
) -> None:
    """D.P.R. 57/2022 art. 13 p. 40, halved.

    Assistente capo +17 451.38 and +25 490.64, sovrintendente capo +29 582.45
    (291.225), ispettore superiore +29 652.54.
    """
    assert _role_pay("nocs_operator", level, years) == Decimal(amount)


def test_the_fine_is_capped_at_five_thirtieths() -> None:
    """D.P.R. 737/1981 art. 4: stipend and fixed allowances, 2,419.05 x 5/30."""
    fine = DisciplinaryFineEvent(date(2026, 9, 10), Decimal(600))
    result = _run(PayrollRun.regular(2026, 9), events=(fine,))
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")
    assert decision.amount == Decimal("403.18")
