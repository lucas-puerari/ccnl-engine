"""Logistica, cooperative section art. 63 A, the sickness of a member (p. 101).

Read on the page image, c. 14: the pay of the points 1, 2, 3, 4 and 6 of art.
61, "fino al centottantesimo giorno nell'arco dell'anno legale": the first
event of the calendar year 100% from the first day, the second 90% from the
second, the third 80% from the third, any other 70% from the fourth.  C. 15:
a hospital stay, day hospital, dialysis or a disease of INPS circular 95/2016
is paid 100% for 240 days, and c. 14 "non trova applicazione".

Ill for ten days from Monday 5 October 2026; a day is 1/22 of the month and
the stated pay of September has 26 days paid.  Three waiting days, then five
working days, for which INPS pays six days, the Sunday out, at 50%:

- level 3, day 1,916.84 / 22 = 87.129; INPS (1,946.84 / 26 + 1,946.84 / 6 /
  25) x 50% x 6 = 263.58.  First event 261.39 and 435.65 - 263.58 = 172.07;
  second, 90% of two waiting days, 156.84 and 392.09 - 263.58 = 128.51; third,
  80% of one, 69.70 and 348.52 - 263.58 = 84.94; fourth nothing, and 70% of
  five, 304.96 - 263.58 = 41.38;
- level C3, day 1,971.61 / 22 = 89.619; INPS on 2,021.61, 273.70.  268.86 and
  174.40; 161.32 and 129.59; 71.69 and 84.78; nothing and 39.97.

The cents follow the days deducted, each rounded by element.  An employee who
is no member has art. 63 A, whose waiting days fall from the fourth short
absence of the year: the third is whole, on the whole month, 2,021.61 / 22 x 3
= 275.68.
"""

from __future__ import annotations

from dataclasses import replace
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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_HIRED = date(2025, 1, 1)
_STAFF = ("logistica-trasporto-confetra", "3", "1946.84")
_DRIVER = ("logistica-trasporto-confetra-viaggiante", "C3", "2021.61")
_ZERO = Decimal(0)

type _Worker = tuple[str, str, str]


def _episode(name: str, first: date, last: date) -> SicknessEpisode:
    return SicknessEpisode(
        name,
        first,
        last,
        hospital_stays=(),
        serious_illness=False,
        short_absence_exempt=False,
    )


_EARLIER = tuple(
    _episode(f"S{n}", date(2026, n, 9), date(2026, n, 13)) for n in (2, 3, 4)
)


def _paid(
    worker: _Worker,
    earlier: int,
    *,
    hospital: bool = False,
    subsector: str | None = "cooperazione_soci",
) -> tuple[Decimal, Decimal]:
    """Run October 2026 after ``earlier`` events of the year.

    Returns:
        The pay of the waiting days and the top-up of the others.
    """
    ccnl_id, level, september = worker
    zero = PeriodState.zero()
    ill = replace(
        _episode("S10", date(2026, 10, 5), date(2026, 10, 14)),
        inps_base=InpsSicknessBase(Decimal(september), _ZERO, paid_days=26),
        hospital_stays=((date(2026, 10, 5), date(2026, 10, 7)),) if hospital else (),
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 10),
            payment_date=date(2026, 10, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                roles=frozenset(),
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                legacy_section_applicable=False,
                subsector=subsector,
            ),
            facts=PeriodFacts(events=(ill,)),
            opening_state=replace(
                zero,
                accrual=replace(zero.accrual, sickness_episodes=_EARLIER[:earlier]),
            ),
        )
    )
    items = {i.item_id.rsplit("_", 1)[1]: i.amount for i in result.pay_items}
    return items.get("crnz", _ZERO), items.get("intg", _ZERO)


def _events(worker: _Worker) -> list[tuple[str, str]]:
    """Run the same illness as the first, second, third and fourth event.

    Returns:
        The two amounts of each.
    """
    return [(str(a), str(b)) for a, b in (_paid(worker, n) for n in range(4))]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_events_of_the_year_of_an_operaio() -> None:
    """Level 3."""
    assert _events(_STAFF) == [
        ("261.39", "172.07"),
        ("156.84", "128.51"),
        ("69.70", "84.94"),
        ("0", "41.38"),
    ]


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_events_of_the_year_of_a_driver() -> None:
    """Level C3."""
    assert _events(_DRIVER) == [
        ("268.86", "174.40"),
        ("161.32", "129.59"),
        ("71.69", "84.78"),
        ("0", "39.97"),
    ]


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_hospital_stay_of_an_operaio() -> None:
    """The fourth absence of the year with a stay is paid as the first."""
    assert _paid(_STAFF, 3, hospital=True) == (Decimal("261.39"), Decimal("172.07"))


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_hospital_stay_of_a_driver() -> None:
    """The fourth absence of the year with a stay is paid as the first."""
    assert _paid(_DRIVER, 3, hospital=True) == (Decimal("268.86"), Decimal("174.40"))


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_an_employee_who_is_no_member() -> None:
    """The third absence of the year: 275.68 against the 71.69 of a member."""
    assert _paid(_DRIVER, 2, subsector=None)[0] == Decimal("275.68")
    assert _paid(_DRIVER, 2)[0] == Decimal("71.69")
