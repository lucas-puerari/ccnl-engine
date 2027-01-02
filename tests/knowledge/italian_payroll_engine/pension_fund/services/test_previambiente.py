"""Previambiente on the CCNL Servizi Ambientali (art. 65 lett. A).

Enrolled: 2.033% employer and 1.30% employee "sulla base retributiva
convenzionale" (c. 5-6), 22 EUR a month (c. 5 lett. e) and the 5 EUR
insurance of c. 13, on 12 monthly payments.  Not enrolled: 10 EUR (c. 11)
and the 5 EUR insurance, on a permanent contract or an apprenticeship.

Q, conventional base 2077.84 (the table of the CCNL: 42.24 employer, 27.01
employee): employer 2077.84 x 2.033% = 42.2424 -> 42.24, plus 22 + 5 =
69.24, solidarity 6.924 -> 6.92; employee 2077.84 x 1.30% = 27.01192 ->
27.01.  At 2% the employee rate goes on the TFR base (c. 9): March 2026,
3518.41 + 10.33 EDR + 135.00 of the quadri (p. 63) + 153.32 ad personam of who
was a Q on 31 January 2026 (p. 69) = 3817.06 x 2% = 76.3412 -> 76.34; the closed
list of art. 71 cc. 2-3 (p. 177) leaves out the 50.00 of the indennita
integrativa, in the pay of the month: 3867.06.
Not enrolled: 15.00, solidarity 1.50.

A month paid in part (c. 8, "commisurato alla retribuzione corrisposta"):
one unpaid day of 8 hours at 20 EUR leaves 3707.06 of 3867.06, a share of
0.958624898...; the conventional base 1991.86..., employer 40.49 + 21.09
(22 in that share) + 5 = 66.58, employee 25.89.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = [
    pytest.mark.legal_scenario,
    pytest.mark.census("igiene-ambientale-utilitalia"),
]

_SLUG = "igiene-ambientale-utilitalia"
_FIXED_TERM = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)


def _enrolled(
    base: Decimal | None = Decimal("2077.84"), rate: str = "0.013"
) -> PensionFundEnrolment:
    return PensionFundEnrolment(
        "PREVIAMBIENTE", Decimal(rate), tfr_to_fund=True, conventional_base=base
    )


def _march(
    pension: PensionFundEnrolment | NoPensionFund,
    contract: Permanent | FixedTerm | None = None,
    events: tuple[WorkEvent, ...] = (),
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_SLUG,
        level_code="Q",
        seniority=new_hire(),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        pension_fund=pension,
        contract_type=contract or Permanent(),
    )
    return regular_period(
        employment=employment,
        month=3,
        events=events,
        current_year=employment_only(),
    )


def _entry(result: PeriodResult, account: str) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account),
        Decimal(0),
    )


def _limitations(result: PeriodResult) -> set[str]:
    return {limitation.id for limitation in result.assurance.limitations}


@pytest.mark.parametrize("contract", [Permanent(), _FIXED_TERM], ids=str)
def test_enrolled_on_the_conventional_base(contract: Permanent | FixedTerm) -> None:
    """42.24 + 22 + 5 = 69.24 employer, 27.01 employee, any contract."""
    result = _march(_enrolled(), contract)
    assert _entry(result, "pension_fund_employer") == Decimal("69.24")
    assert _entry(result, "pension_fund_employee") == Decimal("27.01")
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.inputs["solidarity"] == Decimal("6.92")
    assert decision.inputs["paid_share"] == 1


def test_higher_employee_rate_on_the_tfr_base() -> None:
    """2% of 3817.06 = 76.34; the employer part stays on the conventional base."""
    result = _march(_enrolled(rate="0.02"))
    assert _entry(result, "pension_fund_employee") == Decimal("76.34")
    assert _entry(result, "pension_fund_employer") == Decimal("69.24")


@pytest.mark.parametrize(
    ("contract", "employer"),
    [(Permanent(), "15.00"), (_FIXED_TERM, "0")],
    ids=["permanent", "fixed_term"],
)
def test_not_enrolled(contract: Permanent | FixedTerm, employer: str) -> None:
    """10 + 5 on a permanent contract, nothing on a fixed term (c. 11)."""
    result = _march(NoPensionFund(), contract)
    assert _entry(result, "pension_fund_employer") == Decimal(employer)


def test_unknown_conventional_base_is_a_missing_fact() -> None:
    """The rates are left out: 22 + 5 employer, an incomplete issue."""
    result = _march(_enrolled(base=None))
    assert _entry(result, "pension_fund_employer") == Decimal("27.00")
    assert _entry(result, "pension_fund_employee") == 0
    (issue,) = [
        i for i in result.issues if i.code == "pension_fund_conventional_base_unknown"
    ]
    assert issue.fact == "conventional_base"
    assert not result.is_payable


def test_month_without_pay_owes_the_insurance_alone() -> None:
    """C. 8: nothing of c. 5 for a month without pay; the 5 EUR stays."""
    absence = AbsenceEvent(
        event_date=date(2026, 3, 1),
        hours=Decimal(1),
        hourly_rate=Decimal("3867.06"),
        end_date=date(2026, 3, 31),
        suspends_accrual=False,
        no_pay_due=True,
    )
    result = _march(_enrolled(), events=(absence,))
    assert _entry(result, "pension_fund_employer") == Decimal("5.00")
    assert _entry(result, "pension_fund_employee") == 0


def test_month_paid_in_part_owes_the_share_paid() -> None:
    """An unpaid day: the rates and the 22 EUR in the share of the pay paid."""
    absence = AbsenceEvent(
        event_date=date(2026, 3, 10),
        hours=Decimal(8),
        hourly_rate=Decimal(20),
        suspends_accrual=False,
        no_pay_due=True,
    )
    result = _march(_enrolled(), events=(absence,))
    assert _entry(result, "pension_fund_employer") == Decimal("66.58")
    assert _entry(result, "pension_fund_employee") == Decimal("25.89")
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.inputs["paid_share"] == Decimal("3707.06") / Decimal("3867.06")
    assert not any("fund_paid_month" in i for i in _limitations(result))


def test_converted_seniority_stays_whole_in_a_month_paid_in_part() -> None:
    """Lett. A bis: 66.58 + the unscaled January award 30.72 = 97.30."""
    since = date(2022, 3, 1)
    enrolment = PensionFundEnrolment(
        "PREVIAMBIENTE",
        Decimal("0.013"),
        tfr_to_fund=True,
        conventional_base=Decimal("2077.84"),
        seniority_to_fund=True,
    )
    employment = Employment(
        ccnl_id=_SLUG,
        level_code="Q",
        seniority=SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(since),
        pension_fund=enrolment,
        contract_type=Permanent(),
    )
    absence = AbsenceEvent(
        event_date=date(2026, 3, 10),
        hours=Decimal(8),
        hourly_rate=Decimal(20),
        suspends_accrual=False,
        no_pay_due=True,
    )
    result = regular_period(
        employment=employment,
        month=3,
        events=(absence,),
        current_year=employment_only(),
    )
    assert _entry(result, "pension_fund_employer") == Decimal("97.30")


@pytest.mark.parametrize(
    ("converted", "employer", "seniority"),
    [(True, "45.72", "0"), (False, "15.00", "23.94")],
)
def test_a_member_by_the_tfr_alone_keeps_the_converted_increment(
    converted: bool, employer: str, seniority: str
) -> None:
    """Lett. A bis c. 5: the increment out of the pay goes whole to the fund.

    Hired in March 2022: January 2024 grants 22/36. Its converted value
    is 30.72, in addition to the 15.00; without the option cash is 23.94.
    """
    since = date(2022, 3, 1)
    employment = Employment(
        ccnl_id=_SLUG,
        level_code="Q",
        seniority=SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(since),
        pension_fund=PensionFundEnrolment(
            "PREVIAMBIENTE",
            Decimal(0),
            tfr_to_fund=True,
            seniority_to_fund=converted,
        ),
        contract_type=Permanent(),
    )
    result = regular_period(
        employment=employment, month=3, current_year=employment_only()
    )
    assert _entry(result, "pension_fund_employer") == Decimal(employer)
    assert _entry(result, "pension_fund_employee") == 0
    paid = [i.amount for i in result.pay_items if "seniority" in i.item_id]
    assert len(paid) == int(Decimal(seniority) > 0)
    assert sum(paid, Decimal(0)) == Decimal(seniority)
