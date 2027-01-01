"""Direct checks of proration dates and probation terms."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.probation_exit.rules import probation_unknown
from italian_payroll_engine.compensation.proration import services
from italian_payroll_engine.compensation.proration.services import (
    _daily_basis,
    _hourly_basis,
    _probation_exit,
    run_proration,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.working_time.subsector.models import SubsectorRules
from tests.unit.italian_payroll_engine.compensation.proration.test_services import (
    _hourly_request,
    _request,
)

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_FIRST = date(2026, 3, 1)
_LAST = date(2026, 3, 10)
_CHAIN = MonthlyPayChain(base=Decimal(1600), seniority=Decimal(0), allowances=())


def test_hourly_basis_uses_first_day_without_a_selected_rate() -> None:
    """An ordinary worker earns 8 x 10, not the rate of the second day or a minimum."""
    ccnl = load_ccnl("edilizia-ance")
    hourly = ccnl.parameters.hourly_pay
    assert hourly is not None
    second = date(2026, 3, 2)
    divisor = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_FIRST, valid_until=second, value=Decimal(160)),
            ValidityPeriod(valid_from=second, valid_until=None, value=Decimal(200)),
        )
    )
    params = ccnl.parameters.model_copy(
        update={
            "hourly_divisor": divisor,
            "hourly_pay": hourly.model_copy(
                update={"minimum_service_hours": Decimal(5)}
            ),
        }
    )
    request = _hourly_request(_FIRST, Decimal(8))
    result = _hourly_basis(
        request,
        ccnl.model_copy(update={"parameters": params}),
        None,
        WorkerCategory.OPERAIO,
    )
    assert result is not None
    assert result.inputs() == {
        "ordinary_hours_worked": Decimal(8),
        "hourly_divisor": Decimal(160),
    }
    assert result.apply(_CHAIN).base == Decimal(80)


def test_daily_basis_prices_the_actual_and_possible_probation_span(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ten calendar days remain payable while probation is unknown."""
    ccnl = load_ccnl("bancari-abi")
    period = EmploymentPeriod(_FIRST, _LAST, TerminationCause.DISMISSAL)
    roles = frozenset({"sample"})
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(**{
            **vars(_request(_FIRST)),
            "employment_period": period,
            "roles": roles,
            "level_code": "3A1",
        }),
    )
    probation = Mock(wraps=probation_unknown)
    quota = Mock(wraps=services._month_quota)
    monkeypatch.setattr(services, "probation_unknown", probation)
    monkeypatch.setattr(services, "_month_quota", quota)
    worker = WorkerCategory.IMPIEGATO
    result = _daily_basis(request, ccnl, (_FIRST, _LAST), worker)
    assert ccnl.work_rules is not None
    assert ccnl.ruleset is not None
    probation.assert_called_once_with(
        ccnl.work_rules.probation_exit, period, _LAST, worker, roles, level="3A1"
    )
    assert len(quota.call_args_list) == 2
    alternative = quota.call_args_list[1]
    assert alternative.args[3:] == (ccnl.ruleset.id, (_FIRST, date(2026, 3, 31)))
    assert alternative.kwargs == {"half_month": False, "probation": True}
    assert result.notice is not None
    assert (result.notice.code, result.notice.fact, result.paid_until) == (
        "probation_exit_unknown",
        "probation_until",
        None,
    )
    assert result.proration is not None
    assert result.proration.units == Decimal(10)
    assert result.proration.divisor == Decimal(30)
    clause = f"{ccnl.ruleset.id}:work_rules.absence_rules.part_month_thirtieths"
    assert clause in {name for name, _ in result.rules}


def test_probation_exit_reads_default_sector_override() -> None:
    """An employer without a sector can still take the default sector rule."""
    rules = load_ccnl("bancari-abi").work_rules
    assert rules is not None
    clause = rules.probation_exit
    assert clause is not None
    override = clause.model_copy(update={"whole_month": False})
    own = rules.model_copy(
        update={"subsector_rules": {"": SubsectorRules(probation_exit=override)}}
    )
    request = _request(_FIRST)
    assert _probation_exit(rules, request) is clause
    assert _probation_exit(own, request) is override


def test_run_proration_passes_month_start_to_both_replacement_bases(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The two replacement bases see March 1, not the hire or payment date."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    request = _request(date(2026, 3, 15))
    home = Mock(return_value=None)
    percentage = Mock(return_value=None)
    monkeypatch.setattr(services, "home_work_basis", home)
    monkeypatch.setattr(services, "percentage_basis", percentage)
    result = run_proration(request, ccnl, RunKind.REGULAR)
    home.assert_called_once_with(request, ccnl, _FIRST, None)
    assert percentage.call_args.args[:3] == (request, ccnl, _FIRST)
    assert result.apply(_CHAIN).base == Decimal("861.54")
