"""The share of a pay element a first- or third-level apprentice is paid.

The hours of the month split into school, training at the employer and
work (D.Lgs. 81/2015 art. 43 c. 7, art. 45 c. 3): an element is paid on
each kind of hour at the rate the track sets for it, so its share is the
mean of those rates weighed by the hours.  A monthly element takes the
share of its amount; an element quoted per hour (the indennità
territoriale di settore and the EVR of the edilizia provincial tables)
takes the share of its hourly rate, which the run then pays on the hours
of the month like the monthly elements are paid on the whole month.  An
indemnity the track pays on presence (:attr:`DualTrack.presence_elements`)
is paid whole on the hours at the employer, nothing on the school hours.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from ccnl_engine.apprenticeship.dual.models import DualPeriod, DualTrack
    from ccnl_engine.compensation.models import Allowance
    from ccnl_engine.employment.apprentice.inputs import DualHours

__all__ = ["element_share", "weighed", "weighed_allowance"]

_ZERO = Decimal(0)


def element_share(
    code: str, track: DualTrack, period: DualPeriod, hours: DualHours
) -> Decimal:
    """Return the share of element ``code`` paid over ``hours``.

    Returns:
        For a presence element, the hours at the employer (work and
        training) divided by the hours of the month.  Otherwise the work
        rate of the period on the work hours (``0`` for an
        element outside :attr:`DualTrack.work_elements`), the training
        share on the training hours at the employer (of the work rate or
        whole, :attr:`DualTrack.company_training_on`; ``0`` for an element
        outside :attr:`DualTrack.company_training_elements`), nothing on
        the school hours, divided by the hours of the month; unrounded.
    """
    if code in track.presence_elements:
        return (hours.work + hours.company_training) / hours.total
    work = track.work_elements
    work_rate = period.work_rate if work is None or code in work else _ZERO
    training = track.company_training_elements
    paid = training is None or code in training
    on = work_rate if track.company_training_on == "work" else Decimal(1)
    training_rate = track.company_training_rate * on if paid else _ZERO
    share = hours.work * work_rate + hours.company_training * training_rate
    return share / hours.total


def weighed(
    value: Decimal, code: str, track: DualTrack, period: DualPeriod, hours: DualHours
) -> Decimal:
    """Return the monthly ``value`` of element ``code`` for the hours.

    Returns:
        ``value`` times :func:`element_share`, rounded to the cent.
    """
    return money(value * element_share(code, track, period, hours))


def weighed_allowance(
    allowance: Allowance,
    value: Decimal,
    track: DualTrack,
    period: DualPeriod,
    hours: DualHours,
) -> tuple[Allowance, Decimal]:
    """Return ``allowance`` and its monthly ``value`` for the hours.

    Returns:
        The allowance with its hourly rate, when quoted per hour, times
        :func:`element_share` (unrounded: the run rounds the rate times
        the hours once), and :func:`weighed` of ``value`` (the zero
        placeholder of an hourly allowance stays zero).
    """
    share = element_share(allowance.code, track, period, hours)
    monthly = money(value * share)
    if allowance.hourly is None:
        return allowance, monthly
    rate = TimeSeries(
        periods=tuple(
            p if p.value is None else p.model_copy(update={"value": p.value * share})
            for p in allowance.hourly.periods
        )
    )
    return allowance.model_copy(update={"hourly": rate}), monthly
