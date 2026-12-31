"""Direct checks of opening TFR funds, quotas and rule availability."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.severance.loaders import load_tfr_settlement_rules
from italian_payroll_engine.severance.settlement.fund import services
from italian_payroll_engine.severance.settlement.fund.services import (
    _Fund,
    _fund,
    _quotas_before,
    _revaluation,
    _rules_of,
)
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ZERO = Decimal(0)


@pytest.mark.parametrize(("hired", "complete"), [(2025, False), (2026, True)])
def test_quota_requires_january_only_for_prior_year_hires(
    hired: int, complete: bool
) -> None:
    """The known €400 quota lacks January, which a February hire does not need."""
    accrual = SimpleNamespace(
        tfr_quota=Mock(return_value=SimpleNamespace(amount=Decimal(400))),
        runs_of=Mock(return_value=(SimpleNamespace(month=2, kind=RunKind.REGULAR),)),
    )
    month = PeriodId(2026, 3)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            cp=month,
            request=SimpleNamespace(period_id=month),
            opening=SimpleNamespace(accrual=accrual),
        ),
    )
    assert _quotas_before(ctx, date(hired, 2, 1)) == (
        Decimal(400) if complete else None
    )


@pytest.mark.parametrize("hire", [2025, 2026])
def test_undeclared_fund_for_a_new_hire_has_known_zero_revaluations(hire: int) -> None:
    """Only a current-year hire has a known empty opening fund without a fact."""
    ctx = cast("RunContext", SimpleNamespace(request=SimpleNamespace(tfr_fund=None)))
    assert _fund(ctx, 2026, date(hire, 1, 1)) == (
        _Fund(_ZERO, _ZERO, _ZERO) if hire == 2026 else None
    )


def test_missing_run_revaluation_stays_unknown_for_a_positive_fund(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A €1,000 fund cannot assume zero when its revaluation was not decided."""
    run = Mock(return_value=None)
    monkeypatch.setattr(services, "run_tfr_revaluation", run)
    ctx = cast("RunContext", SimpleNamespace())
    assert _revaluation(ctx, _Fund(Decimal(1000), _ZERO, _ZERO)) is None
    run.assert_called_once_with(ctx)


@pytest.mark.parametrize("cessation_year", [2025, 2026])
def test_settlement_rules_apply_only_in_the_correct_tax_year(
    cessation_year: int,
) -> None:
    """A 2026 tax context cannot supply the prior year's settlement rules."""
    settlement = present(load_tfr_settlement_rules(2026))
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                year_rules=SimpleNamespace(year=2026, tfr_settlement=settlement)
            )
        ),
    )
    assert _rules_of(ctx, cessation_year) is (
        settlement if cessation_year == 2026 else None
    )
