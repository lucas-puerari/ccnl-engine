"""Operai agricoli e florovivaisti: overtime, nights, holidays, part time, travel.

R is the renewal of 28 May 2026, C the CCNL of 23 May 2022 (PDF pages).

- Art. 43 (C p. 47-48), agricoli: 25% overtime, 35% festive, 40% night, 40% festive
  overtime, 45% night and festive.  Art. 44 (C p. 49-50), florovivaisti: 29, 40, 48,
  50 and 55%.  10% for the regular shifts.
- Art. 17 (R p. 10-11): the hours past those agreed, 15% to a quarter of the year and
  35% past it; the elastic clauses, 15%.
- Allegato 2 art. 5 (R p. 57), manutenzione del verde: 8, 11, 16 and 26 euro a day by
  the distance.  Art. 49 (C p. 51): seven days of pay for a transfer.
- Art. 56 (C p. 57): the travel expenses on their receipts.

Area 2 hired in January 2020, March 2026: 1,364.33 / 169 = 8.072959 an hour; with
200.00 of provincial wage 9.256391.  Florovivaisti 1,401.29 / 169 = 8.291657.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    FLOWERS,
    PART_TIME,
    agri_run,
    otd_run,
    posted,
    provincial,
)

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_DAY = date(2026, 3, 10)
_VERDE = frozenset({"manutenzione_verde"})


@pytest.mark.parametrize(
    ("sector", "kind", "paid"),
    [
        ("agricoli", OvertimeKind.WEEKDAY, "115.70"),
        ("agricoli", OvertimeKind.NIGHT, "129.59"),
        ("agricoli", OvertimeKind.HOLIDAY, "129.59"),
        ("agricoli", OvertimeKind.NIGHT_HOLIDAY, "134.22"),
        (FLOWERS, OvertimeKind.WEEKDAY, "122.23"),
        (FLOWERS, OvertimeKind.NIGHT, "140.23"),
        (FLOWERS, OvertimeKind.HOLIDAY, "142.13"),
        (FLOWERS, OvertimeKind.NIGHT_HOLIDAY, "146.86"),
    ],
)
def test_ten_hours_of_overtime(sector: str, kind: OvertimeKind, paid: str) -> None:
    """Ten hours at 9.256391 or 9.475089, the provincial wage in, and their rate."""
    work = OvertimeEvent(_DAY, D(10), kind=kind)

    found = posted(agri_run(work, sector=sector, element=provincial("200.00")))
    assert found["evt0"] == D(paid)


@pytest.mark.parametrize(
    ("sector", "premium", "hours"),
    [("agricoli", "20.18", "80.73"), (FLOWERS, "24.05", "82.92")],
)
def test_ten_hours_in_the_bank(sector: str, premium: str, hours: str) -> None:
    """The premium with the month and, at the end, the ten hours not rested.

    1,364.33 / 169 x 10 = 80.73 and 25% of it; 1,401.29 / 169 x 10 = 82.92 and 29%.
    """
    work = OvertimeEvent(_DAY, D(10), banked=True)
    ended = EmploymentPeriod(
        date(2020, 1, 1), date(2026, 3, 31), TerminationCause.RESIGNATION
    )

    month = posted(agri_run(work, sector=sector))
    end = posted(agri_run(work, sector=sector, employment_period=ended))
    assert month["evt0"] == D(premium)
    assert "leave_banca_ore" not in month
    assert end["leave_banca_ore"] == D(hours)


def test_the_banked_hours_of_a_fixed_term_worker() -> None:
    """25% of 78.71 with the month, 78.71 in December or at the end."""
    work = OvertimeEvent(_DAY, D(10), banked=True)
    ended = EmploymentPeriod(
        date(2026, 3, 2), date(2026, 3, 31), TerminationCause.RESIGNATION
    )
    result = posted(otd_run("100", work, employment_period=ended))

    assert (result["evt0"], result["leave_banca_ore"]) == (D("19.68"), D("78.71"))


@pytest.mark.parametrize(
    ("sector", "paid"), [("agricoli", "29.62"), (FLOWERS, "36.38")]
)
def test_a_night_of_ordinary_hours(sector: str, paid: str) -> None:
    """Eight hours: 40% of 9.256391, 48% of 9.475089."""
    night = NightShiftEvent(_DAY, hours=D(8))

    found = posted(agri_run(night, sector=sector, element=provincial("200.00")))
    assert found["evt0"] == D(paid)


@pytest.mark.parametrize(
    ("sector", "tfr"), [("agricoli", "120.20"), (FLOWERS, "123.30")]
)
def test_the_regular_overtime_in_the_tfr(sector: str, tfr: str) -> None:
    """Art. 58: art. 2120 of the civil code, the overtime that is not occasional in.

    (1,564.33 x 27 / 26 + 115.70) / 13.5 = 128.90 and (1,601.29 x 27 / 26 + 122.23) /
    13.5 = 132.23, less 0.50% of the INPS base, 1,740 and 1,785.
    """
    work = OvertimeEvent(_DAY, D(10), non_occasional=True)

    found = posted(agri_run(work, sector=sector, element=provincial("200.00")))
    assert found["tfr"] == D(tfr)


@pytest.mark.parametrize(
    ("kind", "before", "paid"),
    [
        (OvertimeKind.SUPPLEMENTARY, "0", "92.84"),
        (OvertimeKind.SUPPLEMENTARY, "300", "108.98"),
        (OvertimeKind.ELASTIC_PLACEMENT, None, "12.11"),
        (OvertimeKind.ELASTIC_INCREASE, None, "92.84"),
    ],
    ids=["to-a-quarter", "past-a-quarter", "moved", "added"],
)
def test_the_hours_of_a_part_time(
    kind: OvertimeKind, before: str | None, paid: str
) -> None:
    """Ten hours at 8.072959: 1.15, 1.35 past 300 of 1,200, 0.15 alone when moved."""
    more = OvertimeEvent(
        _DAY,
        D(10),
        kind=kind,
        supplementary_hours_before=None if before is None else D(before),
        agreed_annual_hours=None if before is None else D(1200),
    )

    assert posted(agri_run(more, **PART_TIME))["evt0"] == D(paid)


@pytest.mark.parametrize(
    ("distance", "paid"),
    [("7", "8.00"), ("15", "8.00"), ("20", "11.00"), ("40", "16.00"), ("80", "26.00")],
)
def test_the_travel_of_the_landscaping(distance: str, paid: str) -> None:
    """The bands of the renewal, a day out of the town of the seat."""
    trip = TravelAllowanceEvent(_DAY, 1, True, "none", distance_km=D(distance))
    result = posted(agri_run(trip, sector=FLOWERS, roles=_VERDE))

    assert result.get("evt0", D(0)) == D(paid)


@pytest.mark.parametrize("sector", ["agricoli", FLOWERS])
def test_no_travel_allowance_of_the_others(sector: str) -> None:
    """Art. 56 owes the expenses on their receipts: a day away has no amount."""
    trip = TravelAllowanceEvent(_DAY, 1, True, "none", distance_km=D(20))

    with pytest.raises(MissingRuleError, match="state daily_amount"):
        agri_run(trip, sector=sector)


def test_the_transfer_of_a_florovivaista() -> None:
    """Seven days of 1,401.29 / 26 = 377.27."""
    move = TravelAllowanceEvent(_DAY, 7, True, "none", relocation=True)

    assert posted(agri_run(move, sector=FLOWERS))["evt0"] == D("377.27")


@pytest.mark.parametrize(("sector", "paid"), [("agricoli", "6.46"), (FLOWERS, "6.63")])
def test_a_night_of_a_regular_shift(sector: str, paid: str) -> None:
    """Arts. 43 and 44 (C p. 47-49): 10% alone, in place of 40% and 48%.

    Eight hours at 1,364.33 / 169 and at 1,401.29 / 169.
    """
    shift = ShiftWorkEvent(_DAY, hours=D(8), kind=ShiftKind.NIGHT)

    assert posted(agri_run(shift, sector=sector))["evt0"] == D(paid)
