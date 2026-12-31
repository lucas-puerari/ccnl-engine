"""A sum paid once because of the termination (art. 17 c. 1 lett. a TUIR).

Federturismo Allegato 9: the ratei of the premio di anzianità on a
termination.  Stated as ArrearsEvent with ``on_termination``: taxed
separately at the caller's rate of the TFR (art. 19 c. 2), whatever year
it refers to, and in the INPS and TFR bases (maintainer's decision of
2026-11-29).  2000.00 less 189.80 of employee INPS, "al netto dei
contributi obbligatori dovuti per legge" (art. 19 c. 2, Normattiva page sha256
ca9ea75d4b71973f9fc061cd2eb475edd99c4b2218908184457d19738fd6a2d6), at 23%:
416.35.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import ArrearsEvent
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import TfrFundBalance
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.mutation.italian_payroll_engine.period.services.test_variable_events_financial import (  # noqa: E501
    _MONTH,
    _YEAR,
    _base,
    _req,
)
from tests.mutation.italian_payroll_engine.severance.settlement import (
    test_services_wiring as settlement,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _award(rate: Decimal | None) -> ArrearsEvent:
    return ArrearsEvent(
        event_date=date(_YEAR, _MONTH, 28),
        amount=Decimal("2000.00"),
        separate_tax_rate=rate,
        on_termination=True,
    )


def _run(*events: object) -> PeriodResult:
    request = _req(*events) if events else _base()
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _account(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account),
        Decimal(0),
    )


def test_the_award_is_taxed_apart_and_enters_inps_and_tfr() -> None:
    """416.35 of separate tax; the INPS and TFR bases grow by 2000.00 (TFR 138.15)."""
    base, award = _run(), _run(_award(Decimal("0.23")))
    (decision,) = (d for d in award.decisions if d.reason_code == "termination_award")
    assert decision.reason_code == "termination_award"
    assert decision.amount == Decimal("416.35")
    assert decision.inputs["separate_tax_rate"] == Decimal("0.23")
    assert decision.inputs["rate_source"] == "caller"
    (tax,) = (e for e in award.ledger_entries if e.account == AccountKind.SEPARATE_TAX)
    assert tax.amount == Decimal("416.35")
    assert tax.policy_decision_id is not None
    assert len(award.pay_items) == len(base.pay_items) + 1
    assert _account(award, AccountKind.EMPLOYEE_CONTRIBUTIONS) > _account(
        base, AccountKind.EMPLOYEE_CONTRIBUTIONS
    )
    tfr = _account(award, AccountKind.TFR_ACCRUAL) - _account(
        base, AccountKind.TFR_ACCRUAL
    )
    # 2000 / 13.5 less the 0.50% FPLD contribution on the same base: 138.15.
    expected = Decimal(2000) / Decimal("13.5") - Decimal(2000) * Decimal("0.005")
    assert abs(tfr - expected) <= Decimal("0.01")


def test_without_the_rate_the_award_is_incomplete() -> None:
    """No rate: no separate tax, an incomplete decision and issue."""
    base, award = _run(), _run(_award(None))
    (decision,) = (d for d in award.decisions if d.reason_code == "termination_award")
    assert decision.amount is None
    (issue,) = (i for i in award.issues if i.code == "termination_award_rate_unknown")
    assert issue.capability == decision.capability
    assert issue.status == CalculationStatus.INCOMPLETE
    assert _account(award, AccountKind.SEPARATE_TAX) == 0
    assert len(award.pay_items) == len(base.pay_items) + 1
    for account in (AccountKind.EMPLOYEE_CONTRIBUTIONS, AccountKind.TFR_ACCRUAL):
        assert _account(award, account) > _account(base, account)


@pytest.mark.parametrize("caller", [None, Decimal("0.23")])
def test_the_computed_tfr_rate_also_taxes_the_award(caller: Decimal | None) -> None:
    """The safeguard rate on EUR 90,000 taxes the award unless overridden."""
    end = date(2026, 1, 31)
    tfr = TerminationTFREvent(end)
    award = ArrearsEvent(
        end, Decimal(2000), separate_tax_rate=caller, on_termination=True
    )
    period = EmploymentPeriod(date(2014, 2, 1), end)
    events = (tfr, award)
    initial = settlement._run(employment_period=period, events=events)
    (payout,) = (d for d in initial.decisions if d.reason_code == "tfr_due")
    quota = Decimal(payout.inputs["run_quota"])
    fund = TfrFundBalance(2025, Decimal(90000) - quota, Decimal(0), Decimal(0))
    result = settlement._run(employment_period=period, tfr_fund=fund, events=events)
    (tax,) = (d for d in result.decisions if d.reason_code == "average_rate")
    (charge,) = (d for d in result.decisions if d.reason_code == "termination_award")
    assert tax.inputs["brackets_year"] == "2006"
    assert tax.inputs["reference_income"] == Decimal(90000)
    assert tax.amount == Decimal(30490)
    rate = Decimal(30490) / Decimal(90000) if caller is None else caller
    assert charge.inputs["separate_tax_rate"] == rate
    assert charge.inputs["rate_source"] == (
        "tfr_settlement" if caller is None else "caller"
    )
    assert charge.amount == settlement._money(Decimal(charge.inputs["taxable"]) * rate)
    assert all(i.code != "termination_award_rate_unknown" for i in result.issues)


def test_on_termination_is_a_bool() -> None:
    """A non-bool flag is refused."""
    with pytest.raises(InvalidInputError, match="on_termination"):
        ArrearsEvent(
            event_date=date(_YEAR, _MONTH, 28),
            amount=Decimal(1),
            on_termination="yes",  # type: ignore[arg-type]
        )
