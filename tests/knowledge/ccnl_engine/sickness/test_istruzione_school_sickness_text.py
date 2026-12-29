"""School payroll: Art. 35 p. 54 and Art. 62 p. 79 (2024); Art. 17 p. 27 (2007).

For an ATA collaborator in 2026 the monthly tabellare is EUR 1,514.59
(2025-2027 table A1). Art. 62 p. 79 c. 5 and older Art. 45 p. 48 c. 4
keep the ordinary sickness treatment during ATA probation. The first
nine months under Art. 17 c. 8(a) likewise keep the fixed pay in full.
"""

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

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
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.events import SicknessEpisode
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _pay(
    roles: frozenset[str],
    sick: bool,
    *,
    fixed: bool = False,
    earlier_days: int = 0,
    therapy: bool = False,
    probation: bool = False,
) -> Decimal:
    hired = (
        date(2026, 2, 1) - timedelta(days=earlier_days)
        if earlier_days
        else date(2025, 9, 1)
        if "school_annual_or_june_appointment" in roles
        else date(2026, 1, 1)
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 2),
            payment_date=date(2026, 2, 27),
            employment=Employment(
                ccnl_id="istruzione-ricerca-aran",
                roles=roles,
                level_code="COLLABORATORE_SCOLASTICO",
                category=WorkerCategory.OPERAIO,
                contract_type=(
                    FixedTerm(naspi_exclusion=NaspiExclusion.PUBLIC_ADMINISTRATION)
                    if fixed
                    else Permanent()
                ),
                employment_period=EmploymentPeriod(
                    hired,
                    date(2026, 6, 30)
                    if "school_annual_or_june_appointment" in roles
                    else date(2026, 3, 31)
                    if fixed
                    else None,
                    probation_until=date(2026, 3, 1) if probation else None,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(
                events=(
                    SicknessEpisode(
                        "illness",
                        date(2026, 2, 1),
                        date(2026, 2, 28),
                        hospital_stays=(),
                        serious_illness=therapy,
                        short_absence_exempt=False,
                    ),
                )
                if sick
                else (),
            ),
            opening_state=(
                replace(
                    PeriodState.zero(),
                    accrual=replace(
                        PeriodState.zero().accrual,
                        sickness_episodes=(
                            SicknessEpisode(
                                "prior",
                                date(2026, 2, 1) - timedelta(days=earlier_days),
                                date(2026, 1, 31),
                                hospital_stays=(),
                                serious_illness=False,
                                short_absence_exempt=False,
                            ),
                        ),
                    ),
                )
                if earlier_days
                else PeriodState.zero()
            ),
        )
    )
    amounts = {str(item.item_id): item.amount for item in result.pay_items}
    return (
        amounts["base_salary_2026-02-regular"]
        + amounts["allowance_CIA_2026-02-regular"]
        - sum((v for k, v in amounts.items() if k.endswith("_abs")), Decimal(0))
        + sum(
            (v for k, v in amounts.items() if k.endswith(("_crnz", "_intg"))),
            Decimal(0),
        )
    )


def test_ordinary_illness_in_ata_probation_keeps_full_fixed_pay() -> None:
    """Probation keeps fundamental pay, but the first ten days lose CIA.

    Art. 62 c. 5 and Art. 17 c. 8(a): EUR 1,514.59 tabellare
    plus EUR 88.80 CIA, less 10/30 x 88.80 = 29.60: EUR 1,573.79.
    """
    assert _pay(frozenset(), True, probation=True) == Decimal("1573.79")
    assert _pay(frozenset(), True) == Decimal("1573.79")


def test_annual_school_appointment_first_month_full() -> None:
    """Art. 35 cc. 3-4 p. 54: (1,514.59 + 88.80) - 29.60 = 1,573.79."""
    assert _pay(
        frozenset({"school_annual_or_june_appointment"}), True, fixed=True
    ) == Decimal("1573.79")


def test_annual_school_appointment_second_and_fourth_months() -> None:
    """The second month pays half and the fourth none.

    Art. 35 c. 4 p. 54: (1,514.59 + 88.80)/2 = 801.70,
    less 10/30 x 88.80/2 = 14.80: 786.90; then zero.
    """
    role = frozenset({"school_annual_or_june_appointment"})
    assert _pay(role, True, fixed=True, earlier_days=30) == Decimal("786.90")
    assert _pay(role, True, fixed=True, earlier_days=90) == Decimal(0)


def test_short_school_appointment_first_month_half() -> None:
    """The short appointment pays half in the first month.

    Art. 35 c. 6 p. 54: 50% x (1,514.59 + 88.80) = 801.70;
    less 10/30 x 88.80 x 50% = 14.80, leaves EUR 786.90.
    """
    assert _pay(frozenset({"school_short_appointment"}), True, fixed=True) == Decimal(
        "786.90"
    )


def test_short_school_appointment_after_thirty_paid_days() -> None:
    """Art. 35 c. 6 p. 54: day 31 has no contractual sick pay."""
    assert _pay(
        frozenset({"school_short_appointment"}), True, fixed=True, earlier_days=30
    ) == Decimal(0)


def test_certified_severe_therapy_keeps_full_pay_outside_ordinary_count() -> None:
    """Certified therapy retains accessory pay.

    Art. 17 c. 9 p. 27: protected therapy pays 1,514.59 + 88.80
    = 1,603.39. Ordinary 90%: first 3/30 = 160.34 x .9 = 144.31;
    next 7/30 = 374.12 x .9 = 336.71; final 20/30 = 1,068.93
    x .9 = 962.04. Sum 1,443.06 less 10/30 x 88.80 x .9
    = 26.64, gives 1,416.42.
    """
    assert _pay(frozenset(), True, earlier_days=270) == Decimal("1416.42")
    assert _pay(frozenset(), True, earlier_days=270, therapy=True) == Decimal("1603.39")


def test_ordinary_tenth_to_twelfth_and_thirteenth_to_eighteenth_month() -> None:
    """Later tiers retain the first-ten-day cut of accessory pay.

    Art. 17 c. 8(b-c): 90% of 3, 7, 20 by-30 units of 1,603.39
    rounds to 144.31 + 336.71 + 962.04 = 1,443.06, less 26.64
    of CIA = 1,416.42. At 50%: 80.17 + 187.06 + 534.47
    = 801.70, less 10/30 x 88.80 x .5 = 14.80: 786.90.
    """
    assert _pay(frozenset(), True, earlier_days=270) == Decimal("1416.42")
    assert _pay(frozenset(), True, earlier_days=360) == Decimal("786.90")
