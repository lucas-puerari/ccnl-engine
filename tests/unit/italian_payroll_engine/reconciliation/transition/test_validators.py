"""Transition violations identify broken counters and carried recoveries."""

from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
    carried_item_id,
)
from italian_payroll_engine.irpef.prior.rules import PriorTotals, prior_decision
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.transition.validators import (
    _entry_total,
    _expected_step,
    check_carried_recovery_advance,
    check_credit_recovery_bounds,
    check_run_counters,
    check_ytd_continuity,
)
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.tax_credit.account.models import (
    SommaEsenteAccount,
    TrattamentoAccount,
)
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    OPENING,
    RUN_ID,
    YEAR,
    ResultBuilder,
    ledger_entry,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def test_missing_competence_run_reports_counter_violation() -> None:
    """The closing accrual must append the run once."""
    result = ResultBuilder().build()
    opening = replace(OPENING, accrual=result.closing_state.accrual)
    (violation,) = check_run_counters(result, opening)
    assert violation.invariant_id == InvariantCode.RUN_COUNTERS_ADVANCE
    assert violation.message == f"competence run '{RUN_ID}' not closed once"


def test_missing_payment_reports_counter_violation() -> None:
    """The closing cash state must append the payment once."""
    result = ResultBuilder().build()
    cash = replace(result.closing_state.cash, payments=())
    result = replace(result, closing_state=replace(result.closing_state, cash=cash))
    (violation,) = check_run_counters(result, OPENING)
    assert violation.invariant_id == InvariantCode.RUN_COUNTERS_ADVANCE
    assert violation.message == f"payment of run '{RUN_ID}' not closed once"


def test_wrong_carried_installment_reports_expected_and_actual() -> None:
    """A 120 euro plan over ten installments requires 12, not 7 euros."""
    plan = RecoveryPlan("somma_esente", Decimal(120), Decimal(12), 10, 0)
    obligation = RecoveryObligation(2025, plan)
    opening = replace(
        OPENING,
        cash=replace(
            OPENING.cash, obligations=EmploymentObligations(recoveries=(obligation,))
        ),
    )
    entry = ledger_entry(
        "recovery", AccountKind.CREDIT_RECOVERIES, Decimal(7)
    ).model_copy(update={"entry_id": carried_item_id(obligation, str(RUN_ID))})
    result = ResultBuilder(ledger_entries=(entry,)).build()
    advanced = replace(obligation, plan=replace(plan, installments_posted=1))
    cash = replace(
        result.closing_state.cash,
        obligations=EmploymentObligations(recoveries=(advanced,)),
    )
    result = replace(result, closing_state=replace(result.closing_state, cash=cash))
    (violation,) = check_carried_recovery_advance(result, opening)
    assert violation.invariant_id == InvariantCode.CARRIED_RECOVERY_ADVANCE
    assert violation.expected == Decimal(12)
    assert violation.actual == Decimal(7)
    assert violation.message == (
        "carried recovery of 2025 did not post its installment 12"
    )


def test_unadvanced_carried_recovery_reports_violation() -> None:
    """Posting an installment also advances the closing recovery plan."""
    plan = RecoveryPlan("somma_esente", Decimal(120), Decimal(12), 10, 0)
    obligation = RecoveryObligation(2025, plan)
    obligations = EmploymentObligations(recoveries=(obligation,))
    opening = replace(OPENING, cash=replace(OPENING.cash, obligations=obligations))
    entry = ledger_entry(
        "recovery", AccountKind.CREDIT_RECOVERIES, Decimal(12)
    ).model_copy(update={"entry_id": carried_item_id(obligation, str(RUN_ID))})
    result = ResultBuilder(ledger_entries=(entry,)).build()
    cash = replace(result.closing_state.cash, obligations=obligations)
    result = replace(result, closing_state=replace(result.closing_state, cash=cash))
    (violation,) = check_carried_recovery_advance(result, opening)
    assert violation.invariant_id == InvariantCode.CARRIED_RECOVERY_ADVANCE
    assert violation.message == "carried recoveries not advanced by one installment"


