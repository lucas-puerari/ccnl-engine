"""The CCNL as it applies to a worker paid by the service percentage.

Pubblici esercizi: an overtime hour pays the premium alone, the percentage
paying the hour (art. 126 c. 5); a holiday worked pays the 20% alone, the
percentage paying the hours and ``paid_holiday_days`` the day (art. 132
c. 3); the quattordicesima is 70% of a monthly pay (art. 178), scatti
included: art. 179 c. 1 lists them and art. 184 c. 1, which leaves them out,
is "salvo quanto previsto dagli articoli 167 e seguenti"; the ordinary night
work of the night venues is in their percentage (art. 270 c. 2).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.hourly.inclusive.rules import (
    with_all_inclusive_rate,
)
from italian_payroll_engine.compensation.service_percentage.policies import (
    service_percentage,
)
from italian_payroll_engine.working_time.supplement.models import (
    PUBLIC_HOLIDAY_WORK,
    SupplementWork,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.working_time.models import TimeSupplements
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

__all__ = ["with_role_pay", "with_service_percentage"]

_THIRTEEN = Decimal(13)
_ZERO = Decimal(0)


def _supplement(band: SupplementBand, *, night_paid: bool) -> SupplementBand:
    """Return the supplement of the ordinary hours of the worker.

    Returns:
        A holiday band without the hours themselves; a night band at zero
        when ``night_paid`` by the percentage; any other band unchanged.
    """
    if band.work in PUBLIC_HOLIDAY_WORK:
        return band.model_copy(update={"hours_paid_apart": False})
    if night_paid and band.work is SupplementWork.NIGHT:
        periods = tuple(
            p.model_copy(update={"value": _ZERO}) for p in band.rate.periods
        )
        return band.model_copy(update={"rate": TimeSeries(periods=periods)})
    return band


def _times(rules: TimeSupplements, *, night_paid: bool) -> TimeSupplements:
    return rules.model_copy(
        update={
            "overtime_bands": tuple(
                b.model_copy(update={"hour_paid": False}) for b in rules.overtime_bands
            ),
            "supplement_bands": tuple(
                _supplement(b, night_paid=night_paid) for b in rules.supplement_bands
            ),
        }
    )


def with_service_percentage(
    ccnl: CCNL, roles: frozenset[str] | None, level_code: str
) -> CCNL:
    """Return ``ccnl`` for a worker paid by the service percentage.

    Returns:
        ``ccnl`` unchanged for any other worker; else a copy with the
        premiums alone on the overtime and holiday hours, no night
        supplement in a night venue, and the share of the quattordicesima
        with the scatti in it.
    """
    spec = service_percentage(ccnl, roles, level_code)
    if spec is None or ccnl.work_rules is None:
        return ccnl
    months = TimeSeries(
        periods=tuple(
            p.model_copy(
                update={
                    "value": _THIRTEEN + spec.fourteenth_share,
                    "provenance": spec.fourteenth_provenance,
                }
            )
            for p in ccnl.parameters.additional_months.periods
        )
    )
    scatti = ccnl.parameters.seniority_increments.model_copy(
        update={"excluded_from_extra_months": ()}
    )
    times = ccnl.work_rules.time_supplements
    night_paid = spec.night_role in (roles or frozenset())
    return ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={
                    "additional_months": months,
                    "seniority_increments": scatti,
                }
            ),
            "work_rules": ccnl.work_rules.model_copy(
                update={
                    "time_supplements": None
                    if times is None
                    else _times(times, night_paid=night_paid)
                }
            ),
        }
    )


def with_role_pay(ccnl: CCNL, roles: frozenset[str] | None, level_code: str) -> CCNL:
    """Return ``ccnl`` for a worker whose role is paid apart from the table.

    Returns:
        The copy of :func:`with_service_percentage` or of
        :func:`~italian_payroll_engine.compensation.hourly.inclusive.rules.with_all_inclusive_rate`,
        ``ccnl`` unchanged for any other worker.
    """
    paid = with_service_percentage(ccnl, roles, level_code)
    return with_all_inclusive_rate(paid, roles, level_code)
