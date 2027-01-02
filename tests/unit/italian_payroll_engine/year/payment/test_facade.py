"""The next run and the remaining payments of a plan, from the facade.

Commercio level 4, 2026: the first run is January, then February.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_DOWN, getcontext, localcontext
from types import SimpleNamespace
from unittest.mock import Mock, call, sentinel

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.amount.policies import ENGINE_CONTEXT
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.year.payment import facade
from tests.knowledge.italian_payroll_engine.balance.builders import unpaid_months_before
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_PLAN = year(commercio_l4())


@pytest.mark.parametrize("method", ["remaining_payments", "calculate_next_period"])
def test_a_state_of_another_type_is_refused_by_name(method: str) -> None:
    """The error names the argument and what it must be."""
    with pytest.raises(InvalidInputError) as refused:
        getattr(_ENGINE, method)(_PLAN, "may")

    assert str(refused.value) == "state must be a PeriodState; got 'may'"
    assert refused.value.field == "state"
    assert refused.value.feature == "competence_year"


def test_preview_excludes_only_payments_closed_in_the_selected_state() -> None:
    """The schedule lists both runs; the resumed preview starts with February."""
    opening = unpaid_months_before(2, day=28)
    plan = year(
        commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 2, 28))),
        opening_state=opening,
    )
    jan = PaymentId(PayrollRun.regular(2026, 1).identifier, date(2026, 1, 28))
    feb = PaymentId(PayrollRun.regular(2026, 2).identifier, date(2026, 2, 28))
    assert _ENGINE.plan_payments(plan) == (jan, feb)
    assert _ENGINE.remaining_payments(plan) == (feb,)
    closed = unpaid_months_before(3, day=28)
    assert _ENGINE.remaining_payments(plan, closed) == ()


def test_exhausted_plan_does_not_compute_another_payment() -> None:
    """Advancing the exhausted plan rejects state, without running a payslip."""
    plan = replace(
        _PLAN,
        employment=commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 31))),
    )
    closed = unpaid_months_before(2, day=28)
    with pytest.raises(
        InvalidInputError, match="the state has closed every run of the plan of 2026"
    ) as error:
        _ENGINE.calculate_next_period(plan, closed)
    assert (error.value.field, error.value.feature) == ("state", "competence_year")


@pytest.mark.parametrize("resume", [False, True])
def test_next_period_returns_the_single_unclosed_run(
    monkeypatch: pytest.MonkeyPatch, *, resume: bool
) -> None:
    """Use the selected opening and ask the year calculator for exactly one run."""
    repo, resolver = bundled_repository(), bundled_policies()
    engine = PayrollEngine(
        repository=repo, policies=resolver, mode=EngineMode.OPERATIONAL
    )
    converted = replace(_PLAN, opening_state=PeriodState(), payment_day=27)
    state = unpaid_months_before(2, day=27) if resume else None
    opening = converted.opening_state if state is None else state
    steps = Mock()
    steps.convert.return_value = converted
    steps.validate.return_value = None

    def calculate_one(*_args: object, **_kwargs: object) -> SimpleNamespace:
        assert (getcontext().prec, getcontext().rounding) == (
            ENGINE_CONTEXT.prec,
            ENGINE_CONTEXT.rounding,
        )
        return SimpleNamespace(period_results=(sentinel.next_run,))

    steps.calculate.side_effect = calculate_one
    monkeypatch.setattr(facade, "require_instance", steps.validate)
    monkeypatch.setattr(facade, "competence_plan", steps.convert)
    monkeypatch.setattr(facade, "calculate_competence_year", steps.calculate)

    with localcontext(prec=5, rounding=ROUND_DOWN):
        result = facade.PlanFacade.calculate_next_period(engine, _PLAN, state)
        assert (getcontext().prec, getcontext().rounding) == (5, ROUND_DOWN)

    assert steps.mock_calls == [
        call.validate(
            state, PeriodState, "state", feature="competence_year", optional=True
        ),
        call.convert(_PLAN),
        call.calculate(
            replace(converted, opening_state=opening),
            repo=repo,
            resolver=resolver,
            bundle_version=repo.bundle_version,
            mode=EngineMode.OPERATIONAL,
            limit=1,
        ),
    ]
    assert result is sentinel.next_run
