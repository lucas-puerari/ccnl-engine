"""Logistica art. 63, sickness and work injury of section one (pp. 88-89).

Read on the page images:

- A c. 7-8: the job is kept 245 days within 24 months up to five years of
  service, 365 within 30 months beyond; the serious diseases of INPS circular
  95/2016 are left out of the count;
- A c. 12: "l'intera retribuzione globale mensile per 3 mesi e della metà di
  essa per altri 5 mesi" up to five years, "per 5 mesi e della metà di essa
  per altri 7" beyond, 18 months in full for the serious diseases;
- B c. 5 bis: "Durante il periodo di infortunio o malattia professionale
  l'Azienda riconoscerà al lavoratore il trattamento complessivo di cui
  comma 12 della precedente lettera A)".

A c. 14 sets against the top-up "unicamente la parte di indennità afferente la
normale retribuzione globale mensile di cui all'art.61 del CCNL comma 1 punti
1, 2, 3, 4 e 6 aumentata figurativamente dell'incidenza contributiva a carico
del dipendente": the part for the minimum and the scatti, over 1 - 9.49%.  The
EPA (point 10), the EDR of 2011 (point 9), the function allowance (point 8) and
the ratei of the 13th and 14th in the INPS daily base are left out.

The months of an injury and of one unbroken sickness are of the calendar;
separate sicknesses count months of 30 days.  Sickness, an operaio ill from 2
March 2026 whose pay of February is stated with 24 days paid; April has 24 days
INPS pays, June 25, at 66.66%.  Staff, level 3, minimum 1916.84 and EPA 30:

- April, RMGG 1946.84 / 24 + 1946.84 / 6 / 25 = 94.097267, INPS 1505.41;
  counted 1916.84 / 24 * 24 * 66.66% = 1277.77, over 0.9051 = 1411.74;
  top-up 1946.84 - 1411.74 = 535.10 (441.43 before, on the whole indemnity);
- June, over five years (three scatti, 72.81): still in full, 1626.78 and
  2019.65 - 1526.42 = 493.23.  Up to five years the three months end on 1 June:
  1946.84 / 22 - 58.83 = 29.66, then half the pay is below INPS.  A serious
  disease, in full: 1568.13 and 476.28.

Travelling, level C3, minimum 1971.61, EPA 50, February 2000: April 1546.51
and 585.06; June over five years (74.37) 1610.95 and 598.22, serious disease
1610.95 and 525.20.
Up to five years 1 June has 2021.61 / 22 - 59.86 = 32.03.

A worker injured from 9 January 2026 is on days 51-81 in March, on days
113-143 in May.  B c. 5 bis recalls c. 12 and not c. 14: the whole INAIL
indemnity is set against the gross pay, the reading that favours the worker.
Staff, level 3, in March: INAIL 1946.84 / 168 * 39 / 6 * 31 * 60% = 1401.03;
top-up 1946.84 - 1401.03 = 545.81 (422.77 under c. 14).  In May the junior one
gets half, below the 75% of INAIL: no top-up; over five years, 2019.65 /
168 * 39 / 6 * 31 * 75% = 1816.78 and 202.87.  Travelling, level C3, in March:
INAIL on 2021.61, 1454.84; top-up 566.77 (453.99 under c. 14).

Art. 57 c. 13 (p. 73): for an apprentice "è confermata la normativa di cui agli
articoli 63 e 77".  Tabella A pays C3 95% of the minimum in the second year,
1873.03, and the EPA whole, 1923.03.  April: 1923.03 / 24 + 1923.03 / 6 / 25
= 92.946450, INPS 1486.99; the part of the minimum, 1248.56, over 1 - 6.14%
(5.84% of the apprentice and 0.30% of the CIGS) = 1330.23; top-up 592.80.
June, up to five years: 1923.03 / 22 - 55.43 = 31.98 on the 1st, then half the
pay is below INPS, 1548.95.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    InpsSicknessBase,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_JUNIOR, _SENIOR = date(2025, 1, 1), date(2020, 1, 1)


type _Paid = tuple[Decimal, Decimal]


def _paid(
    ccnl: str,
    level: str,
    month: int,
    hired: date,
    event: SicknessEpisode | WorkInjuryEvent,
    contract: Permanent | Apprentice | None = None,
) -> _Paid:
    """Run ``month`` of 2026.

    Returns:
        The insurer share and the top-up.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                roles=frozenset(),
                level_code=level,
                category=(
                    WorkerCategory.OPERAIO
                    if isinstance(event, SicknessEpisode)
                    else None
                ),
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(events=(event,)),
        )
    )
    items = {i.item_id.rsplit("_", 1)[1]: i.amount for i in result.pay_items}
    zero = Decimal(0)
    return items.get("inps", items.get("inail", zero)), items.get("intg", zero)


