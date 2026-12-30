"""What the surcharge of a run posts, records and tells."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 5, 1)


def _result(month: int) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 28),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                roles=frozenset(),
                contract_type=FixedTerm(
                    renewals=0,
                    naspi_exclusion=NaspiExclusion.NONE,
                    term_ends_on=date(2026, 4, 30),
                ),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )


def test_the_item_and_the_decision() -> None:
    """19 days of June at 40%: 7.6 days of 1,956.54, taxed and with TFR."""
    result = _result(6)
    item = next(i for i in result.pay_items if "overrun" in i.item_id)
    entry = next(e for e in result.ledger_entries if "overrun" in e.entry_id)
    made = next(d for d in result.decisions if d.reason_code == "fixed_term_overrun")

    assert item.item_id == "fixed_term_overrun_2026-06-regular"
    assert (item.quantity, item.amount) == (Decimal(19), Decimal("495.66"))
    assert item.source == "Continuazione oltre il termine: D.Lgs. 81/2015 art. 22"
    assert (entry.amount, entry.entry_id) == (item.amount, item.item_id)
    assert made.capability == "base_salary"
    assert made.status is CalculationStatus.FINAL
    assert made.rule == "law/fixed-term-overrun:dlgs81-2015-art22"
    assert made.rule_version == "2026"
    assert made.amount == item.amount
    assert dict(made.inputs) == {
        "term_ends_on": "2026-04-30",
        "days": Decimal(19),
        "days_of_pay": Decimal("7.6"),
        "monthly": Decimal("1956.54"),
    }


def _notice(month: int) -> CalculationIssue:
    found = [i for i in _result(month).issues if i.code.startswith("fixed_term_")]
    assert len(found) == 1
    return found[0]


def test_the_notice_of_an_old_term() -> None:
    """One that does not block, which names the term and says what to update."""
    notice = _notice(5)

    assert notice.code == "fixed_term_past_its_term"
    assert notice.message == (
        "the employment goes on past 2026-04-30, the term stated: each day past "
        "it takes the surcharge of D.Lgs. 81/2015 art. 22 c. 1; if the contract "
        "was extended or renewed, state its new term in FixedTerm.term_ends_on"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.CONDITION
    assert notice.capability == "base_salary"
    assert notice.blocks is False


def test_the_notice_of_a_permanent_contract() -> None:
    """From the fifty-first day, in the month it comes and after."""
    notice = _notice(7)

    assert notice.code == _notice(6).code == "fixed_term_converted"
    assert notice.message == (
        "the employment goes on past 2026-04-30, the term stated: from "
        "2026-06-20 the contract is permanent and is to be stated so, with no "
        "surcharge from that day (D.Lgs. 81/2015 art. 22 c. 2); if the contract "
        "was extended or renewed, state its new term in FixedTerm.term_ends_on"
    )
    assert notice.blocks is False


def test_a_month_within_the_term_has_no_notice() -> None:
    """April ends on the day of the term."""
    assert [i for i in _result(4).issues if i.code.startswith("fixed_term_")] == []
