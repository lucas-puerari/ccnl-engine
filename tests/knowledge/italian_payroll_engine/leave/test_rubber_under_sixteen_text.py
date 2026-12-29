"""Signed base Art. 2 c. 10, PDF p. 22: under-16 apprentices.

"La durata delle ferie è di 30 giorni di calendario per gli apprendisti di età
inferiore a 16 anni e di 4 settimane per quelli che hanno superato i 16 anni di
età." On a five-day week 30 calendar days are 30 * 5 / 7 working days;
other apprentices accrue 4 * 5 = 20 working days annually.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import Apprentice, NoPensionFund, Permanent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("roles", "annual"),
    [
        (frozenset({"apprendista_sotto_16_anni"}), Decimal(150) / 7),
        (frozenset(), Decimal(20)),
    ],
    ids=["younger-than-sixteen", "sixteen-or-older"],
)
def test_apprentice_calendar_days_are_converted_to_working_days(
    roles: frozenset[str], annual: Decimal
) -> None:
    """The under-sixteen role is supplied by the caller, not inferred from age."""
    hired = date(2026, 1, 1)
    employment = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="H",
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hired, None),
        roles=roles,
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Apprentice(months_elapsed=8, levels_below=1),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment)
    (ferie,) = (
        balance
        for balance in result.closing_state.accrual.leave.balances
        if balance.bucket is LeaveBucket.FERIE
    )
    assert abs(Decimal(ferie.accrued_twelfths) - annual) < Decimal("0.000001")


def test_every_adolescent_under_sixteen_receives_thirty_calendar_days() -> None:
    """Art. 16 c. 5 p. 42: under-sixteens get 30 calendar days.

    'Per gli adolescenti che non hanno compiuto i 16 anni, il periodo di
    cui al 1° comma è stabilito in 30 giorni di calendario.'
    """
    hired = date(2026, 1, 1)
    worker = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hired, None),
        roles=frozenset({"adolescente_sotto_16_anni"}),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=worker)
    (ferie,) = (
        balance
        for balance in result.closing_state.accrual.leave.balances
        if balance.bucket is LeaveBucket.FERIE
    )
    assert abs(Decimal(ferie.accrued_twelfths) - Decimal(150) / 7) < Decimal("0.000001")
    # Level I minimum EUR 1,614.73: 10/7 additional days, at 8/173 h/day.
    extra = (Decimal(150) / 7 - 20) * Decimal("1614.73") * 8 / 173
    assert round(extra, 2) == Decimal("106.67")
