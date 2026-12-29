"""Federmeccanica: the thirteenth, the 485, apprentices, Cometa, notice, maternity.

CCNL 22 November 2025, definitive text; minimi of 1 June 2026, C3 2,211.43,
one scatto 29.64, 2,241.07 a month.

    Sez. IV Tit. IV art. 7 (p. 135): a thirteenth of the monthly pay, by
        twelfths; 'la frazione di mese superiore a 15 giorni' is a month.
        Hired on 10 July: 6/12 of 2,211.43 = 1,105.72; on 20 July, 12 days:
        5/12 = 921.43
    art. 13 (p. 138): 485 with the June pay, by the months of the year
        before.  Hired on 10 July 2025: 6/12 = 242.50; on 20 December: none
        No word on part time: whole at 20 and 24 hours of 40 (general
        criterion).  Cut by the hours it would be 242.50 and 291.00.
    art. 15 (p. 139): Cometa on the minimo, 2% of the firm = 44.23, 1.2% of
        the worker = 26.54; 2.2% = 48.65 for who enrolled under 35
    Apprentices, art. 8 (p. 226): 85, 90 and 95% of the minimo in the three
        periods of 12 months: 1,879.72, 1,990.29, 2,100.86
    Tit. VIII art. 1 (p. 192): the indemnity in place of the notice, in
        months of the pay with the thirteenth (x 13/12):
        C1 2,047.17: 0.33 = 731.86; 2,097.27: 0.67 = 1,522.27;
           2,147.37: 1 = 2,326.32
        C3 2,241.07: 1.5 = 3,641.74; 2,300.35: 2 = 4,984.09;
           2,359.63: 2.5 = 6,390.66
        B2 2,579.39: 2 = 5,588.68; 2,652.21: 3 = 8,619.68;
           2,725.03: 4 = 11,808.46
    Tit. VI art. 4 (p. 162): in maternity 'l'intera retribuzione globale':
        INPS 80% of 2,427.83 = 1,942.26, the firm 298.81, 2,241.07 in all.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MaternityLeaveEvent, NoticeIndemnityEvent
from italian_payroll_engine.inputs import Apprentice, PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    paid,
    run,
)

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_END = date(2026, 9, 30)


@pytest.mark.parametrize(
    ("hired", "amount"),
    [
        pytest.param(date(2024, 1, 1), "2241.07", id="whole-year"),
        pytest.param(date(2026, 7, 10), "1105.72", id="22-days-count"),
        pytest.param(date(2026, 7, 20), "921.43", id="12-days-do-not"),
    ],
)
def test_the_thirteenth(hired: date, amount: str) -> None:
    """A twelfth for each month of more than 15 days."""
    assert run(12, hired=hired, thirteenth=True).period_gross == Decimal(amount)


@pytest.mark.parametrize(
    ("hired", "premium", "amount", "relief"),
    [
        pytest.param(date(2024, 1, 1), False, "485.00", "2.42", id="whole-year"),
        pytest.param(date(2025, 7, 10), False, "242.50", "1.21", id="six-months"),
        pytest.param(date(2025, 12, 20), False, "0", "0", id="twelve-days"),
        pytest.param(date(2024, 1, 1), True, "0", "0", id="company-bargaining"),
    ],
)
def test_the_equalising_element_of_june(
    hired: date, premium: bool, amount: str, relief: str
) -> None:
    """Of a firm without company bargaining, and out of the TFR base.

    The TFR only bears the 0.50% of L. 297/1982 on it: 485 x 0.5% = 2.42.
    """
    result = run(6, hired=hired, company_premium=premium)
    without = run(6, hired=hired, company_premium=True)

    assert result.period_gross - without.period_gross == Decimal(amount)
    accrued = [paid(r, "tfr_2026-06-regular") for r in (without, result)]
    assert accrued[0] - accrued[1] == Decimal(relief)


@pytest.mark.parametrize(
    "hours", [pytest.param(20, id="20-of-40"), pytest.param(24, id="24-of-40")]
)
def test_the_equalising_element_of_a_part_time(hours: int) -> None:
    """Whole: the clause cuts it by the months of service and by nothing else."""
    result = run(6, week=(hours, 40), company_premium=False)
    without = run(6, week=(hours, 40), company_premium=True)

    assert result.period_gross - without.period_gross == Decimal("485.00")


@pytest.mark.parametrize(
    ("elapsed", "amount"),
    [
        pytest.param(11, "1879.72", id="first-period"),
        pytest.param(12, "1990.29", id="second-period"),
        pytest.param(24, "2100.86", id="third-period"),
    ],
)
def test_the_apprentice(elapsed: int, amount: str) -> None:
    """36 months: 12 at 85%, 12 at 90%, 12 at 95%."""
    apprentice = Apprentice(elapsed, "professionalizzante_36")
    assert run(9, apprentice=apprentice).period_gross == Decimal(amount)


@pytest.mark.parametrize(
    ("young", "firm"),
    [
        pytest.param(False, "44.23", id="two-per-cent"),
        pytest.param(True, "48.65", id="enrolled-under-35"),
    ],
)
def test_cometa(young: bool, firm: str) -> None:
    """On the minimo, without the scatto."""
    fund = PensionFundEnrolment("COMETA", Decimal("0.012"), False, young_member=young)
    result = run(9, fund=fund)
    assert paid(result, "pension_fund_employer_2026-09-regular") == Decimal(firm)
    assert paid(result, "pension_fund_employee_2026-09-regular") == Decimal("26.54")


@pytest.mark.parametrize(
    ("level", "hired", "indemnity"),
    [
        pytest.param("C1", 2024, "731.86", id="C1-to-5-years"),
        pytest.param("C1", 2019, "1522.27", id="C1-to-10-years"),
        pytest.param("C1", 2010, "2326.32", id="C1-past-10-years"),
        pytest.param("C3", 2024, "3641.74", id="C3-to-5-years"),
        pytest.param("C3", 2019, "4984.09", id="C3-to-10-years"),
        pytest.param("C3", 2010, "6390.66", id="C3-past-10-years"),
        pytest.param("B2", 2024, "5588.68", id="B2-to-5-years"),
        pytest.param("B2", 2019, "8619.68", id="B2-to-10-years"),
        pytest.param("B2", 2010, "11808.46", id="B2-past-10-years"),
    ],
)
def test_the_indemnity_in_place_of_the_notice(
    level: str, hired: int, indemnity: str
) -> None:
    """Three groups of levels, three lengths of service."""
    result = run(
        9,
        NoticeIndemnityEvent(_END),
        level=level,
        hired=date(hired, 1, 1),
        ended=_END,
    )
    assert paid(result, "_evt0") == Decimal(indemnity)


def test_the_month_of_maternity() -> None:
    """The whole gross pay, the INPS part included."""
    leave = MaternityLeaveEvent(date(2026, 9, 1), _END)
    result = run(9, leave, category=IMPIEGATO)
    assert paid(result, "_inps") == Decimal("1942.26")
    assert paid(result, "_intg") == Decimal("298.81")


@pytest.mark.parametrize(
    ("subsector", "shifts", "amount"),
    [
        pytest.param("steel", True, "2344.70", id="steel-rotation"),
        pytest.param("steel", False, "2241.07", id="steel-other-hours"),
        pytest.param("general", True, "2241.07", id="other-sectors"),
    ],
)
def test_the_eight_hours_of_the_steel_rotations(
    subsector: str, shifts: bool, amount: str
) -> None:
    """Art. 5 (p. 114): with the thirteenth, 2,241.07 / 173 x 8 = 103.63."""
    result = run(12, thirteenth=True, subsector=subsector, qualifying_shifts=shifts)
    assert result.period_gross == Decimal(amount)
