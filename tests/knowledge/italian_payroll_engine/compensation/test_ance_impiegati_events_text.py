"""Edilizia ANCE impiegati: probation, higher duties, titles, marriage and death.

Coordinated text of 2025 (PDF 22363708bbe4):

- art. 42 (p. 42): in the probation a dismissal is paid "sino alla metà o alla
  fine del mese in corso", a sickness gives "alcun trattamento economico";
- art. 64 (p. 51): the premio annuo is for the clerk "non in prova";
- art. 59 (p. 48): the days in a higher category pay "la differenza tra il
  trattamento economico goduto e quello minimo contrattuale" of it;
- art. 68 (p. 52): fifteen days for the marriage at the elements 1 to 10;
- art. 73 (p. 55): the notice indemnity to the heirs, art. 60 (p. 49) to who
  leaves for a pay late by more than ten days;
- art. 77 (p. 68): 5% of the minimo to a graduate kept in the second category,
  8% to the holder of a diploma in the third, 10% of the elements of point 3 of
  art. 24 to who leads five operai or more and works with them;
- art. 101 (p. 93): the service as operaio counts for the notice.

A month is level 5 2,209.70 and level 6 2,551.19 without scatti, an hour a
hundred and seventy-third.
"""

from __future__ import annotations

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
    PeriodResult,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
    tfr_quota,
)

pytestmark = pytest.mark.census("edilizia-ance-impiegati")

_ID, _CLERK = "edilizia-ance-impiegati", WorkerCategory.IMPIEGATO
_PROBATION = date(2026, 8, 31)


def _run(
    *events: WorkEvent,
    level: str = "6",
    role: str | None = None,
    hired: date = date(2025, 3, 1),
    probation: date | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    run = run or PayrollRun.regular(2026, 5)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                category=_CLERK,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, None, probation_until=probation
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset() if role is None else frozenset({role}),
                full_time_week_days=5,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026),
        )
    )


def _item(result: PeriodResult, prefix: str) -> Decimal:
    items = result.pay_items
    return sum((i.amount for i in items if i.item_id.startswith(prefix)), Decimal(0))


@pytest.mark.parametrize(
    ("cause", "day", "base", "gross"),
    [
        pytest.param(
            TerminationCause.DISMISSAL, 10, "852.54", "1547.51", id="first-half"
        ),
        pytest.param(
            TerminationCause.DISMISSAL, 20, "1676.02", "3030.87", id="second-half"
        ),
        pytest.param(
            TerminationCause.RESIGNATION, 10, "620.03", "1240.97", id="resignation"
        ),
    ],
)
def test_the_end_in_the_probation(
    cause: TerminationCause, day: int, base: str, gross: str
) -> None:
    """June 2026: 88 hours to the 15th, the month, 64 hours to the 10th.

    The tredicesima is in, 2 or 3 twelfths; the premio annuo is not.
    """
    worker = Leaver(_ID, "5", date(2026, 4, 1), _CLERK)
    result = terminate(worker, date(2026, 6, day), cause, probation_until=_PROBATION)

    assert _item(result, "base_salary") == Decimal(base)
    assert _item(result, "extra_month_fourteenth") == 0
    assert result.period_gross == Decimal(gross)


def test_the_end_after_the_probation_pays_the_premio_annuo() -> None:
    """Over on 31 May: two twelfths of 2,209.70 of each, June has ten days."""
    worker = Leaver(_ID, "5", date(2026, 4, 1), _CLERK)
    result = terminate(worker, date(2026, 6, 10), probation_until=date(2026, 5, 31))

    assert _item(result, "extra_month_thirteenth") == Decimal("368.29")
    assert _item(result, "extra_month_fourteenth") == Decimal("368.29")


@pytest.mark.parametrize(
    ("probation", "paid"),
    [
        pytest.param(_PROBATION, "1371.44", id="in-probation"),
        pytest.param(date(2026, 4, 30), "2551.19", id="after"),
    ],
)
def test_a_sickness_in_the_probation_is_not_paid(probation: date, paid: str) -> None:
    """11 to 22 May, 80 hours: 1,179.75 off, and on again after the probation."""
    illness = SicknessEpisode("may", date(2026, 5, 11), date(2026, 5, 22))
    result = _run(illness, hired=date(2026, 3, 1), probation=probation)

    net = result.period_gross - result.unpaid_absence_deduction
    assert net == Decimal(paid)


