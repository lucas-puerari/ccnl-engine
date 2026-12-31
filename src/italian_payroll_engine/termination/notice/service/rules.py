"""The band of a termination for the service of the worker.

A CCNL may count a part of a month of service of some days as a whole
month (Assaeroporti art. G38: "computandosi come mese intero la frazione di
mese pari o superiore ai 15 giorni", ``NoticeRules.part_month_from_days``),
and may set the notice as days for each year of service, a year counted in
twelfths, within a minimum and a maximum (art. G38: "giorni 20 per ogni
anno di anzianità, con un minimo di 2 mesi ed un massimo di 8 mesi",
``NoticeBand.days_per_year``).  The days of a part of a day are rounded up
for a dismissal and down for a resignation: the longer notice the employer
owes and the shorter the worker owes (general criterion of 6 December 2026,
the worker-favourable reading; maintainer decision of 13 December 2026 on
the halves of a resignation).
"""

from __future__ import annotations

import math
from datetime import date
from fractions import Fraction
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.inputs import SeniorityFact
from italian_payroll_engine.termination.notice.rules import add_months
from italian_payroll_engine.termination.notice.service.qualification.rules import (
    former_share,
    weighted_service,
)
from italian_payroll_engine.termination.notice.service.steps.rules import stepped_notice
from italian_payroll_engine.termination.notice.training.rules import extended, extension

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import DismissalGround
    from italian_payroll_engine.termination.notice.band.models import NoticeBand
    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = [
    "conventional_months",
    "counted_service",
    "own_service",
    "per_year",
    "service_band",
]

#: Days of a month in the minimum and the maximum of a per-year notice.
_MONTH_DAYS = 30


def counted_service(
    rules: NoticeRules, seniority: SeniorityFact, day: date
) -> tuple[int, bool]:
    """Return the months of service on ``day`` and whether a part runs past.

    Returns:
        The completed months and whether the service runs some days past
        them; under ``part_month_from_days`` a part of at least those days
        counts as a further whole month and a shorter one is dropped.
    """
    months = seniority.months_at(day)
    part = seniority.part_month_on(day)
    least = rules.part_month_from_days
    if least is None or not part:
        return months, part
    anniversary = add_months(seniority.as_of, months - seniority.months)
    if (day - anniversary).days >= least:
        return months + 1, False
    return months, False


def own_service(
    rules: NoticeRules, seniority: SeniorityFact, hired_on: date | None, day: date
) -> SeniorityFact:
    """Return the seniority the notice counts under ``service_from_hire``.

    Ristorazione collettiva art. 229 c. 1: the employment with the new
    contractor starts "ex novo", and art. 230 c. 2 counts the service with the
    outgoing one "ai soli fini del computo di cui all'articolo 182", the
    increments.  The recognised seniority holds that service too, so the
    notice counts from the hire.

    Returns:
        The service from ``hired_on`` when the CCNL counts it alone and it is
        shorter than the recognised one on ``day``; else ``seniority``.
    """
    if not rules.service_from_hire or hired_on is None:
        return seniority
    own = SeniorityFact.since(hired_on, seniority.source)
    return min(seniority, own, key=lambda fact: fact.months_at(day))


def conventional_months(rules: NoticeRules, stated: int | None) -> int:
    """Return the months of conventional seniority the notice adds.

    Returns:
        The ``stated`` months up to the most the CCNL counts; zero for none.

    Raises:
        InvalidInputError: When some are stated under a CCNL that adds none.
    """
    if not stated:
        return 0
    most = rules.conventional_seniority_max_months
    if most is None:
        msg = "the CCNL adds no conventional seniority to the service of the notice"
        raise InvalidInputError(
            msg,
            field="NoticeIndemnityEvent.conventional_seniority_months",
            feature="termination_notice",
        )
    return min(stated, most)


def per_year(band: NoticeBand, months: int, *, round_up: bool) -> NoticeBand:
    """Return the band of a per-year notice for ``months`` of service.

    Returns:
        ``band`` without ``days_per_year``; else a copy whose notice is the
        days of the twelfths of service, rounded up or down to the day and
        held within the minimum and the maximum; whole calendar months
        when they are a multiple of 30 days (the minimum of "2 mesi").
    """
    if band.days_per_year is None:
        return band
    exact = Fraction(band.days_per_year * months, 12)
    days = math.ceil(exact) if round_up else math.floor(exact)
    if band.minimum_days is not None:
        days = max(days, band.minimum_days)
    if band.maximum_days is not None:
        days = min(days, band.maximum_days)
    whole, rest = divmod(days, _MONTH_DAYS)
    notice = {"months": whole, "days": 0} if not rest else {"months": 0, "days": days}
    return band.model_copy(update={**notice, "days_per_year": None})


def service_band(
    terms: NoticeTerms,
    cause: TerminationCause,
    day: date,
    ground: DismissalGround | None = None,
    conventional: int | None = None,
    minimum_months: int | None = None,
) -> tuple[NoticeBand | None, int]:
    """Return the band of the worker for ``cause`` on an act of ``day``.

    The caller has checked that the CCNL states a notice and the service;
    ``conventional`` are the months of conventional seniority stated.

    Returns:
        The band, its per-year notice set for the service and, on a
        resignation, the notice the training of the worker adds
        (:mod:`..training`); ``None`` when no band applies; and the months
        of service counted.
    """
    rules, seniority = terms.rules, terms.seniority
    assert rules is not None
    assert seniority is not None
    own = own_service(rules, seniority, terms.hired_on, day)
    months, part = counted_service(rules, own, day)
    share = former_share(rules, terms)
    if share is not None and seniority.operaio_months is not None:
        months, part = weighted_service(months, part, seniority.operaio_months, share)
    elif (
        terms.category is WorkerCategory.IMPIEGATO
        and rules.prior_operaio_share is not None
        and seniority.operaio_months is not None
    ):
        previous = min(months, seniority.operaio_months)
        months -= previous - int(previous * rules.prior_operaio_share)
    months += conventional_months(rules, conventional)
    if minimum_months is not None:
        months = max(months, minimum_months)
    band = rules.band(
        terms.level,
        cause,
        months,
        terms.category,
        terms.hired_on,
        ground,
        part_month=part,
        roles=terms.roles or frozenset(),
        weekly_hours=terms.weekly_hours,
        received_on=day,
    )
    if band is None:
        return None, months
    band = per_year(band, months, round_up=cause is TerminationCause.DISMISSAL)
    band = stepped_notice(
        band, months, round_up=cause is not TerminationCause.RESIGNATION
    )
    hours = terms.training_hours
    if cause is TerminationCause.RESIGNATION and hours is not None:
        added = extension(rules.training_extensions, terms, hours, months, day)
        if added is not None:
            band = extended(band, added)
    return band, months
