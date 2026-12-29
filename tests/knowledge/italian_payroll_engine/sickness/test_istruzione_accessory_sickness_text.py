"""School Art. 77 p. 71 (2007): tabellare is fundamental, CIA accessory.

Art. 82 p. 73 and 2025-2027 Table A5 p. 17: CIA is EUR 88.80 a
month in 2026 for a collaborator. Art. 71 c. 1 D.L. 112/2008 removes
this fixed accessory item for the first ten ordinary sick days.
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
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _gross(month: int, *episodes: SicknessEpisode) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="istruzione-ricerca-aran",
                level_code="COLLABORATORE_SCOLASTICO",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                seniority=SeniorityFact.since(
                    date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(events=episodes),
        )
    )
    return sum(
        (
            -item.amount if str(item.item_id).endswith("_abs") else item.amount
            for item in result.pay_items
            if str(item.item_id).startswith(("base_salary_", "allowance_CIA_"))
            or str(item.item_id).endswith(("_abs", "_crnz", "_intg", "_inps"))
        ),
        Decimal(0),
    )


def _episode(
    name: str,
    month: int,
    first: int,
    last: int,
    *,
    service_cause: bool | None = None,
    hospital_stays: tuple[tuple[date, date], ...] | None = None,
    serious_illness: bool | None = None,
    relapse_of: str | None = None,
    excluded_comporto_days: tuple[date, ...] | None = None,
) -> SicknessEpisode:
    return SicknessEpisode(
        name,
        date(2026, month, first),
        date(2026, month, last),
        service_cause=service_cause,
        hospital_stays=hospital_stays,
        serious_illness=serious_illness,
        relapse_of=relapse_of,
        excluded_comporto_days=excluded_comporto_days,
    )


def test_six_and_fifteen_days() -> None:
    """Six days cost EUR 17.76 of CIA.

    1,514.59 + 88.80 = 1,603.39; six days x 88.80/30 = 17.76.
    Fifteen days cost only ten x 2.96 = 29.60.
    """
    assert _gross(2, _episode("six", 2, 1, 6)) == Decimal("1585.63")
    assert _gross(2, _episode("fifteen", 2, 1, 15)) == Decimal("1573.79")


def test_cross_month_and_two_episodes() -> None:
    """The cut carries across months; a new illness resets it.

    Jan 28-31 costs 3 by-30 units x 2.96 = 8.88 (day 31
    is beyond the monthly quota); Feb 1-6 costs 6 x 2.96 = 17.76.
    Two six-day illnesses cost 12 x 2.96 = 35.52.
    """
    crossing = SicknessEpisode("cross", date(2026, 1, 28), date(2026, 2, 6))
    assert _gross(1, crossing) == Decimal("1594.51")
    assert _gross(2, crossing) == Decimal("1585.63")
    assert _gross(2, _episode("one", 2, 1, 6), _episode("two", 2, 15, 20)) == Decimal(
        "1567.87"
    )


def test_relapse_continues_first_ten_days() -> None:
    """A relapse continues the first ten-day window.

    Six first days plus four of a five-day relapse cost 10 x 2.96
    = 29.60, not a second ten-day deduction.
    """
    assert _gross(
        2,
        _episode("initial", 2, 1, 6),
        _episode("relapse", 2, 10, 14, relapse_of="initial"),
    ) == Decimal("1573.79")


def test_declared_protected_days() -> None:
    """Protected illness retains the monthly CIA.

    Service cause, hospital and certified life-saving therapy retain
    the 88.80 CIA: 1,514.59 + 88.80 = 1,603.39 for the month.
    """
    assert _gross(2, _episode("service", 2, 1, 6, service_cause=True)) == Decimal(
        "1603.39"
    )
    assert _gross(
        2,
        _episode(
            "hospital", 2, 1, 6, hospital_stays=((date(2026, 2, 1), date(2026, 2, 6)),)
        ),
    ) == Decimal("1603.39")
    assert _gross(2, _episode("therapy", 2, 1, 6, serious_illness=True)) == Decimal(
        "1603.39"
    )
    # One protected hospital day among six costs five x 2.96 = 14.80.
    stay = ((date(2026, 2, 3), date(2026, 2, 3)),)
    assert _gross(2, _episode("partial", 2, 1, 6, hospital_stays=stay)) == Decimal(
        "1588.59"
    )
    # A caller-declared protected day hospital day is excluded too.
    assert _gross(
        2,
        _episode("day-hospital", 2, 1, 6, excluded_comporto_days=(date(2026, 2, 3),)),
    ) == Decimal("1588.59")
