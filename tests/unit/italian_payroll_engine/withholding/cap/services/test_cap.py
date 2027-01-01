"""IRPEF and surtax withheld up to the pay left, the shortfall carried.

Art. 23 c. 3 DPR 600/1973 (art. 33 c. 4 D.Lgs. 33/2025 from 2027): the
conguaglio settles the tax on the whole year; what the pay cannot cover on
the last slot is communicated to the worker.

The Metalmeccanico C3 case: 100 absence hours at 12.50 EUR deduct 1,250 EUR
of the 2,158.26 EUR January pay, and a 3,000 EUR fringe benefit in kind,
above the 1,000 EUR threshold, is taxed in full.  The expectation is derived
by hand:

- INPS base 2,158.26 - 1,250 + 3,000 = 3,908.26, 3,908 to the whole euro
  (INPS circ. 208/2001); employee INPS 9.19% IVS (359.15) plus 0.30% CIGS
  (11.72), rounded per component: 370.87; pay left in cash 2,158.26 -
  1,250 - 370.87 = 537.39;
- taxable of the month 3,908.26 - 370.87 = 3,537.39, taxed on the brackets
  divided by twelve (art. 23 c. 2 lett. a) DPR 600/1973): 23% of 2,333.33
  plus 33% of the rest = 934.01;
- projected taxable: 3,537.39 plus twelve slots of 2,158.26 less 9.49% INPS
  (2,457.83 on 25,899.12): 26,978.68; art. 13 deduction 1,910 + 1,190 *
  0.0785 + 65 = 2,068.42, times 31/365 = 175.67; ulteriore detrazione
  1,000 * 31/365 = 84.93; IRPEF of January 934.01 - 175.67 - 84.93 = 673.41
  (``regular_month_withholding``);
- shortfall: 673.41 - 537.39 = 136.02, carried to February.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.withholding.cap.services import (
    CappedWithholding,
    cap_withholding,
)

_YEAR = 2026
_ZERO = Decimal(0)


def _amounts(irpef: Decimal, surtax: Decimal) -> _PeriodAmounts:
    return _PeriodAmounts(
        monthly_gross=_ZERO,
        inps_employee=_ZERO,
        inps_employer=_ZERO,
        tfr=TfrAccrual(quota=_ZERO),
        period_irpef=irpef,
        period_tratt=_ZERO,
        period_surtax=surtax,
        period_taxable=_ZERO,
        period_substitute_tax=_ZERO,
        pdr_eligible=_ZERO,
    )


def _entry(account: AccountKind, amount: Decimal) -> LedgerEntry:
    return LedgerEntry(
        entry_id=f"{account}_x",
        competence_period=CompetencePeriod(year=_YEAR, month=12),
        payment_date=date(_YEAR, 12, 27),
        pay_item_id="x",
        pay_item_kind="x",
        account=account,
        amount=amount,
    )


_RULES = load_year_rules(_YEAR, TaxSector.INDUSTRIA, 50)


def _cap(
    irpef: Decimal, surtax: Decimal, pay: Decimal, *, last_slot: bool = False
) -> CappedWithholding:
    entries = [_entry(AccountKind.CASH_EARNINGS, pay)]
    if irpef > _ZERO:
        entries.append(_entry(AccountKind.ORDINARY_TAX, irpef))
    elif irpef < _ZERO:
        entries.append(_entry(AccountKind.CREDITS, -irpef))
    if surtax:
        entries.append(_entry(AccountKind.SURTAX, surtax))
    return cap_withholding(
        _amounts(irpef, surtax),
        tuple(entries),
        WithholdingShortfall(),
        last_slot=last_slot,
        rules=_RULES,
    )


class TestCapWithholding:
    """Order of the cap and what is never capped."""

    def test_nothing_to_cap(self) -> None:
        """A run whose pay covers the tax is left unchanged, no decision."""
        amounts = _amounts(Decimal(100), Decimal(10))
        capped = cap_withholding(
            amounts,
            (_entry(AccountKind.CASH_EARNINGS, Decimal(500)),),
            WithholdingShortfall(),
            last_slot=False,
            rules=_RULES,
        )
        assert capped.amounts is amounts
        assert capped.decisions == ()

    def test_irpef_before_surtax(self) -> None:
        """IRPEF is withheld first; the surtax takes what is left."""
        capped = _cap(Decimal(100), Decimal(30), Decimal(120))
        assert capped.amounts.period_irpef == Decimal(100)
        assert capped.amounts.period_surtax == Decimal(20)
        assert capped.shortfall == WithholdingShortfall(surtax=Decimal(10))

    def test_refund_is_not_capped(self) -> None:
        """A conguaglio refund is paid; only the surtax is capped."""
        capped = _cap(Decimal(-40), Decimal(80), Decimal(0))
        assert capped.amounts.period_irpef == Decimal(-40)
        assert capped.amounts.period_surtax == Decimal(40)
        assert capped.shortfall == WithholdingShortfall(surtax=Decimal(40))

    def test_last_slot_reports_the_shortfall(self) -> None:
        """A shortfall left on the last slot is a provisional issue."""
        capped = _cap(Decimal(100), _ZERO, Decimal(60), last_slot=True)
        (issue,) = capped.issues
        assert issue.code == "withholding_shortfall_unrecovered"
        assert issue.status == CalculationStatus.PROVISIONAL
        assert "40 IRPEF" in issue.message

    def test_no_pay_left_withholds_nothing(self) -> None:
        """Deductions above the pay leave nothing to withhold."""
        amounts = _amounts(Decimal(50), _ZERO)
        entries = (
            _entry(AccountKind.CASH_EARNINGS, Decimal(10)),
            _entry(AccountKind.EMPLOYEE_CONTRIBUTIONS, Decimal(20)),
            _entry(AccountKind.ORDINARY_TAX, Decimal(50)),
        )
        capped = cap_withholding(
            amounts, entries, WithholdingShortfall(), last_slot=False, rules=_RULES
        )
        assert capped.amounts.period_irpef == _ZERO
        assert capped.shortfall.irpef == Decimal(50)
