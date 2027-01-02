"""Distinguish a missing territorial fact from an absent or unpriced table."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.province.validators import (
    caller_stated_issue,
    condition_issue,
    province_issues,
    provincial_issue,
    territorial_issue,
)
from italian_payroll_engine.inputs import ContributableHours, WorkerCategory
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.territorial.models import TerritorialTable

_ANCE = "edilizia-ance"
_ANCE_OFFICE = "edilizia-ance-impiegati"
_BAKERY = "panificazione-artigianato-confartigianato"
_COMMERCIO = "commercio-confcommercio"


def _context(
    slug: str,
    level: str,
    province: str | None = None,
    *,
    employer: EmployerProfile | None = None,
    repo: KnowledgeRepository | None = None,
) -> RunContext:
    """Use March terms for the stated province, without processing the run.

    Returns:
        The resolved run context supplying the validator's territorial facts.
    """
    request = PeriodCalculationRequest(
        ccnl_id=slug,
        level_code=level,
        category=WorkerCategory.IMPIEGATO
        if slug in {_COMMERCIO, _ANCE_OFFICE}
        else WorkerCategory.OPERAIO,
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        work_province=province,
        ordinary_hours_worked=ContributableHours(Decimal(100))
        if slug == _ANCE
        else None,
        employer=employer or EmployerProfile(headcount=Headcount(20)),
    )
    return build_context(request, repo or bundled_repository(), bundled_policies())


class _AmendedAgreementRepository(BundledKnowledgeRepository):
    """Use a valid variant of one agreement with the bundled tables."""

    def __init__(self, ccnl: CCNL) -> None:
        super().__init__()
        self._ccnl = ccnl

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Load the agreement, using the amendment for its slug.

        Returns:
            The amended or bundled agreement for the requested slug.
        """
        if ccnl_id == self._ccnl.meta.ccnl_id:
            return self._ccnl
        return super().load_ccnl(ccnl_id)

    def load_territorial_tables(self, family: str) -> tuple[TerritorialTable, ...]:
        """Look up tables by a family slug, not an absent family.

        Returns:
            The bundled tables for the family.

        Raises:
            ValueError: If the lookup is attempted without a family slug.
        """
        if not family:
            msg = "A territorial table lookup requires a family slug"
            raise ValueError(msg)
        return super().load_territorial_tables(family)


@pytest.mark.parametrize(
    ("province", "code", "cause", "fact", "words"),
    [
        (
            None,
            "work_province_unknown",
            IssueCause.FACT,
            "work_province",
            "edilizia-industria tables by the province of work, which is not stated",
        ),
        (
            "IT-RG",
            "territorial_table_missing",
            IssueCause.RULE,
            None,
            "no edilizia-industria table for IT-RG",
        ),
        (
            "IT-BA",
            "territorial_value_missing",
            IssueCause.RULE,
            None,
            "IT-BA has no value of mensa, trasporto for this worker on 2026-03-01",
        ),
    ],
)
def test_required_territorial_data_blocks_if_unknown_or_unpriced(
    province: str | None,
    code: str,
    cause: IssueCause,
    fact: str | None,
    words: str,
) -> None:
    """A nationwide family needs the province, its table and values in force."""
    issue = territorial_issue(_context(_ANCE, "1", province))
    assert issue is not None
    assert (issue.code, issue.cause, issue.fact) == (code, cause, fact)
    assert issue.blocks
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.capability == "territorial_supplement"
    assert words in issue.message


def test_listed_provinces_only_require_a_notice_when_the_location_is_unknown() -> None:
    """The Veneto bakery tables add ERR and ERT only in the seven listed provinces."""
    issue = territorial_issue(_context(_BAKERY, "A2"))
    assert issue is not None
    assert issue.code == "work_province_unknown"
    assert issue.fact == "work_province"
    assert issue.capability == "territorial_supplement"
    assert issue.blocks is False
    assert not issue.blocks
    assert issue.status is CalculationStatus.PROVISIONAL
    assert "panificazione-artigianato tables (err_veneto, ert_veneto)" in issue.message
    assert "IT-BL, IT-PD, IT-RO, IT-TV, IT-VE, IT-VI, IT-VR" in issue.message
    assert issue.message.endswith("state PeriodFacts.work_province")
    assert territorial_issue(_context(_BAKERY, "A2", "IT-GE")) is None
    assert territorial_issue(_context(_BAKERY, "A2", "IT-VE")) is None


