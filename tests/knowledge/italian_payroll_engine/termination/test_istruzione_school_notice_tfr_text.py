"""School Arts. 23 (2007), 82-83 (2007), 56 (2024), 5 (2027).

Art. 23 p. 33: through five years two months, through ten three,
thereafter four. Art. 4 of 2027 p. 4 changes the salary, not the term.
Tables A4-A5 p. 17 of 2027: CIA 88.80 in 2026, 94.60 in 2027
for a school collaborator; DSGA fixed 3031.90 / 12 in 2026;
Art. 82 c. 3 and Art. 56 c. 2 put them in TFR, not TFS.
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
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"


def _period(
    year: int, level: str, *, roles: frozenset[str] = frozenset()
) -> PeriodResult:
    hired = date(2023, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 2),
            payment_date=date(year, 2, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                roles=roles,
                category=(
                    WorkerCategory.QUADRO
                    if level == "FUNZIONARIO_ED_ESPERTO"
                    else WorkerCategory.IMPIEGATO
                    if level == "DOCENTE_SECONDARIA"
                    else WorkerCategory.OPERAIO
                ),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(),
        )
    )


def _amount(result: PeriodResult, prefix: str) -> Decimal:
    (item,) = [i for i in result.pay_items if i.item_id.startswith(prefix)]
    return item.amount


@pytest.mark.parametrize(
    ("hire", "expected"),
    [
        (date(2023, 1, 1), "3459.21"),
        (date(2018, 1, 1), "5188.82"),
        (date(2014, 1, 1), "7483.19"),
    ],
)
def test_school_notice_indefinite(hire: date, expected: str) -> None:
    """Art. 23 p. 33: (1514.59 + 88.80 + 1514.59/12) x 2 or 3.

    at 12 years, (19739.05/12 + 88.80 + 19739.05/144) x 4.
    The thirteenth-ratei is in the notice base, unlike the TFR monthly quota.
    """
    result = terminate(
        Leaver(_ID, "COLLABORATORE_SCOLASTICO", hire, WorkerCategory.OPERAIO),
        date(2026, 3, 31),
        TerminationCause.DISMISSAL,
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal(expected)


def test_2027_salary_changes_notice_base_not_the_term() -> None:
    """Art. 4 p. 4: (1540.49 + 94.60 + 1540.49/12) x 2 = 3526.93."""
    result = terminate(
        Leaver(
            _ID,
            "COLLABORATORE_SCOLASTICO",
            date(2026, 1, 1),
            WorkerCategory.OPERAIO,
        ),
        date(2027, 3, 31),
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal("3526.93")


def test_ata_cia_is_paid_and_enters_tfr_once() -> None:
    """Art. 82 c. 3 p. 73: 88.80 on 12 months; 88.80 / 13.5 = 6.58."""
    result = _period(2026, "COLLABORATORE_SCOLASTICO")
    assert _amount(result, "allowance_CIA_") == Decimal("88.80")
    assert _amount(result, "tfr_") == Decimal("118.77")  # (1514.59 + 88.80)/13.5


def test_dsga_fixed_replaces_cia() -> None:
    """Art. 56 c. 2 p. 73: 3031.90 / 12 = 252.66, in TFR."""
    result = _period(2026, "FUNZIONARIO_ED_ESPERTO", roles=frozenset({"dsga"}))
    assert (_amount(result, "allowance_DSGA_FIXED_") * 12).quantize(
        Decimal("0.01")
    ) == Decimal("3031.90")
    assert not [i for i in result.pay_items if i.item_id.startswith("allowance_CIA_")]
    assert _amount(result, "tfr_") == Decimal("182.53")  # (2211.44 + 3031.90/12)/13.5


def test_2027_increase_is_only_from_its_effective_date() -> None:
    """Art. 5 p. 4: 18485.88 / 12 versus 18175.08 / 12; CIA +5.80."""
    earlier = _period(2026, "COLLABORATORE_SCOLASTICO")
    later = _period(2027, "COLLABORATORE_SCOLASTICO")
    assert _amount(later, "allowance_CIA_") - _amount(
        earlier, "allowance_CIA_"
    ) == Decimal("5.80")
    assert _amount(later, "tfr_") == Decimal("121.12")  # (1540.49 + 94.60)/13.5
    assert _amount(later, "base_salary_") - _amount(earlier, "base_salary_") == Decimal(
        "25.90"
    )


def test_teacher_rpd_is_in_tfr_once() -> None:
    """Art. 83 c. 2 p. 74: 205.10 on twelve months in 2026."""
    result = _period(2026, "DOCENTE_SECONDARIA")
    assert _amount(result, "allowance_RPD_0_") == Decimal("205.10")
    assert _amount(result, "tfr_") == Decimal("171.16")  # (25267.04/12 + 205.10)/13.5
