"""Pay the fixed part and the monthly minimum of the staff paid by commission."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level

__all__ = [
    "COMMISSION_GUARANTEE",
    "GUARANTEE_OF_ABSENCE",
    "with_commission_guarantee",
]

#: Code of the allowance that tops the month up to the minimum.
COMMISSION_GUARANTEE = "commission_guarantee"
#: Code of its part for the days away that hold no commissions.
GUARANTEE_OF_ABSENCE = "commission_guarantee_absence"
_CENT = Decimal("0.01")
_ZERO = Decimal(0)


def _constant(value: Decimal) -> TimeSeries:
    return TimeSeries(
        periods=(ValidityPeriod(valid_from=date.min, valid_until=None, value=value),)
    )


def _top_up(code: str, amount: Decimal, *, in_tfr: bool) -> Allowance:
    return Allowance(
        code=code,
        description="minimum of the staff paid by commission",
        monthly=_constant(amount),
        part_time_proportionable=False,
        apprenticeship_pct_relevant=False,
        tfr_relevant=in_tfr,
    )


def _with_fixed_part(
    level: Level, fixed_part: Decimal, short: Decimal, short_in_tfr: Decimal
) -> Level:
    """Return the level paid the fixed part, topped up by ``short``.

    The TFR base takes the average commissions of every day of a suspension
    (art. 2120 c. 3 c.c.): there the minimum is topped up by ``short_in_tfr``
    only, the rest of ``short`` being an allowance outside it.

    Returns:
        A copy of ``level`` whose base salary is the fixed part, with the
        top-up allowances that are positive.
    """
    level = level.model_copy(update={"base_salary": _constant(fixed_part)})
    within = max(short_in_tfr, _ZERO)
    apart = max(short, _ZERO) - within
    added = tuple(
        _top_up(code, amount, in_tfr=in_tfr)
        for code, amount, in_tfr in (
            (COMMISSION_GUARANTEE, within, True),
            (GUARANTEE_OF_ABSENCE, apart, False),
        )
        if amount > 0
    )
    return level.model_copy(
        update={"fixed_allowances": (*level.fixed_allowances, *added)}
    )


def with_commission_guarantee(
    ccnl: CCNL,
    level_code: str,
    as_of: date,
    fixed_part: Decimal | None,
    commissions: Decimal,
    hours_share: Decimal,
    *,
    regular: bool,
    paid_absences: Decimal = _ZERO,
    suspensions: Decimal | None = None,
) -> CCNL:
    """Return the CCNL paying the commission worker's fixed part and minimum.

    The fixed part replaces the paga base of the level, the other elements
    (contingenza, terzo elemento, scatti) stay owed apart.  On a regular run
    the minimum, ``share`` times the paga base (times ``hours_share`` for a
    part-time worker), is compared with the fixed part actually paid and
    the commissions of the month, those the ferie and the paid absences are
    paid with (``paid_absences``) included, and the shortfall is paid on top.
    ``suspensions`` are those the TFR base holds, more than ``paid_absences``
    when a day away is paid without them; ``None`` for the same amount.  The
    year-end conguaglio is not modelled: the clause states no recovery of
    the monthly sums already paid.

    Returns:
        ``ccnl`` unchanged without the CCNL rule or the fixed part and with no
        commission in the month; else a copy whose level pays them.

    Raises:
        InvalidInputError: When a fixed part is stated and the CCNL has no
            such rule.
        MissingRequiredFactError: When the month pays commissions under the
            rule and the fixed part is not stated.
    """
    rules = ccnl.work_rules
    guarantee = None if rules is None else rules.commission_guarantee
    if guarantee is None:
        if fixed_part is not None:
            msg = f"{ccnl.meta.ccnl_id} sets no fixed part of a commission worker"
            raise InvalidInputError(
                msg, field="CommissionFacts.fixed_part", feature="base_salary"
            )
        return ccnl
    if fixed_part is None:
        if commissions:
            msg = (
                f"{ccnl.meta.ccnl_id} pays a commission worker at least "
                f"{guarantee.share} times the paga base: state "
                "CommissionFacts.fixed_part, the monthly fixed part "
                "agreed in writing (the table for a worker paid the table)"
            )
            raise MissingRequiredFactError(msg, feature="base_salary")
        return ccnl
    level = ccnl.level_by_code(level_code)
    short = in_tfr = _ZERO
    if regular:
        minimum = guarantee.share * level.base_salary.value_at(as_of)
        gap = (minimum - fixed_part) * hours_share - commissions
        held = paid_absences if suspensions is None else suspensions
        short = (gap - paid_absences).quantize(_CENT, ROUND_HALF_UP)
        in_tfr = (gap - held).quantize(_CENT, ROUND_HALF_UP)
    paid = _with_fixed_part(level, fixed_part, short, in_tfr)
    levels = tuple(paid if lvl.code == level_code else lvl for lvl in ccnl.levels)
    if guarantee.annual_floor_role is not None and rules is not None:
        annual = guarantee.model_copy(
            update={"annual_floor_minimum": level.base_salary.value_at(as_of)}
        )
        rules = rules.model_copy(update={"commission_guarantee": annual})
        return ccnl.model_copy(update={"levels": levels, "work_rules": rules})
    return ccnl.model_copy(update={"levels": levels})
