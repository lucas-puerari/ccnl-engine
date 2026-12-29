"""Calzaturiero art. 86: the operaio's sickness, from the first day past month six.

CCNL 2013, PDF p. 143: "dal 1° al 3° giorno il 50% della retribuzione normale
di fatto; dal 4° al 16° giorno il 90%; dal 17° al 180° giorno il 100% della
retribuzione netta di fatto"; "Per malattie di durata superiore ai 16
giorni, il 100% [...] verrà corrisposto a decorrere dal primo giorno di
malattia"; "ove venisse a cessare il trattamento economico a carico
dell'I.N.P.S. l'azienda riconoscerà un'indennità pari al 50% della
retribuzione normale di fatto per il periodo di malattia eccedente il 6°
mese compiuto e fino a termine della conservazione del posto".

EUR 2600 a month, 100 a day (1/26), Sundays out; a synthetic INPS of 50%
from day 4.  An illness from Monday 6 July 2026:

- 3 days: 3 x 50 of carenza;
- 10 days: 3 x 50, then 6 days of INPS 50 and 40 of integration (90%);
- 200 days, July: the 3 waiting days at 100, 20 days of 50 + 50;
- December, a whole month: 26 quotas of 50 + 50;
- January 2027: 179 days of 2026 leave the new year its own 180 INPS days
  (circ. 145/1993 point 6): 18 quotas of 50 to 21 January.  1 January, day
  180, has the integration of 50 too; from 2 January, past the sixth month,
  the 50% of the employer is due only once INPS has ceased.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

_FIRST = date(2026, 7, 6)


def _terms() -> SicknessTerms:
    work = load_ccnl("calzaturiero-assocalzaturifici").work_rules
    assert work is not None
    ccnl = work.sickness_rules_by_category[WorkerCategory.OPERAIO]
    inps = InpsSickPayRates(
        carenza_days=3,
        bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
        annual_max_days=180,
        coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
    )
    return SicknessTerms(
        rules=SickPayRules(inps, True, ccnl),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
        category=WorkerCategory.OPERAIO,
    )


@pytest.mark.census("calzaturiero-assocalzaturifici")
@pytest.mark.parametrize(
    ("days", "window", "paid"),
    [
        (3, (_FIRST, date(2026, 7, 8)), ("150.00", "0", "0")),
        (10, (_FIRST, date(2026, 7, 15)), ("150.00", "300.00", "240.00")),
        (200, (_FIRST, date(2026, 7, 31)), ("300.00", "1000.00", "1000.00")),
        (200, (date(2026, 12, 1), date(2026, 12, 31)), ("0", "1300.00", "1300.00")),
        (200, (date(2027, 1, 1), date(2027, 1, 21)), ("0", "900.00", "50.00")),
    ],
    ids=["three-days", "ten-days", "long-july", "long-december", "past-month-six"],
)
def test_the_operaio_schedule(
    days: int, window: tuple[date, date], paid: tuple[str, str, str]
) -> None:
    """Carenza, INPS and integration of each month of the illness."""
    episode = SicknessEpisode("a", _FIRST, _FIRST + timedelta(days=days - 1))
    pay = episode_pay(episode, window, _terms())

    assert pay is not None
    assert (pay.carenza, pay.inps, pay.integration) == tuple(Decimal(v) for v in paid)
