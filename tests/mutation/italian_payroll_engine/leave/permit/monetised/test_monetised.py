"""Federmeccanica art. 5: the 8 PAR hours of the steel shift workers, in money.

"Per gli stessi lavoratori turnisti addetti al settore siderurgico, tale
permesso di 8 ore è monetizzato [...]; la monetizzazione è corrisposta
insieme alla tredicesima mensilità al valore retributivo sul quale la stessa
è computata" (CCNL 5 febbraio 2021, PDF p. 155).  The run paying the
thirteenth pays 8 hours over the divisor 173 of that thirteenth.
"""

from __future__ import annotations

import json
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.bundle.loaders import read_resource
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.extra_month.settlement.services import (
    ExtraMonthSettlement,
)
from italian_payroll_engine.inputs import EmploymentPeriod, IndividualElement
from italian_payroll_engine.leave.permit.monetised.services import (
    monetised_permit_payment,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.loaders import _parse_policy_rules
from italian_payroll_engine.pay_item.policies import PolicyResolver
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_SLUG = "metalmeccanico-federmeccanica"


def _run(
    subsector: str | None,
    shifts: bool | None,
    *,
    thirteenth: bool = True,
    period: EmploymentPeriod | None = None,
    month: int = 12,
    elements: tuple[IndividualElement, ...] = (),
    seniority: SeniorityFact | None = None,
    policies: PolicyResolver | None = None,
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), subsector=subsector),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 28),
            ccnl_id=_SLUG,
            level_code="C3",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            qualifying_shifts=shifts,
            employment_period=period,
            individual_elements=elements,
            seniority=seniority,
            run=PayrollRun.thirteenth(2026, 12) if thirteenth else None,
        ),
        repo=bundled_repository(),
        resolver=policies or bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(result: PeriodResult) -> Decimal | None:
    found = [
        i.amount for i in result.pay_items if i.item_id.startswith("permit_monetised_")
    ]
    return found[0] if found else None


def _extra_gross(result: PeriodResult) -> Decimal:
    (amount,) = (
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary_")
    )
    return amount


def test_the_thirteenth_of_a_steel_shift_worker_pays_8_hours() -> None:
    """8 / 173 of the thirteenth paid: 8 x 2211.43 / 173 = 102.26."""
    result = _run("steel", True)
    expected = (Decimal(8) * _extra_gross(result) / Decimal(173)).quantize(
        Decimal("0.01"), ROUND_HALF_UP
    )

    assert _paid(result) == expected == Decimal("102.26")


@pytest.mark.parametrize(
    ("subsector", "shifts"),
    [("steel", False), ("general", True), ("general", False)],
)
def test_other_workers_take_no_money(subsector: str, shifts: bool) -> None:
    """A day worker of steel, or a shift worker outside steel."""
    assert _paid(_run(subsector, shifts)) is None


@pytest.mark.parametrize(
    ("subsector", "shifts"), [("steel", None), (None, True), (None, None)]
)
def test_unstated_facts_pay_no_hours(
    subsector: str | None, shifts: bool | None
) -> None:
    """A pending fact: nothing is paid until the rotation and sector are known."""
    assert _paid(_run(subsector, shifts)) is None


def test_a_regular_month_pays_nothing_and_accrues_no_leave() -> None:
    """The hours are money, never leave: the PAR stays at 124."""
    result = _run("steel", True, thirteenth=False, month=3)

    assert _paid(result) is None
    (rol,) = [
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.ROL
    ]
    assert rol.accrued_twelfths == Decimal(124)


def test_the_ratei_at_the_termination_carry_the_hours() -> None:
    """A leaver of 30 June: the ratei of the thirteenth and their 8 hours."""
    period = EmploymentPeriod(date(2020, 1, 1), date(2026, 6, 30))
    result = _run("steel", True, thirteenth=False, period=period, month=6)

    paid = _paid(result)
    assert paid is not None
    assert paid > 0


def _base(result: PeriodResult) -> Decimal:
    (found,) = (d for d in result.decisions if d.reason_code == "accrued")
    return Decimal(found.inputs["base"])


def test_the_hours_on_an_element_out_of_the_tfr() -> None:
    """173.00 more in the thirteenth: 8.00 more, paid and not in the TFR base."""

    def run(*, tfr: bool) -> PeriodResult:
        element = IndividualElement(
            "element", Decimal(173), absorbable=False, tfr_relevant=tfr
        )
        return _run("steel", True, elements=(element,))

    without, outside, inside = _run("steel", True), run(tfr=False), run(tfr=True)

    assert _paid(outside) == _paid(inside) == Decimal("110.26")
    assert abs(_base(outside) - _base(without)) <= Decimal("0.01")
    assert abs(_base(inside) - _base(without) - 181) <= Decimal("0.01")


