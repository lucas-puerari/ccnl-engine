"""Deductions the trattamento integrativo compares with the gross tax.

D.L. 3/2020 art. 1 c. 1, second and third periods (Normattiva, in force on
6 October 2026,
https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legge:2020-02-05;3~art1!vig=2026-10-06):
above 15,000 and up to 28,000 EUR the credit is due "a
condizione che la somma delle detrazioni di cui agli articoli 12 e 13, comma
1, [...] sia di ammontare superiore all'imposta lorda", and equals "la
differenza tra la somma delle detrazioni ivi elencate e l'imposta lorda",
"comunque non superiore a 1.200 euro".  The ulteriore detrazione of L.
207/2024 art. 1 c. 6 is not in the list.

Reddito complessivo 20,000 EUR, full year 2026:

- imposta lorda (art. 11 TUIR, 23% up to 28,000): 20,000 x 0.23 = 4,600.00;
- art. 13 c. 1 lett. b TUIR (Normattiva, in force on 6 October 2026,
  https://www.normattiva.it/uri-res/N2Ls?urn:nir:presidente.repubblica:decreto:1986-12-22;917~art13!vig=2026-10-06):
  1,910 + 1,190 x (28,000 - 20,000) / 13,000,
  the ratio truncated to 0.6153 (c. 6): 1,910 + 732.21 = 2,642.21.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.irpef.net.rules import CapacityTest, NetIrpef
from italian_payroll_engine.tax_credit.models import TrattamentoIntegrativoRules
from italian_payroll_engine.tax_credit.recovery.models import (
    InstallmentRun,
    RecoveryPlan,
)
from italian_payroll_engine.tax_credit.rules import CreditOutcome
from italian_payroll_engine.tax_credit.trattamento_integrativo.rules import (
    increment_reading_open,
    resolve_trattamento,
)
from tests.unit.italian_payroll_engine.builders import make_year_rules

_D = Decimal
_INCOME = _D(20_000)
_GROSS = _D("4600.00")
_ART13 = _D("2642.21")
_RULES = make_year_rules().model_copy(
    update={
        "trattamento_integrativo": TrattamentoIntegrativoRules(
            threshold_mid=_D(15_000), threshold_upper=_D(28_000), max_amount=_D(1200)
        )
    }
)


def _annual(family: Decimal, ulteriore: Decimal) -> NetIrpef:
    return NetIrpef(
        gross=_GROSS,
        work_deduction=_ART13,
        family_deductions=family,
        ulteriore=CreditOutcome(ulteriore, "full_amount"),
    )


@pytest.mark.parametrize(
    ("family", "ulteriore", "expected", "reason"),
    [
        # 2,642.21 alone does not exceed 4,600.00.
        (_D(0), _D(0), _D("0.00"), "deductions_not_above_irpef"),
        # 2,642.21 + 2,500.00 - 4,600.00 = 542.21.
        (_D(2500), _D(0), _D("542.21"), "deductions_above_irpef"),
        # 2,642.21 + 3,500.00 - 4,600.00 = 1,542.21, capped at 1,200.
        (_D(3500), _D(0), _D("1200.00"), "deductions_above_irpef"),
        # 2,642.21 + 1,500.00 = 4,142.21 <= 4,600.00: the 1,000 ulteriore
        # detrazione, not in the list, does not make the credit due.
        (_D(1500), _D(1000), _D("0.00"), "deductions_not_above_irpef"),
    ],
)
def test_family_deductions_enter_the_sum_and_ulteriore_does_not(
    family: Decimal, ulteriore: Decimal, expected: Decimal, reason: str
) -> None:
    """The annual credit is art. 12 + art. 13 c. 1 less the gross tax."""
    _, _, _, decisions = resolve_trattamento(
        _INCOME, _annual(family, ulteriore), _RULES, _D(0), 12, run=InstallmentRun()
    )
    decision = decisions[0]

    assert decision.amount == expected
    assert decision.reason_code == reason
    assert decision.inputs["relevant_deductions"] == _ART13 + family


def test_component_carries_the_annual_credit_only_when_due() -> None:
    """A credit of 542.21 is traced; no credit leaves no component."""
    _, due, _, decisions = resolve_trattamento(
        _INCOME, _annual(_D(2500), _D(0)), _RULES, _D(0), 12, run=InstallmentRun()
    )
    _, none, _, _ = resolve_trattamento(
        _INCOME, _annual(_D(0), _D(0)), _RULES, _D(0), 12, run=InstallmentRun()
    )

    assert due is not None
    assert due.amount == _D("542.21")
    assert due.rule_id
    assert none is None
    assert decisions[0].inputs["taxable_income"] == _INCOME


def test_a_plan_in_force_takes_its_installment_not_the_balance() -> None:
    """A recovery of 240.00 in eight installments posts 30.00 on the run.

    The annual credit due (542.21) would otherwise be paid over the slots:
    the plan in force decides the run, not the balance (D.L. 3/2020 art. 1
    c. 3, eight installments above 60 EUR).
    """
    plan = RecoveryPlan(
        kind="trattamento_integrativo",
        original_amount=_D("240.00"),
        installment_amount=_D("30.00"),
        installments_total=8,
        installments_posted=2,
    )
    period, _, next_plan, decisions = resolve_trattamento(
        _INCOME,
        _annual(_D(2500), _D(0)),
        _RULES,
        _D(0),
        12,
        plan,
        run=InstallmentRun(),
    )

    assert period == _D("-30.00")
    assert next_plan is not None
    assert next_plan.installments_posted == 3
    assert decisions[0].inputs["recovery_in_progress"] == "true"


def test_the_credit_up_to_15000_follows_the_days_of_the_year() -> None:
    """Up to 15,000 EUR the 1,200 EUR are rapportati al periodo di lavoro.

    D.L. 3/2020 art. 1 c. 1, first period: income 10,000, gross tax
    10,000 x 0.23 = 2,300.00 above the art. 13 deduction less 75: the
    credit is due in full over a year and in proportion over half of it.
    """
    annual = NetIrpef(
        gross=_D("2300.00"),
        work_deduction=_D("1955.00"),
        family_deductions=_D(0),
        ulteriore=CreditOutcome(_D(0), "full_amount"),
    )
    full = resolve_trattamento(
        _D(10_000), annual, _RULES, _D(0), 1, run=InstallmentRun()
    )[3][0].amount
    half = resolve_trattamento(
        _D(10_000), annual, _RULES, _D(0), 1, None, 182, run=InstallmentRun()
    )[3][0].amount

    assert full == _D("1200.00")
    assert half is not None
    assert _D(0) < half < _D("1200.00")


def test_the_decision_states_every_input_of_the_credit() -> None:
    """Taxable, gross tax, both deductions, their sum, days, plan, period."""
    period, component, _, decisions = resolve_trattamento(
        _INCOME, _annual(_D(2500), _D(0)), _RULES, _D(0), 12, run=InstallmentRun()
    )

    assert dict(decisions[0].inputs) == {
        "taxable_income": _INCOME,
        "irpef_gross": _GROSS,
        "work_deduction": _ART13,
        "family_deductions": _D(2500),
        "relevant_deductions": _ART13 + _D(2500),
        "substitute_income": _D(0),
        "tested_irpef_gross": _GROSS,
        "tested_work_deduction": _ART13,
        "eligible_work_days": "365",
        "recovery_in_progress": "false",
        "period_amount": period,
    }
    assert component is not None
    assert component.fonte == "Art. 1 D.L. 3/2020 (L. 207/2024)"


def test_two_slots_left_share_the_credit_still_due() -> None:
    """542.21 over the two slots left: 271.11 on this run."""
    period, *_ = resolve_trattamento(
        _INCOME, _annual(_D(2500), _D(0)), _RULES, _D(0), 2, run=InstallmentRun()
    )

    assert period == _D("271.11")


@pytest.mark.parametrize(
    ("adjustment", "remaining", "paid", "amount"),
    [
        (False, 4, "342.21", "50.00"),  # 200 due over the four slots left.
        (True, 4, "342.21", "0"),  # Left to the four regular runs.
        (True, 2, "342.21", "0"),
        (True, 1, "342.21", "200.00"),  # The conguaglio settles the balance.
        (True, 4, "582.21", "-40.00"),  # An excess comes back at once.
    ],
)
def test_an_adjustment_takes_no_share_while_regular_runs_are_left(
    *, adjustment: bool, remaining: int, paid: str, amount: str
) -> None:
    """Of an annual credit of 542.21, a run that has no slot pays no share."""
    period, _, plan, decisions = resolve_trattamento(
        _INCOME,
        _annual(_D(2500), _D(0)),
        _RULES,
        _D(paid),
        remaining,
        run=InstallmentRun(adjustment=adjustment),
    )

    assert period == _D(amount)
    assert plan is None
    assert decisions[0].amount == _D("542.21")
    assert decisions[0].inputs["period_amount"] == _D(amount)


@pytest.mark.parametrize(
    ("paid", "period", "plan"),
    [(_D("60.00"), _D("-60.00"), False), (_D("240.00"), _D("-30.00"), True)],
)
def test_an_overpayment_up_to_60_eur_is_recovered_at_once(
    paid: Decimal, period: Decimal, *, plan: bool
) -> None:
    """D.L. 3/2020 art. 1 c. 3: eight installments only above 60 EUR."""
    amount, _, next_plan, decisions = resolve_trattamento(
        _INCOME,
        _annual(_D(0), _D(0)),
        _RULES.model_copy(update={"ruleset": None}),
        paid,
        12,
        run=InstallmentRun(),
    )
    recovery = decisions[1]

    assert amount == period
    assert (next_plan is not None) is plan
    assert recovery.inputs["net_paid_before"] == paid
    assert recovery.rule_version == str(_RULES.year)
    if next_plan is not None:
        assert next_plan.installments_total == 8


def _plan_of_500() -> RecoveryPlan:
    """Return a mid-year recovery of 500.00 at 62.50 a run.

    Returns:
        The plan with two of its eight installments posted.
    """
    return RecoveryPlan(
        kind="trattamento_integrativo",
        original_amount=_D("500.00"),
        installment_amount=_D("62.50"),
        installments_total=8,
        installments_posted=2,
    )


def test_the_conguaglio_pays_the_credit_a_running_plan_no_longer_owes() -> None:
    """Entitlement 1,200.00, net paid 375.00: the conguaglio pays 825.00.

    D.L. 3/2020 art. 1 c. 3 recovers the credit that "in sede di conguaglio
    [...] si riveli non spettante": the conguaglio compares the annual
    entitlement with what was paid, so a plan opened on a mid-year
    projection ends there instead of carrying 312.50 into the next year.
    Income 12,000.00 is below 15,000: the full 1,200.00 is due when the
    gross tax exceeds the art. 13 deduction less 75.00.
    """
    low = NetIrpef(
        gross=_D("2760.00"),
        work_deduction=_D("1955.00"),
        family_deductions=_D(0),
        ulteriore=None,
    )
    period, _, next_plan, decisions = resolve_trattamento(
        _D(12_000), low, _RULES, _D("375.00"), 1, _plan_of_500(), run=InstallmentRun()
    )

    assert decisions[0].amount == _D("1200.00")
    assert period == _D("825.00")
    assert next_plan is None


def test_the_conguaglio_keeps_a_plan_that_matches_the_excess() -> None:
    """Paid 1,575.00 against 1,200.00: the 375.00 left is the plan's residual."""
    low = NetIrpef(
        gross=_D("2760.00"),
        work_deduction=_D("1955.00"),
        family_deductions=_D(0),
        ulteriore=None,
    )
    period, _, next_plan, _ = resolve_trattamento(
        _D(12_000), low, _RULES, _D("1575.00"), 1, _plan_of_500(), run=InstallmentRun()
    )

    assert period == _D("-62.50")
    assert next_plan is not None
    assert next_plan.installments_posted == 3


