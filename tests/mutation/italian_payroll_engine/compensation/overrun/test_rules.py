"""The days past a term, their surcharge and the workers the law leaves out."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.compensation.overrun.rules import (
    converted_on,
    in_scope,
    overrun_days,
    short_service,
    surcharge_units,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.regime.models import EmploymentSector

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_TERM = date(2026, 4, 30)
_YEAR = date(2025, 5, 1)
_SEASONAL = NaspiExclusion.SEASONAL


@pytest.mark.parametrize(
    ("hired", "day"),
    [
        (date(2025, 11, 1), date(2026, 6, 20)),
        (date(2025, 11, 2), date(2026, 5, 31)),
        (_YEAR, date(2026, 6, 20)),
    ],
)
def test_the_day_the_contract_becomes_permanent(hired: date, day: date) -> None:
    """Six months whole count as six: 50 days, one day less 30."""
    assert converted_on(hired, _TERM) == day


@pytest.mark.parametrize(
    ("first", "last", "count", "start"),
    [
        (date(2026, 4, 1), date(2026, 4, 30), 0, None),
        (date(2026, 4, 1), date(2026, 5, 1), 1, date(2026, 5, 1)),
        (date(2026, 5, 1), date(2026, 5, 31), 31, date(2026, 5, 1)),
        (date(2026, 6, 1), date(2026, 6, 30), 19, date(2026, 6, 1)),
        (date(2026, 7, 1), date(2026, 7, 31), 0, None),
    ],
)
def test_the_days_of_a_month(
    first: date, last: date, count: int, start: date | None
) -> None:
    """From the day after the term to the fiftieth."""
    days = overrun_days(_YEAR, _TERM, first, last)

    assert len(days) == count
    assert (days[0] if days else None) == start


def test_the_tenth_and_the_eleventh_day() -> None:
    """20% on 10 May, 40% on 11 May."""
    tenth, eleventh = date(2026, 5, 10), date(2026, 5, 11)

    assert surcharge_units(_TERM, (tenth,)) == Decimal("0.2")
    assert surcharge_units(_TERM, (eleventh,)) == Decimal("0.4")
    assert surcharge_units(_TERM, (tenth, eleventh)) == Decimal("0.6")
    assert surcharge_units(_TERM, ()) == 0


def _context(
    contract: object,
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
    *,
    sector: TaxSector = TaxSector.TERZIARIO,
    exempt: frozenset[WorkerCategory] = frozenset(),
    source: object | None = None,
    employer: EmploymentSector | None = EmploymentSector.PRIVATE,
) -> RunContext:
    supplements = SimpleNamespace(rest_extension_26ths=source)
    ccnl = SimpleNamespace(
        meta=SimpleNamespace(tax_sector=sector, employer_options=()),
        work_rules=SimpleNamespace(time_supplements=supplements),
        parameters=SimpleNamespace(),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            worker_category=category,
            contract=SimpleNamespace(
                ccnl=ccnl,
                year_rules=SimpleNamespace(fixed_term_exempt_categories=exempt),
            ),
            request=SimpleNamespace(
                contract_type=contract,
                sector=employer,
                employer=SimpleNamespace(options={}),
            ),
        ),
    )


def test_who_the_law_is_for() -> None:
    """A fixed term with a stated term, a replacement one too."""
    stated = FixedTerm(term_ends_on=_TERM)
    replacing = FixedTerm(
        term_ends_on=_TERM, naspi_exclusion=NaspiExclusion.REPLACEMENT
    )
    operai = frozenset({WorkerCategory.OPERAIO})

    assert in_scope(_context(stated))
    assert in_scope(_context(stated, None))
    assert in_scope(_context(replacing))
    assert in_scope(_context(stated, employer=None))
    assert in_scope(_context(FixedTerm(term_ends_on=_TERM, naspi_exclusion=_SEASONAL)))
    assert in_scope(_context(stated, WorkerCategory.IMPIEGATO, exempt=operai))


def test_who_the_law_leaves_out() -> None:
    """Art. 29, the public sector and a contract without a term."""
    stated = FixedTerm(term_ends_on=_TERM)
    public = FixedTerm(
        term_ends_on=_TERM, naspi_exclusion=NaspiExclusion.PUBLIC_ADMINISTRATION
    )
    operai = frozenset({WorkerCategory.OPERAIO})

    assert not in_scope(_context(Permanent()))
    assert not in_scope(_context(FixedTerm()))
    assert not in_scope(_context(public))
    assert not in_scope(_context(stated, employer=EmploymentSector.PUBLIC))
    assert not in_scope(_context(stated, WorkerCategory.DIRIGENTE))
    assert not in_scope(_context(stated, exempt=operai))
    assert not in_scope(_context(stated, sector=TaxSector.PUBBLICA_AMMINISTRAZIONE))


def test_a_special_service_lasts_three_days() -> None:
    """29 April to 1 May is one; to 2 May it is an employment like the others."""
    start, third, fourth = date(2026, 4, 29), date(2026, 5, 1), date(2026, 5, 2)
    service = FixedTerm(
        term_ends_on=_TERM, naspi_exclusion=NaspiExclusion.SHORT_SERVICE
    )

    assert short_service(service, start, third)
    assert not short_service(service, start, fourth)
    assert not short_service(FixedTerm(term_ends_on=_TERM), start, third)
