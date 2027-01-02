"""Pass only the retained TFR quota to the termination settlement stage."""

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    ArrearsEvent,
    BonusEvent,
    NoticeIndemnityEvent,
    TerminationTFREvent,
    TfrAdvanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NaspiCase,
    NoPensionFund,
    PensionFundEnrolment,
    TerminationCause,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import RunEvents, run_amounts
from italian_payroll_engine.period.step.severance.services import run_tfr_settlement
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

_CENT = Decimal("0.01")


def test_regular_run_without_advance_keeps_its_bonus_and_accrual() -> None:
    """Ordinary pay does not liquidate accrued TFR without a settlement event."""
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 1),
            payment_date=date(2026, 1, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            tfr_treasury_fund=False,
            events=(BonusEvent(date(2026, 1, 12), Decimal(120)),),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    initial = RunEvents(*variable_events(ctx))
    amounts = run_amounts(ctx, initial.totals)
    final, remaining = run_tfr_settlement(ctx, initial, amounts)
    assert final == initial
    assert remaining == amounts
    assert [
        entry.amount
        for entry in final.entries
        if entry.account is AccountKind.CASH_EARNINGS
    ] == [Decimal(120)]


@pytest.mark.parametrize("fund", [False, True])
def test_termination_settles_only_the_employer_quota(*, fund: bool) -> None:
    """The first month's TFR is paid and taxed only when kept by the employer."""
    end = date(2026, 1, 31)
    employee_fund = (
        PensionFundEnrolment(
            "COMETA", Decimal("0.012"), tfr_to_fund=True, young_member=False
        )
        if fund
        else NoPensionFund()
    )
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 1),
            payment_date=end,
            run=PayrollRun(RunKind.TERMINATION, 1, 2026),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2026, 1, 1), end),
            pension_fund=employee_fund,
            tfr_treasury_fund=False,
            events=(TerminationTFREvent(end, separate_tax_rate=Decimal("0.23")),),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    initial = RunEvents(*variable_events(ctx))
    events, remaining = run_tfr_settlement(
        ctx, initial, run_amounts(ctx, initial.totals)
    )
    # Art. 2120 c.c. and L. 297/1982: C3 pay divided by 13.5, less 0.5%
    # of the contribution base (EUR 2,158 after rounding to whole euros).
    quota = (Decimal("2158.26") / Decimal("13.5")).quantize(
        _CENT, ROUND_HALF_UP
    ) - Decimal(2158) * Decimal("0.005")
    expected = [] if fund else [quota]
    assert [
        entry.amount
        for entry in events.entries
        if entry.account is AccountKind.TFR_SETTLEMENT
    ] == expected
    assert [
        entry.amount
        for entry in events.entries
        if entry.account is AccountKind.SEPARATE_TAX
    ] == [(paid * Decimal("0.23")).quantize(_CENT, ROUND_HALF_UP) for paid in expected]
    assert remaining.amounts.apart_inps == 0
    assert events.totals.tfr_advances == ()
    assert any(
        d.reason_code == ("pension_fund_tfr" if fund else "tfr_due")
        for d in events.totals.decisions
    )
    assert {
        (issue.code, issue.blocks)
        for issue in events.totals.issues
        if issue.code == "tfr_settlement_pension_fund_tfr"
    } == ({("tfr_settlement_pension_fund_tfr", True)} if fund else set())


def _settle(
    *events: object,
    ccnl_id: str = "metalmeccanico-federmeccanica",
    level_code: str = "C3",
    paid_on: date = date(2026, 1, 31),
    tfr: TfrAccrual | None = None,
    ended_by: TerminationCause | None = TerminationCause.DISMISSAL,
) -> tuple[RunEvents, RunEvents]:
    """Settle the TFR of the termination run of a worker hired on 1 January.

    Returns:
        The events before and after the settlement.
    """
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 1),
            payment_date=paid_on,
            run=PayrollRun(RunKind.TERMINATION, 1, 2026),
            ccnl_id=ccnl_id,
            level_code=level_code,
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            seniority=SeniorityFact.since(
                date(2026, 1, 1), SenioritySource.EMPLOYMENT_CONTRACT
            ),
            employment_period=EmploymentPeriod(
                date(2026, 1, 1),
                date(2026, 1, 31),
                ended_by=ended_by,
                just_cause=None if ended_by is None else False,
                naspi_case=None if ended_by is None else NaspiCase.ORDINARY,
            ),
            tfr_treasury_fund=False,
            events=events,  # type: ignore[arg-type]
        ),
        bundled_repository(),
        bundled_policies(),
    )
    initial = RunEvents(*variable_events(ctx))
    run = run_amounts(ctx, initial.totals)
    if tfr is not None:
        run = replace(run, amounts=replace(run.amounts, tfr=tfr))
    return initial, run_tfr_settlement(ctx, initial, run)[0]


def _on_account(events: RunEvents, account: AccountKind) -> list[Decimal]:
    return [entry.amount for entry in events.entries if entry.account is account]