@pytest.mark.parametrize(
    ("income", "family", "open_reading"),
    [
        # 26,000 EUR: in the 65 EUR band and in the 15,000-28,000 band.
        # 2,642.21 stands in for art. 13 here; with 1,980.00 of art. 12 the
        # excess over 4,600.00 is 22.21, which the 65.00 alone produces.
        (_D(26_000), _D(1980), True),
        # The excess of 1,542.21 is capped at 1,200.00 with or without 65.00.
        (_D(26_000), _D(3500), False),
        # No excess with or without the 65.00.
        (_D(26_000), _D(0), False),
        # 20,000 EUR is below the 25,000 EUR band of art. 13 c. 1.1.
        (_D(20_000), _D(1980), False),
    ],
)
def test_the_65_eur_increment_is_an_open_reading_only_when_it_decides(
    income: Decimal, family: Decimal, *, open_reading: bool
) -> None:
    """D.L. 3/2020 art. 1 c. 1 lists "articoli 12, 13, comma 1".

    Whether the 65 EUR of art. 13 c. 1.1 TUIR count in that sum is not
    settled by a source the bundle cites: the run is incomplete only when
    leaving them out would change the credit.
    """
    _, _, _, decisions = resolve_trattamento(
        income, _annual(family, _D(0)), _RULES, _D(0), 12, run=InstallmentRun()
    )
    assert increment_reading_open(decisions[0], _RULES) is open_reading