def _ill(february: str, *, serious: bool = False) -> SicknessEpisode:
    return SicknessEpisode(
        "S1",
        date(2026, 3, 2),
        date(2026, 12, 31),
        hospital_stays=(),
        serious_illness=serious,
        inps_base=InpsSicknessBase(Decimal(february), Decimal(0), paid_days=24),
    )


_INJURY = WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31))


def _amounts(insurer: str, top_up: str) -> _Paid:
    return Decimal(insurer), Decimal(top_up)


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_staff_sickness_by_seniority() -> None:
    """A c. 12 and 14: April in full; June in full over five years, else half."""
    pay, senior = _ill("1946.84"), _ill("2019.65")

    assert _paid(_STAFF, "3", 4, _JUNIOR, pay) == _amounts("1505.41", "535.10")
    assert _paid(_STAFF, "3", 6, _SENIOR, senior) == _amounts("1626.78", "493.23")
    assert _paid(_STAFF, "3", 6, _JUNIOR, pay) == _amounts("1568.14", "29.66")
    serious = _ill("1946.84", serious=True)
    assert _paid(_STAFF, "3", 6, _JUNIOR, serious) == _amounts("1568.13", "476.28")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_travelling_sickness_up_to_five_years() -> None:
    """A c. 12 n. 1: three months in full, then half, below INPS."""
    pay = _ill("2000")

    assert _paid(_TRAVEL, "C3", 4, _JUNIOR, pay) == _amounts("1546.51", "585.06")
    assert _paid(_TRAVEL, "C3", 6, _JUNIOR, pay) == _amounts("1610.95", "32.03")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_travelling_sickness_over_five_years() -> None:
    """A c. 12 n. 2: June, days 92-121, still in full."""
    paid = _paid(_TRAVEL, "C3", 6, _SENIOR, _ill("2000"))

    assert paid == _amounts("1610.95", "598.22")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_travelling_serious_disease() -> None:
    """A c. 12: eighteen months in full, June included."""
    paid = _paid(_TRAVEL, "C3", 6, _JUNIOR, _ill("2000", serious=True))

    assert paid == _amounts("1610.95", "525.20")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_travelling_apprentice_has_the_sickness_of_the_others() -> None:
    """Art. 57 c. 13: April in full on the pay of the apprentice, June halved."""
    pay, second = _ill("1923.03"), Apprentice(months_elapsed=15)

    april = _paid(_TRAVEL, "C3", 4, _JUNIOR, pay, second)
    assert april == _amounts("1486.99", "592.80")
    june = _paid(_TRAVEL, "C3", 6, _JUNIOR, pay, second)
    assert june == _amounts("1548.95", "31.98")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_staff_injury_takes_the_treatment_of_the_sickness() -> None:
    """B c. 5 bis: in full for 3 months, then half up to five years of service.

    March: 1,946.84 less 1,946.84 / 168 x 39 / 6 x 0.60 x 31 = 1,401.03.
    """
    assert _paid(_STAFF, "3", 3, _JUNIOR, _INJURY) == _amounts("1401.03", "545.81")
    assert _paid(_STAFF, "3", 5, _JUNIOR, _INJURY)[1] == 0


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_travelling_injury_takes_the_treatment_of_the_sickness() -> None:
    """B cc. 5 bis and 10, March: the INAIL indemnity advanced, and the top-up."""
    paid = _paid(_TRAVEL, "C3", 3, _JUNIOR, _INJURY)

    assert paid == _amounts("1454.84", "566.77")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_staff_injury_over_five_years_is_in_full_for_five_months() -> None:
    """A c. 12 n. 2, May: 2019.65 less INAIL at 75%."""
    paid = _paid(_STAFF, "3", 5, _SENIOR, _INJURY)

    assert paid == _amounts("1816.78", "202.87")


