"""The value of the monetised PAR hours (Federmeccanica art. 5, steel shifts).

8 hours over the divisor 173 of the thirteenth: on 1,700 of base, 20 of
seniority and 10 of allowance, 8 x 1,730 / 173 = 80.00.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.agreement.validity.rules import (
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.extra_month.settlement.services import (
    ExtraMonthSettlement,
)
from italian_payroll_engine.leave.permit.monetised.services import (
    monetised_permit_payment,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.policies import PolicyResolver, _Rule
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import RunKind
from tests.unit.italian_payroll_engine.absence.insured.builders import insured_request

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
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


def _steel_context(kind: RunKind, *, shifts: bool | None = True) -> RunContext:
    """Build the December run of a steel worker.

    Returns:
        The run context with a hand-valued pay chain.
    """
    req = insured_request(12)
    request = replace(
        req,
        employer=replace(req.employer, subsector="steel"),
        qualifying_shifts=shifts,
        payment_date=_DAY,
        run=PayrollRun(run_kind=kind, year=2026, month=12),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    return replace(ctx, chain=_PAY, ratei_chain=_PAY)


def _paid(
    kind: RunKind = RunKind.THIRTEENTH,
    *,
    shifts: bool | None = True,
    accrued: str | None = None,
    liquidated: ExtraMonthKind = ExtraMonthKind.THIRTEENTH,
) -> ExtraMonthSettlement:
    ctx = _steel_context(kind, shifts=shifts)
    settlements: tuple[ExtraMonthAccrual, ...] = ()
    if accrued is not None:
        start = date(2026, 1, 1)
        settlements = (
            ExtraMonthAccrual(
                kind=liquidated,
                window=AccrualWindow(start, start, date(2026, 12, 31)),
                months=int(accrued),
            ),
        )
    return monetised_permit_payment(replace(ctx, settlements=settlements))


def test_the_thirteenth_run_pays_the_hours_at_its_own_value() -> None:
    """One earning of 8 units, in every base."""
    found = _paid()

    amount = Decimal("80.00")
    (item,) = found.items
    (entry,) = found.entries
    assert (item.item_id, item.quantity, item.amount, item.payment_date) == (
        "permit_monetised_2026-12-thirteenth",
        Decimal(8),
        amount,
        _DAY,
    )
    assert (entry.account, entry.amount) == (AccountKind.CASH_EARNINGS, amount)
    assert entry.policy_decision_id
    assert item.source
    assert (found.inps_base, found.tfr_base, found.irpef_base) == (
        amount,
        amount,
        amount,
    )


@pytest.mark.parametrize(
    ("accrued", "amount"), [("6", Decimal("40.00")), ("1", Decimal("6.67"))]
)
def test_a_liquidated_thirteenth_pays_them_on_its_share(
    accrued: str, amount: Decimal
) -> None:
    """Half a thirteenth: 865 of gross, 8 x 865 / 173 = 40.00.

    One month: 141.67 base + 1.67 seniority + 0.83 allowance = 144.17;
    8 x 144.17 / 173 rounds to 6.67.
    """
    found = _paid(RunKind.REGULAR, accrued=accrued)

    assert [i.amount for i in found.items] == [amount]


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


@pytest.mark.parametrize(
    ("tax", "contribution", "tfr", "inps_base", "tfr_base", "irpef_base"),
    [
        ("exempt", "included", "included", 80, 80, 0),
        ("ordinary", "excluded", "included", 0, 80, 80),
        ("ordinary", "included", "excluded", 80, 0, 80),
    ],
)
def test_monetised_hours_enter_only_the_bases_allowed_by_policy(
    tax: str,
    contribution: str,
    tfr: str,
    inps_base: int,
    tfr_base: int,
    irpef_base: int,
) -> None:
    """Excluding a base does not take the EUR 80 earning out of the other bases."""
    ctx = _steel_context(RunKind.THIRTEENTH)
    rule = _Rule(
        policy_id="test/permit",
        policy_version="1",
        kinds=("fixed_allowance_earning",),
        effective_from=date(2020, 1, 1),
        effective_until=None,
        tax=tax,
        contribution=contribution,
        tfr=tfr,
        cost="employee_cash",
        legal_basis="test",
    )
    found = monetised_permit_payment(replace(ctx, resolver=PolicyResolver([rule])))

    assert (found.inps_base, found.tfr_base, found.irpef_base) == (
        Decimal(inps_base),
        Decimal(tfr_base),
        Decimal(irpef_base),
    )


class _NextYearDivisor(BundledKnowledgeRepository):
    """Use a contract whose divisor is only known from January 2027."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the contract with a future hourly divisor.

        Returns:
            The bundled contract with no divisor effective in December 2026.
        """
        contract = super().load_ccnl(ccnl_id)
        divisor = TimeSeries(
            periods=(
                ValidityPeriod(
                    value=Decimal(173), valid_from=date(2027, 1, 1), valid_until=None
                ),
            ),
        )
        parameters = contract.parameters.model_copy(update={"hourly_divisor": divisor})
        return contract.model_copy(update={"parameters": parameters})


def test_zero_thirteenth_does_not_need_an_effective_hourly_divisor() -> None:
    """A December hire below the accrual threshold has no hours to monetise."""
    req = insured_request(12)
    request = replace(
        req,
        employer=replace(req.employer, subsector="steel"),
        qualifying_shifts=True,
        run=PayrollRun(run_kind=RunKind.THIRTEENTH, year=2026, month=12),
        employment_period=EmploymentPeriod(date(2026, 12, 22)),
    )
    ctx = build_context(request, _NextYearDivisor(), bundled_policies())

    assert monetised_permit_payment(ctx) == ExtraMonthSettlement()


def test_tfr_base_leaves_out_the_share_of_an_excluded_individual_allowance() -> None:
    """Eight hours on 1,730 gross give EUR 80, less EUR 0.46 on the excluded 10."""
    ctx = _steel_context(RunKind.THIRTEENTH)
    excluded = _ALLOWANCE.model_copy(update={"individual": True, "tfr_relevant": False})
    chain = replace(_PAY, allowances=((excluded, Decimal(10)),))
    found = monetised_permit_payment(replace(ctx, chain=chain))

    assert found.tfr_base == Decimal("79.54")
