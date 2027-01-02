"""Funzioni Centrali: differentials, seniority pay and position pay of a worker.

c209278 art. 29(2), p. 46: the basic monthly pay holds the salary
differentials; the individual monthly pay adds RIA and personal allowances.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    DisciplinaryFineEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import IndividualElement
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.working_time.types import OvertimeKind, ShiftKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_CCNL = "funzioni-centrali-aran"
_DAY = date(2026, 3, 10)


def _element(code: str, monthly: str) -> tuple[IndividualElement, ...]:
    """State one continuing element of the worker.

    Returns:
        The individual elements of the employment.
    """
    return (IndividualElement(code, Decimal(monthly)),)


def _of_kind(result: PeriodResult, kind: str) -> Decimal:
    """Add the items of one kind.

    Returns:
        Their total.
    """
    return sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))


@pytest.mark.parametrize(
    ("level", "code", "monthly", "gross"),
    [
        pytest.param(
            "OPERATORI", "differenziale_stipendiale", "61.54", "1805.01", id="operatori"
        ),
        pytest.param(
            "ASSISTENTI",
            "differenziale_stipendiale",
            "96.15",
            "1930.71",
            id="assistenti",
        ),
        pytest.param(
            "FUNZIONARI",
            "differenziale_stipendiale",
            "173.08",
            "2401.07",
            id="funzionari",
        ),
        pytest.param("FUNZIONARI", "ria", "100.00", "2327.99", id="ria"),
        pytest.param(
            "ELEVATE_PROFESSIONALITA",
            "retribuzione_di_posizione",
            "846.15",
            "3888.56",
            id="position",
        ),
        pytest.param(
            "FUNZIONARI",
            "indennita_posizione_organizzativa",
            "269.23",
            "2497.22",
            id="organisational-position",
        ),
    ],
)
@pytest.mark.parametrize("extra", [False, True], ids=["month", "thirteenth"])
def test_individual_pay_is_paid_thirteen_times(
    level: str, code: str, monthly: str, gross: str, *, extra: bool
) -> None:
    """A thirteenth of the annual amount, in the month and in the thirteenth.

    c151362 Table 1, p. 78: 800 / 13 = 61.54, 1,250 / 13 = 96.15 and
    2,250 / 13 = 173.08. Art. 16, p. 24: a position of 11,000 is 846.15.
    c209278 art. 17(2), p. 29: 3,500 over thirteen is 269.23.
    c84769 art. 72, p. 87: the thirteenth is the individual monthly pay.
    """
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12) if extra else None,
        ccnl_id=_CCNL,
        level_code=level,
        individual_elements=_element(code, monthly),
    )
    paid = _of_kind(result, "base_salary_earning")
    paid += _of_kind(result, "individual_element_earning")
    paid += _of_kind(result, "fixed_allowance_earning")
    assert paid == Decimal(gross)


def test_differential_enters_the_overtime_and_shift_hour() -> None:
    """Art. 29(2)(a) and (3), p. 46, with a differential of 100.00 a month.

    Ten hours: 1934.56 x 13/12 / 156 x 1.15 x 10 = 154.50. Eight night shift
    hours at 30%: 1934.56 / 156 x 0.30 x 8 = 29.76.
    """
    result = commercio_run(
        OvertimeEvent(_DAY, Decimal(10), kind=OvertimeKind.WEEKDAY),
        ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT),
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        individual_elements=_element("differenziale_stipendiale", "100.00"),
    )
    paid = {i.item_id[-5:]: i.amount for i in result.pay_items if "_evt" in i.item_id}
    assert paid == {"_evt0": Decimal("154.50"), "_evt1": Decimal("29.76")}


@pytest.mark.parametrize(
    ("code", "amount"),
    [
        pytest.param("differenziale_stipendiale", "29.76", id="differential"),
        pytest.param("differenziale_stipendiale_2022", "29.76", id="differential-2022"),
        pytest.param("ria", "28.22", id="ria"),
        pytest.param("indennita_posizione_organizzativa", "28.22", id="position"),
    ],
)
def test_shift_hour_takes_the_differentials_alone(code: str, amount: str) -> None:
    """c246097 art. 28, p. 40, on c209278 art. 29(2)(a), p. 46: eight night hours.

    1834.56 / 156 x 0.30 x 8 = 28.22; with a differential of 100.00 it is
    1934.56 / 156 x 0.30 x 8 = 29.76.
    """
    result = commercio_run(
        ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT),
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        individual_elements=_element(code, "100.00"),
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert item.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("code", "amount"),
    [
        pytest.param("differenziale_stipendiale_2022", "154.50", id="differential"),
        pytest.param("ria", "146.51", id="ria"),
        pytest.param("indennita_posizione_organizzativa", "146.51", id="position"),
    ],
)
def test_overtime_hour_takes_the_differentials_alone(code: str, amount: str) -> None:
    """c84769 art. 25(4), p. 31, on c209278 art. 29(2)(a), p. 46: ten hours.

    1,834.56 x 13/12 / 156 x 1.15 x 10 = 146.51; with a differential of
    100.00 it is 1,934.56 x 13/12 / 156 x 1.15 x 10 = 154.50.
    """
    result = commercio_run(
        OvertimeEvent(_DAY, Decimal(10), kind=OvertimeKind.WEEKDAY),
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        individual_elements=_element(code, "100.00"),
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert item.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("code", "amount"),
    [
        pytest.param("differenziale_stipendiale", "24.80", id="differential"),
        pytest.param("ria", "24.80", id="ria"),
        pytest.param("assegno_personale", "24.80", id="personal-allowance"),
        pytest.param("indennita_posizione_organizzativa", "23.52", id="position"),
        pytest.param("indennita_specifiche_responsabilita", "23.52", id="duty"),
    ],
)
def test_short_strike_takes_off_the_individual_pay(code: str, amount: str) -> None:
    """c84769 art. 81(1), p. 93, on letter b) of c209278 art. 29(2), p. 46.

    The letter holds the RIA and the personal allowances: two hours are
    1,934.56 / 156 x 2 = 24.80. Position and responsibility pay are not in it:
    1,834.56 / 156 x 2 = 23.52.
    """
    strike = AbsenceEvent(
        _DAY,
        Decimal(2),
        no_pay_due=False,
        suspends_accrual=False,
        reason="strike",
    )
    result = commercio_run(
        strike,
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        individual_elements=_element(code, "100.00"),
    )
    assert _of_kind(result, "absence_deduction") == Decimal(amount)


def test_fine_cap_counts_the_differential() -> None:
    """c84769 art. 61(1)(c): four hours, (2227.99 + 173.08) / 156 x 4 = 61.57."""
    result = commercio_run(
        DisciplinaryFineEvent(_DAY, Decimal(200)),
        ccnl_id=_CCNL,
        level_code="FUNZIONARI",
        individual_elements=_element("differenziale_stipendiale", "173.08"),
    )
    (fine,) = [i for i in result.pay_items if "fine" in i.item_id]
    assert fine.amount == Decimal("61.57")


@pytest.mark.parametrize(
    ("code", "lost"),
    [
        ("retribuzione_di_posizione", "141.03"),
        ("indennita_posizione_organizzativa", "141.03"),
        ("differenziale_stipendiale", "0"),
    ],
)
def test_position_pay_stops_in_the_first_ten_sickness_days(
    code: str, lost: str
) -> None:
    """c209278 art. 24(10)(a), p. 39: 846.15 / 30 x 5 = 141.03 off.

    Position pay comes back from the eleventh day only; a differential is
    part of the basic pay and is never lost.
    """
    result = commercio_run(
        SicknessEpisode("illness", date(2026, 3, 2), date(2026, 3, 6)),
        ccnl_id=_CCNL,
        level_code="ELEVATE_PROFESSIONALITA",
        individual_elements=_element(code, "846.15"),
    )
    net = _of_kind(result, "absence_deduction") - _of_kind(result, "sickness_item")
    assert net == Decimal(lost)


@pytest.mark.parametrize(
    ("local", "amount"),
    [("100", "1240.00"), ("300", "1300.00")],
    ids=["floor", "local"],
)
def test_best_ratings_add_at_least_thirty_per_cent(local: str, amount: str) -> None:
    """c84769 art. 78(2), p. 91: 1,000 + max(30% x 800, the local amount)."""
    result = commercio_run(
        BonusEvent(
            _DAY,
            Decimal(1000),
            positive_rating_mean=Decimal(800),
            local_rating_premium=Decimal(local),
        ),
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
    )
    (bonus,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert bonus.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "amount"),
    [
        pytest.param("ASSISTENTI", "1000.00", id="individual-performance"),
        pytest.param("ASSISTENTI", "500.00", id="territorial-mobility"),
        pytest.param("FUNZIONARI", "1038.48", id="arrears-from-january"),
        pytest.param("ELEVATE_PROFESSIONALITA", "3000.00", id="executive-result"),
        pytest.param("ELEVATE_PROFESSIONALITA", "2200.00", id="interim-result"),
    ],
)
def test_negotiated_awards_are_ordinary_pay(level: str, amount: str) -> None:
    """The administration sets the sum; the payslip adds it to the taxed pay.

    c209278 art. 33(2)(b) and (h), pp. 49-50; c151362 art. 16(8)-(9), pp.
    24-25: an interim post pays at most 20% of its position, 11,000 x 20%.
    c246097 art. 16(3), p. 25: a differential runs from 1 January, so six
    months of arrears are 6 x 173.08 = 1,038.48.
    """
    plain = commercio_run(ccnl_id=_CCNL, level_code=level)
    result = commercio_run(
        BonusEvent(_DAY, Decimal(amount)), ccnl_id=_CCNL, level_code=level
    )
    (bonus,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert bonus.amount == Decimal(amount)
    assert (
        result.closing_state.cash.earnings.taxable
        > plain.closing_state.cash.earnings.taxable
    )


def test_specific_responsibility_pay_stops_in_a_short_sickness() -> None:
    """c151362 art. 54(1), p. 68: up to 1,000 a year, "accessoria".

    1,000 / 12 = 83.33 a month; five sickness days take off 83.33 x 5 / 30.
    """
    element = IndividualElement(
        "indennita_specifiche_responsabilita", Decimal("83.33"), extra_months=False
    )
    result = commercio_run(
        SicknessEpisode("illness", date(2026, 3, 2), date(2026, 3, 6)),
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        individual_elements=(element,),
    )
    net = _of_kind(result, "absence_deduction") - _of_kind(result, "sickness_item")
    assert net == Decimal("13.89")
