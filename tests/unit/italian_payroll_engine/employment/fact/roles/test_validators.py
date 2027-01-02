"""Role questions should be raised only when a specific pay rule needs them."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.compensation.presence.models import DailyPresenceAllowance
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.roles.validators import (
    fixed_term_appointment_issue,
    piecework_issues,
    pieceworker_issue,
    roles_issue,
    uncommon_role_issue,
)
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent, PieceworkEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.models import SeniorityIncrements

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.ports import KnowledgeRepository

_METAL = "metalmeccanico-federmeccanica"
_DAY = date(2026, 12, 9)
_D = Decimal
_DECEMBER = date(2026, 12, 1)
_METAL_TABLE_START = date(2021, 6, 1)


class _SingleAgreementRepository(BundledKnowledgeRepository):
    """Use a controlled agreement table with the ordinary statutory rules."""

    def __init__(self, ccnl: CCNL) -> None:
        self.ccnl = ccnl

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Load the agreement for the requested identifier.

        Returns:
            The agreement prepared for this request.
        """
        assert ccnl_id == self.ccnl.meta.ccnl_id
        return self.ccnl


def _series(value: int, starts: date = _METAL_TABLE_START) -> TimeSeries:
    current = ValidityPeriod(valid_from=starts, valid_until=None, value=_D(value))
    if starts == _METAL_TABLE_START:
        return TimeSeries(periods=(current,))
    not_in_force = ValidityPeriod(
        valid_from=_METAL_TABLE_START,
        valid_until=starts,
        gap_kind=SalaryGapKind.NOT_APPLICABLE,
    )
    return TimeSeries(periods=(not_in_force, current))


def _metal_agreement(
    *,
    daily: tuple[DailyPresenceAllowance, ...] = (),
    fixed: tuple[Allowance, ...] = (),
    increment: int | None = None,
) -> CCNL:
    """Set controlled role rules on C3, retaining the agreement's pay ladder.

    Returns:
        A validated agreement for the test request.
    """
    ccnl = load_ccnl(_METAL)
    level = ccnl.level_by_code("C3")
    seniority = ccnl.parameters.seniority_increments
    if increment is not None:
        seniority = SeniorityIncrements(
            cadence_months=12,
            maximum_count=1,
            amount_by_level={"C3": _series(increment)},
            amount_by_level_by_role={"specialist": {"C3": _series(increment + 1)}},
            provenance=seniority.provenance,
        )
    revised = level.model_copy(
        update={
            "fixed_allowances": tuple(
                a.model_copy(update={"provenance": level.provenance}) for a in fixed
            )
        }
    )
    parameters = ccnl.parameters.model_copy(
        update={"daily_presence_allowances": daily, "seniority_increments": seniority}
    )
    return CCNL.model_validate(
        ccnl.model_copy(
            update={
                "parameters": parameters,
                "levels": tuple(revised if lv is level else lv for lv in ccnl.levels),
            }
        )
    )


def _context(
    *,
    slug: str = _METAL,
    level: str = "C3",
    month: int = 12,
    started: date | None = None,
    fixed_term: bool = False,
    roles: frozenset[str] | None = None,
    events: tuple[OvertimeEvent | NightShiftEvent | PieceworkEvent, ...] = (),
    repository: KnowledgeRepository | None = None,
    seniority: SeniorityFact | None = None,
    paid_hours: ContributableHours | None = None,
) -> RunContext:
    """Set facts for a real employment without calculating its payslip.

    Returns:
        The resolved run context for role validation.
    """
    return build_context(
        PeriodCalculationRequest(
            ccnl_id=slug,
            level_code=level,
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            category=WorkerCategory.IMPIEGATO,
            employer=EmployerProfile(headcount=Headcount(10)),
            contract_type=FixedTerm() if fixed_term else Permanent(),
            employment_period=None if started is None else EmploymentPeriod(started),
            roles=roles,
            events=events,
            seniority=seniority,
            contributable_hours=paid_hours,
        ),
        bundled_repository() if repository is None else repository,
        bundled_policies(),
    )


