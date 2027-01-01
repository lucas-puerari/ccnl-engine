"""The hire-day fallback reads an available table without changing other months."""

from dataclasses import replace
from datetime import date

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.context.models import TemporalContext
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.context.agreement.hire_day.rules import (
    from_the_hire_day,
    reading_day,
)

_FIRST = date(2026, 2, 1)
_HIRED = date(2026, 2, 25)


def test_first_partial_month_reads_on_hire_day() -> None:
    """The Tecnologo table starts on 25 February, after the first."""
    level = load_ccnl("universita-tecnologi-aran").level_by_code("TECNOLOGO")
    context = TemporalContext.from_period(2026, 2, date(2026, 2, 28))

    result = from_the_hire_day(context, level, EmploymentPeriod(_HIRED))

    assert result.competence == _HIRED
    assert result == replace(context, competence=_HIRED)


def test_unchanged_context_is_returned_directly() -> None:
    """Without an employment period the original context is returned."""
    level = load_ccnl("universita-tecnologi-aran").level_by_code("TECNOLOGO")
    context = TemporalContext.from_period(2026, 2, date(2026, 2, 28))

    assert from_the_hire_day(context, level, None) is context


def test_hire_on_first_keeps_first() -> None:
    """An employment starting on the reading day does not move it."""
    level = load_ccnl("universita-tecnologi-aran").level_by_code("TECNOLOGO")
    assert reading_day(_FIRST, level, EmploymentPeriod(_FIRST)) == _FIRST


def test_hire_in_later_month_keeps_first() -> None:
    """A March hire cannot change February's reading day."""
    level = load_ccnl("universita-tecnologi-aran").level_by_code("TECNOLOGO")
    assert reading_day(_FIRST, level, EmploymentPeriod(date(2026, 3, 2))) == _FIRST


def test_missing_table_on_hire_day_keeps_first() -> None:
    """A 10 February hire precedes the 25 February table."""
    level = load_ccnl("universita-tecnologi-aran").level_by_code("TECNOLOGO")
    assert reading_day(_FIRST, level, EmploymentPeriod(date(2026, 2, 10))) == _FIRST


def test_existing_first_day_table_keeps_first() -> None:
    """A table already in force on 1 February needs no fallback."""
    level = load_ccnl("commercio-confcommercio").level_by_code("4")
    assert reading_day(_FIRST, level, EmploymentPeriod(_HIRED)) == _FIRST
