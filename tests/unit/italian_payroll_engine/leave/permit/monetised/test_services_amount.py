"""The value of the monetised PAR hours (Federmeccanica art. 5, steel shifts).

8 hours over the divisor 173 of the thirteenth: on 1,700 of base, 20 of
seniority and 10 of allowance, 8 x 1,730 / 173 = 80.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.settlement.services import (
    ExtraMonthSettlement,
)
from italian_payroll_engine.leave.permit.monetised.services import (
    monetised_permit_payment,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ALLOWANCE = Allowance(
    code="edr",
    description="EDR",
    monthly=TimeSeries(
        periods=(
            ValidityPeriod(
                value=Decimal(10), valid_from=date(2024, 1, 1), valid_until=None
            ),
        )
    ),
    months_per_year=13,
    tfr_relevant=True,
)
_PAY = MonthlyPayChain(
    base=Decimal(1700),
    seniority=Decimal(20),
    allowances=((_ALLOWANCE, Decimal(10)),),
)
_DAY = date(2026, 12, 18)


def _paid(
    kind: RunKind = RunKind.THIRTEENTH,
    *,
    shifts: bool | None = True,
    accrued: str | None = None,
    liquidated: ExtraMonthKind = ExtraMonthKind.THIRTEENTH,
) -> ExtraMonthSettlement:
    settlements: tuple[SimpleNamespace, ...] = ()
    if accrued is not None:
        ratei = SimpleNamespace(
            kind=liquidated,
            accrued=Decimal(accrued),
            fraction=Decimal("0.5"),
        )
        settlements = (ratei,)
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=load_ccnl("metalmeccanico-federmeccanica"),
            tctx=SimpleNamespace(competence=date(2026, 12, 1), payment=_DAY),
        ),
        run_kind=kind,
        chain=_PAY,
        ratei_chain=_PAY,
        settlements=settlements,
        request=SimpleNamespace(
            employer=EmployerProfile(headcount=Headcount(50), subsector="steel"),
            qualifying_shifts=shifts,
        ),
        resolver=bundled_policies(),
        policy_context=PolicyContext(year=2026, as_of=_DAY),
        run_id="december",
        cp=CompetencePeriod(year=2026, month=12),
    )
    return monetised_permit_payment(cast("RunContext", ctx))


def test_the_thirteenth_run_pays_the_hours_at_its_own_value() -> None:
    """One earning of 8 units, in every base."""
    found = _paid()

    amount = Decimal("80.00")
    (item,) = found.items
    (entry,) = found.entries
    assert (item.item_id, item.quantity, item.amount, item.payment_date) == (
        "permit_monetised_december",
        Decimal(8),
        amount,
        _DAY,
    )
    assert (entry.account, entry.amount) == (AccountKind.CASH_EARNINGS, amount)
    assert entry.policy_decision_id
    assert (found.inps_base, found.tfr_base, found.irpef_base) == (
        amount,
        amount,
        amount,
    )


def test_a_liquidated_thirteenth_pays_them_on_its_share() -> None:
    """Half a thirteenth: 865 of gross, 8 x 865 / 173 = 40.00."""
    found = _paid(RunKind.REGULAR, accrued="6")

    assert [i.amount for i in found.items] == [Decimal("40.00")]


@pytest.mark.parametrize(
    ("kind", "accrued"),
    [(RunKind.REGULAR, None), (RunKind.REGULAR, "0")],
    ids=["no_thirteenth", "no_rateo"],
)
def test_a_run_that_pays_no_thirteenth_pays_no_hours(
    kind: RunKind, accrued: str | None
) -> None:
    """The hours go with it."""
    assert _paid(kind, accrued=accrued) == ExtraMonthSettlement()


def test_a_liquidated_fourteenth_pays_no_hours() -> None:
    """The hours are paid with the thirteenth alone."""
    found = _paid(RunKind.REGULAR, accrued="6", liquidated=ExtraMonthKind.FOURTEENTH)

    assert found == ExtraMonthSettlement()


def test_a_worker_off_shifts_has_no_hours() -> None:
    """Zero hours, no earning."""
    assert _paid(shifts=False) == ExtraMonthSettlement()
