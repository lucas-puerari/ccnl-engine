"""Direct checks of the inputs routed through the pay chain."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock, patch

import pytest

from italian_payroll_engine.apprenticeship.cohort.rules import dual_cohort
from italian_payroll_engine.apprenticeship.models import UnderClassificationPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element import rules, services
from italian_payroll_engine.compensation.element.models import (
    ChainSeniority,
    ChainWorker,
)
from italian_payroll_engine.compensation.element.rules import (
    _allowance_active,
    _level_chain,
)
from italian_payroll_engine.compensation.element.services import (
    _contract_chain,
    _resolve_chain,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.entry.models import EntryPay
from italian_payroll_engine.compensation.entry.rules import (
    _entry_pay_problem,
    entry_level,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.clock.services import service_clocks
from italian_payroll_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.seniority.promotion.inputs import SeniorityPromotion
from tests.unit.italian_payroll_engine.compensation.element.rules import test_chain

_DAY = date(2026, 3, 1)
_HIRED = date(2024, 3, 1)
_ROLES = frozenset({"certified"})


@pytest.mark.parametrize("mode", ["bonus", "zero", "apprentice"])
def test_resolve_chain_forwards_facts_and_gates_the_maxed_raise(
    mode: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The maxed raise turns a 20 increment into 25 only for eligible staff."""
    ccnl = load_ccnl("commercio-confcommercio")
    level = ccnl.level_by_code("4")
    apprentice = Apprentice(5, track="standard")
    contract = apprentice if mode == "apprentice" else Permanent()
    worker = ChainWorker(
        roles=_ROLES,
        category=None,
        hired_on=_HIRED,
        weekly_hours=None,
        full_time_weekly_hours=None,
    )
    fact = SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS)
    service = ChainSeniority(
        months=24,
        increment_months=6,
        level_started_on=None,
        fact=fact,
        career_months=None,
    )
    maxed = Mock(return_value=Decimal(5))
    cohort = Mock(wraps=dual_cohort)
    initial = MonthlyPayChain(
        base=Decimal(1200),
        seniority=Decimal(0 if mode == "zero" else 20),
        allowances=(),
    )
    contract_chain = Mock(return_value=(initial, None))
    monkeypatch.setattr(services, "maxed_bonus", maxed)
    monkeypatch.setattr(services, "dual_cohort", cohort)
    monkeypatch.setattr(services, "_contract_chain", contract_chain)
    with patch.object(
        MonthlyPayChain,
        "for_fixed_term",
        autospec=True,
        side_effect=MonthlyPayChain.for_fixed_term,
    ) as terms:
        chain, scaling = _resolve_chain(
            ccnl, level, contract, _DAY, worker=worker, service=service
        )
        terms.assert_called_once_with(chain, False, _ROLES, _HIRED, _DAY)
    assert contract_chain.call_args.kwargs["seniority_months"] == 24
    if mode == "apprentice":
        cohort.assert_called_once_with(ccnl, level, apprentice, _HIRED)
    else:
        cohort.assert_not_called()
    assert contract_chain.call_args.kwargs["increment_months"] == 6
    if mode == "bonus":
        maxed.assert_called_once_with(ccnl.parameters.seniority_increments, fact, _DAY)
    else:
        maxed.assert_not_called()
    assert (chain.base, chain.seniority, scaling) == (
        Decimal(1200),
        Decimal({"bonus": 25, "zero": 0, "apprentice": 20}[mode]),
        None,
    )


@pytest.mark.parametrize(
    ("hire", "fact_on", "months", "day", "paid"),
    [
        (date(2000, 1, 1), date(2026, 2, 1), 83, date(2026, 2, 1), "80"),
        (date(2000, 1, 1), date(2026, 2, 1), 83, _DAY, "189.61"),
        (date(2000, 1, 1), _DAY, 84, _DAY, "80"),
        (date(2000, 1, 1), date(2026, 3, 15), 84, _DAY, "80"),
        (date(2000, 1, 1), date(2026, 3, 15), 84, date(2029, 2, 15), "80"),
        (date(2000, 1, 1), date(2026, 3, 15), 84, date(2029, 3, 15), "189.61"),
        (date(1995, 7, 1), date(2026, 2, 1), 83, _DAY, "189.61"),
        (date(1995, 7, 2), date(2026, 2, 1), 46, _DAY, "189.61"),
    ],
)
def test_stated_pay_uses_the_nomination_clock_only_for_new_steps(
    hire: date, fact_on: date, months: int, day: date, paid: str
) -> None:
    """The EUR 80 award stays, and each later nomination step adds 109.61."""
    ccnl = load_ccnl("bancari-abi")
    fact = SeniorityFact(
        months,
        fact_on,
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(1, Decimal(80)),
        promotion=SeniorityPromotion(date(2022, 3, 15), "QD2"),
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(day.year, day.month),
        payment_date=day,
        ccnl_id="bancari-abi",
        level_code="QD3",
        contract_type=Permanent(),
        seniority=fact,
        employment_period=EmploymentPeriod(hire),
    )
    ordinary, steps, award = service_clocks(ccnl, request, None, day, "QD3")
    service = ChainSeniority(
        months=ordinary,
        increment_months=steps,
        level_started_on=None,
        fact=fact,
        career_months=None,
        award_clock=award,
    )
    worker = ChainWorker(
        roles=frozenset(),
        category=None,
        hired_on=hire,
        weekly_hours=None,
        full_time_weekly_hours=None,
    )
    chain, _ = _resolve_chain(
        ccnl,
        ccnl.level_by_code("QD3"),
        Permanent(),
        day,
        worker=worker,
        service=service,
    )
    assert chain.seniority == Decimal(paid)