@pytest.mark.parametrize(
    ("tratt_mid", "tratt_upper", "increment_lo", "increment_hi", "expected"),
    [
        (26_000, 28_000, 25_000, 35_000, False),
        (15_000, 26_000, 25_000, 35_000, True),
        (15_000, 28_000, 26_000, 35_000, False),
        (15_000, 28_000, 25_000, 26_000, True),
    ],
)
def test_only_the_upper_ends_of_the_two_bands_are_included(
    tratt_mid: int,
    tratt_upper: int,
    increment_lo: int,
    increment_hi: int,
    *,
    expected: bool,
) -> None:
    """The increment accounts for the credit: €4,622.21 - €4,600 = €22.21."""
    rules = _RULES.model_copy(
        update={
            "trattamento_integrativo": TrattamentoIntegrativoRules(
                threshold_mid=_D(tratt_mid),
                threshold_upper=_D(tratt_upper),
                max_amount=_D(1200),
            ),
            "work_deduction": _RULES.work_deduction.model_copy(
                update={
                    "increment_lo": _D(increment_lo),
                    "increment_hi": _D(increment_hi),
                    "detr_increment": _D(65),
                }
            ),
        }
    )
    decision = CalculationDecision(
        capability="trattamento_integrativo",
        status=CalculationStatus.FINAL,
        rule="trattamento_integrativo",
        rule_version=str(rules.year),
        reason_code="credit_due",
        inputs={
            "taxable_income": _D(26_000),
            "relevant_deductions": _D("4622.21"),
            "irpef_gross": _GROSS,
        },
        amount=_D("22.21"),
    )
    assert increment_reading_open(decision, rules) is expected


