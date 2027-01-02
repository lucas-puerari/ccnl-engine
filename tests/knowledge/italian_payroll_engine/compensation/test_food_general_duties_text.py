"""General Art. 27 of the food industry agreement, not the special sections."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, HigherDuties, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("alimentari-federalimentare")


@pytest.mark.parametrize(
    ("start", "replacement", "expected"),
    [
        (date(2026, 3, 1), False, "122.81"),
        (date(2026, 2, 9), True, "122.81"),
        (date(2026, 3, 1), True, "39.08"),
        (date(2026, 3, 12), True, "0.00"),
    ],
    ids=[
        "day_one",
        "replacement_after_twenty",
        "replacement_split",
        "replacement_wait",
    ],
)
def test_general_food_duty_difference(
    start: date, replacement: bool, expected: str
) -> None:
    """Higher TEM 1,853.19 less own TEM 1,730.38 is 122.81, the own IAR aside.

    Art. 27 compares the "retribuzione di fatto", which Art. 31 (p. 85) defines
    without the IAR; Art. 51 lett. D (p. 118) has the IAR bear on the 13th, the
    14th and the TFR alone.  In March the difference begins on day 21 for a
    replacement: 7 of the 22 working days, 39.08.
    """
    result = commercio_run(
        ccnl_id="alimentari-federalimentare",
        level_code="6",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        higher_duties=(HigherDuties("5", start, None, replacement),),
    )
    premium = sum(
        (i.amount for i in result.pay_items if "HIGHER_DUTIES" in i.item_id), Decimal(0)
    )
    assert premium == Decimal(expected)
    assert not any(i.code == "higher_duties_passage_reached" for i in result.issues)


def test_general_food_passage_after_one_and_a_half_months() -> None:
    """Thirty-one days in January and fifteen in February complete the term."""
    result = commercio_run(
        ccnl_id="alimentari-federalimentare",
        level_code="6",
        month=2,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        higher_duties=(HigherDuties("5", date(2026, 1, 1), None, False),),
    )
    (issue,) = [i for i in result.issues if i.code == "higher_duties_passage_reached"]
    assert "2026-02-15" in issue.message


@pytest.mark.parametrize(
    ("role", "levels", "start", "amount"),
    [
        ("sugar_industry", ("6", "5"), 1, "123.56"),
        ("sugar_industry", ("3", "3A"), 1, "185.30"),
        ("oil_industry", ("OL8", "OL7"), 1, "26.99"),
        ("oil_industry", ("OL8", "OL7"), 12, "0.00"),
    ],
    ids=["sugar-from-day-one", "sugar-level-3-to-3a", "oil-from-day-21", "oil-wait"],
)
def test_section_replacement_pay(
    role: str, levels: tuple[str, str], start: int, amount: str
) -> None:
    """Sugar point 8, pp. 191-192: "minimo tabellare" plus the fixed premium gap.

    Point 17(2), p. 216: (1325.21 - 1204.74) + (33.90 - 30.81) = 123.56;
    (1746.84 - 1566.16) + (44.68 - 40.06) = 185.30, with no merit pay.

    Oil, pp. 249 and 262, its own levels 8 and 7: 1492.72 + 517.21 - 1409.10 -
    516.00 = 84.83 from day 21 of the replacement, 7 of 22 working days: 26.99.
    """
    result = commercio_run(
        ccnl_id="alimentari-federalimentare",
        level_code=levels[0],
        employer=EmployerProfile(
            headcount=Headcount(50),
            subsector="saccarifero" if role == "sugar_industry" else "olio_margarina",
            second_level_premium=True,
        ),
        roles=frozenset({role}),
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        higher_duties=(HigherDuties(levels[1], date(2026, 3, start), None, True),),
    )
    assert sum(
        i.amount for i in result.pay_items if "HIGHER_DUTIES" in i.item_id
    ) == Decimal(amount)
    assert not any(i.code == "higher_duties_passage_reached" for i in result.issues)


@pytest.mark.parametrize("premium", [True, False], ids=["agreement", "art-51-bis"])
def test_the_difference_from_3a_to_level_2(premium: bool) -> None:
    """Art. 27, p. 74: (1,987.80 + 530.51) - (1,746.84 + 525.83) = 245.64.

    The EDR is the same at both levels.  The element of Art. 51 bis (31.76),
    paid without a company agreement, has "riflesso alcuno sugli istituti
    contrattuali" (p. 119) and lowers the difference no more than the IAR.
    Art. 2103 c. 7 of the civil code: "il trattamento corrispondente
    all'attività svolta", so no less than a colleague of level 2.
    """
    result = commercio_run(
        ccnl_id="alimentari-federalimentare",
        level_code="3A",
        category=WorkerCategory.IMPIEGATO,
        employer=EmployerProfile(headcount=Headcount(50), second_level_premium=premium),
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        higher_duties=(HigherDuties("2", date(2026, 3, 1), None, False),),
    )
    assert sum(
        i.amount for i in result.pay_items if "HIGHER_DUTIES" in i.item_id
    ) == Decimal("245.64")
