"""Tax and credit lines of a run: IRPEF, trattamento, surtax and PdR tax.

Each line is a stem, a kind, an account, an amount, the pay-item class, the
codice tributo and the pay-item amount when it differs.  The amounts are small
and distinct so that a swapped stem, class or account shows in the shape.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.ledger.line.services import WITHHOLDING
from italian_payroll_engine.ledger.line.tax.services import tax_lines
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import (
    IRPEF_WITHHOLDING,
    PDR_SUBSTITUTE_TAX,
    TRATTAMENTO_CREDIT,
)
from italian_payroll_engine.pay_item.facade import (
    EmployeeWithholdingItem,
    TaxCreditItem,
    TaxRefundItem,
)
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxPart,
)
from italian_payroll_engine.surtax.rules import RunSurtax

_ZERO = Decimal(0)
_PARTS = (
    SurtaxPart(SurtaxComponent.REGIONAL_BALANCE, 2025, Decimal(20)),
    SurtaxPart(SurtaxComponent.MUNICIPAL_BALANCE, 2025, Decimal(8)),
    SurtaxPart(SurtaxComponent.MUNICIPAL_ADVANCE, 2026, Decimal(5)),
)


@dataclass(frozen=True)
class _Shape:
    """The fields of a tax line that a test compares."""

    stem: str
    kind: str
    account: AccountKind
    amount: Decimal
    item_type: object
    remittance_code: str | None
    item_amount: Decimal | None


def _shape(amounts: _PeriodAmounts) -> list[_Shape]:
    return [
        _Shape(
            line.stem,
            line.kind,
            line.account,
            line.amount,
            line.item_type,
            line.remittance_code,
            line.item_amount,
        )
        for line in tax_lines(amounts)
    ]


def _amounts(
    *,
    irpef: Decimal = _ZERO,
    tratt: Decimal = _ZERO,
    surtax: Decimal = _ZERO,
    run_surtax: RunSurtax | None = None,
    substitute: Decimal = _ZERO,
) -> _PeriodAmounts:
    run = run_surtax if run_surtax is not None else RunSurtax()
    return _PeriodAmounts(
        monthly_gross=Decimal(2000),
        inps_employee=_ZERO,
        inps_employer=_ZERO,
        tfr=TfrAccrual(quota=_ZERO),
        period_irpef=irpef,
        period_tratt=tratt,
        period_surtax=surtax,
        period_taxable=_ZERO,
        period_substitute_tax=substitute,
        pdr_eligible=_ZERO,
        surtax=run,
    )


def test_irpef_withheld_is_a_coded_withholding_and_none_is_no_line() -> None:
    """IRPEF of 200 is withheld under 1001; an IRPEF of zero posts no line."""
    assert _shape(_amounts(irpef=Decimal(200))) == [
        _Shape(
            "irpef",
            WITHHOLDING,
            AccountKind.ORDINARY_TAX,
            Decimal(200),
            EmployeeWithholdingItem,
            IRPEF_WITHHOLDING,
            None,
        )
    ]
    assert _shape(_amounts(irpef=_ZERO)) == []


def test_irpef_given_back_is_a_positive_refund_line() -> None:
    """IRPEF of -50 is refunded as 50 on the tax refunds account."""
    assert _shape(_amounts(irpef=Decimal(-50))) == [
        _Shape(
            "irpef_refund",
            "tax_refund_item",
            AccountKind.TAX_REFUNDS,
            Decimal(50),
            TaxRefundItem,
            None,
            None,
        )
    ]


def test_trattamento_paid_is_a_coded_credit_and_recovered_keeps_its_sign() -> None:
    """Trattamento paid 100 is a 1701 credit.

    Recovered 30 is positive on its account and keeps -30 as the pay item amount.
    """
    assert _shape(_amounts(tratt=Decimal(100))) == [
        _Shape(
            "tratt_integ",
            "tax_credit_item",
            AccountKind.CREDITS,
            Decimal(100),
            TaxCreditItem,
            TRATTAMENTO_CREDIT,
            None,
        )
    ]
    assert _shape(_amounts(tratt=Decimal(-30))) == [
        _Shape(
            "tratt_integ",
            "tax_credit_item",
            AccountKind.CREDIT_RECOVERIES,
            Decimal(30),
            TaxCreditItem,
            None,
            Decimal(-30),
        )
    ]


def test_the_surtax_withheld_posts_the_carried_in_first_then_the_parts() -> None:
    """Carried in 10, due 33, withheld 25: the carried 10 is an uncoded line.

    The 15 left goes to the regional part; the municipal parts wait.
    """
    run = RunSurtax(parts=_PARTS, carried_in=Decimal(10))

    assert _shape(_amounts(surtax=Decimal(25), run_surtax=run)) == [
        _Shape(
            "surtax",
            WITHHOLDING,
            AccountKind.SURTAX,
            Decimal(10),
            EmployeeWithholdingItem,
            None,
            None,
        ),
        _Shape(
            "surtax_regional_balance_2025",
            WITHHOLDING,
            AccountKind.SURTAX,
            Decimal(15),
            EmployeeWithholdingItem,
            "3802",
            None,
        ),
    ]


def test_a_surtax_given_back_is_a_positive_uncoded_refund_line() -> None:
    """A surtax refund of 12.50 posts on the surtax refunds account."""
    run = RunSurtax(refund=Decimal("12.50"))

    assert _shape(_amounts(run_surtax=run)) == [
        _Shape(
            "surtax_refund",
            "tax_refund_item",
            AccountKind.SURTAX_REFUNDS,
            Decimal("12.50"),
            TaxRefundItem,
            None,
            None,
        )
    ]


def test_the_pdr_substitute_tax_is_a_ledger_line_with_its_code() -> None:
    """A substitute tax of 7 is coded 1053 and has no pay item class."""
    assert _shape(_amounts(substitute=Decimal(7))) == [
        _Shape(
            "substitute_tax",
            "productivity_bonus_earning",
            AccountKind.SUBSTITUTE_TAX,
            Decimal(7),
            None,
            PDR_SUBSTITUTE_TAX,
            None,
        )
    ]
