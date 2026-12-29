"""Signed base Art. 16, PDF pp. 42-43: legacy groups 1 and 2.

An employee hired before 31 March 1996 who has completed 18 years
keeps five weeks plus 2.5 days, or 27.5 working days a year. A January
2026 accrual is 27.5/12 days; a 31 March 1996 hire does not qualify.
A group 3 worker with over 18 years of service gets 25/12 days for the same month.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import NoPensionFund, Permanent, TerminationCause
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("hire_date", "roles", "days"),
    [
        (date(1996, 3, 30), frozenset({"gruppi_1_2"}), "27.5"),
        (date(1996, 3, 31), frozenset({"gruppi_1_2"}), "25"),
        (date(1996, 3, 30), frozenset(), "25"),
    ],
    ids=["legacy-group", "hired-on-cutoff", "other-group"],
)
def test_legacy_entitlement_accrues_in_january(
    hire_date: date, roles: frozenset[str], days: str
) -> None:
    """The hire boundary is exclusive and the groups must be stated."""
    employment = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="C",
        seniority=SeniorityFact.since(hire_date, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hire_date, None),
        roles=roles,
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment)
    (ferie,) = (
        balance
        for balance in result.closing_state.accrual.leave.balances
        if balance.bucket is LeaveBucket.FERIE
    )
    assert Decimal(ferie.accrued_twelfths) == Decimal(days)


@pytest.mark.parametrize(
    ("hire_date", "expected"),
    [(date(2008, 1, 1), "20"), (date(2007, 12, 1), "25")],
)
def test_group_three_five_weeks_only_after_eighteen_years(
    hire_date: date, expected: str
) -> None:
    """Art. 16 c. 1 B, base PDF p. 42: over 18 years means month 217."""
    employment = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        seniority=SeniorityFact.since(hire_date, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hire_date, None),
        roles=frozenset({"gruppo_3"}),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment)
    (ferie,) = (
        balance
        for balance in result.closing_state.accrual.leave.balances
        if balance.bucket is LeaveBucket.FERIE
    )
    assert Decimal(ferie.accrued_twelfths) == Decimal(expected)


@pytest.mark.parametrize(
    ("hire_date", "roles", "expected"),
    [
        (date(2016, 1, 1), frozenset({"gruppi_1_2"}), "20"),
        (date(2015, 12, 1), frozenset({"gruppi_1_2"}), "25"),
        (date(2015, 12, 1), frozenset({"gruppo_3"}), "20"),
        (date(2007, 12, 1), frozenset({"gruppi_1_2"}), "25"),
    ],
)
def test_group_one_two_get_five_weeks_after_ten_years(
    hire_date: date, roles: frozenset[str], expected: str
) -> None:
    """Base Art. 16 c. 1, PDF p. 42: groups 1/2 cross at month 121.

    Five additional days at level I: 1614.73 * 5 / (173 / 8) = EUR 373.35.
    Group 3 crosses only at month 217, and not at month 121.
    """
    employment = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        seniority=SeniorityFact.since(hire_date, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hire_date, None),
        roles=roles,
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment)
    (ferie,) = (
        balance
        for balance in result.closing_state.accrual.leave.balances
        if balance.bucket is LeaveBucket.FERIE
    )
    assert Decimal(ferie.accrued_twelfths) == Decimal(expected)


def test_new_hire_receives_ferie_and_both_permit_pools_on_exit() -> None:
    """Arts. 9 and 16, pp. 34-35, 42: one January month at level I.

    Monthly pay is EUR 1,614.73 plus EUR 30 substitute result bonus.
    Unused ferie: (1644.73 / 21.625) * 20 / 12 = EUR 126.76;
    abolished holidays: (1644.73 / 173) * 32 / 12 = EUR 25.35;
    ordinary ROL: (1644.73 / 173) * 52 / 12 = EUR 41.20.
    """
    hired = date(2026, 1, 1)
    employment = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(
            hired, date(2026, 1, 31), ended_by=TerminationCause.RESIGNATION
        ),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment)
    leave = {
        item.item_id.split("_")[1]: item.amount
        for item in result.pay_items
        if item.item_id.startswith("leave_")
    }
    assert leave == {
        "ferie": Decimal("126.76"),
        "rol": Decimal("41.20"),
        "ex": Decimal("25.35"),
    }


def test_legacy_group_receives_unused_ferie_on_exit() -> None:
    """Art. 16 c. 9 and Norma transitoria, pp. 42-43.

    At C the January 2026 minimum is EUR 2,189.60, plus five scatti
    of EUR 16.53 and the EUR 43 substitute result bonus (Arts. 23-24,
    base PDF pp. 50-52, Annex 1). One twelfth of 27.5 days
    at eight hours per day is (2189.60 + 5*16.53 + 43) / (173/8)
    * (27.5/12) = EUR 245.35. See Art. 18, PDF p. 45, for /173.
    """
    hired = date(1996, 3, 30)
    employment = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="C",
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(
            hired, date(2026, 1, 31), ended_by=TerminationCause.RESIGNATION
        ),
        roles=frozenset({"gruppi_1_2"}),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment)
    (ferie,) = (
        item for item in result.pay_items if item.item_id.startswith("leave_ferie_")
    )
    assert ferie.amount == Decimal("245.35")
