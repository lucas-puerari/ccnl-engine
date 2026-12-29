"""Federmeccanica 22 November 2025, Tit. VI art. 2 (PDF p. 160), sickness.

The integration runs "fino al raggiungimento del normale trattamento economico
complessivo netto che avrebbe percepito se avesse lavorato", for "il lavoratore
non in prova".  The INPS indemnity bears no contribution: it stands for the
gross / 0.9051 (the worker's INPS rate is 9.49%).  An impiegato has none, so
the integration is the whole share.  C3 with one scatto, 84.15 a day until
May 2026 and 86.195 from June; the INPS share is on the same day of pay:

- 2-31 March, operaio: 3 waiting days; 15 days at 50%, 1,262.25 - 631.13 /
  0.9051 = 564.95; 8 days at 66.66%, 673.20 - 448.76 / 0.9051 = 177.39;
  together 742.34 (855.56 on the gross pay).  Impiegato 23 x 84.15 = 1,935.45;
- fourth absence of the year up to five days, 4-8 May: "quarta assenza: 66%",
  252.45 x 0.66 = 166.62 for the first three days, which are the waiting days;
  the other two, operaio 168.30 - 84.15 / 0.9051 = 75.33, impiegato 168.30;
  the fifth 50%, 126.23;
- September, sick since 1 April: past 122 days, 80%, operaio 1,792.86 -
  1,321.53 / 0.9051 = 332.76, impiegato 1,792.86; in hospital the whole month,
  "superiore a 10 giorni", 780.98 and 2,241.07;
- a holiday reaches "l'intera retribuzione globale" (art. 9, p. 124), read as
  gross: sick 9 March to 30 April, Easter Monday in the 66.66% of INPS, operaio
  2,187.90 - 1,458.45 / 0.9051 = 576.53, plus 56.10 / 0.9051 - 56.10 = 5.88;
  582.41, impiegato 2,187.90;
- in probation nothing beyond the INPS indemnity: 14-30 September, 15 days,
  2,211.43 / 26 x 15 = 1,275.83 off; the 12 from the 17th at 50%, 510.33.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

_PROBATION = date(2024, 3, 1)


def _short(day: date, days: int = 3) -> SicknessEpisode:
    return SicknessEpisode(
        f"short-{day}",
        day,
        day.replace(day=day.day + days - 1),
        short_absence_exempt=False,
    )


_EARLIER = (
    _short(date(2026, 1, 12)),
    _short(date(2026, 2, 9)),
    _short(date(2026, 3, 9)),
    _short(date(2026, 4, 13)),
)


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize(
    ("category", "integration"),
    [(OPERAIO, "742.34"), (IMPIEGATO, "1935.45")],
    ids=["operaio", "impiegato"],
)
def test_the_integration_reaches_the_net_pay(
    category: WorkerCategory, integration: str
) -> None:
    """2-31 March: the net pay is the one of the month worked, to a cent."""
    result = run(
        3,
        SicknessEpisode("march", date(2026, 3, 2), date(2026, 3, 31)),
        category=category,
        probation_until=_PROBATION,
    )
    worked = run(3, category=category, probation_until=_PROBATION)

    assert paid(result, "_crnz") == Decimal("252.45")
    assert paid(result, "_intg") == Decimal(integration)
    assert abs(result.period_net - worked.period_net) <= Decimal("0.01")


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize(
    ("category", "integration"),
    [(OPERAIO, "75.33"), (IMPIEGATO, "168.30")],
    ids=["operaio", "impiegato"],
)
@pytest.mark.parametrize(
    ("before", "first_days"), [(3, "166.62"), (4, "126.23")], ids=["fourth", "fifth"]
)
def test_the_repeated_short_absences(
    category: WorkerCategory, integration: str, before: int, first_days: str
) -> None:
    """4-8 May after three or four short absences of the year."""
    result = run(
        5,
        _short(date(2026, 5, 4), 5),
        category=category,
        probation_until=_PROBATION,
        earlier=_EARLIER[:before],
    )

    assert paid(result, "_crnz") == Decimal(first_days)
    assert paid(result, "_intg") == Decimal(integration)


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize(
    ("category", "in_hospital", "integration"),
    [
        (OPERAIO, False, "332.76"),
        (OPERAIO, True, "780.98"),
        (IMPIEGATO, False, "1792.86"),
        (IMPIEGATO, True, "2241.07"),
    ],
    ids=["operaio-home", "operaio-hospital", "impiegato-home", "impiegato-hospital"],
)
def test_a_long_stay_in_hospital_is_paid_in_full(
    category: WorkerCategory, *, in_hospital: bool, integration: str
) -> None:
    """September 2026, past the 122 days of the whole pay."""
    stays = ((date(2026, 9, 1), date(2026, 9, 30)),) if in_hospital else ()
    result = run(
        9,
        SicknessEpisode(
            "long", date(2026, 4, 1), date(2026, 9, 30), hospital_stays=stays
        ),
        category=category,
        probation_until=_PROBATION,
    )

    assert paid(result, "_intg") == Decimal(integration)


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize(
    ("category", "inps"),
    [(OPERAIO, "510.33"), (IMPIEGATO, "0")],
    ids=["operaio", "impiegato"],
)
def test_nothing_is_added_in_the_probation(category: WorkerCategory, inps: str) -> None:
    """14-30 September, in probation to 30 October."""
    result = run(
        9,
        SicknessEpisode("new", date(2026, 9, 14), date(2026, 9, 30)),
        category=category,
        hired=date(2026, 9, 1),
        probation_until=date(2026, 10, 30),
    )

    assert paid(result, "_abs") == Decimal("1275.83")
    assert paid(result, "_inps") == Decimal(inps)
    assert paid(result, "_intg") == Decimal(0)
    assert paid(result, "_crnz") == Decimal(0)


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize(
    ("category", "integration"),
    [(OPERAIO, "582.41"), (IMPIEGATO, "2187.90")],
    ids=["operaio", "impiegato"],
)
def test_a_holiday_reaches_the_gross_pay(
    category: WorkerCategory, integration: str
) -> None:
    """April 2026 with Easter Monday on the 6th."""
    result = run(
        4,
        SicknessEpisode("april", date(2026, 3, 9), date(2026, 4, 30)),
        category=category,
        probation_until=_PROBATION,
    )

    assert paid(result, "_intg") == Decimal(integration)
