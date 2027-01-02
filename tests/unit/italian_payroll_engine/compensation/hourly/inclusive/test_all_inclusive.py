"""The all-inclusive hourly pay of the Turismo extra and surroga workers.

Art. 155(3) of the 2010 text: the hourly pay "è comprensivo degli effetti
derivanti da tutti gli istituti economici diretti ed indiretti [...] ivi
compresi i ratei di tredicesima e quattordicesima mensilità, nonché di
trattamento di fine rapporto". Level 5 in May 2026: 5 hours x 14.85 =
74.25, with no TFR (74.25 / 13.5 = 5.50 before), no extra-month ratei and
no leave; the same worker without the role accrues all three.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hourly.inclusive.rules import (
    all_inclusive,
    inclusive_tfr_excluded,
    with_all_inclusive_rate,
)
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.compensation.proration.results import RunProration
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.extra_month.services import run_accrual
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.commission.rules import with_commission
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.legal_scenario

_SLUG = "turismo-federalberghi"
_CCNL = load_ccnl(_SLUG)
_EXTRA = frozenset({"extra"})


def _thirteenth(roles: frozenset[str]) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 15),
        ccnl_id=_SLUG,
        level_code="5",
        seniority=new_hire(),
        contract_type=FixedTerm(),
        roles=roles,
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
    )


def test_the_thirteenth_of_an_extra_is_refused() -> None:
    """The extra's thirteenth is in the hourly pay; another worker accrues it."""
    with pytest.raises(OutOfScopeError, match="thirteenth") as raised:
        run_accrual(_thirteenth(_EXTRA), _CCNL, date(2026, 12, 1))
    assert raised.value.reason == "extra_month_in_percentage"
    accrual = run_accrual(_thirteenth(frozenset()), _CCNL, date(2026, 12, 1))
    assert accrual is not None
    assert accrual.accrued == 12


def test_the_ccnl_of_an_extra_pays_twelve_months_without_leave() -> None:
    """Twelve payments sourced on the rate table; no leave, no Sunday clause."""
    assert with_all_inclusive_rate(_CCNL, None, "5") is _CCNL
    assert with_all_inclusive_rate(_CCNL, _EXTRA, "unknown") is _CCNL
    ccnl = with_all_inclusive_rate(_CCNL, _EXTRA, "5")
    months = ccnl.parameters.additional_months.periods
    assert {p.value for p in months} == {Decimal(12)}
    assert [p.valid_from for p in months] == [
        p.valid_from for p in _CCNL.parameters.additional_months.periods
    ]
    spec = _CCNL.parameters.hourly_pay
    assert spec is not None
    source = spec.rates[1].rate.periods[-1].provenance
    assert all(p.provenance == source for p in months)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.leave_rules is None
    assert ccnl.work_rules.sunday_holidays is None
    bare = _CCNL.model_copy(update={"work_rules": None})
    assert with_all_inclusive_rate(bare, _EXTRA, "5").work_rules is None


def test_the_ccnl_of_an_extra_has_no_seasonal_supplement() -> None:
    """Pubblici esercizi art. 95 is one of the institutes art. 164 c. 3 pays."""
    fipe = load_ccnl("pubblici-esercizi-fipe-angem")
    assert fipe.parameters.seasonal_supplement is not None
    ccnl = with_all_inclusive_rate(fipe, _EXTRA, "5")
    assert ccnl.parameters.seasonal_supplement is None
    assert ccnl.parameters.hourly_pay == fipe.parameters.hourly_pay
    assert with_all_inclusive_rate(fipe, frozenset(), "5") is fipe


def test_only_a_selected_rate_is_all_inclusive() -> None:
    """A CCNL without hourly pay or a worker without the role is not."""
    assert all_inclusive(_CCNL, _EXTRA, "5")
    assert not all_inclusive(_CCNL, frozenset(), "5")
    monthly = load_ccnl("terziario-confesercenti")
    assert not all_inclusive(monthly, _EXTRA, "5")
    assert with_all_inclusive_rate(monthly, _EXTRA, "5") is monthly


def test_the_tfr_leaves_out_the_base_of_a_rate_alone() -> None:
    """The base joins the excluded pay only on a selected hourly rate."""
    chain = MonthlyPayChain(base=Decimal("74.25"), seniority=Decimal(0), allowances=())
    proration = RunProration(span=None)
    assert inclusive_tfr_excluded(chain, proration, chain) == 0
    by_hours = HourlyBasis(Decimal(5), Decimal(172))
    assert (
        inclusive_tfr_excluded(chain, replace(proration, hourly=by_hours), chain) == 0
    )
    by_rate = replace(by_hours, rate=Decimal("14.85"))
    assert inclusive_tfr_excluded(
        chain, replace(proration, hourly=by_rate), chain
    ) == Decimal("74.25")


def test_an_element_beside_the_rate_keeps_its_tfr() -> None:
    """20.00 of an element enters the TFR, 7.00 of another does not."""
    chain = MonthlyPayChain(base=Decimal(70), seniority=Decimal(3), allowances=())
    chain = with_commission(chain, Decimal(20), "element", "in the TFR")
    out = with_commission(chain, Decimal(7), "other", "out of the TFR")
    allowance, amount = out.allowances[-1]
    outside = allowance.model_copy(update={"tfr_relevant": False})
    chain = replace(out, allowances=(*chain.allowances, (outside, amount)))
    by_hours = HourlyBasis(Decimal(5), Decimal(172))
    by_rate = replace(by_hours, rate=Decimal(14))

    found = [
        inclusive_tfr_excluded(chain, RunProration(span=None, hourly=basis), chain)
        for basis in (None, by_hours, by_rate)
    ]
    assert found == [Decimal(7), Decimal(7), Decimal(77)]


def test_the_hour_of_the_rate_can_price_the_supplements() -> None:
    """Level 5 is worth 14.85 x 172 in May 2026; the others and the extras as before."""
    spec = _CCNL.parameters.hourly_pay
    assert spec is not None
    assert not spec.rates_price_supplements
    own = spec.model_copy(update={"rates_price_supplements": True})
    parameters = _CCNL.parameters.model_copy(update={"hourly_pay": own})
    ccnl = with_all_inclusive_rate(
        _CCNL.model_copy(update={"parameters": parameters}), _EXTRA, "5"
    )
    may = date(2026, 5, 1)
    divisor = _CCNL.parameters.hourly_divisor.value_at(may)

    paid = {lv.code: lv.base_salary for lv in ccnl.levels}
    before = {lv.code: lv.base_salary for lv in _CCNL.levels}
    assert paid["5"].value_at(may) == Decimal("14.85") * divisor
    assert paid | {"5": before["5"]} == before
    rate = next(r.rate for r in spec.rates if r.level == "5")
    assert [(p.valid_from, p.provenance) for p in paid["5"].periods] == [
        (p.valid_from, p.provenance) for p in rate.periods
    ]
    plain = with_all_inclusive_rate(_CCNL, _EXTRA, "5")
    assert {lv.code: lv.base_salary for lv in plain.levels} == before
    assert ccnl.parameters.additional_months == plain.parameters.additional_months
