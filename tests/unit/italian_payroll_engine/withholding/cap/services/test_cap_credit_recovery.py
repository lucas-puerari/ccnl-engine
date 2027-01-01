"""Credit recoveries the pay cannot cover are carried as a shortfall.

AdE circ. 29/E/2020 par. 6 and 4/E/2025 par. 1.2: a recovery the
conguaglio di fine rapporto cannot make "per incapienza della retribuzione"
falls under art. 23 c. 3 DPR 600/1973 and is communicated to the worker.
The cap takes the credit recoveries first, then IRPEF, then surtax.

Every case is built by hand: 1,000 EUR of cash earnings less 100 EUR of
employee INPS leave 900 EUR of pay before tax and recoveries.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.withholding.cap.services import (
    cap_withholding,
    run_net,
)
from italian_payroll_engine.withholding.rules import WithholdingTopic, withholding_rule

_YEAR = 2026
_ZERO = Decimal(0)
_RULES = load_year_rules(_YEAR, TaxSector.INDUSTRIA, 50)
_IRPEF = Decimal(200)


def _amounts() -> _PeriodAmounts:
    return _PeriodAmounts(
        monthly_gross=Decimal(1000),
        inps_employee=Decimal(100),
        inps_employer=_ZERO,
        tfr=TfrAccrual(quota=_ZERO),
        period_irpef=_IRPEF,
        period_tratt=_ZERO,
        period_surtax=_ZERO,
        period_taxable=_ZERO,
        period_substitute_tax=_ZERO,
        pdr_eligible=_ZERO,
    )


def _entry(account: AccountKind, amount: Decimal) -> LedgerEntry:
    return LedgerEntry(
        entry_id=f"{account}_x",
        competence_period=CompetencePeriod(year=_YEAR, month=3),
        payment_date=date(_YEAR, 3, 27),
        pay_item_id="x",
        pay_item_kind="x",
        account=account,
        amount=amount,
    )


def _entries(*extra: LedgerEntry) -> tuple[LedgerEntry, ...]:
    return (
        _entry(AccountKind.CASH_EARNINGS, Decimal(1000)),
        _entry(AccountKind.EMPLOYEE_CONTRIBUTIONS, Decimal(100)),
        _entry(AccountKind.ORDINARY_TAX, _IRPEF),
        *extra,
    )


def test_recovery_above_the_pay_is_carried() -> None:
    """A 1,500 EUR recovery on 900 EUR of pay.

    The recovery takes the 900 EUR and IRPEF nothing: 600 EUR of recovery
    and the 200 EUR of IRPEF are carried, and the run gives back 600 EUR
    on ``CREDIT_RECOVERY_SHORTFALL`` so that its net is
    1,000 - 100 - 1,500 + 600 = 0.
    """
    entries = _entries(_entry(AccountKind.CREDIT_RECOVERIES, Decimal(1500)))
    capped = cap_withholding(
        _amounts(), entries, WithholdingShortfall(), last_slot=True, rules=_RULES
    )
    assert capped.amounts.period_irpef == _ZERO
    assert capped.shortfall == WithholdingShortfall(
        irpef=Decimal(200), credit_recovery=Decimal(600)
    )
    assert capped.recovery_adjustment == Decimal(600)
    (decision,) = capped.decisions
    assert decision.reason_code == "withholding_capped"
    assert decision.inputs["pay_available"] == Decimal(900)
    assert decision.inputs["credit_recovery_due"] == Decimal(1500)
    assert decision.amount == Decimal(800)
    (issue,) = capped.issues
    assert issue.code == "withholding_shortfall_unrecovered"
    assert "600 credit recovery" in issue.message
    net = run_net((
        _entry(AccountKind.CASH_EARNINGS, Decimal(1000)),
        _entry(AccountKind.EMPLOYEE_CONTRIBUTIONS, Decimal(100)),
        _entry(AccountKind.CREDIT_RECOVERIES, Decimal(1500)),
        _entry(AccountKind.CREDIT_RECOVERY_SHORTFALL, capped.recovery_adjustment),
    ))
    assert net == _ZERO


def test_carried_recovery_is_withheld_on_the_next_run() -> None:
    """600 EUR carried in, 900 EUR of pay, 200 EUR of IRPEF.

    The run withholds the 600 EUR first (a 600 EUR recovery), then the 200 EUR
    of IRPEF from the 300 EUR left: nothing is carried out.
    """
    capped = cap_withholding(
        _amounts(),
        _entries(),
        WithholdingShortfall(credit_recovery=Decimal(600)),
        last_slot=False,
        rules=_RULES,
    )
    assert capped.amounts.period_irpef == _IRPEF
    assert capped.shortfall == WithholdingShortfall()
    assert capped.recovery_adjustment == Decimal(-600)
    (decision,) = capped.decisions
    assert decision.reason_code == "shortfall_withheld"
    assert capped.issues == ()


@pytest.mark.parametrize("bundled_ruleset", [True, False])
def test_refunds_and_recovery_leave_only_ten_for_surtax(
    *, bundled_ruleset: bool
) -> None:
    """Art. 23 c. 3 DPR 600/1973: recoveries precede IRPEF and surtax.

    Cash 100 plus 20 tax refund and 10 surtax refund give 130 EUR
    available. Recovery takes 40, IRPEF 80, leaving 10 for 30 of
    surtax. Thus 20 EUR carries out; the original ledger nets to -20
    (100 + 20 + 10 - 40 - 80 - 30). The decision records the tax-year
    rule or the bundled version, depending on provenance.
    """
    entries = (
        _entry(AccountKind.CASH_EARNINGS, Decimal(100)),
        _entry(AccountKind.TAX_REFUNDS, Decimal(20)),
        _entry(AccountKind.SURTAX_REFUNDS, Decimal(10)),
        _entry(AccountKind.CREDIT_RECOVERIES, Decimal(40)),
        _entry(AccountKind.ORDINARY_TAX, Decimal(80)),
        _entry(AccountKind.SURTAX, Decimal(30)),
    )
    assert run_net(entries) == Decimal(-20)
    rules = _RULES if bundled_ruleset else _RULES.model_copy(update={"ruleset": None})
    amounts = replace(_amounts(), period_irpef=Decimal(80), period_surtax=Decimal(30))
    result = cap_withholding(
        amounts, entries, WithholdingShortfall(), last_slot=True, rules=rules
    )
    assert result.amounts == replace(amounts, period_surtax=Decimal(10))
    assert result.shortfall == WithholdingShortfall(surtax=Decimal(20))
    assert result.recovery_adjustment == _ZERO
    law = withholding_rule(WithholdingTopic.CONGUAGLIO, _YEAR)
    version = (
        _RULES.ruleset.version
        if bundled_ruleset and _RULES.ruleset is not None
        else str(_YEAR)
    )
    assert result.decisions == (
        CalculationDecision(
            capability="withholding_shortfall",
            status=CalculationStatus.FINAL,
            reason_code="withholding_capped",
            rule="dpr600-1973-art23-c3",
            rule_version=version,
            inputs={
                "pay_available": Decimal(130),
                "irpef_due": Decimal(80),
                "surtax_due": Decimal(30),
                "credit_recovery_due": Decimal(40),
                "carried_in": _ZERO,
            },
            source=law.source,
            amount=Decimal(20),
        ),
    )
    assert result.issues == (
        CalculationIssue(
            code="withholding_shortfall_unrecovered",
            capability="withholding_shortfall",
            message=(
                "withholding_shortfall: 0 IRPEF, 20 surtax and 0 credit "
                "recovery of the tax year were not withheld for lack of pay; "
                "art. 23 c. 3 DPR 600/1973 requires the amount to be "
                "communicated to the worker, who pays it by 15 January of the "
                "next year unless a written deferral is agreed"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
        ),
    )