def test_a_full_carried_recovery_clears_the_plan_on_termination() -> None:
    """The residual is 120 less three 12-euro installments; nothing is carried."""
    plan = RecoveryPlan("somma_esente", Decimal(120), Decimal(12), 10, 3)
    obligation = RecoveryObligation(2025, plan)
    residual = Decimal(120 - 3 * 12)
    assert _expected_step(obligation, residual) == (residual, None)
    assert _expected_step(obligation, Decimal(12)) == (
        Decimal(12),
        replace(obligation, plan=replace(plan, installments_posted=4)),
    )
    opening = replace(
        OPENING,
        cash=replace(
            OPENING.cash, obligations=EmploymentObligations(recoveries=(obligation,))
        ),
    )
    run = PayrollRun(run_kind=RunKind.TERMINATION, month=1, year=YEAR)
    entry = ledger_entry(
        "recovery", AccountKind.CREDIT_RECOVERIES, residual
    ).model_copy(update={"entry_id": carried_item_id(obligation, run.run_id)})
    result = replace(ResultBuilder(ledger_entries=(entry,)).build(), run=run)
    assert check_carried_recovery_advance(result, opening) == []


def test_entry_total_returns_decimal_zero_without_matching_entries() -> None:
    """An unrelated posting contributes nothing to the requested amount."""
    entry = ledger_entry("salary", AccountKind.CASH_EARNINGS, Decimal(200))
    result = ResultBuilder(ledger_entries=(entry,)).build()
    total = _entry_total(result, {"missing"})
    assert isinstance(total, Decimal)
    assert total == Decimal(0)


def test_ytd_gross_violation_reports_opening_plus_cash_earnings() -> None:
    """Opening gross of 10 plus 3 cash earnings must close at 13, not 3."""
    opening = replace(
        OPENING,
        cash=replace(
            OPENING.cash,
            earnings=replace(OPENING.cash.earnings, gross=Decimal(10)),
        ),
    )
    result = ResultBuilder(
        closing_gross=Decimal(3),
        closing_inps=Decimal(0),
        ledger_entries=(ledger_entry("salary", AccountKind.CASH_EARNINGS, Decimal(3)),),
    ).build()
    assert check_ytd_continuity(result, opening) == [
        ReconciliationViolation(
            invariant_id=InvariantCode.YTD_CONTINUITY,
            message="gross_ytd not correctly accumulated from ledger",
            expected=Decimal(13),
            actual=Decimal(3),
        )
    ]


def test_ytd_inps_violation_reports_opening_plus_employee_contributions() -> None:
    """Opening INPS of 10 plus 3 employee contributions must close at 13."""
    opening = replace(
        OPENING,
        cash=replace(
            OPENING.cash,
            earnings=replace(OPENING.cash.earnings, inps_employee=Decimal(10)),
        ),
    )
    entries = (
        ledger_entry("employee_inps", AccountKind.EMPLOYEE_CONTRIBUTIONS, Decimal(3)),
        ledger_entry("employer_inps", AccountKind.EMPLOYER_CONTRIBUTIONS, Decimal(8)),
    )
    result = ResultBuilder(
        closing_gross=Decimal(0), closing_inps=Decimal(12), ledger_entries=entries
    ).build()
    (violation,) = check_ytd_continuity(result, opening)
    assert violation.invariant_id == InvariantCode.YTD_CONTINUITY
    assert violation.expected == Decimal(13)
    assert violation.actual == Decimal(12)
    assert (
        violation.message == "inps_employee_ytd not correctly accumulated from ledger"
    )


def test_ytd_surtax_excludes_730_and_refunds_and_includes_prior_withholding() -> None:
    """Opening 10 plus payroll 18 less refund 4 plus prior withholding 3 is 27."""
    opening = replace(
        OPENING,
        cash=replace(OPENING.cash, tax=replace(OPENING.cash.tax, surtax=Decimal(10))),
    )
    entries = (
        ledger_entry("regional_surtax", AccountKind.SURTAX, Decimal(18)).model_copy(
            update={"remittance_code": "3802"}
        ),
        ledger_entry("form730_regional", AccountKind.SURTAX, Decimal(6)).model_copy(
            update={"remittance_code": "3803"}
        ),
        ledger_entry("municipal_refund", AccountKind.SURTAX_REFUNDS, Decimal(4)),
    )
    result = ResultBuilder(
        closing_gross=Decimal(0), closing_inps=Decimal(0), ledger_entries=entries
    ).build()
    decision = prior_decision(
        PriorTotals(taxable=Decimal(60), regional_surtax=Decimal(3)), YEAR
    )
    assert decision is not None
    closing = result.closing_state
    cash = replace(closing.cash, tax=replace(closing.cash.tax, surtax=Decimal(27)))
    result = replace(
        result, closing_state=replace(closing, cash=cash), decisions=(decision,)
    )
    assert check_ytd_continuity(result, opening) == []

    # Closing at 31 omits the 4-euro refund.
    wrong_cash = replace(cash, tax=replace(cash.tax, surtax=Decimal(31)))
    wrong_result = replace(result, closing_state=replace(closing, cash=wrong_cash))
    assert check_ytd_continuity(wrong_result, opening) == [
        ReconciliationViolation(
            invariant_id=InvariantCode.YTD_CONTINUITY,
            message="surtax_ytd not correctly accumulated from ledger",
            expected=Decimal(27),
            actual=Decimal(31),
        )
    ]


