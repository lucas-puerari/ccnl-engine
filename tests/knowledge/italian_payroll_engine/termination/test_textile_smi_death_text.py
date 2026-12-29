"""Art. 79, signed 2022 PDF p. 88: death before five years.

For an eligible survivor of an indefinite worker past probation, both TFR
and indemnity in lieu of notice are calculated on five conventional years.
At level 3 in January 2026 the pay is EUR 1853.17; 13 monthly payments,
so four deemed years add 1853.17 * 13 * 4 / 13.5 = EUR 7138.14 to TFR,
without an IVS deduction for the months in which no wages were paid.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent, TerminationTFREvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    apprentice_until,
    decision,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("tessile-smi")
_DEATH = TerminationCause.DEATH


def _run(
    eligible: bool | None,
    *,
    hired: date = date(2026, 1, 1),
    ended: date = date(2026, 1, 31),
    contract: Permanent | FixedTerm | Apprentice | None = None,
    probation: date | None = None,
) -> PeriodResult:
    """Settle a first-month employment with no opening fund or earlier quota.

    Returns:
        The payroll result for the departure month.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(ended.year, ended.month),
            payment_date=date(ended.year, ended.month, 28),
            employment=Employment(
                ccnl_id="tessile-smi",
                level_code="3",
                category=WorkerCategory.OPERAIO,
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(
                    hired, ended, _DEATH, probation_until=probation
                ),
                full_time_week_days=5,
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(
                    TerminationTFREvent(ended, eligible_death_survivor=eligible),
                    *((NoticeIndemnityEvent(ended),) if contract is None else ()),
                )
            ),
        )
    )


def _payout(result: PeriodResult) -> Decimal:
    """Find the computed gross TFR, not the net payout after separate tax.

    Returns:
        Gross TFR paid on termination.
    """
    amount = next(
        d.amount
        for d in result.decisions
        if d.capability == "termination_tfr" and d.reason_code == "tfr_due"
    )
    assert amount is not None
    return amount


def test_eligible_recipient_receives_conventional_service() -> None:
    """One actual month: 59 deemed months at the current monthly quota."""
    true, false = _run(True), _run(False)
    # 1853.17 * 13 / 12 / 13.5 * 59 = 8773.96. The extra nine
    # notice days add 2007.60 * 9 / 30 = 602.28 to the pay base;
    # 602.28 / 13.5 less 0.5% IVS = 41.60 more TFR quota.
    assert _payout(true) - _payout(false) == Decimal("8815.56")
    due = next(d for d in true.decisions if d.reason_code == "tfr_due")
    assert due.inputs["conventional_tfr"] == Decimal("8773.96")
    assert decision(true, "notice_indemnity_due").inputs["months_of_service"] == "60"
    assert decision(false, "notice_indemnity_due").inputs["months_of_service"] == "0"


def test_unknown_and_false_pay_ordinary_and_only_unknown_notifies() -> None:
    """Do not silently treat an unknown recipient as eligible."""
    unknown, false = _run(None), _run(False)
    assert _payout(unknown) == _payout(false)
    assert {
        i.capability
        for i in unknown.issues
        if i.code == "death_survivor_eligibility_unknown" and not i.blocks
    } == {"termination_tfr", "termination_notice"}
    assert not any(i.code == "death_survivor_eligibility_unknown" for i in false.issues)


@pytest.mark.parametrize("probation", [date(2026, 1, 31), date(2026, 2, 1)])
def test_during_probation_keeps_ordinary_service(probation: date) -> None:
    """Last day of trial, and beyond it, do not deem five years."""
    assert _payout(_run(True, probation=probation)) == _payout(
        _run(False, probation=probation)
    )


def test_past_probation_receives_conventional_service() -> None:
    """The worker who passed probation yesterday is covered."""
    assert _payout(_run(True, probation=date(2026, 1, 30))) - _payout(
        _run(False, probation=date(2026, 1, 30))
    ) == Decimal("8815.56")


def test_fixed_term_keeps_ordinary_service() -> None:
    """Art. 79 expressly reserves the minimum to an indefinite contract."""
    fixed = FixedTerm(renewals=0, term_ends_on=date(2026, 12, 31))
    assert _payout(_run(True, contract=fixed)) == _payout(_run(False, contract=fixed))


def test_indefinite_apprentice_is_not_a_fixed_term() -> None:
    """An open-ended apprentice beyond trial takes the same minimum."""
    apprentice = replace(apprentice_until(date(2028, 1, 31)), track="prof_L3")
    true = _run(True, contract=apprentice)
    false = _run(False, contract=apprentice)
    assert _payout(true) > _payout(false)


def test_notice_boundary_is_five_year_anniversary() -> None:
    """The day before five calendar years is eligible; the anniversary is not."""
    hired = date(2021, 3, 11)
    before = _run(True, hired=hired, ended=date(2026, 3, 10))
    ordinary = _run(False, hired=hired, ended=date(2026, 3, 10))
    anniversary = _run(True, hired=hired, ended=date(2026, 3, 11))
    after = _run(True, hired=hired, ended=date(2026, 3, 12))
    # March level 3: 1868.67 * 13 / 12 = 2024.39. Ordinary notice
    # of 21 days pays 2024.39 * 21 / 30 = 1417.07.
    assert decision(before, "notice_indemnity_due").amount == Decimal("2024.39")
    assert decision(ordinary, "notice_indemnity_due").amount == Decimal("1417.07")
    assert decision(anniversary, "notice_indemnity_due").amount == Decimal("1417.07")
    assert decision(after, "notice_indemnity_due").amount == Decimal("2024.39")
    assert decision(before, "notice_indemnity_due").inputs["months_of_service"] == "60"
    assert (
        decision(ordinary, "notice_indemnity_due").inputs["months_of_service"] == "59"
    )
    assert decision(after, "notice_indemnity_due").inputs["months_of_service"] == "60"


def test_invalid_survivor_fact_is_refused() -> None:
    """No truthy strings or integers accepted for the eligibility fact."""
    with pytest.raises(InvalidInputError):
        TerminationTFREvent(date(2026, 1, 31), eligible_death_survivor=1)  # type: ignore[arg-type]
