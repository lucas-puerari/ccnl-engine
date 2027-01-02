"""Operai agricoli e florovivaisti: the pay of a fixed-term worker.

R is the renewal of 28 May 2026, C the CCNL of 23 May 2022 (PDF pages).

- Art. 50 (R p. 29): the terzo elemento, 30.44% of the salario contrattuale "così
  come definito dal contratto provinciale": holidays 5.45, ferie, 13th and 14th
  8.33 each.  Arts. 43 and 44 (C p. 48-49): "anche per le ore straordinarie,
  festive e notturne, ma nella misura in atto per le ore ordinarie".
- Art. 58 (R p. 35): the TFR, 8.63% of the salario contrattuale; "per le ore di
  lavoro non ordinario, svolto a titolo non occasionale", 10%.
- Art. 50 (R p. 30): 13.00 euro a month, 0.50 a day, without EBAN.
- Arts. 21 and 22 (R pp. 14 and 16): the workers of letters b) and c) "possono essere
  retribuiti con le stesse modalità previste per gli operai a tempo indeterminato",
  the 13th and the 14th "proporzionati alle giornate lavorate e rapportati a 312".

Area 2, 100 hours of March 2026: 1,330.25 / 169 x 100 = 787.13; the provincial
wage 200.00 a month more: 118.34 on the hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import AbsenceEvent, HolidayWorkEvent, OvertimeEvent
from italian_payroll_engine.inputs import FixedTerm
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    FLOWERS,
    agri_run,
    otd_run,
    posted,
    provincial,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_DAY = date(2026, 3, 10)
_AS_PERMANENT = FixedTerm(renewals=0, paid_as_permanent=True)
_MARCH = EmploymentPeriod(date(2026, 3, 9), date(2026, 3, 31))


@pytest.mark.parametrize(
    ("sector", "wage", "terzo"),
    [("agricoli", "787.13", "239.60"), (FLOWERS, "809.00", "246.26")],
)
def test_the_terzo_elemento(sector: str, wage: str, terzo: str) -> None:
    """30.44% of 787.13 and of 809.00, 8.09 an hour; no increment, no extra month."""
    result = otd_run("100", sector=sector)
    found = posted(result)

    assert (found["base_salary"], found["terzo_elemento"]) == (D(wage), D(terzo))
    assert "seniority" not in found
    assert [m.months for m in result.extra_months if m.months] == []


def test_the_terzo_elemento_of_the_provincial_wage() -> None:
    """30.44% of 787.13 + 118.34 = 905.47."""
    found = posted(otd_run("100", element=provincial("200.00")))

    assert found["terzo_elemento"] == D("275.63")


@pytest.mark.parametrize(
    ("month", "sector"), [(3, "agricoli"), (3, FLOWERS), (11, "agricoli")]
)
def test_the_holidays_are_in_the_terzo_elemento(month: int, sector: str) -> None:
    """San Giuseppe and the first Sunday of November pay nothing apart."""
    found = posted(otd_run("100", month=month, sector=sector))

    assert not {"further_holiday", "sunday_holiday"} & found.keys()


def test_a_holiday_worked() -> None:
    """Art. 41 (R p. 25): eight hours of a Sunday among the 108, 35% of 62.97.

    850.10 for the hours, 30.44% and 8.63% on it.
    """
    worked = HolidayWorkEvent(date(2026, 3, 15), hours=D(8))
    found = posted(otd_run("108", worked))

    assert (found["base_salary"], found["evt0"]) == (D("850.10"), D("22.04"))
    assert "evt0_hours" not in found
    assert (found["terzo_elemento"], found["tfr"]) == (D("258.77"), D("73.36"))


@pytest.mark.parametrize(
    ("regular", "tfr"),
    [(False, "78.14"), (True, "87.19"), (None, "78.14")],
    ids=["occasional", "ten-per-cent", "unstated"],
)
def test_the_tfr(tfr: str, *, regular: bool | None) -> None:
    """8.63% of 905.47; 10% of the ten hours at 9.054734, whose pay is 113.18."""
    overtime = OvertimeEvent(_DAY, D(10), non_occasional=regular)
    found = posted(otd_run("100", overtime, element=provincial("200.00")))

    assert found["evt0"] == D("113.18")
    assert found["terzo_elemento"] == D("303.19")
    assert found["tfr"] == D(tfr)


def test_the_quota_of_who_does_not_pay_eban() -> None:
    """13.00 x 100 / 169 = 7.69, out of the TFR base."""
    found = posted(otd_run("100", firm={"contractual_funds": frozenset()}))

    assert found["eban_otd_element"] == D("7.69")
    assert found["tfr"] == D("67.93")


@pytest.mark.parametrize(
    ("sector", "wage"), [("agricoli", "1330.25"), (FLOWERS, "1367.21")]
)
def test_the_month_of_who_is_paid_as_a_permanent(sector: str, wage: str) -> None:
    """The month of a permanent worker, no terzo elemento and no increment."""
    found = posted(agri_run(sector=sector, contract_type=_AS_PERMANENT))

    assert found["base_salary"] == D(wage)
    assert not {"terzo_elemento", "seniority"} & found.keys()


def test_the_thirteenth_by_the_days_over_312() -> None:
    """Hired on 8 April: 20 days of April and 8 months of 26, 1,398.09 x 228 / 312."""
    result = agri_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        contract_type=_AS_PERMANENT,
        employment_period=EmploymentPeriod(date(2026, 4, 8)),
    )

    assert posted(result)["base_salary"] == D("1021.68")


@pytest.mark.parametrize(
    ("absent", "paid"),
    [((), "85.27"), ((date(2026, 3, 18),), "81.01")],
    ids=["twenty-days", "a-day-without-pay"],
)
def test_the_ratei_of_a_short_term(absent: tuple[date, ...], paid: str) -> None:
    """From 9 to 31 March: 1,330.25 x 20 / 312, x 19 / 312; the ferie are paid too."""
    events = [AbsenceEvent(day, D("6.5"), working_days=1) for day in absent]
    found = posted(
        agri_run(*events, contract_type=_AS_PERMANENT, employment_period=_MARCH)
    )

    assert found["extra_month_thirteenth"] == D(paid)
    assert found["extra_month_fourteenth"] == D(paid)
    assert "leave_ferie" in found


def test_the_month_once_transformed() -> None:
    """Art. 23 (C p. 27): once permanent, "la stessa disciplina" of the others.

    A full month of 169 hours as a fixed-term worker: 1,330.25 and 30.44% of it,
    404.93.  The same month after the transformation: 1,330.25 and no terzo
    elemento.
    """
    before = posted(otd_run("169"))
    after = posted(agri_run())

    assert (before["base_salary"], before["terzo_elemento"]) == (
        D("1330.25"),
        D("404.93"),
    )
    assert after["base_salary"] == D("1330.25")
    assert "terzo_elemento" not in after


def test_eban_of_a_fixed_term_worker() -> None:
    """Art. 7 (C p. 11): 0.60% of 787.13 + 239.60, 6.16, and 10% of solidarity."""
    found = amounts(otd_run("100"), "eban")

    assert found == [D("6.16"), D("0.62")]


@pytest.mark.parametrize(
    ("years", "paid"),
    [(2, []), (3, [D("3.31")])],
    ids=["third-year", "fourth-year"],
)
def test_the_additional_element_of_the_fourth_year(
    years: int, paid: list[Decimal]
) -> None:
    """Art. 54 bis (R p. 34), from 2027: 0.4% of 1,398.09 / 169 x 100 = 827.27."""
    result = otd_run(
        "100",
        contract_type=FixedTerm(renewals=0, qualifying_years=years),
        run=PayrollRun.regular(2027, 3),
        payment_date=date(2027, 3, 27),
    )

    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("elemento_agg")
    ] == paid
