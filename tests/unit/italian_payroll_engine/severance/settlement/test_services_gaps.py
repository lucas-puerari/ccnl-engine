"""When the computed TFR settlement stops short, and what it records.

The run of January 2026 closes an employment: the quotas of the year before
it are zero, and an empty fund has no revaluation.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    TfrFundBalance,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
from italian_payroll_engine.severance.settlement.services import (
    TfrSettlement,
    _applied_rate,
    tfr_settlement,
)
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ZERO = Decimal(0)
_EVENT = TerminationTFREvent(date(2026, 1, 31))
_EMPTY = TfrFundBalance(2025, _ZERO, _ZERO, _ZERO)


def _settled(
    *,
    fund: TfrFundBalance | None = _EMPTY,
    quota: str = "100",
    event: TerminationTFREvent = _EVENT,
    paid: tuple[TfrAdvancePaid, ...] = (),
    to_pension_fund: bool = False,
    ctx: RunContext | None = None,
) -> TfrSettlement:
    return tfr_settlement(
        ctx or settlement_context(tfr_fund=fund),
        event,
        Decimal(quota),
        run_to_pension_fund=to_pension_fund,
        paid=paid,
    )


def test_the_tfr_of_a_pension_fund_is_not_paid_by_the_employer() -> None:
    """No payout, with the reason."""
    result = _settled(to_pension_fund=True)

    assert result.payout is None
    assert result.payout_gap is not None
    assert result.payout_gap.reason == "pension_fund_tfr"


def test_an_employment_without_a_period_has_no_years_of_service() -> None:
    """The start of the employment is the missing fact."""
    ctx = settlement_context()
    ctx = replace(ctx, request=replace(ctx.request, employment_period=None))

    result = _settled(ctx=ctx)

    assert result.payout is None
    assert result.payout_gap is not None
    assert "set Employment.employment_period" in result.payout_gap.message


@pytest.mark.parametrize(
    "fund",
    [None, TfrFundBalance(2024, Decimal(1000), _ZERO, _ZERO)],
    ids=["not_stated", "of_another_year"],
)
def test_the_fund_of_the_year_before_is_asked(fund: TfrFundBalance | None) -> None:
    """A hire of 2020 carries a fund at 31 December 2025."""
    result = _settled(fund=fund)

    assert result.payout is None
    assert result.payout_gap is not None
    assert result.payout_gap.fact == "tfr_fund"


def test_the_quotas_of_the_months_before_are_asked() -> None:
    """March without the state of January and February."""
    ctx = settlement_context(month=3, tfr_fund=_EMPTY)

    result = _settled(ctx=ctx, event=TerminationTFREvent(date(2026, 3, 28)))

    assert result.payout is None
    assert result.payout_gap is not None
    assert result.payout_gap.fact == "tfr_quotas"


@pytest.mark.parametrize(
    ("advanced", "payout"), [("100", Decimal(0)), ("40", Decimal(60))]
)
def test_the_advances_of_the_year_come_off_the_payout(
    advanced: str, payout: Decimal
) -> None:
    """Up to the whole TFR; the inputs name them."""
    paid = (TfrAdvancePaid(date(2026, 1, 5), Decimal(advanced)),)

    result = _settled(paid=paid)

    assert result.payout == payout
    assert result.inputs["advances_of_year"] == Decimal(advanced)


def test_advances_above_the_whole_tfr_are_not_settled() -> None:
    """100.01 out of a TFR of 100."""
    result = _settled(paid=(TfrAdvancePaid(date(2026, 1, 5), Decimal("100.01")),))

    assert result.payout is None
    assert result.payout_gap is not None
    assert result.payout_gap.reason == "advances_above_tfr"


@pytest.mark.parametrize(
    ("fund", "paid", "reason", "fact"),
    [
        (
            TfrFundBalance(2025, Decimal(1000), None, _ZERO),
            (),
            "required_fact_missing",
            "revaluations",
        ),
        (
            TfrFundBalance(2025, Decimal(1000), _ZERO, None),
            (),
            "required_fact_missing",
            "advances",
        ),
        (
            _EMPTY,
            (TfrAdvancePaid(date(2026, 1, 5), Decimal(40)),),
            "advances_of_year_untaxed",
            "advances",
        ),
    ],
    ids=["revaluations", "advances", "advance_of_the_year_without_tax"],
)
def test_a_tax_fact_not_known_leaves_the_tax_out(
    fund: TfrFundBalance,
    paid: tuple[TfrAdvancePaid, ...],
    reason: str,
    fact: str,
) -> None:
    """The payout stands; the tax names why it is not computed."""
    result = _settled(fund=fund, paid=paid)

    assert result.payout is not None
    assert result.tax is None
    assert result.tax_gap is not None
    assert (result.tax_gap.reason, result.tax_gap.fact) == (reason, fact)


def test_the_tax_withheld_on_the_advances_is_taken_off() -> None:
    """Art. 19 c. 4 TUIR on the whole TFR.

    Taxable 20,000 - 500 + 100 = 19,600, plus 7,800 advanced: 27,400 over 73
    months is a reference income of 27,400 / 73 x 144 = 54,049.32.  Its IRPEF,
    6,440 + 7,260 + 4,049.32 x 43% = 15,441.21, is 28.5687%:
    7,827.83 on the whole, less the 1,900 withheld, 5,927.83.
    """
    fund = TfrFundBalance(
        2025,
        Decimal(20000),
        Decimal(500),
        Decimal(8000),
        advances_taxable=Decimal(7800),
        advances_tax=Decimal(1900),
    )

    result = _settled(fund=fund)

    assert result.tax == Decimal("5927.83")
    assert result.inputs["reference_income"] == Decimal("54049.32")
    assert (result.inputs["advances_taxable"], result.inputs["advances_tax"]) == (
        Decimal(7800),
        Decimal(1900),
    )


def test_a_survivor_of_a_death_below_the_minimum_gets_the_missing_months() -> None:
    """Tessile, five years: 13 months served, 47 added at the monthly quota."""
    period = EmploymentPeriod(
        date(2025, 1, 1), date(2026, 1, 15), TerminationCause.DEATH
    )
    ctx = settlement_context(ccnl_id="tessile-smi", period=period, tfr_fund=_EMPTY)
    event = TerminationTFREvent(date(2026, 1, 15), eligible_death_survivor=True)

    result = _settled(ctx=ctx, event=event)

    supplement = money(ctx.tfr_pay * 13 / 12 / Decimal("13.5") * 47)
    assert supplement > _ZERO
    assert result.payout == Decimal(100) + supplement
    assert result.inputs["conventional_tfr"] == supplement
    assert result.inputs["eligible_death_survivor"] == "true"
    assert result.inputs["months_of_service"] == "60"


@pytest.mark.parametrize(
    ("settlement", "rate"),
    [
        (
            TfrSettlement(
                Decimal(100),
                None,
                tax=Decimal(27),
                caller_rate=Decimal("0.27"),
                inputs={"average_rate": Decimal("0.23")},
            ),
            Decimal("0.27"),
        ),
        (TfrSettlement(Decimal(100), None), None),
    ],
    ids=["caller_rate_wins", "untaxed"],
)
def test_the_rate_carried_to_the_other_indemnities(
    settlement: TfrSettlement, rate: Decimal | None
) -> None:
    """Art. 19 c. 2 TUIR: the rate the TFR was taxed with."""
    assert _applied_rate(settlement) == rate


def test_a_public_tfr_held_by_inps_is_not_paid_here() -> None:
    """The TFS is paid by INPS."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(public_end_of_service=PublicEndOfService.TFS)
        ),
    )

    result = _settled(ctx=ctx)

    assert result.payout is None
    assert result.payout_gap is not None
    assert result.payout_gap.reason == "tfr_at_inps"
