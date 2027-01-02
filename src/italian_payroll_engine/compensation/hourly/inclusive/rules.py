"""All-inclusive hourly pay of a caller-selected role.

Turismo, art. 155(3) of the CCNL of 20 February 2010: the hourly pay of the
extra and surroga workers "è comprensivo degli effetti derivanti da tutti
gli istituti economici diretti ed indiretti [...] ivi compresi i ratei di
tredicesima e quattordicesima mensilità, nonché di trattamento di fine
rapporto" (Pubblici esercizi, art. 164(3) of the CCNL of 8 February 2018,
the same words).  A worker paid by a selected ``HourlyRate`` so accrues no
extra month, no leave, no paid holiday and no TFR on that pay, and takes no
seasonal supplement on it.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.proration.hourly.rules import (
    selected_hourly_rate,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.hourly.rate.models import HourlyRate
    from italian_payroll_engine.compensation.proration.results import RunProration
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "all_inclusive",
    "inclusive_tfr_excluded",
    "with_all_inclusive_rate",
    "without_indirect_pay",
]

_TWELVE = Decimal(12)


def all_inclusive(ccnl: CCNL, roles: frozenset[str] | None, level_code: str) -> bool:
    """Whether the worker is paid by an all-inclusive hourly rate of the CCNL.

    Returns:
        ``True`` when ``roles`` and ``level_code`` select a row of
        ``parameters.hourly_pay.rates``.
    """
    spec = ccnl.parameters.hourly_pay
    return (
        spec is not None and selected_hourly_rate(spec, roles, level_code) is not None
    )


def with_all_inclusive_rate(
    ccnl: CCNL, roles: frozenset[str] | None, level_code: str
) -> CCNL:
    """Return ``ccnl`` for a worker paid by an all-inclusive hourly rate.

    The rate already pays the extra months, the ferie, the festività and
    the seasonal supplement: the copy pays twelve monthly payments, with no
    leave rules, no Sunday-holiday clause and no seasonal supplement.  Each
    period keeps the dates of the CCNL's ``additional_months`` with the
    provenance of the selected rate.  With ``hourly_pay.rates_price_supplements``
    the level is worth the rate on the month, so that an hour of overtime, of
    night or of a holiday is that of the rate.

    Returns:
        ``ccnl`` unchanged, or that copy.
    """
    spec = ccnl.parameters.hourly_pay
    selected = None if spec is None else selected_hourly_rate(spec, roles, level_code)
    if spec is None or selected is None:
        return ccnl
    if spec.rates_price_supplements:
        ccnl = _with_level_at_rate(ccnl, selected)
    return without_indirect_pay(ccnl, selected.rate.periods[-1].provenance)


def _with_level_at_rate(ccnl: CCNL, selected: HourlyRate) -> CCNL:
    """Return ``ccnl`` with the level of ``selected`` worth its rate by the month.

    Returns:
        A copy whose base salary of that level is the rate times the hourly
        divisor of the day each period of the rate starts.
    """
    divisor = ccnl.parameters.hourly_divisor
    monthly = TimeSeries(
        periods=tuple(
            p.model_copy(update={"value": p.value * divisor.value_at(p.valid_from)})
            for p in selected.rate.periods
            if p.value is not None
        )
    )
    levels = tuple(
        level.model_copy(update={"base_salary": monthly})
        if level.code == selected.level
        else level
        for level in ccnl.levels
    )
    return ccnl.model_copy(update={"levels": levels})


def without_indirect_pay(ccnl: CCNL, source: RuleProvenance | None) -> CCNL:
    """Return ``ccnl`` for a worker whose pay holds the indirect institutes.

    Args:
        ccnl: The CCNL of the run.
        source: The clause that says so.

    Returns:
        A copy with twelve monthly payments, no leave rules, no Sunday-holiday
        clause and no seasonal supplement.
    """
    months = TimeSeries(
        periods=tuple(
            p.model_copy(update={"value": _TWELVE, "provenance": source})
            for p in ccnl.parameters.additional_months.periods
        )
    )
    parameters = ccnl.parameters.model_copy(
        update={"additional_months": months, "seasonal_supplement": None}
    )
    work = ccnl.work_rules
    return ccnl.model_copy(
        update={
            "parameters": parameters,
            "work_rules": None
            if work is None
            else work.model_copy(update={"leave_rules": None, "sunday_holidays": None}),
        }
    )


def inclusive_tfr_excluded(
    chain: MonthlyPayChain, proration: RunProration, regular: MonthlyPayChain
) -> Decimal:
    """Return the pay of the chain the TFR leaves out.

    Returns:
        The allowances the CCNL leaves out of the TFR, plus the base of a
        run paid by an all-inclusive hourly rate, which already pays it; the
        whole pay of a home worker, who accrues a percentage of its own.  The
        pay a sickness takes off the hours of a month, on the ``regular`` chain,
        stays in the TFR (art. 2120 c. 3 c.c.): it is taken off what is left out,
        below zero when more.
    """
    hourly = proration.hourly
    if hourly is not None and hourly.by_piece:
        return chain.base + chain.seniority + chain.allowances_total
    inclusive = hourly is not None and hourly.rate is not None
    kept = Decimal(0) if hourly is None else hourly.pay_kept_in_tfr(regular)
    return chain.tfr_excluded_total + (chain.base if inclusive else Decimal(0)) - kept
