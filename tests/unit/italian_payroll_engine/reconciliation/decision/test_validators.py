"""Decision invariant violations retain their diagnostic amounts and identity."""

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.account.models import (
    FringeYtd,
    RegimeCapAccount,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.decision.validators import (
    _check_cap_chain,
    _check_pdr_cap,
    _eligibility_violations,
    check_decision_provenance,
    check_substitute_tax_eligibility,
    check_substitute_tax_plafond,
)
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
    RunFacts,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    OPENING,
    ResultBuilder,
    ledger_entry,
)


def _decision(
    capability: str, inputs: dict[str, Decimal | str], amount: str = "0"
) -> CalculationDecision:
    return CalculationDecision(
        capability=capability,
        status=CalculationStatus.FINAL,
        reason_code="decided",
        rule="rule",
        rule_version="1",
        inputs=inputs,
        amount=Decimal(amount),
    )


def test_eligible_amount_above_remaining_cap() -> None:
    """The available cap, not the annual cap, bounds the eligible amount."""
    decision = _decision(
        "night_substitute_tax",
        {
            "annual_cap": Decimal(100),
            "cap_available": Decimal(40),
            "eligible_amount": Decimal(50),
        },
    )
    assert _check_cap_chain([decision], Decimal(60)) == [
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_PLAFOND,
            "night_substitute_tax eligible amount exceeds the cap left",
            Decimal(40),
            Decimal(50),
        )
    ]


def test_pdr_advance_mismatch() -> None:
    """The closing PdR account must include the current eligible amount."""
    result = ResultBuilder().build()
    result = replace(
        result,
        decisions=(_decision("bonus_pdr", {"eligible_amount": Decimal(20)}),),
        closing_state=replace(
            result.closing_state,
            cash=replace(result.closing_state.cash, fringe=FringeYtd(pdr=Decimal(15))),
        ),
    )
    assert _check_pdr_cap(result, OPENING, RunFacts()) == [
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_PLAFOND,
            "fringe.pdr not advanced by the PdR eligible amount",
            Decimal(20),
            Decimal(15),
        )
    ]


@pytest.mark.parametrize("cap", [15, 20], ids=["exceeded", "exactly_reached"])
def test_pdr_limit_exceeded(cap: int) -> None:
    """An otherwise correct advance still must stay within the PdR limit."""
    result = ResultBuilder().build()
    result = replace(
        result,
        decisions=(_decision("bonus_pdr", {"eligible_amount": Decimal(20)}),),
        closing_state=replace(
            result.closing_state,
            cash=replace(result.closing_state.cash, fringe=FringeYtd(pdr=Decimal(20))),
        ),
    )
    violations = _check_pdr_cap(result, OPENING, RunFacts(pdr_cap=Decimal(cap)))
    if cap == 20:
        assert violations == []
        return
    assert violations == [
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_PLAFOND,
            "fringe.pdr 20 exceeds the PdR limit 15",
            Decimal(15),
            Decimal(20),
        )
    ]


@pytest.mark.parametrize(
    ("eligible", "tax"), [(10, "0"), (0, "3")], ids=["eligible_amount", "tax_only"]
)
def test_ineligible_regime_with_eligible_amount(eligible: int, tax: str) -> None:
    """A non-eligible regime cannot have an eligible amount or substitute tax."""
    decision = _decision(
        "night_substitute_tax",
        {"eligibility": "ineligible", "eligible_amount": Decimal(eligible)},
        tax,
    )
    assert _eligibility_violations(decision) == [
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_ELIGIBILITY,
            f"night_substitute_tax is ineligible but taxes {eligible} "
            "at the substitute rate",
            Decimal(0),
            Decimal(eligible),
        )
    ]


def test_tax_without_eligible_amount() -> None:
    """A PdR decision cannot post tax on a zero eligible amount."""
    decision = _decision("bonus_pdr", {"eligible_amount": Decimal(0)}, "3")
    assert _eligibility_violations(decision) == [
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_ELIGIBILITY,
            "bonus_pdr posts substitute tax on no eligible amount",
            Decimal(0),
            Decimal(3),
        )
    ]


@pytest.mark.parametrize("decided", [Decimal(2), None], ids=["partial", "unexplained"])
def test_posted_substitute_tax_differs_from_decision(decided: Decimal | None) -> None:
    """The ledger total must match the sum of decision amounts."""
    result = ResultBuilder(
        ledger_entries=(ledger_entry("tax", AccountKind.SUBSTITUTE_TAX, Decimal(4)),)
    ).build()
    if decided is not None:
        result = replace(
            result,
            decisions=(
                _decision("bonus_pdr", {"eligible_amount": Decimal(20)}, str(decided)),
            ),
        )
    violations = check_substitute_tax_eligibility(result)
    assert violations == [
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_ELIGIBILITY,
            "SUBSTITUTE_TAX total differs from the decided substitute tax",
            Decimal(0) if decided is None else decided,
            Decimal(4),
        )
    ]
    assert isinstance(violations[0].expected, Decimal)


def test_cap_available_must_account_for_the_previous_eligible_decision() -> None:
    """After 60 of an annual cap of 100 only 40 remains, not the original 100."""
    first = _decision(
        "night_substitute_tax",
        {
            "annual_cap": Decimal(100),
            "cap_available": Decimal(100),
            "eligible_amount": Decimal(60),
        },
    )
    next_decision = replace(
        first,
        inputs={
            "annual_cap": Decimal(100),
            "cap_available": Decimal(100),
            "eligible_amount": Decimal(20),
        },
    )
    assert _check_cap_chain([first, next_decision], Decimal(0)) == [
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_PLAFOND,
            "night_substitute_tax cap_available disagrees with the cap",
            Decimal(40),
            Decimal(100),
        ),
    ]


