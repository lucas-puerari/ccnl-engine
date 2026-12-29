"""School 2007 agreement, art. 119 p. 103: site pay on illness days 1-45."""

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
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _site_difference(end: date, amount: Decimal = Decimal(300)) -> Decimal:
    """Return the extra gross pay attributable to the supplied site element.

    Returns:
        The difference in monthly earnings with and without the site element.
    """

    def run(with_site: bool) -> Decimal:
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 2),
                payment_date=date(2026, 2, 27),
                employment=Employment(
                    ccnl_id="istruzione-ricerca-aran",
                    level_code="COLLABORATORE_SCOLASTICO",
                    roles=frozenset({"overseas_school"}),
                    category=WorkerCategory.OPERAIO,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(date(2025, 1, 1)),
                    seniority=SeniorityFact.since(
                        date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                    individual_elements=(
                        (
                            IndividualElement(
                                code="overseas_site", monthly=amount, extra_months=False
                            ),
                        )
                        if with_site
                        else ()
                    ),
                ),
                employer=EmployerProfile(
                    headcount=Headcount(20), legacy_section_applicable=False
                ),
                facts=PeriodFacts(
                    events=(SicknessEpisode("site", date(2026, 1, 1), end),)
                ),
            )
        )
        return sum(
            (
                item.amount * (-1 if item.item_id.endswith("_abs") else 1)
                for item in result.pay_items
                if str(item.item_id).startswith("allowance_")
                or str(item.item_id).endswith(("_abs", "_intg", "_crnz", "_inps"))
            ),
            Decimal(0),
        )

    return run(True) - run(False)


def test_site_allowance_first_45_days_then_daily_cut() -> None:
    """Art. 119 p. 103: EUR 300 - (days after day 45) x EUR 300/30."""
    assert _site_difference(date(2026, 2, 14)) == Decimal("300.00")
    assert _site_difference(date(2026, 2, 15)) == Decimal("290.00")
    assert _site_difference(date(2026, 2, 19)) == Decimal("250.00")
