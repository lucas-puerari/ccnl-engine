"""The days a fixed-term contract goes on past its term and their surcharge.

D.Lgs. 81/2015 art. 22 (Normattiva, text in force from 1 March 2017, page
sha256 02d9e43cc269b698...): when the employment goes on past the term "il
datore di lavoro è tenuto a corrispondere al lavoratore una maggiorazione
della retribuzione per ogni giorno di continuazione del rapporto pari al 20
per cento fino al decimo giorno successivo e al 40 per cento per ciascun
giorno ulteriore"; past the thirtieth day of a contract shorter than six
months, or the fiftieth of a longer one, it "si trasforma in contratto a
tempo indeterminato dalla scadenza dei predetti termini".

Art. 29 (page sha256 7aed6af7bd047c7f...) leaves out the operai of
agriculture hired for a term (c. 1 b), the dirigenti (c. 2 a), the "speciali
servizi di durata non superiore a tre giorni" of tourism and catering (c. 2 b)
and the staff of the health service, the public schools and the universities
(c. 2 c and d).  The other public employers keep rules of their own (D.Lgs.
165/2001 art. 36), so the engine adds nothing in the public sector.  Seasonal
work is not in the list and takes the surcharge.  Out of the engine: the
hires from the mobility lists (c. 1 a), the volunteer firemen (c. 1 c) and
the temporary work in the ports (c. 2 b), which no input states.

A clause that stops the 40% at the twentieth day (Logistica art. 55 c. 11)
gives less than the law, which stands.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.compensation.rest_extension.rules import rests_past_term
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.termination.notice.rules import add_months

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "converted_on",
    "in_scope",
    "overrun_days",
    "short_service",
    "surcharge_units",
]

_FIRST_DAYS = 10
_FIRST_RATE = Decimal("0.2")
_LATER_RATE = Decimal("0.4")
_SHORT_MONTHS = 6
_SHORT_LIMIT = 30
_LONG_LIMIT = 50
_SERVICE_DAYS = 3


def _public_employer(ctx: RunContext, terms: FixedTerm) -> bool:
    """Return whether the CCNL, the sector or the exclusion is a public one.

    Returns:
        ``True`` also for a public administration that applies the CCNL of
        a private sector.
    """
    return (
        ctx.contract.ccnl.meta.tax_sector is TaxSector.PUBBLICA_AMMINISTRAZIONE
        or ctx.request.sector is EmploymentSector.PUBLIC
        or terms.naspi_exclusion is NaspiExclusion.PUBLIC_ADMINISTRATION
    )


def in_scope(ctx: RunContext) -> bool:
    """Return whether art. 22 is for the worker of the run.

    Returns:
        ``True`` for a fixed term with a stated term, but for the workers
        art. 29 leaves out, the public sector and the seasonal worker whose
        contract a CCNL extends by the rest of the overtime.
    """
    request, contract = ctx.request, ctx.contract
    terms, category = request.contract_type, ctx.worker_category
    if not isinstance(terms, FixedTerm) or terms.term_ends_on is None:
        return False
    if (
        category is WorkerCategory.DIRIGENTE
        or category in contract.year_rules.fixed_term_exempt_categories
        or _public_employer(ctx, terms)
    ):
        return False
    return not rests_past_term(contract.ccnl, terms, request.employer.options)


def short_service(terms: FixedTerm, started_on: date, last: date) -> bool:
    """Return whether the employment to ``last`` is a special service.

    Returns:
        ``True`` for a special service still within its three days: one that
        goes on longer is no longer "di durata non superiore a tre giorni".
    """
    return (
        terms.naspi_exclusion is NaspiExclusion.SHORT_SERVICE
        and (last - started_on).days < _SERVICE_DAYS
    )


def converted_on(started_on: date, term: date) -> date:
    """Return the day the contract becomes permanent.

    Returns:
        The day after the thirtieth from ``term`` for a contract shorter
        than six months, after the fiftieth for the others.
    """
    short = term < add_months(started_on, _SHORT_MONTHS) - timedelta(days=1)
    return term + timedelta(days=1 + (_SHORT_LIMIT if short else _LONG_LIMIT))


def overrun_days(
    started_on: date, term: date, first: date, last: date
) -> tuple[date, ...]:
    """Return the days from ``first`` to ``last`` past ``term``.

    Returns:
        The calendar days, up to the day before the contract becomes
        permanent.
    """
    start = max(first, term + timedelta(days=1))
    end = min(last, converted_on(started_on, term) - timedelta(days=1))
    return tuple(start + timedelta(days=n) for n in range((end - start).days + 1))


def surcharge_units(term: date, days: tuple[date, ...]) -> Decimal:
    """Return the days of pay the surcharge of ``days`` is worth.

    Returns:
        A fifth of a day up to the tenth from ``term``, two fifths after.
    """
    early = sum((day - term).days <= _FIRST_DAYS for day in days)
    return early * _FIRST_RATE + (len(days) - early) * _LATER_RATE
