"""The termination settles the TFR a partial conferment keeps in the company.

D.Lgs. 252/2005 art. 8 c. 9-bis: a worker may pay the fund only part of the
TFR maturando; the rest accrues in the company and is settled with the
termination like the TFR of a worker with no fund.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
    TfrAdvancePaid,
    TfrQuotaYtd,
)
from tests.integration.italian_payroll_engine.severance.settlement.test_services_wiring import (  # noqa: E501
    _run,
    _settlement,
)


def _opening(*advances: TfrAdvancePaid) -> PeriodState:
    """Return a state of 2026 without quotas and with ``advances``.

    Returns:
        The opening of January.
    """
    zero = PeriodState.zero()
    quotas = (TfrQuotaYtd(2026, Decimal(0), advances),)
    return replace(zero, accrual=replace(zero.accrual, tfr_quotas=quotas))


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


def test_the_advances_of_the_year_without_their_tax_leave_it_open() -> None:
    """Art. 19 c. 4 TUIR: 700 paid in the year lower the TFR, not the tax base.

    Imported with the opening balances and no tax: the TFR is paid without
    them, and the conguaglio of their tax is not computed.
    """
    opening = _opening(TfrAdvancePaid(date(2026, 1, 10), Decimal(700)))
    (due, _) = _settlement(_run())
    (left, tax) = _settlement(_run(opening_state=opening))

    # Paid before the 15th: no month of revaluation on the 700.
    # 20000 revalued to January at 0.363025% less 17%: 72.60 - 12.34 = 60.26;
    # on 19300: 70.06 - 11.91 = 58.15.
    assert due.amount is not None
    assert left.amount == due.amount - 700 - Decimal("2.11")
    assert tax.amount is None
    assert tax.reason_code == "advances_of_year_untaxed"


@pytest.mark.parametrize("known", ["taxable", "tax"])
def test_one_fact_of_the_tax_is_not_enough(known: str) -> None:
    """The conguaglio needs the taxable and the tax of every advance."""
    paid = TfrAdvancePaid(date(2026, 1, 10), Decimal(700), **{known: Decimal(1)})
    whole = TfrAdvancePaid(date(2026, 1, 11), Decimal(1), Decimal(1), Decimal(0))
    (_, tax) = _settlement(_run(opening_state=_opening(whole, paid)))

    assert tax.reason_code == "advances_of_year_untaxed"


def test_the_tax_of_the_advances_of_the_year_is_taken_back() -> None:
    """Art. 19 c. 4 TUIR: the tax of the whole TFR less what was withheld.

    The advance is in the TFR of the year, so the rate and the tax of the whole
    do not move: 160 withheld on it leave 160 less at the end.
    """
    paid = TfrAdvancePaid(date(2026, 1, 10), Decimal(700), Decimal(690), Decimal(160))
    (_, plain) = _settlement(_run())
    (_, tax) = _settlement(_run(opening_state=_opening(paid)))

    assert plain.amount is not None
    assert tax.amount == plain.amount - 160
    assert tax.inputs["average_rate"] == plain.inputs["average_rate"]
    assert plain.inputs["taxable"] - tax.inputs["taxable"] == 690  # type: ignore[operator]
    assert tax.inputs["advances_taxable"] == Decimal(690)
    assert tax.inputs["advances_tax"] == Decimal(160)


def test_a_caller_rate_taxes_what_the_end_pays() -> None:
    """The advance bore its own tax: the rate is on the taxable left."""
    paid = TfrAdvancePaid(date(2026, 1, 10), Decimal(700), Decimal(690), Decimal(160))
    event = TerminationTFREvent(date(2026, 1, 31), separate_tax_rate=Decimal("0.2"))
    (_, plain) = _settlement(_run(events=(event,)))
    (_, tax) = _settlement(_run(events=(event,), opening_state=_opening(paid)))

    assert plain.amount is not None
    assert plain.amount - 138 == tax.amount
