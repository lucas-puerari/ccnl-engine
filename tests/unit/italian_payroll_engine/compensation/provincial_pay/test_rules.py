"""The wage of the contratto provinciale the run asks for, and when again."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.provincial_pay.models import ProvincialPay
from italian_payroll_engine.compensation.provincial_pay.rules import (
    provincial_wage_issue,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    AGRI,
    provincial,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")
_JANUARY, _JUNE = date(2026, 1, 1), date(2026, 6, 1)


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
    assert provincial_wage_issue(_run(agricultural=False)) is None


def _run(
    month: int = 6,
    *,
    agricultural: bool = True,
    equal_to_minimo: bool = False,
    elements: tuple[SecondLevelElement, ...] = (),
) -> RunContext:
    """Use an Area 2 agricultural worker (or a shop worker on a national table).

    Returns:
        The run context with the supplied provincial-wage facts.
    """
    request = PeriodCalculationRequest(
        ccnl_id=AGRI if agricultural else "commercio-confcommercio",
        level_code="Area2" if agricultural else "4",
        category=WorkerCategory.OPERAIO if agricultural else WorkerCategory.IMPIEGATO,
        period_id=PeriodId(2026, month),
        payment_date=date(2026, month, 27),
        employer=EmployerProfile(
            headcount=Headcount(10),
            subsector="agricoli" if agricultural else None,
            provincial_pay_element=False if equal_to_minimo else None,
            second_level_elements=elements,
        ),
    )
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize("other", [None, "company", "different_level", "future"])
def test_only_an_applicable_territorial_excess_above_the_floor_answers(
    other: str | None,
) -> None:
    """Art. 50 requires a territorial excess for this level and this month."""
    elements = (
        ()
        if other is None
        else (
            SecondLevelElement(
                "cpl",
                Decimal(100),
                SecondLevelAgreement.COMPANY
                if other == "company"
                else SecondLevelAgreement.TERRITORIAL,
                date(2026, 7, 1) if other == "future" else _JUNE,
                levels=("Area1",) if other == "different_level" else ("Area2",),
            ),
        )
    )
    issue = provincial_wage_issue(_run(elements=elements))
    assert issue is not None
    assert issue.code == "provincial_wage_unstated"
    assert issue.capability == "base_salary"
    assert issue.fact == "provincial_pay_element"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert "the amounts shown are the minimo of the level" in issue.message
    assert "without the terzo elemento, less the minimo" in issue.message
    assert "territorial SecondLevelElement" in issue.message


def test_a_wage_equal_to_the_floor_needs_no_excess() -> None:
    """The employer may explicitly say that no provincial wage exceeds the minimo."""
    assert provincial_wage_issue(_run(equal_to_minimo=True)) is None


@pytest.mark.parametrize(
    ("since", "stale"),
    [
        (date(2026, 5, 31), True),
        (_JUNE, False),
        (date(2026, 6, 2), False),
    ],
)
def test_restatement_after_the_june_raise(since: date, stale: bool) -> None:
    """The June 1 increase invalidates older excesses; June 1 itself is current."""
    issue = provincial_wage_issue(_run(7, elements=(provincial("100", since),)))
    if not stale:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "provincial_wage_outdated"
    assert issue.fact == "provincial_pay_element"
    assert issue.blocks
    assert (
        "moved on 2026-06-01 and contratto_provinciale is in force from before"
        in issue.message
    )
    assert "its amount is the excess over another minimo" in issue.message


def _element(code: str, since: date) -> SecondLevelElement:
    return SecondLevelElement(
        code,
        Decimal(100),
        SecondLevelAgreement.TERRITORIAL,
        since,
        levels=("Area2",),
    )


def test_an_element_of_the_level_in_force_answers() -> None:
    """Stated for Area2 from the June raise: nothing is asked in July."""
    assert provincial_wage_issue(_run(7, elements=(_element("cpl", _JUNE),))) is None


def test_the_outdated_request_names_every_element() -> None:
    """Both were stated before the raise of 1 June."""
    elements = (_element("cpl", _JANUARY), _element("edr", _JANUARY))

    issue = provincial_wage_issue(_run(7, elements=elements))

    assert issue is not None
    assert "moved on 2026-06-01 and cpl, edr is in force" in issue.message


def test_the_unstated_request_says_where_the_pay_comes_from() -> None:
    """The CCNL sets the floor, the contratto provinciale the pay."""
    issue = provincial_wage_issue(_run())

    assert issue is not None
    assert issue.message.startswith(
        "the CCNL leaves the pay to the contratto provinciale and sets only its floor: "
    )
