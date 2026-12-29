"""School progression and thirteenth: 2007 Arts. 145, 80 and 2024 Art. 62.

2027 Table A2 p. 15 states assistant annual pay of 20,606.44 for
0-8 years and 22,623.52 for 9-14 years. The 2027 pay table does not
replace the 2007 rules on effective union service or thirteenth accrual.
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
from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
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
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _pay(
    run: PayrollRun,
    hired: date,
    *,
    service: date | None = None,
    ended: date | None = None,
    probation: date | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id="istruzione-ricerca-aran",
                level_code="ASSISTENTE",
                category=WorkerCategory.IMPIEGATO,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    ended,
                    TerminationCause.RESIGNATION if ended else None,
                    False if ended else None,
                    probation_until=probation,
                ),
                seniority=SeniorityFact.since(
                    service or hired, SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )


def test_special_school_festive_ata_turn() -> None:
    """Table E1.8 p. 256: special-school ATA combined night/holiday = 34.65."""
    result = run(
        "regular",
        3,
        ccnl="istruzione-ricerca-aran",
        employment={
            "level_code": "ASSISTENTE",
            "roles": frozenset({"scuola_speciale"}),
        },
        events=(
            HolidayWorkEvent(
                date(2026, 3, 10),
                hours=Decimal(8),
                shifts=1,
                kind=HolidayWorkKind.NIGHT_HOLIDAY,
            ),
        ),
    )
    assert sum(
        (p.amount for p in result.pay_items if "_evt0" in p.item_id), Decimal(0)
    ) == Decimal("34.65")


def test_union_secondment_counts_in_the_ninth_year() -> None:
    """Art. 145 p. 116: nine years including union service pays 22,623.52/12."""
    result = _pay(PayrollRun.regular(2027, 3), date(2018, 1, 1))
    salary = sum(
        (
            p.amount
            for p in result.pay_items
            if p.item_id.startswith(("base_salary", "seniority"))
        ),
        Decimal(0),
    )
    assert salary == Decimal("1885.29")


@pytest.mark.parametrize(
    ("hired", "months"), [(date(2027, 1, 16), 12), (date(2027, 1, 17), 11)]
)
def test_school_thirteenth_more_than_fifteen_days(hired: date, months: int) -> None:
    """Art. 80 cc. 1-4 p. 72: January 16 has 16 days; January 17 has 15.

    Assistant base 20,606.44/12 = 1,717.20 monthly; CIA is on twelve
    months only. The thirteenth is the base times qualifying twelfths.
    """
    result = _pay(PayrollRun.thirteenth(2027, 12), hired)
    assert result.period_gross == (Decimal("1717.20") * months / 12).quantize(
        Decimal("0.01")
    )


def test_ata_probation_exit_pays_accrued_thirteenth() -> None:
    """Art. 62 c. 8 p. 79 and old Art. 45 c. 7 p. 49: one twelfth.

    Of the 2027 assistant monthly base 1,717.20, that is 143.10 at exit.
    """
    result = _pay(
        PayrollRun.regular(2027, 3),
        date(2027, 3, 1),
        ended=date(2027, 3, 20),
        probation=date(2027, 4, 30),
    )
    assert sum(
        (
            p.amount
            for p in result.pay_items
            if p.item_id.startswith("extra_month_thirteenth")
        ),
        Decimal(0),
    ) == Decimal("143.10")