def test_ytd_net_credits_add_prior_payments_and_subtract_run_recoveries() -> None:
    """Trattamento closes at 17 + 5 - 7 = 15, somma esente at 29 + 4 - 9 = 24."""
    opening = replace(
        OPENING,
        cash=replace(
            OPENING.cash,
            trattamento=TrattamentoAccount(Decimal(20), Decimal(3)),
            somma_esente=SommaEsenteAccount(Decimal(30), Decimal(1)),
        ),
    )
    run = PayrollRun(run_kind=RunKind.TERMINATION, month=1, year=YEAR)
    entries = tuple(
        ledger_entry(
            entry_id, AccountKind.CREDIT_RECOVERIES, Decimal(amount)
        ).model_copy(update={"entry_id": entry_id})
        for entry_id, amount in (
            (f"tratt_integ_recovery_{YEAR}-01-termination", 7),
            (f"somma_esente_recovery_{YEAR}-01-termination", 9),
        )
    )
    result = ResultBuilder(
        closing_gross=Decimal(0), closing_inps=Decimal(0), ledger_entries=entries
    ).build()
    decision = prior_decision(
        PriorTotals(
            taxable=Decimal(60), trattamento_paid=Decimal(5), somma_esente=Decimal(4)
        ),
        YEAR,
    )
    assert decision is not None
    closing = result.closing_state
    cash = replace(
        closing.cash,
        trattamento=TrattamentoAccount(Decimal(25), Decimal(10)),
        somma_esente=SommaEsenteAccount(Decimal(34), Decimal(10)),
    )
    result = replace(
        result,
        run=run,
        closing_state=replace(closing, cash=cash),
        decisions=(decision,),
    )
    assert check_ytd_continuity(result, opening) == []

    # Recovering 9 instead of 10 leaves 25 - 9 = 16; recovering 11 leaves 34 - 11 = 23.
    wrong_cash = replace(
        cash,
        trattamento=TrattamentoAccount(Decimal(25), Decimal(9)),
        somma_esente=SommaEsenteAccount(Decimal(34), Decimal(11)),
    )
    wrong_result = replace(result, closing_state=replace(closing, cash=wrong_cash))
    violations = check_ytd_continuity(wrong_result, opening)
    assert len(violations) == 2
    assert set(violations) == {
        ReconciliationViolation(
            invariant_id=InvariantCode.YTD_CONTINUITY,
            message="trattamento net credit not correctly accumulated from ledger",
            expected=Decimal(15),
            actual=Decimal(16),
        ),
        ReconciliationViolation(
            invariant_id=InvariantCode.YTD_CONTINUITY,
            message="somma_esente net credit not correctly accumulated from ledger",
            expected=Decimal(24),
            actual=Decimal(23),
        ),
    }


@pytest.mark.parametrize(
    ("recovered", "broken"),
    [("-0.01", True), ("0", False), ("100", False), ("100.01", True)],
)
@pytest.mark.parametrize("name", ["trattamento", "somma_esente"])
def test_a_credit_recovered_outside_what_was_paid_is_reported(
    name: str, recovered: str, *, broken: bool
) -> None:
    """A credit of 100 euro can be taken back from nothing to all of it.

    The accounts refuse such amounts themselves; the check is there for a
    state that did not pass through them, so it is given one here.
    """
    sound = SimpleNamespace(recognized=Decimal(50), recovered=Decimal(50))
    accounts = {"trattamento": sound, "somma_esente": sound}
    accounts[name] = SimpleNamespace(
        recognized=Decimal(100), recovered=Decimal(recovered)
    )
    state = SimpleNamespace(
        closing_state=SimpleNamespace(cash=SimpleNamespace(**accounts))
    )
    expected = ReconciliationViolation(
        invariant_id=InvariantCode.CREDIT_RECOVERY_BOUNDS,
        message=(
            f"{name} recovered outside [0, recognized]: "
            f"recovered={recovered}, recognized=100"
        ),
        expected=Decimal(100),
        actual=Decimal(recovered),
    )
    found = check_credit_recovery_bounds(cast("PeriodResult", state))
    assert found == ([expected] if broken else [])
