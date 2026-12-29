"""School local awards, ATA CIA and overseas site allowance.

Art. 130 p. 108 and Art. 132 p. 110 (2007) charge project and
collaboration awards to the local institution fund; Art. 133 p. 110
refers educator extra work to Art. 30. Art. 104 p. 95 caps the total
of overseas projects at EUR 1,446,079.31, not any worker's award.
Art. 106 p. 96 makes the nonresident site supplement assignment-specific.
Table A5 p. 17 (2027) sets ATA CIA at 94.60 / 104.20 per month;
Art. 82 pp. 74-75 (2007) pays it from service and on 12 months.
"""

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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"
_LEVEL = "DOCENTE_SECONDARIA"


@pytest.mark.parametrize(
    ("clause", "amount"),
    [
        ("educator_collaboration", "65.00"),
        ("educator_compensation", "75.00"),
        ("educator_projects", "85.00"),
        ("overseas_projects", "95.00"),
    ],
)
def test_institution_award_paid_from_caller_fact(clause: str, amount: str) -> None:
    """Arts. 132, 133, 130, 104: local awards are not national rates.

    An institution which awards EUR 65, 75, 85 or 95 supplies precisely
    that amount as the month's award; no national per-person share is added.
    """
    result = march_run(
        _ID,
        _LEVEL,
        WorkerCategory.IMPIEGATO,
        BonusEvent(date(2026, 3, 10), Decimal(amount)),
    )
    assert sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_evt0")),
        Decimal(0),
    ) == Decimal(amount), clause


def test_nonresident_site_allowance_is_an_individual_monthly_fact() -> None:
    """Art. 106 p. 96: an assigned EUR 120/month adds EUR 120, not a national rate."""
    result = march_run(
        _ID,
        _LEVEL,
        WorkerCategory.IMPIEGATO,
        elements=(
            IndividualElement(
                code="overseas_site", monthly=Decimal("120.00"), extra_months=False
            ),
        ),
    )
    assert sum(
        (item.amount for item in result.pay_items if "overseas_site" in item.item_id),
        Decimal(0),
    ) == Decimal("120.00")


@pytest.mark.parametrize(
    ("level", "expected"),
    [
        ("COLLABORATORE_SCOLASTICO", "94.60"),
        ("ASSISTENTE", "104.20"),
        ("FUNZIONARIO_ED_ESPERTO", "116.60"),
    ],
)
def test_2027_ata_cia_from_replacement_table(level: str, expected: str) -> None:
    """2027 A5 p. 17: collaborator 94.60, assistant 104.20, functionary 116.60."""
    hired = date(2026, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 2),
            payment_date=date(2027, 2, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                category=(
                    WorkerCategory.QUADRO
                    if level == "FUNZIONARIO_ED_ESPERTO"
                    else WorkerCategory.IMPIEGATO
                    if level == "ASSISTENTE"
                    else WorkerCategory.OPERAIO
                ),
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("allowance_CIA_")
        ),
        Decimal(0),
    ) == Decimal(expected)


def test_temporary_ata_cia_partial_month() -> None:
    """Art. 82 c. 5 PDF p. 75: a 15-day substitute earns no CIA."""
    hired = date(2026, 3, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id=_ID,
                level_code="COLLABORATORE_SCOLASTICO",
                category=WorkerCategory.OPERAIO,
                roles=frozenset(),
                contract_type=FixedTerm(renewals=0),
                employment_period=EmploymentPeriod(hired, date(2026, 3, 15)),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("allowance_CIA_")
        ),
        Decimal(0),
    ) == Decimal(0)
    (notice,) = (
        i for i in result.issues if i.code == "fixed_term_appointment_allowance"
    )
    assert "CIA" in notice.message
    assert "school_annual_or_june_appointment" in notice.message
