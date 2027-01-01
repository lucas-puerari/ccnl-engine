"""The prolongation of the parental leave (artt. 33 and 34 c. 2 D.Lgs. 151/2001).

Metalmeccanico Federmeccanica C3 impiegato; the month before the leave paid
2,400.00 with 13 monthly payments a year, so a day is (2,400 + 200) / 30 =
86.666667.  The parent has used every indemnified month and earns 40,000,
above 2.5 times the trattamento minimo (19,885.13): art. 34 c. 3 pays the
whole of March nothing.  C. 2: "Per tutto il periodo di prolungamento del
congedo di cui all'articolo 33 è dovuta [...] un'indennità pari al 30 per
cento della retribuzione": 86.666667 x 30% x 31 = 806.00, no income asked.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.parental.rules import allocate
from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase

_USED = ParentalLeaveTaken(90, 90, 90)


def _leave(
    *,
    prolonged: bool | None = None,
    income: Decimal | None = Decimal(40000),
    taken: ParentalLeaveTaken = _USED,
    topped_up: int | None = None,
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 31),
        date(2022, 6, 1),
        taken,
        date(2022, 9, 1),
        parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        individual_income=income,
        topped_up_days_before=topped_up,
        prolonged=prolonged,
    )


def test_the_prolongation_consumes_no_counter() -> None:
    """With every counter free the days stay at 30%, not at 80%."""
    rates = load_insured_absence_rates().parental
    days = allocate(_leave(prolonged=True, taken=ParentalLeaveTaken(0, 0, 0)), rates)

    assert list(days.rates) == [date(2026, 3, d) for d in range(1, 32)]
    assert set(days.rates.values()) == {Decimal("0.30")}
    assert (days.split, days.cohort_unknown) == (set(), False)
