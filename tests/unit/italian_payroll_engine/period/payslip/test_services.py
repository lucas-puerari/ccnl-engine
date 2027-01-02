"""The withholding of ferie taken in excess against the pay of the run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError, OutOfScopeError
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import CompetencePeriod, LeaveSettlementItem
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.payslip.services import (
    check_absences_within_pay,
    check_excess_leave_within_pay,
    run_facts,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)


def _item(amount: str) -> LeaveSettlementItem:
    return LeaveSettlementItem(
        item_id="leave_ferie",
        competence_period=CompetencePeriod(year=2026, month=5),
        payment_date=date(2026, 5, 27),
        quantity=Decimal(1),
        amount=Decimal(amount),
        source="test",
    )


def test_more_than_the_pay_is_refused() -> None:
    """300 withheld from a pay that falls 50 short of it."""
    items = (_item("-200"), _item("80"), _item("-100"))
    with pytest.raises(OutOfScopeError) as error:
        check_excess_leave_within_pay(items, Decimal(-50))
    assert (error.value.reason, error.value.feature) == ("negative_net", "net_pay")
    assert "(300) are more than the pay of the run by 50" in str(error.value)
    assert error.value.remediation == (
        "agree with the worker how the uncovered amount is settled, or state "
        "EmploymentPeriod.recover_excess_ferie False to waive it"
    )


def test_zero_leave_does_not_change_withheld_amount_in_error() -> None:
    """Only negative leave amounts contribute to the reported withholding."""
    with pytest.raises(OutOfScopeError) as error:
        check_excess_leave_within_pay((_item("-1"), _item("0.00")), Decimal(-1))
    assert "withheld (1)" in str(error.value)


@pytest.mark.parametrize(
    ("amount", "pay"), [("-200", "0"), ("200", "-50"), ("0", "-50")]
)
def test_what_is_left_to_the_other_checks(amount: str, pay: str) -> None:
    """A pay that covers it, or a run that withholds no ferie."""
    check_excess_leave_within_pay((_item(amount),), Decimal(pay))


def test_unpaid_absences_default_to_invalid_input() -> None:
    """Excess unpaid deductions alone are an invalid input, not sickness."""
    entry = LedgerEntry(
        entry_id="entry",
        competence_period=CompetencePeriod(year=2026, month=5),
        payment_date=date(2026, 5, 27),
        pay_item_id="item",
        pay_item_kind="base_salary_earning",
        account=AccountKind.EMPLOYEE_DEDUCTIONS,
        amount=Decimal(101),
    )
    with pytest.raises(InvalidInputError) as error:
        check_absences_within_pay((entry,), Decimal(100))
    assert error.value.feature == "absence"


@pytest.mark.parametrize("deductions", [99, 100, 101])
def test_mixed_sickness_deductions_over_pay_have_the_sickness_reason(
    deductions: int,
) -> None:
    """Mixed quotas require manual settlement only above the pay itself."""
    entry = LedgerEntry(
        entry_id="deduction",
        competence_period=CompetencePeriod(year=2026, month=5),
        payment_date=date(2026, 5, 27),
        pay_item_id="unpaid_absence",
        pay_item_kind="absence_deduction",
        account=AccountKind.EMPLOYEE_DEDUCTIONS,
        amount=Decimal(deductions),
    )
    if deductions <= 100:
        check_absences_within_pay((entry,), Decimal(100), with_sickness=True)
    else:
        with pytest.raises(
            OutOfScopeError,
            match=r"sick days and unpaid absences deduct 101, "
            r"more than the pay of the run \(100\)",
        ) as error:
            check_absences_within_pay((entry,), Decimal(100), with_sickness=True)
        assert error.value.feature == "absence"
        assert error.value.reason == "sickness_with_unpaid_absence"
        assert (
            error.value.remediation == "compute the deductions of this month manually"
        )


@pytest.mark.parametrize(
    ("ceiling_applies", "expected_ceiling"), [(True, Decimal(100000)), (False, None)]
)
@pytest.mark.parametrize("withholding_agent", [True, False])
def test_run_facts_preserve_inputs_and_applicable_ceiling(
    ceiling_applies: bool,
    expected_ceiling: Decimal | None,
    withholding_agent: bool,
) -> None:
    """Reconciliation receives each supplied fact and the applicable massimale."""
    employment = EmploymentPeriod(date(2026, 1, 1))
    request = period(commercio_l4(employment), 5).calculation_request()
    context = build_context(request, bundled_repository(), bundled_policies())
    rules = context.contract.year_rules
    assert rules.inps is not None
    rules = rules.model_copy(
        update={"inps": rules.inps.model_copy(update={"ceiling": Decimal(100000)})}
    )
    window = AccrualWindow(date(2026, 1, 1), date(2026, 1, 1), date(2026, 12, 31))
    accrual = ExtraMonthAccrual(ExtraMonthKind.THIRTEENTH, window, 5)
    facts = run_facts(
        request,
        rules,
        ivs_ceiling_applies=ceiling_applies,
        pdr_cap=Decimal(5000),
        accruals=(accrual,),
        projected_taxable=Decimal(30000),
        withholding_agent=withholding_agent,
    )
    assert facts.employment_period == employment
    assert facts.ivs_ceiling == expected_ceiling
    assert facts.pdr_cap == Decimal(5000)
    assert facts.accruals == (accrual,)
    assert facts.projected_taxable == Decimal(30000)
    assert facts.withholding_agent is withholding_agent