@pytest.mark.parametrize(
    ("ccnl", "level", "insurer", "top_up"),
    [(_STAFF, "3", "1378.43", "568.41"), (_TRAVEL, "C3", "1431.37", "590.24")],
    ids=[_STAFF, _TRAVEL],
)
def test_the_three_months_of_an_injury_are_of_the_calendar(
    ccnl: str, level: str, insurer: str, top_up: str
) -> None:
    """Injured on 30 June: September is whole, October at half has no top-up.

    INAIL pays 28 days at 60% and the last two at 75%, 18.3 days: staff,
    1946.84 / 168 x 6.5 = 75.324167, 1378.43; travelling 78.217054, 1431.37.
    """
    injury = WorkInjuryEvent(date(2026, 6, 30), date(2026, 12, 31))
    assert _paid(ccnl, level, 9, _JUNIOR, injury) == _amounts(insurer, top_up)
    assert _paid(ccnl, level, 10, _JUNIOR, injury)[1] == 0


@pytest.mark.parametrize(
    ("ccnl", "level", "base", "insurer", "top_up"),
    [
        (_STAFF, "3", "1946.84", "1568.13", "326.90"),
        (_TRAVEL, "C3", "2021.61", "1628.36", "347.54"),
    ],
    ids=[_STAFF, _TRAVEL],
)
def test_the_month_of_the_half_pay_is_compared_by_its_days(
    ccnl: str, level: str, base: str, insurer: str, top_up: str
) -> None:
    """Ill from 18 March: in full to 17 June, then 13 days at half.

    The 17 days have 13 of the 22 weekdays and 14 days INPS pays.  Staff:
    1946.84 x 13 / 22 = 1150.41 less 1916.84 / 24 x 14 x 66.66% / 0.9051 =
    823.51; travelling: 1194.59 less 847.05.  The half is below INPS.
    A c. 13 read on the whole month (the other reading): 23.5 thirtieths less
    25 days of INPS, 54.46 for the staff and 71.01 for the travelling.
    """
    ill = SicknessEpisode(
        "S1",
        date(2026, 3, 18),
        date(2026, 12, 31),
        hospital_stays=(),
        serious_illness=False,
        inps_base=InpsSicknessBase(Decimal(base), Decimal(0), paid_days=24),
    )

    assert _paid(ccnl, level, 6, _JUNIOR, ill) == _amounts(insurer, top_up)


@pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
def test_the_sickness_bands_of_section_one(ccnl: str) -> None:
    """A c. 7, 8 and 12: 30 days a month, or the calendar for one sickness."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    cumulation = work.sickness_rules.cumulation
    assert cumulation is not None
    bands = [
        (
            b.seniority_months_from,
            b.full_pay_days,
            b.comporto_days,
            b.window_months,
            [(s.day_from, s.day_until, s.integration_rate) for s in b.steps],
        )
        for b in cumulation.bands
    ]

    assert bands == [
        (0, 90, 245, 24, [(91, 241, Decimal("0.5"))]),
        (60, 150, 365, 30, [(151, 361, Decimal("0.5"))]),
    ]
    assert cumulation.serious_illness is not None
    assert cumulation.serious_illness.full_pay_days == 540
    assert cumulation.serious_illness.full_pay_months == 18
    months = [(b.full_pay_months, b.treatment_months) for b in cumulation.bands]
    assert months == [(3, 8), (5, 12)]
    assert cumulation.serious_illness.outside_comporto is True
