"""Unpaid overseas pay must not alter other runs' pension and tax bases."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.personal_withholding.foreign.services import (
    _applies,
    foreign_salary_due,
)
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(*, rule: bool, abroad: bool, kind: RunKind) -> RunContext:
    """Set only the overseas salary facts read by the rule.

    Returns:
        Minimal run context for the salary reduction switch.
    """
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(
                    parameters=SimpleNamespace(
                        foreign_iis_deduction=object() if rule else None
                    )
                )
            ),
            request=SimpleNamespace(
                foreign_service=abroad, foreign_iis_monthly=Decimal("120.00")
            ),
            run_kind=kind,
        ),
    )


def test_deduction_requires_overseas_service_and_rule() -> None:
    """A stated EUR 120 is not removed for a domestic or extra-month run."""
    assert _applies(_ctx(rule=True, abroad=True, kind=RunKind.REGULAR))
    assert not _applies(_ctx(rule=False, abroad=True, kind=RunKind.REGULAR))
    assert not _applies(_ctx(rule=True, abroad=False, kind=RunKind.REGULAR))
    assert not _applies(_ctx(rule=True, abroad=True, kind=RunKind.THIRTEENTH))


def test_declared_amount_is_not_reversed() -> None:
    """EUR 120 unpaid cash is a positive reduction, not a net deduction."""
    assert foreign_salary_due(
        _ctx(rule=True, abroad=True, kind=RunKind.REGULAR)
    ) == Decimal("120.00")
    assert foreign_salary_due(_ctx(rule=False, abroad=True, kind=RunKind.REGULAR)) == 0
    assert foreign_salary_due(_ctx(rule=True, abroad=False, kind=RunKind.REGULAR)) == 0
