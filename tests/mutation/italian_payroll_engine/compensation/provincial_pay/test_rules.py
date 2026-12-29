"""The wage of the contratto provinciale the run asks for, and when again."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.provincial_pay.models import ProvincialPay
from italian_payroll_engine.compensation.provincial_pay.rules import OUTDATED, UNSTATED
from italian_payroll_engine.inputs import SecondLevelAgreement, SecondLevelElement
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    AGRI,
    agri_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

_CODES = {UNSTATED, OUTDATED}
_JANUARY, _JUNE = date(2026, 1, 1), date(2026, 6, 1)
_COMPANY = SecondLevelAgreement.COMPANY
_TERRITORIAL = SecondLevelAgreement.TERRITORIAL


def _issues(result: PeriodResult) -> list[CalculationIssue]:
    return [i for i in result.issues if i.code in _CODES]


def _element(
    since: date = _JANUARY,
    agreement: SecondLevelAgreement = _TERRITORIAL,
    levels: tuple[str, ...] = (),
    code: str = "cpl",
) -> SecondLevelElement:
    return SecondLevelElement(
        code=code,
        monthly=Decimal(100),
        agreement=agreement,
        valid_from=since,
        levels=levels,
    )


def _asked(
    month: int, *elements: SecondLevelElement, stated: bool | None = None
) -> list[str]:
    facts = {"provincial_pay_element": stated, "second_level_elements": elements}
    return [i.code for i in _issues(agri_run(month=month, firm=facts))]


def test_the_minimo_alone_is_not_the_pay() -> None:
    """Nothing stated: the amounts are the floor, incomplete, and say what to state."""
    (issue,) = _issues(agri_run(firm={"provincial_pay_element": None}))

    assert (issue.code, issue.capability) == ("provincial_wage_unstated", "base_salary")
    assert issue.status.value == "incomplete"
    assert issue.fact == "provincial_pay_element"
    assert issue.message == (
        "the CCNL leaves the pay to the contratto provinciale and sets only its "
        "floor: the amounts shown are the minimo of the level; state the provincial "
        "wage: the wage a month (the wage a day times 26, the wage an hour times the "
        "hourly divisor), without the terzo elemento, less the minimo of the level, "
        "as a territorial SecondLevelElement of "
        "EmployerProfile.second_level_elements, or provincial_pay_element False "
        "when it is the minimo"
    )


@pytest.mark.parametrize(
    ("elements", "stated", "codes"),
    [
        ((), None, [UNSTATED]),
        ((), True, [UNSTATED]),
        ((), False, []),
        ((_element(),), None, []),
        ((_element(agreement=_COMPANY),), None, [UNSTATED]),
        ((_element(levels=("Area1",)),), None, [UNSTATED]),
        ((_element(levels=("Area2",)),), None, []),
        ((_element(date(2026, 4, 1)),), None, [UNSTATED]),
    ],
    ids=[
        "nothing",
        "above-but-not-how-much",
        "the-minimo",
        "stated",
        "of-the-firm",
        "of-another-level",
        "of-the-level",
        "from-april",
    ],
)
def test_what_answers_in_march(
    elements: tuple[SecondLevelElement, ...], codes: list[str], *, stated: bool | None
) -> None:
    """A territorial element of the level in force, or no wage above the minimo."""
    assert _asked(3, *elements, stated=stated) == codes


@pytest.mark.parametrize(
    ("month", "since", "codes"),
    [
        (5, date(2025, 1, 1), []),
        (5, date(2024, 12, 31), [OUTDATED]),
        (6, date(2026, 5, 31), [OUTDATED]),
        (6, _JUNE, []),
        (12, _JUNE, []),
    ],
    ids=["from-2025", "from-2024", "before-june", "june", "december"],
)
def test_an_excess_stated_before_a_rise(
    month: int, since: date, codes: list[str]
) -> None:
    """Art. 50: the wages rise on 1 June 2026 and the minimo with them."""
    assert _asked(month, _element(since)) == codes


def test_the_last_of_two_elements_answers() -> None:
    """One restated in June is enough, the older one a frozen part of the wage."""
    assert _asked(6, _element(code="frozen"), _element(_JUNE)) == []


def test_the_message_of_an_excess_of_before() -> None:
    """It names the element and the day the wages moved."""
    (issue,) = _issues(agri_run(month=6, element=_element()))

    assert issue.message == (
        "the provincial wages or the minimo under them moved on 2026-06-01 and cpl "
        "is in force from before: its amount is the excess over another minimo; "
        "state from that day the wage a month (the wage a day times 26, the wage an "
        "hour times the hourly divisor), without the terzo elemento, less the minimo "
        "of the level, as a territorial SecondLevelElement of "
        "EmployerProfile.second_level_elements"
    )


def _clause(*days: date) -> ProvincialPay:
    clause = load_ccnl(AGRI).parameters.provincial_pay
    assert clause is not None
    return ProvincialPay(restated_from=days, provenance=clause.provenance)


def test_the_days_of_the_clause() -> None:
    """The minimi of 2025, the 3.4% of June 2026 and the 1.7% of January 2027."""
    clause = load_ccnl(AGRI).parameters.provincial_pay
    assert clause is not None
    assert clause.restated_from == (date(2025, 1, 1), _JUNE, date(2027, 1, 1))


@pytest.mark.parametrize(
    ("day", "last"),
    [
        (date(2026, 5, 31), date(2025, 1, 1)),
        (_JUNE, _JUNE),
        (date(2026, 6, 2), _JUNE),
        (date(2024, 12, 31), date.min),
    ],
)
def test_the_last_day_a_wage_moved(day: date, last: date) -> None:
    """The day itself counts; before them all, the first day of the calendar."""
    assert _clause(date(2025, 1, 1), _JUNE).restated_on(day) == last


@pytest.mark.parametrize("days", [(_JUNE, _JANUARY), (_JUNE, _JUNE)])
def test_the_days_are_in_order(days: tuple[date, ...]) -> None:
    """A day before another or twice the same is refused."""
    with pytest.raises(ValidationError, match="distinct days in order"):
        _clause(*days)


def test_the_bundled_ccnls_of_a_national_pay_do_not_ask() -> None:
    """Commercio sets its pay itself."""
    assert load_ccnl("commercio-confcommercio").parameters.provincial_pay is None
