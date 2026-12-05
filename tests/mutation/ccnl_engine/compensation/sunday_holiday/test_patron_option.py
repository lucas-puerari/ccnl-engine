"""Logistica Confetra art. 60 c. 7: the patron saint holiday, or permits."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.agreement.facade import TaxSector
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.sunday_holiday.coincidence import patron_holiday
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employer.option.models import PATRON_PERMITS
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.period.inputs import EmploymentPeriod
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.period.repositories import BundledKnowledgeRepository
from ccnl_engine.period.services import bundled_policies, calculate_period
from tests.mutation.ccnl_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.period.results import PeriodResult

_SLUG = "logistica-trasporto-confetra-viaggiante"
_DECLARED = load_ccnl(_SLUG).parameters.employer_options


class _NoDefault(BundledKnowledgeRepository):
    """The bundle with the patron option of Logistica left without a default."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        params = ccnl.parameters
        option = params.employer_options[PATRON_PERMITS]
        open_option = option.model_copy(update={"default": None})
        options = {PATRON_PERMITS: open_option}
        update = {"employer_options": options}
        return ccnl.model_copy(update={"parameters": params.model_copy(update=update)})


def _run(
    options: dict[str, str],
    *,
    month: int = 9,
    patron: str | None = "09-19",
    repo: BundledKnowledgeRepository | None = None,
    hired: date | None = None,
) -> PeriodResult:
    request = _req(month, slug=_SLUG, level="C3", category=WorkerCategory.OPERAIO)
    employer = EmployerProfile(
        headcount=Headcount(50),
        patron_saint_day=patron,
        inps_sector=TaxSector.INDUSTRIA,
        options=options,
    )
    request = replace(request, employer=employer)
    if hired is not None:
        request = replace(request, employment_period=EmploymentPeriod(hired))
    return calculate_period(
        request, repo=repo or BundledKnowledgeRepository(), resolver=bundled_policies()
    )


def _quota(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if "sunday_holiday" in i.item_id),
        Decimal(0),
    )


def _option_issues(result: PeriodResult) -> list[str]:
    return [i.code for i in result.issues if i.fact == "options"]


@pytest.mark.parametrize(
    ("options", "paid"),
    [
        ({}, Decimal("91.89")),
        ({PATRON_PERMITS: "holiday"}, Decimal("91.89")),
        ({PATRON_PERMITS: "permits"}, Decimal(0)),
    ],
    ids=["default", "holiday", "permits"],
)
def test_the_patron_on_a_saturday_is_paid_unless_replaced(
    options: dict[str, str], paid: Decimal
) -> None:
    """19 September 2026 is a Saturday: 1/22 of the C3 pay, unless permits."""
    result = _run(options)
    assert _quota(result) == paid
    assert _option_issues(result) == []


def test_an_option_the_ccnl_does_not_offer_raises() -> None:
    """The non-travelling staff has no art. 60 c. 7 faculty."""
    request = _req(9, slug="logistica-trasporto-confetra", level="3")
    employer = EmployerProfile(
        headcount=Headcount(50), options={PATRON_PERMITS: "permits"}
    )
    with pytest.raises(InvalidInputError, match="is not an option of"):
        calculate_period(
            replace(request, employer=employer),
            repo=BundledKnowledgeRepository(),
            resolver=bundled_policies(),
        )


def test_an_option_without_a_default_names_the_missing_choice() -> None:
    """The quota is left out with an incomplete options issue."""
    result = _run({}, repo=_NoDefault())
    assert _quota(result) == Decimal(0)
    assert _option_issues(result) == ["option_patron_permits_unknown"]
    (issue,) = (i for i in result.issues if i.fact == "options")
    assert issue.capability == "sunday_holiday"
    assert "the coincidence quota of the patron saint holiday is left out" in (
        issue.message
    )


@pytest.mark.parametrize(
    ("options", "month", "patron", "hired"),
    [
        ({PATRON_PERMITS: "holiday"}, 9, "09-19", None),
        ({}, 8, "09-19", None),
        ({}, 9, "09-18", None),
        ({}, 9, None, None),
        ({}, 9, "09-19", date(2026, 9, 20)),
    ],
    ids=["stated", "other-month", "weekday", "no-patron", "hired-after"],
)
def test_no_issue_when_the_option_is_not_read(
    options: dict[str, str], month: int, patron: str | None, hired: date | None
) -> None:
    """A stated choice, or no patron quota in the month, names nothing."""
    result = _run(options, month=month, patron=patron, repo=_NoDefault(), hired=hired)
    assert _option_issues(result) == []


def test_the_patron_holiday_of_the_employer() -> None:
    """The stated day, unless the option replaces it or leaves it open."""
    open_option = _NoDefault().load_ccnl(_SLUG).parameters.employer_options

    def employer(options: dict[str, str]) -> EmployerProfile:
        return EmployerProfile(
            headcount=Headcount(5), patron_saint_day="06-29", options=options
        )

    assert patron_holiday(_DECLARED, employer({})) == "06-29"
    assert patron_holiday(_DECLARED, employer({PATRON_PERMITS: "permits"})) is None
    assert patron_holiday({}, employer({})) == "06-29"
    assert patron_holiday(open_option, employer({})) is None
    assert patron_holiday(open_option, employer({PATRON_PERMITS: "holiday"})) == (
        "06-29"
    )
