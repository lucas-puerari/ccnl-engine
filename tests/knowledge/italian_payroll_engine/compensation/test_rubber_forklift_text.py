"""2025 renewal Art. 4 par. C, PDF p. 26, forklift logistics promotion.

At January 2027 the signed minima are H EUR 1,796.11 and G EUR 1,883.45:
12 completed months at H from January 2026 earn EUR 87.34 more in 2027.
The result substitute is a separate allowance (H EUR 33; G EUR 35),
so total fixed pay changes by EUR 89.34.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def _base(role: bool, started: date | None) -> Employment:
    return Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="H",
        level_started_on=started,
        roles=frozenset({"carrellista_logistica"}) if role else frozenset(),
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        tfr_fund=no_tfr_fund(2027),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


@pytest.mark.parametrize(
    ("year", "month", "role", "started", "minimum"),
    [
        (2026, 12, True, date(2026, 1, 1), "1796.11"),
        (2027, 1, True, date(2026, 1, 1), "1883.45"),
        (2027, 1, False, date(2026, 1, 1), "1796.11"),
        (2027, 1, True, date(2026, 2, 1), "1796.11"),
    ],
    ids=["before-cutoff", "twelve-months", "different-job", "eleven-months"],
)
def test_forklift_passage_needs_role_date_and_twelve_months(
    year: int, month: int, role: bool, started: date, minimum: str
) -> None:
    """Only a forklift operator who finished a year at H gets G pay."""
    result = regular_period(employment=_base(role, started), year=year, month=month)
    (base,) = (i for i in result.pay_items if i.item_id.startswith("base_salary_"))
    assert base.amount == Decimal(minimum)


def test_small_employer_forklift_follows_express_january_2027_cutoff() -> None:
    """The specific forklift date takes precedence over new-position deferral."""
    result = regular_period(
        employment=_base(True, date(2026, 1, 1)),
        year=2027,
        month=1,
        employer=replace(EMPLOYER, headcount=Headcount(20)),
    )
    (base,) = (i for i in result.pay_items if i.item_id.startswith("base_salary_"))
    assert base.amount == Decimal("1883.45")


def test_eligible_forklift_without_level_start_cannot_be_underpaid() -> None:
    """The mandatory passage requires a stated start at H after the cutoff."""
    with pytest.raises(InvalidInputError, match="date the level began"):
        regular_period(employment=_base(True, None), year=2027, month=1)
