"""The 1% additional IVS and the massimale on a run, through the public API.

INPS circ. 6 of 30 January 2026: the first pensionable band of 2026 is
56,224.00 EUR, 4,685.00 a month, and the 1% applies "sulla quota di
retribuzione eccedente" it; the massimale of the base of a worker first
insured after 1995 (L. 335/1995 art. 2 c. 18) is 122,295.00 EUR.

Federmeccanica C3 impiegato, January 2026, 2,158.26 a month, with a bonus
in the month.  Industria of 50: the worker pays 9.19% IVS and 0.30% CIGS,
one contribution at the whole rate rounded once; above the massimale only
the minor rates apply (FILCTEM CGIL guide 2024 p. 21, the whole 9.49% to
cents once).  The INPS base is rounded to the whole euro (INPS circ.
208/2001).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from italian_payroll_engine import PayrollEngine, PeriodResult
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.results import BlockerCode
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    federmeccanica_c3,
    period,
)

_ENGINE = PayrollEngine.bundled()
_D = Decimal
_MONTHLY_THRESHOLD = _D("4685.00")
_MASSIMALE = _D("122295.00")
_WHOLE_RATE = _D("0.0949")
_MINOR_RATE = _D("0.0030")


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(_D("0.01"), rounding=ROUND_HALF_UP)


def _january(bonus: Decimal, *, history_known: bool = True) -> PeriodResult:
    employment = federmeccanica_c3(WorkerCategory.IMPIEGATO)
    if not history_known:
        employment = replace(employment, contribution_history=None)
    facts = replace(
        RESIDENT_ALGHERO,
        events=(BonusEvent(event_date=date(2026, 1, 15), amount=bonus),),
    )
    return _ENGINE.calculate_period(period(employment, 1, facts=facts))


def _component(result: PeriodResult, name: str) -> tuple[Decimal, Decimal] | None:
    found = [
        (c.base, c.amount)
        for c in result.contribution_breakdown.components
        if c.name == name
    ]
    return found[0] if found else None


def test_a_month_below_the_threshold_owes_no_additional_ivs() -> None:
    """2,158 a month is below 4,685: the worker pays 9.49% only, 204.79."""
    result = _january(_D(0))

    assert _component(result, "addizionale_1pct") is None
    assert result.contribution_breakdown.employee == _cent(_D(2158) * _WHOLE_RATE)


def test_a_month_above_the_threshold_owes_one_percent_of_the_excess() -> None:
    """A bonus of 3,000: base 5,158, excess 473, 1% = 4.73.

    The worker pays 5,158 x 9.49% = 489.49 plus 4.73: 494.22.
    """
    result = _january(_D(3000))

    base = _D(5158)
    additional = _cent((base - _MONTHLY_THRESHOLD) * _D("0.01"))
    assert additional == _D("4.73")
    assert _component(result, "addizionale_1pct") == (
        base - _MONTHLY_THRESHOLD,
        additional,
    )
    assert result.contribution_breakdown.employee == (
        _cent(base * _WHOLE_RATE) + additional
    )
    assert result.blockers == ()


def test_the_massimale_caps_the_ivs_and_the_additional_base() -> None:
    """A bonus of 130,000: base 132,158, of which 122,295 within the massimale.

    IVS base 122,295 (9.19% = 11,238.91); the whole rate on it, 11,605.80,
    and the 0.30% on the 9,863 above it, 29.59; the 1% on 122,295 less
    4,685 = 117,610, 1,176.10.  Worker share 12,811.49.
    """
    result = _january(_D(130_000))

    base = _D(132_158)
    within = _cent(_MASSIMALE * _WHOLE_RATE) + _cent((base - _MASSIMALE) * _MINOR_RATE)
    additional = _cent((_MASSIMALE - _MONTHLY_THRESHOLD) * _D("0.01"))
    assert _component(result, "ivs_employee") == (
        _MASSIMALE,
        _cent(_MASSIMALE * _D("0.0919")),
    )
    assert _component(result, "addizionale_1pct") == (
        _MASSIMALE - _MONTHLY_THRESHOLD,
        additional,
    )
    assert result.contribution_breakdown.employee == within + additional
    assert within + additional == _D("12811.49")
    assert result.blockers == ()


def test_crossing_the_massimale_without_the_contribution_history_blocks() -> None:
    """Whether the massimale applies depends on the first enrolment.

    Without :class:`ContributionHistory` a base that crosses it cannot be
    capped or left uncapped with certainty: a ``missing_fact`` blocker on
    the worker contribution names the fact.
    """
    result = _january(_D(130_000), history_known=False)

    assert not result.is_payable
    blocking = {(i.code, i.capability, i.fact) for i in result.issues if i.blocks}
    assert (
        "ivs_ceiling_eligibility_unknown",
        "inps_employee",
        "contribution_history",
    ) in blocking
    assert (BlockerCode.MISSING_FACT, "inps_employee") in {
        (b.code, b.feature) for b in result.blockers
    }


def test_below_the_massimale_the_history_is_not_needed() -> None:
    """The same worker without history, below the massimale: no blocker."""
    result = _january(_D(3000), history_known=False)

    assert result.blockers == ()