def test_the_hours_of_the_ratei_on_an_element_out_of_the_tfr() -> None:
    """Six twelfths of the thirteenth at 30 June: 4.00, out of the TFR base."""
    period = EmploymentPeriod(date(2020, 1, 1), date(2026, 6, 30))
    element = IndividualElement(
        "element", Decimal(173), absorbable=False, tfr_relevant=False
    )

    def june(*elements: IndividualElement) -> PeriodResult:
        return _run(
            "steel",
            True,
            thirteenth=False,
            period=period,
            month=6,
            elements=elements,
        )

    without, outside = june(), june(element)
    paid, before = _paid(outside), _paid(without)

    assert paid is not None
    assert before is not None
    assert paid - before == Decimal("4.00")
    assert abs(_base(outside) - _base(without)) <= Decimal("0.01")


def test_the_money_of_the_hours_is_ordinary_pay() -> None:
    """2211.43 + 102.26 = 2313.69: base of the contributions and of the tax.

    The base is in whole euro, 2314.  The tax is the first bracket, 23%, of
    2313.69 less the 219.60 of the worker's contributions: 481.64.
    """
    result = _run("steel", True)
    (entry,) = (
        e for e in result.ledger_entries if e.entry_id.startswith("permit_monetised_")
    )
    (ivs,) = (
        c for c in result.contribution_breakdown.components if c.name == "ivs_employee"
    )

    (item,) = (i for i in result.pay_items if i.item_id == entry.pay_item_id)

    assert entry.policy_decision_id == "it/earning/ordinary"
    assert item.source
    assert ivs.base == Decimal(2314)
    assert result.tax_computation.ordinary_tax == Decimal("481.64")


def _outside_every_base() -> PolicyResolver:
    """Take the fixed allowances out of every base of the bundled policies.

    Returns:
        The bundled policies, the fixed allowances exempt and excluded.
    """
    rules = json.loads(read_resource("pay_item/italy.json"))
    ordinary = rules[0]
    ordinary["kinds"].remove("fixed_allowance_earning")
    rules.append(
        ordinary
        | {
            "policy_id": "it/earning/test_exempt",
            "kinds": ["fixed_allowance_earning"],
            "tax": "exempt",
            "contribution": "excluded",
            "tfr": "excluded",
        }
    )
    return PolicyResolver(_parse_policy_rules(rules))


def test_the_policy_of_the_caller_decides_the_bases_of_the_hours() -> None:
    """Exempt and excluded: the 102.26 are paid and enter no base.

    Only the 2211.43 of the thirteenth remain: a base of 2211 euro, 209.82
    of contributions, 23% of 2001.61 in tax, and in the TFR 2211.43 / 13.5
    less 0.50% of 2211.
    """
    result = _run("steel", True, policies=_outside_every_base())
    plain = _run("general", True, policies=_outside_every_base())
    (ivs,) = (
        c for c in result.contribution_breakdown.components if c.name == "ivs_employee"
    )
    (tfr,) = (i.amount for i in result.pay_items if i.item_id.startswith("tfr_"))

    assert _paid(result) == Decimal("102.26")
    assert ivs.base == Decimal(2211)
    assert result.tax_computation.ordinary_tax == Decimal("460.37")
    assert tfr == Decimal("152.75")
    assert result.period_net - plain.period_net == Decimal("102.26")


def test_the_seniority_of_the_thirteenth_is_in_the_value_of_the_hours() -> None:
    """The hours are 8 / 173 of the whole thirteenth, seniority included."""
    since = SeniorityFact.since(date(2015, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    result = _run("steel", True, seniority=since)
    parts = [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith(("base_salary_", "seniority_"))
    ]
    whole = sum(parts, Decimal(0))

    assert len(parts) == 2
    assert _paid(result) == (8 * whole / 173).quantize(Decimal("0.01"), ROUND_HALF_UP)


def test_the_ratei_of_one_month_carry_their_share_of_the_hours() -> None:
    """Hired and left in January: 2158.26 / 12 = 179.86, and 8 / 173 of it."""
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 31))
    result = _run("steel", True, thirteenth=False, period=period, month=1)

    assert _paid(result) == Decimal("8.32")


def test_a_ccnl_without_work_rules_monetises_nothing() -> None:
    """No permit, so no hours to pay."""
    ccnl = load_ccnl(_SLUG).model_copy(update={"work_rules": None})
    ctx = SimpleNamespace(contract=SimpleNamespace(ccnl=ccnl))

    result = monetised_permit_payment(cast("RunContext", ctx))

    assert result == ExtraMonthSettlement()


def test_without_monetised_hours_the_divisor_is_not_read() -> None:
    """A thirteenth of December 2026 whose divisor starts in 2027."""
    ccnl = load_ccnl("commercio-confcommercio")
    later = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2027, 1, 1), valid_until=None, value=Decimal(168)
            ),
        )
    )
    parameters = ccnl.parameters.model_copy(update={"hourly_divisor": later})
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=ccnl.model_copy(update={"parameters": parameters}),
            tctx=SimpleNamespace(competence=date(2026, 12, 1)),
        ),
        run_kind=RunKind.THIRTEENTH,
        chain=MonthlyPayChain(base=Decimal(1700), seniority=Decimal(0), allowances=()),
        request=SimpleNamespace(
            employer=EmployerProfile(headcount=Headcount(50)), qualifying_shifts=None
        ),
    )

    result = monetised_permit_payment(cast("RunContext", ctx))

    assert result == ExtraMonthSettlement()