@pytest.mark.parametrize(
    ("month", "started", "asked"),
    [
        (11, date(2008, 12, 31), False),
        (12, date(2008, 12, 30), True),
        (12, date(2008, 12, 31), True),
        (12, date(2009, 1, 1), False),
    ],
)
def test_yearly_element_needs_prior_operaio_role_only_for_eligible_december_hires(
    month: int,
    started: date,
    asked: bool,
) -> None:
    """December element: an impiegato in service at the end of 2008 may qualify."""
    issue = roles_issue(_context(month=month, started=started))
    code = "ELEMENTO_ANNUO_MENSILIZZAZIONE"
    if asked:
        assert issue is not None
        assert issue.code == "roles_unknown"
        assert issue.capability == "base_salary"
        assert issue.status is CalculationStatus.INCOMPLETE
        assert issue.fact == "roles"
        assert issue.blocks
        assert code in issue.message
    elif issue is not None:
        assert code not in issue.message


@pytest.mark.parametrize(
    ("fixed_term", "roles", "issue_code"),
    [
        (False, frozenset(), None),
        (True, frozenset(), "fixed_term_appointment_allowance"),
        (
            True,
            frozenset({"didactic_term_appointment"}),
            "fixed_term_allowance_start_unknown",
        ),
        (True, frozenset({"academic_year_vacant_appointment"}), None),
    ],
)
def test_afam_cia_needs_the_appointment_and_the_start_for_a_limited_term(
    fixed_term: bool,
    roles: frozenset[str],
    issue_code: str | None,
) -> None:
    """AFAM art. 69(3): the CIA distinguishes ten-month didactic appointments."""
    ctx = _context(
        slug="afam-aran", level="ASSISTENTE", fixed_term=fixed_term, roles=roles
    )
    issue = fixed_term_appointment_issue(ctx)
    if issue_code is None:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == issue_code
    assert issue.capability == "base_salary"
    assert issue.blocks
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.source is not None
    assert issue.source.source_document.document_id == "ccnl-afam-2002-2005"
    assert issue.source.section == "Art. 69(3), (5)-(6)"
    if not roles:
        assert issue.fact == "roles"
        assert "CIA on a fixed term" in issue.message
        assert (
            "academic_year_vacant_appointment, didactic_term_appointment"
            in issue.message
        )
    else:
        assert issue.fact is None
        assert "state EmploymentPeriod.started_on" in issue.message


@pytest.mark.parametrize(
    ("premium", "supplied", "with_piecework", "roles", "notice"),
    [
        ("overtime", False, True, None, True),
        ("overtime", True, True, None, False),
        ("night", False, True, None, True),
        ("night", True, True, None, False),
        ("night", False, False, None, False),
        ("night", False, True, frozenset(), False),
    ],
)
def test_piecework_need_not_distinguish_habitual_workers_for_prepriced_premiums(
    premium: str,
    supplied: bool,
    with_piecework: bool,
    roles: frozenset[str] | None,
    notice: bool,
) -> None:
    """Federmeccanica cottimo: ask only when the premium uses the contractual base."""
    event = (
        OvertimeEvent(_DAY, _D(2), hourly_rate=_D(15) if supplied else None)
        if premium == "overtime"
        else NightShiftEvent(
            _DAY, hours=_D(2), supplement_amount=_D(7) if supplied else None
        )
    )
    events = (
        (event, PieceworkEvent(_DAY, _D(6), _D(100))) if with_piecework else (event,)
    )
    issue, minimum = piecework_issues(_context(events=events, roles=roles))
    assert minimum is None  # The worker states no monthly profit to compare here.
    if not notice:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "pieceworker_role_unstated"
    assert issue.capability == "piecework"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert not issue.blocks
    assert issue.blocks is False
    assert "the hour raised by the minimum profit" in issue.message
    assert "state 'cottimista' in Employment.roles" in issue.message


@pytest.mark.parametrize("holds_appointment", [False, True])
def test_school_cia_requires_an_annual_or_through_june_appointment(
    *, holds_appointment: bool
) -> None:
    """School CCNL art. 82(5): only the specified fixed-term appointment qualifies."""
    roles = (
        frozenset({"school_annual_or_june_appointment"})
        if holds_appointment
        else frozenset()
    )
    ctx = _context(
        slug="istruzione-ricerca-aran",
        level="ASSISTENTE",
        fixed_term=True,
        roles=roles,
    )
    issue = fixed_term_appointment_issue(ctx)
    if holds_appointment:
        assert issue is None
    else:
        assert issue is not None
        assert issue.code == "fixed_term_appointment_allowance"
        assert issue.source is not None
        assert issue.source.source_document.document_id == "ccnl-ir-2025-2027"
        assert "state the role (school_annual_or_june_appointment)" in issue.message