def _march(level: str, *segments: MonthSegment) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_ID,
            level_code=level,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            month_segments=segments,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result.period_gross


def test_the_days_of_a_higher_category_are_paid_at_it() -> None:
    """Nine of the 22 days of March in the first category: 341.49 x 9 / 22."""
    paid = _march(
        "5",
        MonthSegment(date(2026, 3, 1), "5"),
        MonthSegment(date(2026, 3, 10), "6"),
        MonthSegment(date(2026, 3, 21), "5"),
    )

    assert (_march("5"), paid) == (Decimal("2209.70"), Decimal("2349.41"))


@pytest.mark.parametrize(
    ("level", "role", "code", "amount", "tfr"),
    [
        pytest.param(
            "5",
            "laureato_tecnico_amministrativo",
            "LAUREATO",
            "83.80",
            "157.65",
            id="graduate",
        ),
        pytest.param(
            "3",
            "diplomato_tecnico_amministrativo",
            "DIPLOMATO",
            "116.20",
            "144.17",
            id="diploma",
        ),
        pytest.param(
            "4", "caposquadra", "CAPOSQUADRA", "208.56", "142.97", id="team-leader"
        ),
    ],
)
def test_the_premium_of_a_title_or_of_a_team(
    level: str, role: str, code: str, amount: str, tfr: str
) -> None:
    """5% of 1,676.02, 8% of 1,452.56, 10% of 1,564.31 + 521.25.

    The first two raise the minimo and are in the TFR; the third is not listed
    by art. 72, and adds only the 0.50%: 2,085.56 / 13.5 less 11.52 = 142.97.
    """
    month = _run(level=level, role=role)
    extra = _run(level=level, role=role, run=PayrollRun.fourteenth(2026, 6))

    assert _item(month, f"allowance_{code}") == Decimal(amount)
    assert _item(extra, f"allowance_{code}") == Decimal(amount)
    assert tfr_quota(month) == Decimal(tfr)


def test_the_days_of_the_marriage_keep_the_month_whole() -> None:
    """The month whole; 4 to 18 May, 88 hours, take 1,297.72 without the right."""
    unpaid = AbsenceEvent(
        date(2026, 5, 4),
        Decimal(88),
        end_date=date(2026, 5, 18),
        suspends_accrual=False,
        no_pay_due=False,
    )

    assert _run().period_gross == Decimal("2551.19")
    assert _run().unpaid_absence_deduction == 0
    assert _run(unpaid).unpaid_absence_deduction == Decimal("1297.72")


@pytest.mark.parametrize(
    ("cause", "just_cause"),
    [
        pytest.param(TerminationCause.DEATH, False, id="death"),
        pytest.param(TerminationCause.RESIGNATION, True, id="late-pay"),
    ],
)
def test_the_notice_to_the_heirs_and_for_a_late_pay(
    cause: TerminationCause, just_cause: bool
) -> None:
    """Three months from 16 June: 2,589.74 x 14 / 12 x (3 + 5 / 30)."""
    worker = Leaver(_ID, "6", date(2019, 1, 1), _CLERK)
    result = terminate(worker, date(2026, 6, 10), cause, just_cause=just_cause)

    assert decision(result, "notice_indemnity_due").amount == Decimal("9567.65")


@pytest.mark.parametrize(
    ("months", "notice"),
    [
        pytest.param(40, (2, 0), id="as-clerk"),
        pytest.param(100, (3, 0), id="with-the-years-as-operaio"),
    ],
)
def test_the_years_as_operaio_are_in_the_notice(
    months: int, notice: tuple[int, int]
) -> None:
    """The seniority stated holds them: eight years, not three, at level 6."""
    assert length(_ID, "6", months, _CLERK) == notice
