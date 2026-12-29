"""School ATA positions and assigned awards, from the signed agreement.

Art. 52 pp. 71-72 and Table E1.9 p. 259 (2024): selected permanent ATA
receive annual EUR 700, 800, 1,300 or 2,000. Art. 79 c. 4 p. 96
revalues previously held positions to those same rates. Art. 52 c. 5
protects the difference on promotion until absorbed. Art. 54 p. 73
and Art. 30 p. 48 delegate the value of specific ATA assignments to
integrative bargaining, including student assistance. Art. 10 p. 18
(2007) delegates the first-settlement lump sum to integrative bargaining.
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


@pytest.mark.parametrize(
    ("level", "role", "expected"),
    [
        ("COLLABORATORE_SCOLASTICO", "ata_position_collaborator", "58.33"),
        ("OPERATORE", "ata_position_operator", "66.67"),
        ("ASSISTENTE", "ata_position_first", "108.33"),
        ("ASSISTENTE", "ata_position_second", "166.67"),
    ],
)
def test_ata_selected_positions(level: str, role: str, expected: str) -> None:
    """E1.9 p. 259: 700/12, 800/12, 1300/12, 2000/12, rounded to cents.

    Art. 52 selects the role; Art. 79 c. 4 gives existing holders the
    new rate too. An unassigned employee receives no position payment.
    """

    def position(roles: frozenset[str]) -> Decimal:
        hired = date(2020, 9, 1)
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 3),
                payment_date=date(2026, 3, 27),
                employment=Employment(
                    ccnl_id="istruzione-ricerca-aran",
                    level_code=level,
                    category=(
                        WorkerCategory.IMPIEGATO
                        if level == "ASSISTENTE"
                        else WorkerCategory.OPERAIO
                    ),
                    roles=roles,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(hired),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(),
            )
        )
        return sum(
            (item.amount for item in result.pay_items if role.upper() in item.item_id),
            Decimal(0),
        )

    assert position(frozenset({role})).quantize(Decimal("0.01")) == Decimal(expected)
    assert position(frozenset()) == 0


def test_promoted_ata_personal_protection() -> None:
    """Art. 52 c. 5 p. 72: caller's protected EUR 45 adds EUR 45/month.

    The historical difference is individual and is not another position.
    """
    result = march_run(
        "istruzione-ricerca-aran",
        "ASSISTENTE",
        WorkerCategory.IMPIEGATO,
        elements=(
            IndividualElement(
                code="ata_protected_difference",
                monthly=Decimal("45.00"),
                extra_months=False,
            ),
        ),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if "ata_protected_difference" in item.item_id
        ),
        Decimal(0),
    ) == Decimal("45.00")


@pytest.mark.parametrize("amount", ["75.00", "85.00", "95.00"])
def test_integrative_award_from_caller_fact(amount: str) -> None:
    """Arts. 30, 54 pp. 48, 73 and Art. 10 p. 18: assigned EUR 75/85/95.

    Integrative agreements set the individual award, not the national text.
    """
    result = march_run(
        "istruzione-ricerca-aran",
        "COLLABORATORE_SCOLASTICO",
        WorkerCategory.OPERAIO,
        BonusEvent(date(2026, 3, 10), Decimal(amount)),
    )
    assert sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_evt0")),
        Decimal(0),
    ) == Decimal(amount)