def test_pieceworker_notice_needs_an_agreement_work_rule() -> None:
    """Piecework and unpriced overtime alone do not imply a minimum profit rule."""
    ccnl = load_ccnl(_METAL).model_copy(update={"work_rules": None})
    events = (OvertimeEvent(_DAY, _D(2)), PieceworkEvent(_DAY, _D(6), _D(100)))

    assert (
        pieceworker_issue(
            _context(events=events, repository=_SingleAgreementRepository(ccnl))
        )
        is None
    )


@pytest.mark.parametrize(
    ("role", "excluded_role", "uncommon", "starts", "blocks", "notices"),
    [
        ("cashier", None, False, _DECEMBER, True, False),
        (None, "cashier", False, _DECEMBER, True, False),
        (None, None, False, _DECEMBER, False, False),
        ("cashier", None, True, _DECEMBER, False, True),
        ("cashier", None, True, date(2027, 1, 1), False, False),
    ],
)
def test_only_current_role_gated_daily_allowances_ask_about_roles(
    role: str | None,
    excluded_role: str | None,
    *,
    uncommon: bool,
    starts: date,
    blocks: bool,
    notices: bool,
) -> None:
    """Current rates can require or exclude a role; uncommon ones only give notice."""
    daily = DailyPresenceAllowance(
        code="DAILY",
        description="Daily allowance",
        rate=_series(3, starts),
        role=role,
        excluded_role=excluded_role,
        uncommon_role=uncommon,
    )
    agreement = _metal_agreement(daily=(daily,))
    ctx = _context(repository=_SingleAgreementRepository(agreement))

    issue = roles_issue(ctx)
    if blocks:
        assert issue is not None
        assert issue.blocks is True
        assert "DAILY" in issue.message
    else:
        assert issue is None
    notice = uncommon_role_issue(ctx)
    if notices:
        assert notice is not None
        assert "cashier (DAILY, 3 a day)" in notice.message
    else:
        assert notice is None


@pytest.mark.parametrize(("months", "asks"), [(11, False), (12, True)])
def test_first_payable_role_specific_seniority_increment_needs_roles(
    months: int, *, asks: bool
) -> None:
    """A 1-euro increment after twelve months already needs role classification."""
    agreement = _metal_agreement(increment=1)
    ctx = _context(
        repository=_SingleAgreementRepository(agreement),
        seniority=SeniorityFact(months, _DECEMBER, SenioritySource.EMPLOYER_RECORDS),
    )

    issue = roles_issue(ctx)
    if asks:
        assert issue is not None
        assert issue.blocks is True
        assert "specialist" in issue.message
    else:
        assert issue is None


def test_uncommon_monthly_percentage_uses_only_current_unconditional_pay() -> None:
    """The 10% notice counts base, hourly equivalent and seniority, not gated pay."""
    hourly = Allowance(
        code="HOURLY",
        description="Hourly element",
        monthly=_series(0),
        hourly=_series(2),
    )
    gated = Allowance(
        code="GATED",
        description="Another role's pay",
        monthly=_series(50),
        role="specialist",
    )
    future = Allowance(
        code="FUTURE",
        description="Next year's pay",
        monthly=_series(100, date(2027, 1, 1)),
    )
    cash = Allowance(
        code="CASH",
        description="Cash handling supplement",
        monthly=_series(0),
        role="cashier",
        uncommon_role=True,
        percentage_rate=_D("0.10"),
        percentage_base_allowances=("HOURLY", "GATED", "FUTURE"),
        percentage_include_seniority=True,
    )
    agreement = _metal_agreement(fixed=(hourly, gated, future, cash), increment=20)
    ctx = _context(
        repository=_SingleAgreementRepository(agreement),
        seniority=SeniorityFact(12, _DECEMBER, SenioritySource.EMPLOYER_RECORDS),
        paid_hours=ContributableHours(_D(80)),
    )

    # C3 June 2026 minimum and art. 5 divisor: 10% of (2211.43 + 2 * 173 + 20)
    # is 257.743 euros, rounded to 257.74. Use the divisor, not the 80 paid hours.
    issue = uncommon_role_issue(ctx)
    assert issue is not None
    assert issue.code == "uncommon_role_unstated"
    assert issue.capability == "base_salary"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "roles"
    assert issue.cause is IssueCause.FACT
    assert issue.blocks is False
    assert "cashier (CASH, 257.74 a month)" in issue.message


