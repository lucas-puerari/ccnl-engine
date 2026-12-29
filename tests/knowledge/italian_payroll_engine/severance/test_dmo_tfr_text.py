"""DMO arts. 105, 187 and 233: the pay of the TFR.

Testo Unico of 29 September 2025, PDF p. 64: "sono escluse dalla quota annua della
retribuzione utile ai fini del calcolo del trattamento di fine rapporto le seguenti
somme", among them "I compensi per lavoro straordinario e per lavoro festivo" and
"L'indennità sostitutiva di ferie di cui all'art. 142".  The night work and the
permits are not in the list.

Level IV, 1,823.00 a month with two scatti, March 2026:

- 8 hours of a permanent night shift, 1,823.00 x 15% x 8 / 168 = 13.02, in;
- two hours of overtime, and the holiday of 6 April worked, out.

Hired on 1 January 2026 (1,781.68) and dismissed on 31 March: the month, the ratei
of the 13th and 14th of three months, 314.37 and 131.06 each, and the permits left,
28.28, are 2,700.82; the ferie left, 148.47, stay out.

For a suspension of art. 2110 c.c. "in luogo delle indennità economiche corrisposte
dagli istituti assistenziali (INPS, INAIL)" the base holds "l'equivalente della
retribuzione": the whole 1,823.00 in a month of leave, of illness or of injury.

Art. 105 (p. 37): in the probation either side ends the contract "senza preavviso e
con diritto al trattamento di fine rapporto ed ai ratei delle mensilità
supplementari e delle ferie".  From 2 February to 31 March: two ratei of each extra
month, 1,781.68 x 2 / 12 = 296.95, and the ferie of March, 26 / 12 of a day of 68.53
= 148.47.

Art. 187 (p. 56): a month counts whole when "le frazioni di mese" are "superiori o
uguali a 15 giorni".  Hired on 17 March and gone on 30 April the worker has two
ratei, 296.95; hired on the 18th, with 14 days of March, one, 104.79 of minimo and
43.69 of contingenza.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_EIGHT = Decimal(8)
_FIRST, _LAST = date(2026, 3, 2), date(2026, 3, 13)
_WORKING_DAYS = tuple(
    d for d in (_FIRST + timedelta(days=i) for i in range(12)) if d.weekday() < 5
)


def _base(result: PeriodResult) -> object:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


@pytest.mark.parametrize(
    ("event", "month", "base"),
    [
        (NightShiftEvent(date(2026, 3, 10), hours=_EIGHT, regular=True), 3, "1836.02"),
        (OvertimeEvent(date(2026, 3, 10), Decimal(2)), 3, "1823.00"),
        (HolidayWorkEvent(date(2026, 4, 6), hours=_EIGHT, regular=True), 4, "1823.00"),
    ],
    ids=["regular-night", "overtime", "holiday"],
)
def test_the_work_in_the_base(event: WorkEvent, month: int, base: str) -> None:
    """The night premium alone is in."""
    result = commercio_run(
        event, month=month, ccnl_id="dmo-federdistribuzione", level_code="IV"
    )

    assert _base(result) == Decimal(base)


def test_the_ferie_left_stay_out_of_the_base() -> None:
    """The permits left and the ratei are in."""
    result = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        employment_period=EmploymentPeriod(
            date(2026, 1, 1),
            date(2026, 3, 31),
            ended_by=TerminationCause.DISMISSAL,
            just_cause=False,
        ),
    )

    assert amounts(result, "leave_ferie") == [Decimal("148.47")]
    assert _base(result) == Decimal("2700.82")


@pytest.mark.parametrize(
    "event",
    [
        PaternityLeaveEvent(_WORKING_DAYS),
        SicknessEpisode("march", _FIRST, _LAST),
        WorkInjuryEvent(_FIRST, _LAST),
    ],
    ids=["paternity", "sickness", "injury"],
)
def test_the_days_the_institutes_pay_count_whole(event: WorkEvent) -> None:
    """The pay of the month, not the indemnity of INPS or INAIL."""
    result = commercio_run(event, ccnl_id="dmo-federdistribuzione", level_code="IV")

    assert _base(result) == Decimal("1823.00")


def test_the_end_in_the_probation_pays_ratei_ferie_and_tfr() -> None:
    """No indemnity for the notice."""
    result = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        employment_period=EmploymentPeriod(
            date(2026, 2, 2),
            date(2026, 3, 31),
            probation_until=date(2026, 4, 15),
            ended_by=TerminationCause.DISMISSAL,
            just_cause=False,
        ),
    )
    kinds = {type(i).__name__ for i in result.pay_items}

    assert amounts(result, "extra_month_") == [Decimal("296.95")] * 2
    assert amounts(result, "leave_ferie") == [Decimal("148.47")]
    # 1,781.68 + 2 x 296.95 + 28.28 of permits.
    assert _base(result) == Decimal("2403.86")
    assert not any("Notice" in kind for kind in kinds)


@pytest.mark.parametrize(
    ("hired", "rateo"),
    [(17, "296.95"), (18, "148.48")],
    ids=["fifteen-days", "fourteen-days"],
)
def test_the_fraction_of_a_month_of_art_187(hired: int, rateo: str) -> None:
    """Fifteen calendar days make a month of ratei."""
    result = commercio_run(
        month=4,
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        employment_period=EmploymentPeriod(
            date(2026, 3, hired),
            date(2026, 4, 30),
            ended_by=TerminationCause.RESIGNATION,
        ),
    )

    assert amounts(result, "extra_month_") == [Decimal(rateo)] * 2
