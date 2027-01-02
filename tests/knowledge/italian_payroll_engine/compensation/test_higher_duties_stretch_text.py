"""Higher duties paid for their days in sixteen more CCNLs.

Each clause gives the worker the pay of the higher level for the time of
the higher duties, from the first day:
- Bancari ABI art. 99 c. 5: "ha diritto per il periodo [...] alla differenza";
- Carta Assocarta, Chimica Federchimica art. 6 A, DMO art. 100, Gomma
  plastica art. 6 c. 2, Legno art. 17, Terziario Confesercenti art. 116:
  "il trattamento corrispondente all'attività svolta";
- Gas acqua art. 19 and Metalmeccanico Confapi art. 12: the difference from
  the pay of the higher level;
- Legno art. 68 (operai) and Metalmeccanico artigianato art. 32: the pay of
  the higher category "per il tempo" of the duties;
- Sanità privata art. 15: the pay "per tutta la durata dell'adibizione";
- Asstel art. 24 c. 4 (from 1 July 2026): "il relativo trattamento
  economico"; art. 24 c. 3, the higher area: "un compenso non inferiore
  alla differenza tra la sua normale retribuzione e la retribuzione minima
  contrattuale dell'Area Professionale superiore";
- Elettrico art. 8 c. 3: "un'indennità temporanea pari alla differenza tra
  i minimi contrattuali integrati delle due categorie", from the first day;
- Logistica art. 7 c. 2, for both of its bundles: "un compenso non
  inferiore alla differenza tra le retribuzioni contrattuali dei due
  livelli, composte dai minimi conglobati": the base salary holds the
  minimi; the EPA, an allowance of its own, follows the level of each
  stretch too (24.69 and 44.09 in March 2026), so the gap keeps it.
The month paid by level gives the difference between the two base
salaries, the minimum each clause sets.

The worker does the higher duties from the 10th to the 20th of the month.
The month is paid in three stretches (``month_segments``), each at the CCNL
daily quota and rounded to the cent. The quota is 1/26 per day from Monday
to Saturday, and 1/22 per weekday in Chimica, Logistica, the metal crafts and Gomma
plastica (art. 20 c. 8: the working hours of the month, 22 weekdays in March). For March
2026 that is 7, 10 and 9 days (6, 9 and 7 by weekday); for September 2026
(Asstel) 8, 9 and 9.
Bancari, by weekday: 2479.45 x 6/22 + 2742.34 x 9/22 + 2479.45 x 7/22 =
676.21 + 1121.87 + 788.92 = 2587.00.
A promotion after the months each clause sets is a new level the caller
states.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod, HigherDuties
from italian_payroll_engine.pay_item.models import BaseSalaryEarning
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    run_tlc,
)

_OP, _IMP = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _base(
    ccnl_id: str,
    category: WorkerCategory,
    level: str,
    month: int,
    segments: tuple[MonthSegment, ...] = (),
) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id=ccnl_id,
            level_code=level,
            category=category,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            month_segments=segments,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (base,) = [i for i in result.pay_items if isinstance(i, BaseSalaryEarning)]
    return base.amount


@pytest.mark.census("telecomunicazioni-asstel")
@pytest.mark.parametrize(
    ("month", "own", "destination", "gap"),
    [(3, "C1", "C3", "12.64"), (7, "B2", "C1", "5.44"), (7, "C1", "C3", "12.17")],
    ids=["old-level", "higher-area", "higher-band"],
)
def test_asstel_pays_from_the_first_day(
    month: int, own: str, destination: str, gap: str
) -> None:
    """Art. 24 cc. 3-4 p. 71: 'non inferiore alla differenza'.

    One day even when replacing an absent worker. P. 154: C3 EUR 2317.44
    less C1 EUR 1988.73 is EUR 328.71/month; C1 less B2 EUR 1841.94 is EUR
    146.79/month. Prorated over the payable days: 26 in March, 27 in July.
    """
    day = date(2026, month, 10)
    duty = HigherDuties(destination, day, day, replaces_absent=True)
    result = run_tlc(month, level=own, employment={"higher_duties": (duty,)})
    assert cents(result, "allowance_HIGHER_DUTIES") == {"allowance_HIGHER_DUTIES": gap}


@pytest.mark.parametrize(
    ("ccnl_id", "category", "low", "high", "month", "amounts"),
    [
        ("bancari-abi", _IMP, "1e2A", "3A1", 3, ("2479.45", "2742.34", "2587.00")),
        (
            "carta-cartone-assocarta",
            _OP,
            "E",
            "D2",
            3,
            ("1387.97", "1484.89", "1425.24"),
        ),
        (
            "chimica-farmaceutica-federchimica",
            _OP,
            "F",
            "E4",
            3,
            ("1781.46", "1863.04", "1814.83"),
        ),
        (
            "dmo-federdistribuzione",
            _IMP,
            "VI",
            "V",
            3,
            ("1019.94", "1136.07", "1064.61"),
        ),
        ("gas-acqua-utilitalia", _OP, "1", "2", 3, ("1740.34", "1934.30", "1814.94")),
        (
            "gomma-plastica-federazione-gomma-plastica",
            _OP,
            "I",
            "H",
            3,
            ("1614.73", "1796.11", "1688.93"),
        ),
        (
            "legno-arredamento-federlegno",
            _OP,
            "AE1",
            "AE2",
            3,
            ("1230.69", "1455.87", "1317.30"),
        ),
        (
            "legno-arredamento-federlegno",
            _IMP,
            "AE2",
            "AE3",
            3,
            ("1455.87", "1544.94", "1490.14"),
        ),
        (
            "metalmeccanico-artigianato",
            _OP,
            "6",
            "5",
            3,
            ("1521.84", "1595.91", "1552.14"),
        ),
        ("metalmeccanico-confapi", _OP, "1", "2", 3, ("1603.45", "1770.79", "1667.81")),
        (
            "sanita-privata-aiop-aris",
            _IMP,
            "A",
            "A1",
            3,
            ("1467.45", "1506.44", "1482.44"),
        ),
        (
            "telecomunicazioni-asstel",
            _IMP,
            "A1",
            "A2",
            9,
            ("1375.40", "1531.85", "1429.56"),
        ),
        (
            "telecomunicazioni-asstel",
            _IMP,
            "A2",
            "B1",
            9,
            ("1531.85", "1670.50", "1579.85"),
        ),
        (
            "elettrico-elettricita-futura",
            _IMP,
            "B2",
            "B2S",
            3,
            ("2010.61", "2160.86", "2068.40"),
        ),
        (
            "logistica-trasporto-confetra",
            _IMP,
            "5",
            "4",
            3,
            ("1738.31", "1823.56", "1773.18"),
        ),
        (
            "logistica-trasporto-confetra-viaggiante",
            _OP,
            "B3",
            "C3",
            3,
            ("1970.37", "1971.61", "1970.88"),
        ),
        (
            "terziario-confesercenti",
            _IMP,
            "VI",
            "V",
            3,
            ("1019.94", "1136.07", "1064.61"),
        ),
    ],
    ids=[
        "bancari-abi",
        "carta-cartone-assocarta",
        "chimica-farmaceutica-federchimica",
        "dmo-federdistribuzione",
        "gas-acqua-utilitalia",
        "gomma-plastica-federazione-gomma-plastica",
        "legno-arredamento-federlegno-operaio",
        "legno-arredamento-federlegno-impiegato",
        "metalmeccanico-artigianato",
        "metalmeccanico-confapi",
        "sanita-privata-aiop-aris",
        "telecomunicazioni-asstel",
        "telecomunicazioni-asstel-area",
        "elettrico-elettricita-futura",
        "logistica-trasporto-confetra",
        "logistica-trasporto-confetra-viaggiante",
        "terziario-confesercenti",
    ],
)
def test_the_month_pays_the_higher_level_for_its_days(
    ccnl_id: str,
    category: WorkerCategory,
    low: str,
    high: str,
    month: int,
    amounts: tuple[str, str, str],
) -> None:
    """The lower level, the higher level, the month with both."""
    lower, higher, split = (Decimal(a) for a in amounts)
    segments = (
        MonthSegment(date(2026, month, 1), low),
        MonthSegment(date(2026, month, 10), high),
        MonthSegment(date(2026, month, 21), low),
    )

    assert _base(ccnl_id, category, low, month) == lower
    assert _base(ccnl_id, category, high, month) == higher
    assert _base(ccnl_id, category, low, month, segments) == split
