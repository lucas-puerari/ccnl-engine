"""Pay the fixed part and the monthly minimum of the staff paid by commission."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.compensation.models import Allowance
from ccnl_engine.errors import InvalidInputError, MissingRequiredFactError

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.models import Level

__all__ = ["COMMISSION_GUARANTEE", "with_commission_guarantee"]

#: Code of the allowance that tops the month up to the minimum.
COMMISSION_GUARANTEE = "commission_guarantee"
_CENT = Decimal("0.01")
_ZERO = Decimal(0)


def _constant(value: Decimal) -> TimeSeries:
    return TimeSeries(
        periods=(ValidityPeriod(valid_from=date.min, valid_until=None, value=value),)
    )


def _with_fixed_part(level: Level, fixed_part: Decimal, short: Decimal) -> Level:
    """Return the level paid the fixed part, topped up by ``short``.

    Returns:
        A copy of ``level`` whose base salary is the fixed part, with the
        top-up allowance when ``short`` is positive.
    """
    level = level.model_copy(update={"base_salary": _constant(fixed_part)})
    if short <= 0:
        return level
    added = Allowance(
        code=COMMISSION_GUARANTEE,
        description="art. 217 minimum of the staff paid by commission",
        monthly=_constant(short),
        part_time_proportionable=False,
        apprenticeship_pct_relevant=False,
    )
    return level.model_copy(
        update={"fixed_allowances": (*level.fixed_allowances, added)}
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
) -> CCNL:
    """Return the CCNL paying the commission worker's fixed part and minimum.

    The fixed part replaces the paga base of the level, the other elements
    (contingenza, terzo elemento, scatti) stay owed apart.  On a regular run
    the minimum, ``share`` times the paga base (times ``hours_share`` for a
    part-time worker), is compared with the fixed part actually paid and
    the commissions of the month, those the ferie and the paid absences are
    paid with (``paid_absences``) included, and the shortfall is paid on top.  The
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
    short = Decimal(0)
    if regular:
        minimum = guarantee.share * level.base_salary.value_at(as_of)
        short = (
            (minimum - fixed_part) * hours_share - commissions - paid_absences
        ).quantize(_CENT, ROUND_HALF_UP)
    paid = _with_fixed_part(level, fixed_part, short)
    levels = tuple(paid if lvl.code == level_code else lvl for lvl in ccnl.levels)
    return ccnl.model_copy(update={"levels": levels})
