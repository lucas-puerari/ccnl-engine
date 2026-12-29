"""The home-worker fund cannot receive more than the accrued substitute."""

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.amount.types import _AmountsInput
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.contribution.tfr.services import tfr_accrual
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.variable_pay.models import PdRRules
from italian_payroll_engine.withholding.schedule.models import WithholdingPosition


def test_ern_transfer_cannot_exceed_home_tfr_substitute() -> None:
    """EUR 11 cannot be transferred from a EUR 10 quota."""
    # EUR 135 / 13.5 = EUR 10 substitute; EUR 11 cannot be transferred.
    inp = _AmountsInput(
        monthly_gross=Decimal(135),
        in_kind=Decimal(0),
        event_inps_base=Decimal(0),
        event_tfr_base=Decimal(0),
        event_irpef_base=Decimal(0),
        event_substitute_base=Decimal(0),
        opening=TaxCashState(),
        ytd_inps_base=Decimal(0),
        withholding=WithholdingPosition(1, 1, (), True),
        upcoming_gross=Decimal(0),
        rules=load_year_rules(2026, TaxSector.TERZIARIO, 1),
        contract_type=Permanent(),
        category=None,
        pdr_rules=PdRRules(
            max_amount=Decimal(3000),
            flat_tax_rate=Decimal("0.05"),
            income_ceiling=Decimal(80000),
        ),
        ivs_ceiling_applies=False,
        home_pension_tfr_amount=Decimal(11),
    )
    with pytest.raises(
        InvalidInputError,
        match="home-worker pension transfer exceeds the TFR substitute",
    ):
        tfr_accrual(inp, ContributionBreakdown(Decimal(0), Decimal(0), ()))
