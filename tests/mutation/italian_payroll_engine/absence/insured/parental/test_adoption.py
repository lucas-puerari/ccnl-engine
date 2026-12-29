"""The parental leave of an adopted or fostered child, from its entry.

Art. 36 D.Lgs. 151/2001 (Normattiva, in force on 28 November 2026): the
leave of the adoptive and foster parents "entro quattordici anni
dall'ingresso del minore in famiglia, e comunque non oltre il
raggiungimento della maggiore età"; INPS circ. 95 of 26 May 2025, pp. 2 and 5:
the 80% "entro 6 anni dall'ingresso in famiglia del minore in caso di
adozione o di affidamento", and the cohorts by the child "nato o adottato,
affidato/collocato dal 1° gennaio 2025".

By hand, Autorimesse C4, February paid 2400.00 with 14 monthly payments:
RMGG (2400 + 2400 * 2 / 12) / 30 = 93.333333.  A child born on 1 January
2014 and adopted on 1 February 2025, 2-11 March 2026, nothing taken: the
entry of 2025 gives three months at 80% within six years of it, ten days
at 80%, 93.333333 * 8 = 746.67; the CCNL top-up to 80% (art. 68) adds
nothing.  The same child counted from its birth is past six: ten days at
30%, 280.00, and the top-up 93.333333 * 50% * 10 = 466.67.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.hourly.rules import allocate_hours
from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.absence.insured.parental.rules import allocate
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import InpsSicknessBase
from tests.mutation.italian_payroll_engine.absence.insured.parental.test_handlers import (  # noqa: E501
    _amounts,
    _run,
)

_RATES = load_insured_absence_rates().parental
_LOW, _HIGH = Decimal("0.30"), Decimal("0.80")
_NOTHING = ParentalLeaveTaken(0, 0, 0)
_BORN = date(2014, 1, 1)
_ENTRY = date(2025, 2, 1)


def _leave(
    first: date = date(2026, 3, 2),
    last: date = date(2026, 3, 11),
    *,
    born: date = _BORN,
    entry: date | None = _ENTRY,
    taken: ParentalLeaveTaken = _NOTHING,
    end: date | None = None,
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        first,
        last,
        born,
        taken,
        end,
        parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        topped_up_days_before=0,
        entered_family_on=entry,
    )


@pytest.mark.census("autorimesse-ic35")
@pytest.mark.parametrize(
    ("entry", "inps", "top_up"),
    [(_ENTRY, "746.67", None), (None, "280.00", "466.67")],
    ids=["from-entry", "from-birth"],
)
def test_the_adopted_child_is_paid_from_its_entry(
    entry: date | None, inps: str, top_up: str | None
) -> None:
    """80% within six years of the entry; past six from the birth, 30%."""
    amounts = _amounts(
        _run(_leave(entry=entry), ccnl_id="autorimesse-ic35", level_code="C4")
    )
    assert amounts["maternity_item"] == ("inps", Decimal(inps))
    integration = amounts.get("absence_integration_item")
    assert integration == (None if top_up is None else ("intg", Decimal(top_up)))


@pytest.mark.parametrize(
    ("entry", "taken", "rates"),
    [
        (date(2025, 2, 1), ParentalLeaveTaken(60, 60, 0), [_HIGH, _HIGH]),
        (date(2024, 3, 10), ParentalLeaveTaken(60, 60, 0), [_LOW, _LOW]),
        (date(2024, 3, 10), _NOTHING, [_HIGH, _HIGH]),
    ],
    ids=["2025-three-months", "2024-two-months", "2024-first-month"],
)
def test_the_cohort_is_the_year_of_the_entry(
    entry: date, taken: ParentalLeaveTaken, rates: list[Decimal]
) -> None:
    """Entered from 2025: a third month at 80%; in 2024: two."""
    days = allocate(
        _leave(date(2026, 3, 2), date(2026, 3, 3), entry=entry, taken=taken), _RATES
    )
    assert list(days.rates.values()) == rates


def test_the_enhanced_rate_ends_six_years_after_the_entry() -> None:
    """Entered on 10 March 2020: from 10 March 2026 the leave is at 30%."""
    leave = _leave(
        date(2026, 3, 8),
        date(2026, 3, 11),
        born=date(2016, 1, 1),
        entry=date(2020, 3, 10),
        end=date(2023, 1, 2),
    )
    assert list(allocate(leave, _RATES).rates.values()) == [_HIGH, _HIGH, _LOW, _LOW]


def test_the_leave_ends_at_the_majority() -> None:
    """Fourteen years from 2020 would pass the 18th birthday of 15 March 2028."""
    born, entry = date(2010, 3, 15), date(2020, 1, 1)
    allocate(
        _leave(date(2028, 3, 1), date(2028, 3, 14), born=born, entry=entry), _RATES
    )
    with pytest.raises(InvalidInputError) as error:
        allocate(
            _leave(date(2028, 3, 1), date(2028, 3, 15), born=born, entry=entry), _RATES
        )
    assert str(error.value) == (
        "ParentalLeaveEvent.ended_on must precede 14 years from "
        "entered_family_on and the child's majority"
    )


def test_the_leave_ends_fourteen_years_after_the_entry() -> None:
    """Entered on 15 March 2013 at one year: no leave from 15 March 2027."""
    born, entry = date(2012, 3, 15), date(2013, 3, 15)
    allocate(
        _leave(date(2027, 3, 1), date(2027, 3, 14), born=born, entry=entry), _RATES
    )
    with pytest.raises(InvalidInputError, match="14 years from entered_family_on"):
        allocate(
            _leave(date(2027, 3, 1), date(2027, 3, 15), born=born, entry=entry), _RATES
        )


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        (
            {"entry": date(2013, 12, 31)},
            "ParentalLeaveEvent.entered_family_on must not precede child_born_on",
        ),
        (
            {"first": date(2025, 1, 31)},
            (
                "ParentalLeaveEvent.started_on must not precede child_born_on or "
                "entered_family_on"
            ),
        ),
    ],
    ids=["entry-before-birth", "leave-before-entry"],
)
def test_an_impossible_entry_is_rejected(
    changes: dict[str, date], message: str
) -> None:
    """The entry follows the birth; the leave follows the entry."""
    with pytest.raises(InvalidInputError) as error:
        _leave(**changes)  # type: ignore[arg-type]
    assert str(error.value) == message


def _hourly(day: date, entry: date) -> HourlyParentalLeaveEvent:
    return HourlyParentalLeaveEvent(
        (
            LeaveHours(day, Decimal(4)),
            LeaveHours(day.replace(day=day.day + 1), Decimal(4)),
        ),
        date(2010, 3, 15),
        _NOTHING,
        Decimal(8),
        entered_family_on=entry,
    )


def test_the_hourly_leave_is_counted_from_the_entry() -> None:
    """Hours before the entry are rejected; past the majority too."""
    with pytest.raises(
        InvalidInputError,
        match=r"HourlyParentalLeaveEvent\.entered_family_on must not precede",
    ):
        _hourly(date(2026, 3, 2), date(2010, 3, 14))
    with pytest.raises(InvalidInputError, match="precede child_born_on or entered"):
        _hourly(date(2019, 12, 30), date(2020, 1, 1))
    days, _ = allocate_hours(_hourly(date(2026, 3, 2), date(2025, 2, 1)), _RATES)
    assert days.rates() == {date(2026, 3, 2): _HIGH, date(2026, 3, 3): _HIGH}
    with pytest.raises(InvalidInputError, match="and the child's majority"):
        allocate_hours(_hourly(date(2028, 3, 14), date(2020, 1, 1)), _RATES)
