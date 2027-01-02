"""AFAM 2019-2021 Arts. 149, 161, 167, 173, pp. 177, 191-192, 196, 202.

AFAM 2005 Art. 67 p. 54: one twelfth for each month or fraction over 15 days;
Art. 15 p. 15: full salary until clinical recovery after a work injury.
2025-2027 Table D2 p. 30: Operatori 2026 EUR 18,285.99/12 = 1,523.83;
2027 EUR 18,620.19/12 = 1,551.68. Table D3 p. 31: first teacher
band EUR 231.28 in 2026, EUR 239.88 in 2027, twelve payments.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    TerminationCause,
)
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.termination.builders import decision

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("afam-aran")


def _pay(
    *events: WorkInjuryEvent,
    level: str = "OPERATORE",
    employment_period: EmploymentPeriod | None = None,
    run: PayrollRun | None = None,
    month: int = 3,
    roles: frozenset[str] = frozenset(),
    individual_elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="afam-aran",
        level_code=level,
        employment_period=employment_period or EmploymentPeriod(date(2026, 1, 1)),
        run=run,
        month=12 if run else month,
        roles=roles,
        individual_elements=individual_elements,
    )


@pytest.mark.parametrize("level", ["OPERATORE", "ASSISTENTE"])
def test_local_responsibility(level: str) -> None:
    """Arts. 149(3)(b8), 161(2): local EUR 120/month for assigned staff.

    The school supplies both the assignment and the locally agreed amount;
    it is not a national fixed allowance nor a thirteenth-month entitlement.
    """
    result = _pay(
        level=level,
        roles=frozenset({"responsibility_assignment"}),
        individual_elements=(
            IndividualElement(
                code="specific_responsibility",
                monthly=Decimal("120.00"),
                extra_months=False,
                tfr_relevant=False,
            ),
        ),
    )
    assert amounts(result, "allowance_specific_responsibility") == [Decimal("120.00")]


def test_teacher_allowance() -> None:
    """Art. 173(1)(a), p. 202: RPD, 2025-2027 D3 p. 31: EUR 231.28."""
    result = commercio_run(
        ccnl_id="afam-aran",
        level_code="DOCENTE_PRIMA_FASCIA",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert amounts(result, "allowance_RPD_0") == [Decimal("231.28")]


@pytest.mark.parametrize(
    ("hire_day", "expected"),
    [(15, "507.94"), (16, "380.96")],
)
def test_monthly_proration(hire_day: int, expected: str) -> None:
    """Art. 67(4), p. 54: 16 September days earn 4/12, 15 earn 3/12.

    EUR 1,523.83 x 4/12 = 507.94; x 3/12 = 380.96.
    """
    result = _pay(
        employment_period=EmploymentPeriod(date(2026, 9, hire_day)),
        run=PayrollRun.thirteenth(2026, 12),
    )
    assert result.period_gross == Decimal(expected)


def test_probation_exit() -> None:
    """Art. 167(8), p. 196: accrued 13th at exit, EUR 1,523.83 x 3/12 = 380.96.

    A 16-day January and February/March earn three twelfths on exit 31 March.
    """
    result = _pay(
        employment_period=EmploymentPeriod(date(2026, 1, 16), date(2026, 3, 31)),
        month=3,
    )
    assert amounts(result, "extra_month") == [Decimal("380.96")]


def test_teacher_probation_exit_keeps_salary_and_thirteenth_without_notice() -> None:
    """AFAM 2010 Art. 10(4),(6), p. 7: final salary and three accrued twelfths."""
    end = date(2026, 3, 31)
    result = commercio_run(
        NoticeIndemnityEvent(end, withheld_from_worker=True),
        ccnl_id="afam-aran",
        level_code="DOCENTE_PRIMA_FASCIA",
        employment_period=EmploymentPeriod(
            date(2025, 9, 1),
            end,
            ended_by=TerminationCause.RESIGNATION,
            just_cause=False,
            probation_until=date(2026, 8, 31),
        ),
    )
    assert decision(result, "notice_not_owed_in_probation").amount == Decimal(0)
    assert amounts(result, "extra_month") == [Decimal("630.85")]
    assert gross_before_public_tfr(result) == Decimal("3385.54")


def test_injury() -> None:
    """Art. 15(1), p. 15: salary of EUR 1,523.83 remains until recovery.

    The injury lasts 11-27 March: the injury day stays on ordinary salary;
    16 later days remove (1,523.83 + 115.90) x 16/30 = 874.52;
    restore base salary only: 1,523.83 x 3/30 = 152.38 and x 13/30 =
    660.33. Art. 11(8)(a) excludes accessory CIA for long absences.
    """
    result = _pay(WorkInjuryEvent(date(2026, 3, 11), date(2026, 3, 27)))
    assert amounts(result, "2026-03-regular_evt0_abs") == [Decimal("874.52")]
    assert amounts(result, "2026-03-regular_evt0_crnz") == [Decimal("152.38")]
    assert amounts(result, "2026-03-regular_evt0_intg") == [Decimal("660.33")]
    assert not amounts(result, "inail")


@pytest.mark.parametrize(
    ("level", "deduction", "waiting", "restored"),
    [
        ("DOCENTE_PRIMA_FASCIA", "1469.17", "252.34", "1093.48"),
        ("RICERCATORE", "1156.19", "202.01", "875.39"),
    ],
)
def test_academic_injury_excludes_professional_allowance(
    level: str, deduction: str, waiting: str, restored: str
) -> None:
    """2005 arts. 15(1), p. 15, and 11(8)(a), p. 11: keep base only.

    On days after the injury, deduct 16/30 of €2,523.41 + €231.28
    (teacher) or €2,020.14 + €147.72 (researcher); restore just the
    base salary at 3/30 for waiting and 13/30 for the remaining days.
    """
    result = _pay(WorkInjuryEvent(date(2026, 3, 11), date(2026, 3, 27)), level=level)
    assert amounts(result, "2026-03-regular_evt0_abs") == [Decimal(deduction)]
    assert amounts(result, "2026-03-regular_evt0_crnz") == [Decimal(waiting)]
    assert amounts(result, "2026-03-regular_evt0_intg") == [Decimal(restored)]