def _body(role: str, value: int, starts: date = _METAL_TABLE_START) -> Allowance:
    return Allowance(
        code=role.upper(),
        description="Allowance of the body of the worker",
        monthly=_series(value, starts),
        role=role,
        uncommon_role=True,
        role_group="body",
    )


def _notice_of(
    roles: frozenset[str] | None, *fixed: Allowance, daily: bool = False
) -> str | None:
    """Ask for the notice of a worker with these roles.

    Returns:
        Its text, or ``None`` without one.
    """
    presence = DailyPresenceAllowance(
        code="DAILY",
        description="Daily allowance",
        rate=_series(3),
        role="cashier",
        uncommon_role=True,
    )
    agreement = _metal_agreement(fixed=fixed, daily=(presence,) if daily else ())
    ctx = _context(repository=_SingleAgreementRepository(agreement), roles=roles)
    issue = uncommon_role_issue(ctx)
    return None if issue is None else issue.message


_LANGUAGE = Allowance(
    code="LANGUAGE",
    description="Allowance of another kind",
    monthly=_series(5),
    role="language",
    uncommon_role=True,
)


@pytest.mark.parametrize("roles", [frozenset(), frozenset({"language"})])
def test_a_role_outside_the_group_keeps_its_notice(roles: frozenset[str]) -> None:
    """Only a role of the body answers for the allowance of the body."""
    message = _notice_of(roles, _LANGUAGE, _body("north", 10), _body("south", 20))
    assert message == (
        "an allowance is due to a worker with the role north (NORTH, 10 a month), "
        "south (SOUTH, 20 a month), at full time, and none of them is stated: it "
        "is not paid; state one of them in Employment.roles"
    )


def test_unstated_roles_give_one_notice_for_both_kinds() -> None:
    """Without the roles the notice names the group and the other allowances."""
    message = _notice_of(None, _LANGUAGE, _body("north", 10), daily=True)
    assert message is not None
    assert "language (LANGUAGE, 5 a month), north (NORTH, 10 a month)" in message
    assert "cashier (DAILY, 3 a day)" in message
    assert message.endswith("state one of them in Employment.roles")


@pytest.mark.parametrize(
    "fixed",
    [
        pytest.param((_body("north", 10), _body("south", 20)), id="in-force"),
        pytest.param(
            (_body("north", 10, date(2027, 1, 1)), _body("south", 20)), id="not-yet"
        ),
    ],
)
def test_a_role_of_the_group_answers_for_all_of_it(
    fixed: tuple[Allowance, ...],
) -> None:
    """The stated body counts even before its own allowance starts."""
    assert _notice_of(frozenset({"north"}), *fixed) is None


def test_an_allowance_without_a_group_needs_only_some_answer() -> None:
    """An empty set still means that the worker holds no other role."""
    assert _notice_of(frozenset(), _LANGUAGE, daily=True) is None
    message = _notice_of(None, _LANGUAGE, daily=True)
    assert message is not None
    assert message.endswith(
        "and the roles are not stated: it is not paid; state the role in "
        "Employment.roles, or an empty set for none"
    )


_POST = _body("post", 30).model_copy(update={"uncommon_role": False})
_POSTS = (
    _POST.model_copy(update={"excluded_roles": ("private",)}),
    _POST.model_copy(update={"code": "REDUCED", "also_roles": ("private",)}),
)


@pytest.mark.parametrize(
    ("roles", "named"),
    [
        (frozenset[str](), "the role post (POST, 30 a month), at"),
        (frozenset({"private"}), "the role post (REDUCED, 30 a month), at"),
    ],
    ids=["ordinary", "private"],
)
def test_a_group_every_worker_belongs_to_names_the_open_allowance(
    roles: frozenset[str], named: str
) -> None:
    """A role already stated tells which of two amounts the post would pay."""
    message = _notice_of(roles, *_POSTS)
    assert message is not None
    assert named in message


@pytest.mark.parametrize("roles", [None, frozenset({"post"})])
def test_a_group_without_uncommon_roles_leaves_unstated_roles_to_the_block(
    roles: frozenset[str] | None,
) -> None:
    """Without any role the run is blocked; with the post nothing is missing."""
    assert _notice_of(roles, *_POSTS) is None
    agreement = _metal_agreement(fixed=_POSTS)
    ctx = _context(repository=_SingleAgreementRepository(agreement), roles=roles)
    assert (roles_issue(ctx) is None) is (roles is not None)
