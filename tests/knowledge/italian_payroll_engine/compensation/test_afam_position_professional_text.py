"""AFAM Art. 159 p. 190, Arts. 176-177 pp. 203-204, E3.2 p. 260.

The 2025-2027 agreement D3-D5 pp. 30-31 sets the 2027 rates.
The 2022-2024 agreement D3-D5 pp. 62-63 sets the 2026 rates.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("afam-aran")


def _pay(
    level: str,
    years: int = 0,
    year: int = 2026,
    roles: frozenset[str] = frozenset(),
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    start = date(year - years, 1, 1)
    if year == 2027:
        worker = Employment(
            ccnl_id="afam-aran",
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(start),
            seniority=SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=roles,
            individual_elements=elements,
        )
        return regular_period(year=year, month=3, employment=worker)
    return commercio_run(
        ccnl_id="afam-aran",
        level_code=level,
        employment_period=EmploymentPeriod(start),
        month=3,
        roles=roles,
        individual_elements=elements,
    )


@pytest.mark.parametrize(
    ("level", "years", "year", "code", "expected"),
    [
        ("ELEVATA_QUALIFICAZIONE", 0, 2026, "RET_POSIZIONE", "430.17"),
        ("ELEVATA_QUALIFICAZIONE", 0, 2027, "RET_POSIZIONE", "447.38"),
        ("RICERCATORE", 0, 2026, "RPR_0", "147.72"),
        ("RICERCATORE", 15, 2026, "RPR_15", "172.28"),
        ("RICERCATORE", 28, 2026, "RPR_28", "213.69"),
        ("RICERCATORE", 0, 2027, "RPR_0", "156.32"),
        ("RICERCATORE", 15, 2027, "RPR_15", "182.78"),
        ("RICERCATORE", 28, 2027, "RPR_28", "226.69"),
        ("DOCENTE_PRIMA_FASCIA", 0, 2026, "RPD_0", "231.28"),
        ("DOCENTE_PRIMA_FASCIA", 15, 2026, "RPD_15", "283.91"),
        ("DOCENTE_PRIMA_FASCIA", 28, 2026, "RPD_28", "351.92"),
        ("DOCENTE_PRIMA_FASCIA", 0, 2027, "RPD_0", "239.88"),
        ("DOCENTE_PRIMA_FASCIA", 15, 2027, "RPD_15", "294.41"),
        ("DOCENTE_PRIMA_FASCIA", 28, 2027, "RPD_28", "364.92"),
        ("ASSISTENTE", 0, 2026, "CIA", "126.98"),
        ("ASSISTENTE", 0, 2027, "CIA", "135.28"),
    ],
)
def test_national_position_and_professional_rates(
    level: str, years: int, year: int, code: str, expected: str
) -> None:
    """D3-D6: each 2027 monthly rate equals the 2026 rate plus its increment.

    Assistants' CIA, D6 PDF p. 66 and 2025-27 D6 PDF p. 34: 126.98 + 8.30 = 135.28.
    D5: 2026 EUR 5,162.03/12 = 430.17; 2027 EUR 5,368.53/12 = 447.38.
    """
    assert amounts(_pay(level, years, year), f"allowance_{code}") == [Decimal(expected)]


@pytest.mark.parametrize(
    ("day", "code", "monthly"),
    [
        (date(2024, 1, 1), "IND_AMMINISTRAZIONE", "232.88"),
        (date(2024, 4, 30), "IND_AMMINISTRAZIONE", "232.88"),
        (date(2024, 5, 1), "RET_POSIZIONE", "422.79"),
    ],
)
def test_2024_director_allowance_at_reclassification(
    day: date, code: str, monthly: str
) -> None:
    """D5 PDF p. 65 n. 1 + E3.6: (€2,721.14 + €73.43) / 12 = €232.88.

    On 1 May art. 159(6) replaces it: (€5,000 + €73.43) / 12 = €422.79.
    Only the contractual rate can be tested: no bundled 2024 fiscal tables.
    """
    level = load_ccnl("afam-aran").level_by_code("ELEVATA_QUALIFICAZIONE")
    assert [
        (a.code, a.monthly.value_at(day))
        for a in level.fixed_allowances
        if a.monthly.applies_on(day)
    ] == [(code, Decimal(monthly))]


def test_former_ep2_and_locally_assigned_position_as_employee_facts() -> None:
    """Art. 176(2): EUR 100 monthly personal difference for 13 instalments.

    Art. 159(6): locally assigned annual position EUR 6,362.03 in 2026;
    EUR 5,162.03 fixed plus EUR 1,200 variable, paid as EUR 100/month.
    """
    base = _pay("ELEVATA_QUALIFICAZIONE")
    assigned = _pay(
        "ELEVATA_QUALIFICAZIONE",
        elements=(
            IndividualElement("former_ep2_difference", Decimal(100)),
            IndividualElement(
                "local_position_variable", Decimal(100), extra_months=False
            ),
        ),
    )
    assert gross_before_public_tfr(assigned) - gross_before_public_tfr(base) == Decimal(
        200
    )
    assert amounts(assigned, "allowance_former_ep2_difference") == [Decimal(100)]
    assert amounts(assigned, "allowance_local_position_variable") == [Decimal(100)]


def test_former_ep2_personal_difference_in_thirteenth() -> None:
    """Art. 176(2) p. 203: EUR 100 is paid in the thirteenth instalment too."""
    # The same 12 months of service: only the personal difference changes.
    ordinary = commercio_run(
        ccnl_id="afam-aran",
        level_code="ELEVATA_QUALIFICAZIONE",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
    )
    assigned = commercio_run(
        ccnl_id="afam-aran",
        level_code="ELEVATA_QUALIFICAZIONE",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        individual_elements=(IndividualElement("former_ep2_difference", Decimal(100)),),
    )
    assert assigned.period_gross - ordinary.period_gross == Decimal(100)


def test_lab_and_accompanist_professional_indemnity() -> None:
    """Art. 177 and E3.2: EUR 214.24 monthly for twelve months, only the named roles."""
    for role, code in (
        ("tecnico_laboratorio", "PROF_LAB"),
        ("accompagnatore", "PROF_ACCOMP"),
    ):
        assert amounts(
            _pay("FUNZIONARIO", roles=frozenset({role})), f"allowance_{code}"
        ) == [Decimal("214.24")]
        assert amounts(_pay("FUNZIONARIO"), f"allowance_{code}") == []


def test_horizontal_part_time_pay_and_paid_leave() -> None:
    """2005 Art. 42(10-11) pp. 30-31: 18/36 hours pays half, 26 leave days.

    D2 2026 annual Assistente EUR 20,382.19 / 12 rounds to 1,698.52;
    half is 849.26. D6 CIA 126.98 / 2 is 63.49.
    """

    def pay(*events: LeaveTakenEvent) -> PeriodResult:
        return commercio_run(
            *events,
            ccnl_id="afam-aran",
            level_code="ASSISTENTE",
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            weekly_hours=WeeklyHours(Decimal(18)),
            full_time_weekly_hours=WeeklyHours(Decimal(36)),
            full_time_week_days=5,
        )

    ordinary = pay()
    taken = pay(LeaveTakenEvent(date(2026, 3, 5), LeaveBucket.FERIE, Decimal(1)))
    assert amounts(ordinary, "base_salary") == [Decimal("849.26")]
    assert amounts(ordinary, "allowance_CIA") == [Decimal("63.49")]
    assert taken.pay_items == ordinary.pay_items
    assert (
        next(b.accrued for b in taken.leave_balances if b.bucket == LeaveBucket.FERIE)
        == Decimal(26) / 12
    )
