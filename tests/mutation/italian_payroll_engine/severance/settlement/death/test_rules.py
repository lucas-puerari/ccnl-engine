"""Conventional TFR quota of the missing service months at a death.

A worker hired 1 January 2020 under a clause of five years of minimum
service dies on 30 June 2024, before the anniversary of 1 January 2025.  Of
the 60 months the clause counts 40 were served, so 20 are missing.  With a
TFR pay of 2,700 and 13.5 accruals a year the monthly quota is 2,700 / 13.5
= 200 (twelve payments a year), and the supplement is 20 x 200 = 4,000.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.severance.settlement.death import rules as death_rules
from italian_payroll_engine.severance.settlement.death.rules import death_supplement
from italian_payroll_engine.termination.inputs import TerminationTFREvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_START = date(2020, 1, 1)
_DEATH = date(2024, 6, 30)
_AFTER = date(2026, 1, 1)
_MINIMUM = 5
_MONTHS_SERVED = 40
_TFR_PAY = _D(2700)
_DIVISOR = _D("13.5")


@pytest.fixture(autouse=True)
def _twelve_payments(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fix the payments of the year at twelve, so the quota is 2,700 / 13.5."""
    monkeypatch.setattr(death_rules, "yearly_payments", lambda _ccnl, _day: _D(12))


def _work(minimum: int | None) -> SimpleNamespace:
    """Return the work rules of a CCNL with the death minimum given.

    Returns:
        The work rules, with their notice.
    """
    return SimpleNamespace(notice=SimpleNamespace(death_minimum_service_years=minimum))


def _period(ended_by: TerminationCause | None) -> SimpleNamespace:
    """Return the employment period of the worker, ended as given.

    Returns:
        The period, without probation.
    """
    return SimpleNamespace(started_on=_START, ended_by=ended_by, probation_until=None)


_DEFAULT = object()


def _context(
    *,
    work: object = _DEFAULT,
    period: object = _DEFAULT,
    contract: object = None,
) -> RunContext:
    """Return the run context of the worker, permanent and dead by default.

    Returns:
        The context as the supplement reads it.
    """
    work_rules = _work(_MINIMUM) if work is _DEFAULT else work
    employment = _period(TerminationCause.DEATH) if period is _DEFAULT else period
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(work_rules=work_rules),
                year_rules=SimpleNamespace(
                    tfr=SimpleNamespace(accrual_divisor=_DIVISOR)
                ),
            ),
            request=SimpleNamespace(
                employment_period=employment,
                contract_type=Permanent() if contract is None else contract,
            ),
            tfr_pay=_TFR_PAY,
        ),
    )


def _event(on: date = _DEATH, survivor: bool | None = True) -> TerminationTFREvent:
    """Return the termination event of the death.

    Returns:
        The event, with the survivor eligibility given.
    """
    return TerminationTFREvent(on, eligible_death_survivor=survivor)


def test_a_death_before_the_anniversary_pays_the_missing_months() -> None:
    """20 missing months x 200 a month = 4,000, and the minimum is five years."""
    amount, short, minimum = death_supplement(_context(), _event(), _MONTHS_SERVED)
    assert amount == _D(4000)
    assert short is True
    assert minimum == _MINIMUM


def test_a_death_after_the_anniversary_owes_nothing_and_keeps_the_minimum() -> None:
    """Served past five years: no supplement, the minimum is still reported."""
    assert death_supplement(_context(), _event(_AFTER), _MONTHS_SERVED) == (
        _D(0),
        False,
        _MINIMUM,
    )


def test_a_dismissal_owes_no_supplement_and_keeps_the_minimum() -> None:
    """The clause covers the death only; a dismissal of the same worker pays nothing."""
    context = _context(period=_period(TerminationCause.DISMISSAL))
    assert death_supplement(context, _event(), _MONTHS_SERVED) == (
        _D(0),
        False,
        _MINIMUM,
    )


def test_a_survivor_not_eligible_owes_no_supplement() -> None:
    """Short of the anniversary, the survivor must be eligible for the supplement."""
    assert death_supplement(_context(), _event(survivor=False), _MONTHS_SERVED) == (
        _D(0),
        True,
        _MINIMUM,
    )


def test_unknown_months_owe_no_supplement() -> None:
    """Without the months served the missing ones are not known."""
    assert death_supplement(_context(), _event(), None) == (_D(0), True, _MINIMUM)


def test_a_worker_without_period_owes_no_supplement() -> None:
    """No employment period: nothing to compute, the minimum is still reported."""
    assert death_supplement(_context(period=None), _event(), _MONTHS_SERVED) == (
        _D(0),
        False,
        _MINIMUM,
    )


def test_a_ccnl_without_work_rules_has_no_minimum() -> None:
    """No work rules: no minimum and no supplement."""
    context = _context(work=None)
    assert death_supplement(context, _event(), _MONTHS_SERVED) == (
        _D(0),
        False,
        None,
    )


def test_a_ccnl_without_notice_rules_has_no_minimum() -> None:
    """Work rules without a notice clause: no minimum and no supplement."""
    context = _context(work=SimpleNamespace(notice=None))
    assert death_supplement(context, _event(), _MONTHS_SERVED) == (
        _D(0),
        False,
        None,
    )


def test_a_fixed_term_apprentice_is_not_covered() -> None:
    """Only permanent and open-ended apprentices are covered by the minimum."""
    apprentice = Apprentice(months_elapsed=3, fixed_term=True)
    context = _context(contract=apprentice)
    assert death_supplement(context, _event(), _MONTHS_SERVED) == (
        _D(0),
        False,
        _MINIMUM,
    )


def test_an_open_ended_apprentice_is_covered() -> None:
    """An apprentice on an open-ended contract has the same supplement."""
    apprentice = Apprentice(months_elapsed=3, fixed_term=False)
    context = _context(contract=apprentice)
    assert death_supplement(context, _event(), _MONTHS_SERVED) == (
        _D(4000),
        True,
        _MINIMUM,
    )
