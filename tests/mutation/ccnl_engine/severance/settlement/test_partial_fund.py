"""The termination settles the TFR a partial conferment keeps in the company.

D.Lgs. 252/2005 art. 8 c. 9-bis: a worker may pay the fund only part of the
TFR maturando; the rest accrues in the company and is settled with the
termination like the TFR of a worker with no fund.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
    TfrAdvancePaid,
    TfrQuotaYtd,
)
from tests.mutation.ccnl_engine.severance.settlement.test_services_wiring import (
    _run,
    _settlement,
)


def test_the_kept_half_is_settled() -> None:
    """Half to Cometa: the settlement takes half the quota of the run."""
    half = PensionFundEnrolment(
        "COMETA", Decimal("0.012"), tfr_to_fund=True, tfr_share=Decimal("0.5")
    )
    (partial, _) = _settlement(_run(pension_fund=half))
    (kept, _) = _settlement(_run(pension_fund=NoPensionFund()))
    assert partial.reason_code != "pension_fund_tfr"
    assert partial.amount is not None
    assert kept.amount is not None
    assert partial.amount < kept.amount


def test_the_advances_of_the_year_leave_the_tax_to_the_caller() -> None:
    """Art. 19 c. 4 TUIR: 700 paid in the year lower the TFR, not the tax base.

    Imported with the opening balances: the TFR is paid without them, and the
    taxation of the advance and its conguaglio are not computed.
    """
    zero = PeriodState.zero()
    advance = TfrAdvancePaid(date(2026, 1, 10), Decimal(700))
    quotas = (TfrQuotaYtd(2026, Decimal(0), (advance,)),)
    opening = replace(zero, accrual=replace(zero.accrual, tfr_quotas=quotas))
    (due, _) = _settlement(_run())
    (left, tax) = _settlement(_run(opening_state=opening))

    # Paid before the 15th: no month of revaluation on the 700.
    # 20000 revalued to January at 0.363025% less 17%: 72.60 - 12.34 = 60.26;
    # on 19300: 70.06 - 11.91 = 58.15.
    assert due.amount is not None
    assert left.amount == due.amount - 700 - Decimal("2.11")
    assert tax.amount is None
    assert tax.reason_code == "advances_of_year_not_modelled"