def test_without_the_credit_in_force_no_reading_is_open() -> None:
    """A year without the trattamento integrativo has nothing to read."""
    _, _, _, decisions = resolve_trattamento(
        _D(26_000), _annual(_D(1980), _D(0)), _RULES, _D(0), 12, run=InstallmentRun()
    )
    without = _RULES.model_copy(update={"trattamento_integrativo": None})
    assert increment_reading_open(decisions[0], without) is False


def _tested(income: str, gross: str, deduction: str, test: CapacityTest) -> object:
    annual = NetIrpef(_D(gross), _D(deduction), _D(1000), None, test=test)
    _, _, _, decisions = resolve_trattamento(
        _D(income), annual, _RULES, _D(0), 12, run=InstallmentRun()
    )
    return decisions[0]


def test_the_substitute_income_decides_the_test_up_to_15000() -> None:
    """14,900 ordinary and 500 at 5%: the threshold reads 14,900, the test 15,400.

    TUIR art. 3 c. 3 lett. a) keeps the 500 out of the reddito complessivo, so
    the credit stays the whole one of the first period.
    """
    test = CapacityTest(_D(500), _D("3542.00"), _D("3063.27"))

    decision: Any = _tested("14900", "3427.00", "1955.00", test)

    assert (decision.reason_code, decision.amount) == ("full_amount", _D(1200))
    assert decision.inputs["substitute_income"] == _D(500)
    assert decision.inputs["tested_irpef_gross"] == _D("3542.00")
    assert decision.inputs["tested_work_deduction"] == _D("3063.27")
    assert decision.inputs["irpef_gross"] == _D("3427.00")
    assert decision.inputs["work_deduction"] == _D("1955.00")


def test_a_test_not_passed_denies_the_credit_whatever_the_ordinary_tax() -> None:
    """The amounts compared are those of the test, both of them."""
    failed = CapacityTest(_D(500), _D("1880.00"), _D("1955.00"))
    passed = CapacityTest(_D(500), _D("1880.01"), _D("1955.00"))

    denied: Any = _tested("7000", "9999.00", "0.00", failed)
    paid: Any = _tested("7000", "0.00", "9999.00", passed)

    assert (denied.amount, paid.amount) == (_D(0), _D(1200))


def test_above_15000_the_ordinary_tax_is_compared() -> None:
    """2,642.21 + 1,000.00 - 3,500.00 = 142.21, the 3,800.00 of the test unread.

    Circolare di liquidazione mod. 730/2026 par. 8.2.6.2: "Totale Detrazione
    per Capienza [...] - Rigo 16 mod 730-3", the ordinary gross tax.
    """
    test = CapacityTest(_D(900), _D("3800.00"), _D("2500.00"))

    decision: Any = _tested("16000", "3500.00", "2642.21", test)

    assert decision.amount == _D("142.21")