def test_an_advance_is_paid_and_kept_for_the_closing_state() -> None:
    """EUR 50 asked against the EUR 149 accrued in the month is paid whole."""
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 1),
            payment_date=date(2026, 1, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            tfr_treasury_fund=False,
            events=(TfrAdvanceEvent(date(2026, 1, 12), Decimal(50)),),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    initial = RunEvents(*variable_events(ctx))
    final, _ = run_tfr_settlement(ctx, initial, run_amounts(ctx, initial.totals))
    assert [paid.amount for paid in final.totals.tfr_advances] == [Decimal(50)]
    assert _on_account(final, AccountKind.TFR_SETTLEMENT) == [Decimal(50)]


def test_notice_and_award_take_the_rate_of_the_settled_tfr() -> None:
    """Art. 19 c. 2 TUIR: both are taxed at the 23% stated for the computed TFR."""
    end = date(2026, 1, 31)
    _, final = _settle(
        TerminationTFREvent(end, separate_tax_rate=Decimal("0.23")),
        NoticeIndemnityEvent(end),
        ArrearsEvent(end, Decimal(1000), on_termination=True),
    )
    notice = next(
        d for d in final.totals.decisions if d.reason_code == "taxed_at_tfr_rate"
    )
    assert notice.inputs["rate"] == Decimal("0.23")
    indemnity = notice.inputs["indemnity"]
    employee_inps = notice.inputs["employee_inps"]
    assert isinstance(indemnity, Decimal)
    assert isinstance(employee_inps, Decimal)
    assert 0 < employee_inps < indemnity
    assert notice.amount == ((indemnity - employee_inps) * Decimal("0.23")).quantize(
        _CENT, ROUND_HALF_UP
    )
    # EUR 1,000 less 9.49% employee INPS is EUR 905.10, at 23% EUR 208.17.
    award = next(
        d for d in final.totals.decisions if d.reason_code == "termination_award"
    )
    assert award.amount == Decimal("208.17")


def test_notice_tax_is_kept_when_the_caller_states_the_tfr_payout() -> None:
    """Nothing is computed for the TFR, yet the tax of the notice is posted."""
    end = date(2026, 1, 31)
    initial, final = _settle(
        TerminationTFREvent(end, Decimal(100), separate_tax_rate=Decimal("0.23")),
        NoticeIndemnityEvent(end),
    )
    added = final.totals.decisions[len(initial.totals.decisions) :]
    # The ordinary dismissal also owes the NASpI contribution.
    assert [d.reason_code for d in added] == ["taxed_at_tfr_rate", "due"]
    assert final.totals.issues == initial.totals.issues
    assert added[0].amount in _on_account(final, AccountKind.SEPARATE_TAX)


@pytest.mark.parametrize("official_rate", [None, Decimal("0.02")])
def test_late_tfr_of_a_stated_payout_keeps_its_notice_or_interest(
    official_rate: Decimal | None,
) -> None:
    """Commercio art. 255: due 45 days after 31 January, paid 30 April, 44 days late.

    Without the official rate there is only a notice; with 2% the interest is
    EUR 1,000 at 2% plus 2 points for 44 days of 365, that is EUR 4.82.
    """
    end = date(2026, 1, 31)
    initial, final = _settle(
        TerminationTFREvent(
            end,
            Decimal(1000),
            separate_tax_rate=Decimal("0.23"),
            official_rate=official_rate,
        ),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        paid_on=date(2026, 4, 30),
        # A resignation owes no NASpI: only the interest concerns the run.
        ended_by=TerminationCause.RESIGNATION,
    )
    added = [issue.code for issue in final.totals.issues[len(initial.totals.issues) :]]
    interest = final.items[len(initial.items) :]
    if official_rate is None:
        assert added == ["tfr_late_interest_rate_unstated"]
        assert interest == ()
    else:
        assert added == []
        assert [item.amount for item in interest] == [Decimal("4.82")]


def test_a_part_kept_by_the_employer_is_settled_without_the_pension_fund_gap() -> None:
    """Half of EUR 100 goes to the fund: the EUR 50 kept is paid in the settlement."""
    end = date(2026, 1, 31)
    _, final = _settle(
        TerminationTFREvent(end, separate_tax_rate=Decimal("0.23")),
        tfr=TfrAccrual(
            quota=Decimal(100), to_pension_fund=True, fund_share=Decimal("0.5")
        ),
    )
    assert _on_account(final, AccountKind.TFR_SETTLEMENT) == [Decimal(50)]


def test_an_open_question_alone_is_still_reported() -> None:
    """Without the cause of the end, only the NASpI notice is added to the run."""
    end = date(2026, 1, 31)
    initial, final = _settle(
        TerminationTFREvent(end, Decimal(100), separate_tax_rate=Decimal("0.23")),
        ended_by=None,
    )
    assert final.totals.decisions == initial.totals.decisions
    assert [
        issue.code for issue in final.totals.issues[len(initial.totals.issues) :]
    ] == ["naspi_dismissal_cause_unknown"]