def test_rome_its_is_a_notice_until_the_employer_supplies_it() -> None:
    """Without a signed Rome ITS amount, only the employer can supply it."""
    issue = caller_stated_issue(_context(_ANCE, "2", "IT-RM"))
    assert issue is not None
    assert issue.code == "territorial_value_caller_stated"
    assert issue.capability == "territorial_supplement"
    assert issue.cause is IssueCause.RULE
    assert issue.blocks is False
    assert not issue.blocks
    assert issue.status is CalculationStatus.PROVISIONAL
    assert "no signed document of IT-RM read gives the amount of its" in issue.message
    assert "EmployerProfile.second_level_elements" in issue.message
    its = SecondLevelElement(
        "its", Decimal(100), SecondLevelAgreement.TERRITORIAL, date(2026, 1, 1)
    )
    employer = EmployerProfile(headcount=Headcount(20), second_level_elements=(its,))
    assert caller_stated_issue(_context(_ANCE, "2", "IT-RM", employer=employer)) is None


@pytest.mark.parametrize("share", [None, Decimal(0), Decimal("0.30"), Decimal(1)])
def test_evr_paid_in_full_on_an_unstated_condition_gets_a_notice(
    share: Decimal | None,
) -> None:
    """ANCE art. 38: the notice is about an unstated share, not the share's size."""
    employer = EmployerProfile(
        headcount=Headcount(20),
        territorial_shares={"mensa": Decimal(1), "trasporto": Decimal(1)}
        | ({} if share is None else {"evr": share}),
    )
    issue = condition_issue(_context(_ANCE, "2", "IT-MI", employer=employer))
    if share is not None:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "territorial_condition_unstated"
    assert issue.fact == "territorial_shares"
    assert issue.capability == "territorial_supplement"
    assert issue.blocks is False
    assert not issue.blocks
    assert issue.status is CalculationStatus.PROVISIONAL
    assert "evr of IT-MI are paid in full" in issue.message
    assert "company indicators" in issue.message
    assert "EmployerProfile.territorial_shares" in issue.message


@pytest.mark.parametrize(
    ("slug", "province", "shares"),
    [
        pytest.param(
            _ANCE_OFFICE,
            "IT-CS",
            {"evr": Decimal(1)},
            id="cosenza-meal-only-for-operai",
        ),
        pytest.param(
            _ANCE,
            "IT-VI",
            {"mensa": Decimal(1)},
            id="vicenza-evr-not-in-force-in-march",
        ),
    ],
)
def test_unpaid_provincial_allowances_need_no_condition_notice(
    slug: str, province: str, shares: dict[str, Decimal]
) -> None:
    """An unstated share matters only for a covered worker and a current value."""
    employer = EmployerProfile(headcount=Headcount(20), territorial_shares=shares)
    assert condition_issue(_context(slug, "2", province, employer=employer)) is None


def test_fund_rate_does_not_get_an_allowance_condition_notice() -> None:
    """Even a named condition on a fund cannot create an allowance share notice."""
    ccnl = bundled_repository().load_ccnl(_ANCE)
    condition = ccnl.parameters.territorial_conditions[0].model_copy(
        update={"code": "cassa_edile_contributi"}
    )
    parameters = ccnl.parameters.model_copy(
        update={"territorial_conditions": (condition,)}
    )
    repo = _AmendedAgreementRepository(
        ccnl.model_copy(update={"parameters": parameters})
    )
    assert condition_issue(_context(_ANCE, "2", "IT-MI", repo=repo)) is None


@pytest.mark.parametrize("validator", [caller_stated_issue, condition_issue])
def test_provincial_notices_require_a_territorial_family(
    validator: Callable[[RunContext], CalculationIssue | None],
) -> None:
    """A work province alone cannot select tables for an agreement without a family."""
    ccnl = bundled_repository().load_ccnl(_ANCE)
    meta = ccnl.meta.model_copy(update={"territorial_family": None})
    repo = _AmendedAgreementRepository(ccnl.model_copy(update={"meta": meta}))
    assert validator(_context(_ANCE, "2", "IT-MI", repo=repo)) is None


def test_no_province_returns_the_blocker_and_no_provincial_notices() -> None:
    """Without a site location, no local amount is priced or conditional here."""
    gap, stated, condition, meal = province_issues(_context(_ANCE, "2"))
    assert gap is not None
    assert gap.code == "work_province_unknown"
    assert gap.blocks
    assert (stated, condition, meal) == (None, None, None)


@pytest.mark.parametrize("in_force", [None, False, True])
def test_national_third_element_requires_the_provincial_replacement_fact(
    in_force: bool | None,
) -> None:
    """Commercio art. 215 only pays the national element when none replaces it."""
    employer = EmployerProfile(headcount=Headcount(20), provincial_pay_element=in_force)
    issue = provincial_issue(_context(_COMMERCIO, "4", employer=employer))
    if in_force is not None:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "provincial_pay_element_unknown"
    assert issue.fact == "provincial_pay_element"
    assert issue.capability == "base_salary"
    assert issue.blocks
    assert issue.status is CalculationStatus.INCOMPLETE
    assert (
        "TERZO_ELEMENTO_NAZIONALE only where no provincial element replaces it"
        in issue.message
    )
    assert issue.message.endswith("state EmployerProfile.provincial_pay_element")