def _entry_rule() -> EntryPay:
    return EntryPay(
        required_role="certified",
        periods=(
            UnderClassificationPeriod(
                months_from=0,
                months_until=12,
                levels_below=0,
                percentage=Decimal("0.80"),
            ),
        ),
    )


def test_contract_chain_passes_certified_roles_to_entry_pay() -> None:
    """The certified entrant receives 1257.46 x 80% = 1005.97."""
    ccnl = load_ccnl("commercio-confcommercio").model_copy(
        update={"entry_pay": _entry_rule()}
    )
    chain, scaling = _contract_chain(
        ccnl,
        ccnl.level_by_code("4"),
        Permanent(entry_pay=True),
        _DAY,
        seniority_months=2,
        increment_months=2,
        roles=_ROLES,
        worker_category=None,
        hired_on=date(2026, 1, 1),
    )
    assert (chain.base, chain.seniority, scaling) == (
        Decimal("1005.97"),
        Decimal(0),
        None,
    )


@pytest.mark.parametrize("roles", [_ROLES, frozenset(), None])
def test_entry_level_requires_a_certified_role(roles: frozenset[str] | None) -> None:
    """The required role passes; missing and explicitly empty roles do not."""
    rule = _entry_rule()
    ccnl = load_ccnl("commercio-confcommercio").model_copy(update={"entry_pay": rule})
    level = ccnl.level_by_code("4")
    hired = date(2026, 1, 1)
    problem = _entry_pay_problem(ccnl, level, rule, None, roles, hired)
    if roles == _ROLES:
        assert problem is None
        assert entry_level(
            ccnl, level, True, hired, _DAY, roles=roles
        ).base_salary.value_at(_DAY) == Decimal("1005.97")
        return
    with pytest.raises(InvalidInputError) as raised:
        entry_level(ccnl, level, True, hired, _DAY, roles=roles)
    error = raised.value
    assert (error.field, error.feature) == ("Permanent.entry_pay", "base_salary")
    assert str(error) == problem == "entry pay needs role certified"


def test_level_chain_keeps_category_and_increment_clock(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The 25 allowance counts for the declared category; comparison keeps its clock."""
    ccnl = load_ccnl("commercio-confcommercio")
    allowance = test_chain._gated(20, None).model_copy(
        update={
            "eligible_categories": (WorkerCategory.IMPIEGATO,),
        }
    )
    level = ccnl.level_by_code("4").model_copy(
        update={"fixed_allowances": (allowance,)}
    )
    amount = Mock(return_value=Decimal(20))
    monkeypatch.setattr(rules, "_seniority_amount", amount)
    chain = _level_chain(
        ccnl,
        level,
        1,
        _ROLES,
        _DAY,
        worker_category=WorkerCategory.IMPIEGATO,
        is_apprentice=True,
        seniority_months=25,
        increment_months=24,
    )
    assert (chain.base, chain.seniority, chain.allowances_total) == (
        Decimal("1257.46"),
        Decimal(20),
        Decimal(25),
    )
    ordinary, qualified = amount.call_args_list
    for called in (ordinary, qualified):
        assert called.args == (ccnl.parameters.seniority_increments, "4", 1, _DAY)
        assert called.kwargs["roles"] == _ROLES
        assert called.kwargs["seniority_months"] == 24
        assert called.kwargs["worker_category"] is WorkerCategory.IMPIEGATO
    assert ordinary.kwargs["is_apprentice"] is True
    assert qualified.kwargs["is_apprentice"] is False


@pytest.mark.parametrize(
    ("category", "start", "active"),
    [
        (WorkerCategory.IMPIEGATO, date(2026, 3, 2), True),
        (WorkerCategory.IMPIEGATO, date(2026, 2, 1), False),
        (WorkerCategory.OPERAIO, date(2026, 3, 1), False),
    ],
)
def test_allowance_active_at_zero_level_service(
    category: WorkerCategory,
    start: date,
    active: bool,
) -> None:
    """The eligible category holds the allowance below one month, floored at zero."""
    allowance = test_chain._gated(None, 1).model_copy(
        update={
            "level_service": True,
            "eligible_categories": (WorkerCategory.IMPIEGATO,),
        }
    )
    assert (
        _allowance_active(
            allowance,
            _ROLES,
            10,
            _DAY,
            level_started_on=start,
            category=category,
        )
        is active
    )
