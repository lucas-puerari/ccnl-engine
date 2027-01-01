"""The months of a probation a fund charges once it is over."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.fund.health.probation.rules import (
    arrears_months,
    arrears_notice,
    months_owed,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext


def _period(start: date, until: date | None) -> EmploymentPeriod:
    return EmploymentPeriod(start, None, probation_until=until)


@pytest.mark.parametrize(
    ("start", "until", "month", "owed"),
    [
        (date(2026, 4, 1), date(2026, 5, 31), date(2026, 6, 1), "2"),
        (date(2026, 4, 16), date(2026, 5, 31), date(2026, 6, 1), "1.5"),
        (date(2026, 4, 30), date(2026, 5, 1), date(2026, 6, 15), None),
        (date(2025, 11, 1), date(2026, 1, 20), date(2026, 2, 1), "3"),
        (date(2026, 1, 1), date(2026, 1, 31), date(2026, 2, 1), "1"),
        (date(2026, 4, 1), date(2026, 6, 1), date(2026, 6, 1), "0"),
        (date(2026, 4, 1), date(2026, 4, 30), date(2026, 6, 1), "0"),
        (date(2026, 4, 1), None, date(2026, 6, 1), "0"),
    ],
)
def test_the_months_from_the_hire(
    start: date, until: date | None, month: date, owed: str | None
) -> None:
    """Owed by the run after the probation alone, the hire month by its days."""
    expected = 1 + Decimal(1) / 30 if owed is None else Decimal(owed)

    assert months_owed(_period(start, until), month) == expected


def test_an_unstated_period_owes_none() -> None:
    """No date of the hire, no months."""
    assert months_owed(None, date(2026, 6, 1)) == 0


def _context(kind: RunKind = RunKind.REGULAR) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=kind,
            contract=SimpleNamespace(tctx=SimpleNamespace(competence=date(2026, 6, 1))),
            request=SimpleNamespace(
                employment_period=_period(date(2026, 4, 1), date(2026, 5, 31))
            ),
        ),
    )


def _fund(code: str, *, arrears: bool) -> ContractualFund:
    return cast(
        "ContractualFund", SimpleNamespace(code=code, probation_arrears=arrears)
    )


def test_a_fund_goes_back_on_a_regular_run_alone() -> None:
    """Not on the thirteenth, nor for a fund that starts after the probation."""
    back, plain = _fund("a", arrears=True), _fund("b", arrears=False)

    assert arrears_months(_context(), back) == 2
    assert arrears_months(_context(), plain) == 0
    assert arrears_months(_context(RunKind.THIRTEENTH), back) == 0


def test_the_notice_names_the_funds_that_go_back() -> None:
    """One notice that does not block, none when no fund goes back."""
    funds = (_fund("a", arrears=True), _fund("b", arrears=False))
    (notice,) = arrears_notice((*funds, _fund("c", arrears=True)), _context())

    assert notice.code == "contractual_fund_probation_arrears"
    assert notice.message == (
        "the probation is over and a, c is owed from the hire: the earlier months "
        "are charged on the pay of this run, an extra month paid in them left out"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.RULE
    assert notice.capability == "contractual_funds"
    assert notice.blocks is False
    assert arrears_notice(funds[1:], _context()) == ()
