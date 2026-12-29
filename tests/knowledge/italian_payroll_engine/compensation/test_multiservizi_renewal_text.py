"""Multiservizi, renewal of 13 June 2025 and tables of 6 August 2025.

Signed by AGCI Servizi, Confcooperative Lavoro e Servizi, Legacoop Produzione
e Servizi and Unionservizi Confapi (CNEL K511, deposits 234754 and 234752).

Level 2, contingenza 513.96 and EDR 10.33 on top of the tabellare: 854.21
since May 2026 is 1,378.50; 889.21 since October 2026 is 1,413.50.  4 October
2026 is a Sunday: art. 41 adds a day, 1,413.50 / 22 = 64.25, so 1,477.75.

- 5% tax (L. 199/2025 art. 1 c. 7) on the increases of 2026 "in attuazione di
  rinnovi contrattuali sottoscritti dal 1° gennaio 2024 al 31 dicembre 2026", also
  of a tranche begun before (Agenzia delle Entrate, circ. 2/E of 24 February 2026,
  par. 1).  July 2025 rises by 50.00: 40.00 of the renewal of 13 June 2025 and
  10.00, "previsti dal precedente CCNL" (p. 13), of the one signed on 8 June
  2021, out of the law.  So March 2026 taxes 819.21 less 779.21, 40.00: 2.00, and
  October 889.21 less 779.21, 110.00: 5.50; at 14 hours of 40, 38.50 and 1.93.
- Parameters 115 and 125, October 2026: 822.11 + 42.20 + 36.93 + 36.93 =
  938.17; 893.60 + 45.87 + 40.14 + 40.14 = 1,019.75.
- An impiegato of level 3 hired in January 2018, March 2026: 886.85 + 515.42
  + 10.33 = 1,412.60; scatti 64.78 of 2020 and of 2022, 68.17 of 2024 and
  72.90 of 2026 = 270.63: 1,683.23.
- Gender violence, five days after the statutory 90 (art. 52-bis): 1,413.50 /
  22 x 5 = 321.25 deducted and paid back whole.  In November, whose pay is
  above the INPS minimum with the holidays of the 1st and the 4th: a month
  below it with an absence leaves that minimum undetermined.
- An operaio injured on 2 November 2026, back on the 23rd (art. 51): fourteen
  working days after the day of the injury, 1,413.50 / 22 x 14 = 899.50, are
  all paid: 192.76 by the employer for the first three, then 610.07 by INAIL
  (1,413.50 / 173 x 40 / 6 x 60% x 16 x 14 / 12 for the 13th and 14th)
  and the missing 96.67 by the employer.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentSector,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import march_run
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import history, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = [
    pytest.mark.legal_scenario,
    pytest.mark.census("multiservizi-cooperative-confapi"),
]

_CCNL = "multiservizi-cooperative-confapi"
_PRIOR = PriorYearTaxFacts(employment_income=Decimal(25_000))


def _run(
    month: int, *events: WorkEvent, level: str = "2", hours: int | None = None
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(),
        seniority=new_hire(),
        sector=EmploymentSector.PRIVATE,
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        roles=frozenset(),
        weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    return regular_period(
        month=month,
        employment=employment,
        employer=EmployerProfile(headcount=Headcount(50)),
        events=events,
        opening_state=history(employment, month, prior_year=_PRIOR),
        prior_year=_PRIOR,
    )


@pytest.mark.parametrize(
    ("month", "gross"),
    [(5, "1378.50"), (9, "1378.50"), (10, "1477.75")],
    ids=["2026-5", "2026-9", "2026-10"],
)
def test_the_pay_of_level_two(month: int, gross: str) -> None:
    """Tabellare, contingenza and EDR; in October the Sunday holiday too."""
    assert _run(month).period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("level", "amounts"),
    [
        ("2", "769.21 819.21 854.21 889.21 919.21 939.21 964.21 984.21 994.21"),
        (
            "2par115",
            "811.56 864.31 901.24 938.17 969.82 990.92 1017.30 1038.40 1048.95",
        ),
        (
            "4par125",
            "882.13 939.47 979.61 1019.75 1054.15 1077.09 1105.76 1128.70 1140.17",
        ),
    ],
    ids=["2", "2par115", "4par125"],
)
def test_the_printed_tranches(level: str, amounts: str) -> None:
    """The July 2025 amount of 2021 plus each printed increase, to March 2029.

    Level 2 rises by 50, 35, 35, 30, 20, 25, 20 and 10 (art. 73, p. 12).
    """
    found = next(lv for lv in load_ccnl(_CCNL).levels if lv.code == level)
    days = [
        date(2025, 6, 30),
        date(2025, 7, 1),
        date(2026, 5, 1),
        date(2026, 10, 1),
        date(2027, 5, 1),
        date(2027, 12, 1),
        date(2028, 7, 1),
        date(2028, 10, 1),
        date(2029, 3, 1),
    ]

    assert [found.base_salary.value_at(day) for day in days] == [
        Decimal(amount) for amount in amounts.split()
    ]


def test_the_scatti_keep_the_amount_of_their_month() -> None:
    """Only the scatto matured after July 2025 has the new amount."""
    result = march_run(_CCNL, "3", WorkerCategory.IMPIEGATO)

    assert result.period_gross == Decimal("1683.23")


@pytest.mark.parametrize(
    ("month", "hours", "increment", "tax"),
    [
        (3, None, "40.00", "2.00"),
        (10, None, "110.00", "5.50"),
        (10, 14, "38.50", "1.93"),
    ],
    ids=["march", "full_time", "fourteen_hours"],
)
def test_the_increase_is_taxed_at_five_per_cent(
    month: int, hours: int | None, increment: str, tax: str
) -> None:
    """The last tranche of 2021 stays out of the increase."""
    (decision,) = (
        d
        for d in _run(month, hours=hours).decisions
        if d.capability == "rinnovo_substitute_tax"
        and d.inputs.get("paid_in") == "minimum"
    )

    assert decision.inputs["increment"] == Decimal(increment)
    assert decision.amount == Decimal(tax)


def test_the_further_ninety_days_are_paid_whole() -> None:
    """The employer gives back what the run deducts: the net is the same."""
    week = tuple(date(2026, 11, day) for day in range(9, 14))
    leave = _run(11, GenderViolenceLeaveEvent(week, days_taken_before=Decimal(90)))

    amounts = {i.kind: i.amount for i in leave.pay_items if "absence" in i.kind}
    assert amounts == {
        "absence_deduction": Decimal("321.25"),
        "absence_integration_item": Decimal("321.25"),
    }
    assert leave.period_net == _run(11).period_net


def test_an_injury_is_paid_whole_until_recovery() -> None:
    """The INAIL indemnity and the employer's share make up the whole pay."""
    result = _run(11, WorkInjuryEvent(date(2026, 11, 2), date(2026, 11, 21)))

    (decision,) = (d for d in result.decisions if d.capability == "workplace_injury")
    paid = decision.inputs
    assert paid["deduction"] == Decimal("899.50")
    assert paid["carenza"] == Decimal("192.76")
    assert paid["indemnity"] == Decimal("610.07")
    assert paid["integration"] == Decimal("96.67")


def test_a_maternity_leave_of_an_operaia_has_no_top_up() -> None:
    """Art. 52 tops up the impiegate only: the law alone, and no warning."""
    result = _run(10, MaternityLeaveEvent(date(2026, 10, 1), date(2027, 2, 28)))

    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in result.issues}
