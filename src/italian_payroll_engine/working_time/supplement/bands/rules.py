"""Select the in-force supplement band for a worker and work kind."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.working_time.hourly.validators import Unstated
from italian_payroll_engine.working_time.supplement.models import SupplementWork

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.supplement.models import SupplementBand


def _in_force(
    terms: HourlyTerms, work: SupplementWork, day: date, *, added: bool
) -> list[tuple[SupplementBand, Decimal]]:
    """Return the bands of ``work`` for the worker's level in force on ``day``.

    The bands paid on top of the band of the work (``added``) are chosen
    apart from it.

    Returns:
        Each band with its rate on ``day``.
    """
    supplements = terms.supplements
    bands = () if supplements is None else supplements.supplement_bands
    found: list[tuple[SupplementBand, Decimal]] = []
    for band in bands:
        if band.work is not work or band.added is not added:
            continue
        if band.weekdays and day.isoweekday() not in band.weekdays:
            continue
        period = band.rate.period_at(day)
        if (
            (not band.levels or terms.level_code in band.levels)
            and period is not None
            and period.value is not None
        ):
            found.append((band, period.value))
    return found


def _of_service(
    terms: HourlyTerms,
    work: SupplementWork,
    found: list[tuple[SupplementBand, Decimal]],
    service: str | None,
) -> list[tuple[SupplementBand, Decimal]] | str | Unstated:
    """Return the bands of the service of the event, when the CCNL names any.

    An event that states no service takes the bands that name none, when
    the CCNL has some (Esercizi cinematografici art. 60: the hours up to
    the 8th of the day, the ``beyond_8`` ones apart).

    Returns:
        The bands of ``service``, all of them when no band names a service,
        those naming none for an event without one, or the reason none can
        be chosen.
    """
    services = sorted({b.service for b, _ in found if b.service is not None})
    if not services:
        return found
    plain = [(b, r) for b, r in found if b.service is None]
    if service is None and plain:
        return plain
    if service is None:
        shift = work in {SupplementWork.DAY_SHIFT, SupplementWork.NIGHT_SHIFT}
        night = work in {SupplementWork.NIGHT, SupplementWork.NIGHT_EARLY}
        event = "ShiftWorkEvent" if shift else "NightShiftEvent" if night else None
        return Unstated(
            f"{event or 'HolidayWorkEvent'}.service",
            f"the CCNL ({terms.ruleset}) pays {work.value} work by the service "
            f"({', '.join(services)}) and the event does not state it",
        )
    chosen = [(b, r) for b, r in found if b.service == service]
    return chosen or (
        f"the CCNL ({terms.ruleset}) has no {work.value} supplement band for the "
        f"service {service!r}: {', '.join(services)}"
    )


def band_for(
    terms: HourlyTerms,
    work: SupplementWork,
    day: date,
    service: str | None = None,
    *,
    added: bool = False,
) -> tuple[SupplementBand, Decimal] | str | Unstated:
    """Return the band of ``work`` the worker is paid with on ``day``.

    With ``added``, the band paid on top of it.

    Returns:
        The band and its rate, or the reason none can be chosen.
    """
    found = _in_force(terms, work, day, added=added)
    if not found:
        return (
            f"the CCNL ({terms.ruleset}) has no {work.value} supplement band "
            "the engine applies (see its coverage notes)"
        )
    of_service = _of_service(terms, work, found, service)
    if isinstance(of_service, str | Unstated):
        return of_service
    found = of_service
    roles = sorted({b.role for b, _ in found if b.role is not None})
    if roles and terms.roles is None:
        return Unstated(
            "Employment.roles",
            f"the CCNL ({terms.ruleset}) pays {work.value} work apart for the "
            f"roles {', '.join(roles)} and Employment.roles is not stated",
        )
    held = terms.roles or frozenset()
    chosen = next(((b, r) for b, r in found if b.role in held), None)
    chosen = chosen or next(((b, r) for b, r in found if b.role is None), None)
    if chosen is None:
        return (
            f"the CCNL ({terms.ruleset}) has a {work.value} supplement band "
            f"only for the roles {', '.join(roles)}"
        )
    return chosen