def test_work_time_cap_does_not_advance_without_a_decision() -> None:
    """With no eligible supplement, opening use of EUR 60 must still be EUR 60."""
    opening = replace(
        OPENING,
        cash=replace(OPENING.cash, work_time_regime=RegimeCapAccount(Decimal(60))),
    )
    result = ResultBuilder().build()
    closing = replace(
        result.closing_state,
        cash=replace(
            result.closing_state.cash, work_time_regime=RegimeCapAccount(Decimal(61))
        ),
    )
    assert check_substitute_tax_plafond(
        replace(result, closing_state=closing), opening, RunFacts()
    ) == [
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_PLAFOND,
            "work_time_regime.used not advanced by the eligible amounts",
            Decimal(60),
            Decimal(61),
        ),
    ]


def test_a_balanced_cap_advance_still_cannot_exceed_the_annual_cap() -> None:
    """An advance to 101 is invalid even though opening 100 plus this run's 1 is 101."""
    decision = _decision(
        "night_substitute_tax",
        {
            "annual_cap": Decimal(100),
            "cap_available": Decimal(0),
            "eligible_amount": Decimal(1),
        },
    )
    opening = replace(
        OPENING,
        cash=replace(OPENING.cash, work_time_regime=RegimeCapAccount(Decimal(100))),
    )
    result = ResultBuilder().build()
    closing = replace(
        result.closing_state,
        cash=replace(
            result.closing_state.cash, work_time_regime=RegimeCapAccount(Decimal(101))
        ),
    )
    result = replace(result, closing_state=closing, decisions=(decision,))
    assert check_substitute_tax_plafond(result, opening, RunFacts()) == [
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_PLAFOND,
            "work_time_regime.used 101 exceeds the annual cap 100",
            Decimal(100),
            Decimal(101),
        ),
        ReconciliationViolation(
            InvariantCode.SUBSTITUTE_TAX_PLAFOND,
            "night_substitute_tax eligible amount exceeds the cap left",
            Decimal(0),
            Decimal(1),
        ),
    ]


def test_successive_decisions_can_use_the_full_remaining_cap() -> None:
    """Starting at 20, uses of 30 and 50 exactly fill the annual cap of 100."""
    first = _decision(
        "night_substitute_tax",
        {
            "annual_cap": Decimal(100),
            "cap_available": Decimal(80),
            "eligible_amount": Decimal(30),
        },
    )
    second = replace(
        first,
        inputs={
            "annual_cap": Decimal(100),
            "cap_available": Decimal(50),
            "eligible_amount": Decimal(50),
        },
    )
    opening = replace(
        OPENING,
        cash=replace(OPENING.cash, work_time_regime=RegimeCapAccount(Decimal(20))),
    )
    closing = replace(
        OPENING,
        cash=replace(OPENING.cash, work_time_regime=RegimeCapAccount(Decimal(100))),
    )
    result = replace(
        ResultBuilder().build(), decisions=(first, second), closing_state=closing
    )
    assert check_substitute_tax_plafond(result, opening, RunFacts()) == []


def test_uncapped_regime_does_not_spend_the_work_time_cap() -> None:
    """An eligible renewal supplement has no work-time cap to draw down."""
    decision = _decision(
        "rinnovo_substitute_tax",
        {"eligibility": "eligible", "eligible_amount": Decimal(20)},
        "1",
    )
    result = replace(ResultBuilder().build(), decisions=(decision,))
    assert check_substitute_tax_plafond(result, OPENING, RunFacts()) == []


@pytest.mark.parametrize(
    ("capability", "inputs", "amount"),
    [
        pytest.param(
            "night_substitute_tax",
            {"eligibility": "eligible", "eligible_amount": Decimal(20)},
            Decimal(2),
            id="eligible_regime_tax",
        ),
        pytest.param(
            "bonus_pdr", {"eligible_amount": Decimal(0)}, Decimal(0), id="zero_pdr_tax"
        ),
        pytest.param("bonus_pdr", {}, None, id="amount_and_input_defaults"),
        pytest.param(
            "night_substitute_tax",
            {"eligibility": "ineligible", "eligible_amount": Decimal(0)},
            Decimal(0),
            id="ineligible_regime_without_tax",
        ),
    ],
)
def test_decision_without_ineligible_tax_passes_eligibility(
    capability: str, inputs: dict[str, Decimal | str], amount: Decimal | None
) -> None:
    """Allow eligible tax and decisions that take no tax on a nil eligible amount."""
    decision = replace(_decision(capability, inputs), amount=amount)
    assert _eligibility_violations(decision) == []


@pytest.mark.parametrize(
    ("status", "rule", "version", "expected"),
    [
        pytest.param(CalculationStatus.FINAL, " ", "1", True, id="missing_rule"),
        pytest.param(CalculationStatus.FINAL, "rule", " ", True, id="missing_version"),
        pytest.param(CalculationStatus.FINAL, "rule", "1", False, id="complete"),
        pytest.param(CalculationStatus.PROVISIONAL, " ", " ", False, id="not_final"),
    ],
)
def test_final_decisions_require_rule_and_version(
    status: CalculationStatus, rule: str, version: str, expected: bool
) -> None:
    """Only final decisions must identify both parts of their rule provenance."""
    decision = replace(
        _decision("night_substitute_tax", {}),
        status=status,
        rule=rule,
        rule_version=version,
    )
    result = replace(ResultBuilder().build(), decisions=(decision,))
    assert [v.invariant_id for v in check_decision_provenance(result)] == (
        [InvariantCode.DECISION_PROVENANCE] if expected else []
    )
