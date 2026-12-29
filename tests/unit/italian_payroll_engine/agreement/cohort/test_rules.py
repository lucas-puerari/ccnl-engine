"""The rules of the hire cohort of the run, and the issue of an unplaced worker."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.cohort.rules import (
    cohort_issue,
    cohort_of,
    with_cohorts,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.models import LeaveEntitlementTier
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("commercio-confcommercio")
_PERIOD = PeriodId(2026, 3)
_WORK = _CCNL.work_rules
assert _WORK is not None
_LEAVE = _WORK.leave_rules
_SICKNESS = _WORK.sickness_rules
_BETTING, _TRIESTE, _TRIESTE_GORIZIA = _WORK.hire_cohorts


#: Role of a worker who already had thirty days of ferie (protocol 2 art. 5).
_THIRTY_DAYS = frozenset({"ferie_trenta_giorni"})


def _request(
    hired: date | None,
    subsector: str | None = None,
    province: str | None = None,
    level_code: str = "5",
    *,
    seniority: SeniorityFact | None = None,
    roles: frozenset[str] | None = frozenset(),
    category: WorkerCategory | None = None,
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employment_period=None if hired is None else EmploymentPeriod(hired, None),
            seniority=seniority,
            employer=SimpleNamespace(
                subsector=subsector, legacy_section_applicable=None
            ),
            work_province=province,
            full_time_week_days=None,
            level_code=level_code,
            roles=roles,
            category=category,
        ),
    )


def _with_cohorts(ccnl: CCNL, *cohorts: object) -> CCNL:
    assert ccnl.work_rules is not None
    work = ccnl.work_rules.model_copy(update={"hire_cohorts": cohorts})
    return ccnl.model_copy(update={"work_rules": work})


def _ctx(ccnl: CCNL, request: PeriodCalculationRequest) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(request=request, contract=SimpleNamespace(ccnl=ccnl)),
    )


def test_the_first_cohort_the_worker_is_in() -> None:
    """A stated fact rules a cohort out; an unstated one places in none."""
    assert cohort_of(_CCNL, _request(date(1999, 1, 1), "agenzie_scommesse")) is (
        _BETTING
    )
    assert cohort_of(_CCNL, _request(date(1960, 1, 1), None, "IT-TS")) is _TRIESTE
    assert cohort_of(_CCNL, _request(date(1960, 1, 1), None, "IT-GO")) is (
        _TRIESTE_GORIZIA
    )
    assert cohort_of(_CCNL, _request(None, "agenzie_scommesse")) is None
    assert cohort_of(_CCNL, _request(date(2001, 1, 1), "agenzie_scommesse")) is None
    assert cohort_of(_CCNL.model_copy(update={"work_rules": None}), _request(None)) is (
        None
    )


def test_the_betting_cohort_replaces_three_rules() -> None:
    """Sickness, thirty days of ferie and the increments of level 5."""
    request = _request(date(1999, 1, 1), "agenzie_scommesse", roles=_THIRTY_DAYS)
    ccnl = with_cohorts(_CCNL, request, _PERIOD)
    work = ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None

    assert work.sickness_rules is _BETTING.sickness_rules
    assert work.leave_rules.default_annual_days == Decimal(30)
    assert [t.annual_days for t in work.leave_rules.entitlement_tiers] == [Decimal(30)]
    assert ccnl.parameters.seniority_increments is _BETTING.seniority_increments


@pytest.mark.parametrize("roles", [None, frozenset(), frozenset({"cassiere"})])
def test_the_thirty_days_only_with_the_role(roles: frozenset[str] | None) -> None:
    """A worker of the cohort not stated to have had them keeps the CCNL's 26."""
    request = _request(date(1999, 1, 1), "agenzie_scommesse", roles=roles)
    work = with_cohorts(_CCNL, request, _PERIOD).work_rules

    assert work is not None
    assert work.leave_rules == _LEAVE
    assert work.sickness_rules is _BETTING.sickness_rules


def test_a_cohort_without_a_role_keeps_the_days_for_all() -> None:
    """No role to state: the whole cohort has the days, with no issue."""
    cohort = _BETTING.model_copy(update={"annual_leave_role": None})
    ccnl = _with_cohorts(_CCNL, cohort)
    request = _request(date(1999, 1, 1), "agenzie_scommesse", roles=None)
    work = with_cohorts(ccnl, request, _PERIOD).work_rules

    assert work is not None
    assert work.leave_rules is not None
    assert work.leave_rules.default_annual_days == Decimal(30)
    assert cohort_issue(_ctx(ccnl, request)) is None


def test_the_days_of_a_role_outlive_those_of_the_cohort() -> None:
    """Chimica: the 27 days of 1990 leave the two tiers of the long shift."""
    assert _WORK is not None
    assert _LEAVE is not None
    tier = LeaveEntitlementTier(annual_days=Decimal(31), role="turno")
    leave = _LEAVE.model_copy(
        update={"entitlement_tiers": (*_LEAVE.entitlement_tiers, tier)}
    )
    work = _WORK.model_copy(update={"leave_rules": leave})
    ccnl = _CCNL.model_copy(update={"work_rules": work})
    request = _request(date(1999, 1, 1), "agenzie_scommesse", roles=_THIRTY_DAYS)
    kept = with_cohorts(ccnl, request, _PERIOD).work_rules

    assert kept is not None
    assert kept.leave_rules is not None
    tiers = kept.leave_rules.entitlement_tiers
    assert [t.annual_days for t in tiers] == [Decimal(30), Decimal(31)]


def test_the_role_a_cohort_needs_for_its_ferie() -> None:
    """Unknown roles: 26 days credited, an incomplete issue naming the role."""
    request = _request(date(1999, 12, 31), "agenzie_scommesse", roles=None)
    issue = cohort_issue(_ctx(_CCNL, request))

    assert issue is not None
    assert (issue.code, issue.capability, issue.status, issue.fact) == (
        "hire_cohort_leave_unknown",
        "leave",
        CalculationStatus.INCOMPLETE,
        "roles",
    )
    assert issue.message == (
        "the CCNL keeps 30 days of ferie for the workers hired by 1999-12-31 who "
        "already had them, and the roles are not stated: the run credits the days "
        "of the CCNL; state Employment.roles (ferie_trenta_giorni for a worker who "
        "had them, an empty set for none)"
    )


def test_a_level_the_cohort_does_not_price_keeps_the_increments() -> None:
    """Level 6 is not in the table of art. 21."""
    request = _request(date(1999, 1, 1), "agenzie_scommesse", level_code="6")
    ccnl = with_cohorts(_CCNL, request, _PERIOD)

    assert ccnl.parameters.seniority_increments == _CCNL.parameters.seniority_increments
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.sickness_rules is _BETTING.sickness_rules


@pytest.mark.parametrize(
    ("level_code", "own"), [("5", True), ("1", False)], ids=["level-5", "level-1"]
)
def test_the_cohort_increments_only_when_they_pay_more(
    level_code: str, *, own: bool
) -> None:
    """26 years: level 5 6 x 43.90 > 8 x 20.30; level 1 6 x 30.99 < 8 x 24.84."""
    hired = date(1999, 12, 31)
    fact = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    request = _request(
        hired, "agenzie_scommesse", level_code=level_code, seniority=fact
    )
    ccnl = with_cohorts(_CCNL, request, PeriodId(2026, 1))

    expected = (
        _BETTING.seniority_increments if own else _CCNL.parameters.seniority_increments
    )
    assert ccnl.parameters.seniority_increments == expected


def test_a_cohort_keeps_the_rules_it_does_not_set() -> None:
    """Trieste and Gorizia set the sickness only."""
    ccnl = with_cohorts(_CCNL, _request(date(1970, 1, 1), None, "IT-GO"), _PERIOD)
    work = ccnl.work_rules
    assert work is not None

    assert work.sickness_rules is _TRIESTE_GORIZIA.sickness_rules
    assert work.leave_rules == _LEAVE
    assert ccnl.parameters == _CCNL.parameters


def test_days_of_ferie_without_leave_rules_change_nothing() -> None:
    """A CCNL without leave rules gets none from a cohort."""
    assert _CCNL.work_rules is not None
    bare = _CCNL.model_copy(
        update={"work_rules": _CCNL.work_rules.model_copy(update={"leave_rules": None})}
    )
    request = _request(date(1999, 1, 1), "agenzie_scommesse", roles=_THIRTY_DAYS)
    ccnl = with_cohorts(bare, request, _PERIOD)

    assert ccnl.work_rules is not None
    assert ccnl.work_rules.leave_rules is None


def test_outside_every_cohort_the_ccnl_is_kept() -> None:
    """A worker hired in 2010 keeps the rules of the CCNL."""
    ccnl = with_cohorts(_CCNL, _request(date(2010, 1, 1), "agenzie_scommesse"), _PERIOD)

    assert ccnl == _CCNL


@pytest.mark.parametrize(
    ("request_", "fact"),
    [
        (_request(None, "agenzie_scommesse"), "seniority"),
        (_request(date(1970, 1, 1)), "work_province"),
    ],
    ids=["hire-date", "province"],
)
def test_the_fact_a_cohort_misses(
    request_: PeriodCalculationRequest, fact: str
) -> None:
    """An incomplete issue naming the hire date or the province of work."""
    issue = cohort_issue(_ctx(_CCNL, request_))

    assert issue is not None
    assert (issue.code, issue.status, issue.fact) == (
        "hire_cohort_unknown",
        CalculationStatus.INCOMPLETE,
        fact,
    )
    assert issue.capability == ("seniority" if fact == "seniority" else "sickness")


@pytest.mark.parametrize(
    "request_",
    [
        _request(date(1999, 1, 1), "agenzie_scommesse"),
        _request(date(2010, 1, 1)),
        _request(None),
        _request(date(1970, 1, 1), None, "IT-RM"),
    ],
    ids=["in-a-cohort", "hired-later", "nothing-stated", "another-province"],
)
def test_no_issue_once_the_worker_is_placed(request_: PeriodCalculationRequest) -> None:
    """In a cohort, or ruled out of every one by a stated fact."""
    assert cohort_issue(_ctx(_CCNL, request_)) is None


def test_no_issue_without_work_rules_or_cohorts() -> None:
    """A CCNL with no cohort places every worker."""
    request = _request(None, "agenzie_scommesse")

    assert cohort_issue(_ctx(_with_cohorts(_CCNL), request)) is None
    assert (
        cohort_issue(_ctx(_CCNL.model_copy(update={"work_rules": None}), request))
        is None
    )


def test_a_cohort_without_sickness_rules_keeps_the_ccnl_ones() -> None:
    """Only the rules a cohort sets replace the CCNL's."""
    ferie_only = _BETTING.model_copy(
        update={"sickness_rules": None, "seniority_increments": None}
    )
    request = _request(date(1999, 1, 1), "agenzie_scommesse", roles=_THIRTY_DAYS)
    ccnl = with_cohorts(_with_cohorts(_CCNL, ferie_only), request, _PERIOD)
    work = ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None

    assert work.sickness_rules == _SICKNESS
    assert work.leave_rules.default_annual_days == Decimal(30)
    assert ccnl.parameters.seniority_increments == _CCNL.parameters.seniority_increments


@pytest.mark.parametrize(
    ("update", "raised"),
    [
        ({"sickness_rules": None, "seniority_increments": None}, False),
        ({"sickness_rules": None}, True),
        ({"seniority_increments": None}, True),
    ],
    ids=["ferie-only", "with-increments", "with-sickness"],
)
@pytest.mark.parametrize("without", ["ferie_accrual", "leave_rules"])
def test_a_cohort_of_ferie_no_ccnl_accrues_asks_for_nothing(
    update: dict[str, object], raised: bool, without: str
) -> None:
    """No accrual of ferie: only the other rules of a cohort need the hire date."""
    assert _WORK is not None
    assert _LEAVE is not None
    leave = (
        _LEAVE.model_copy(update={"ferie_accrual": None})
        if without == "ferie_accrual"
        else None
    )
    cohorts = (_BETTING.model_copy(update=update),)
    work = _WORK.model_copy(update={"leave_rules": leave, "hire_cohorts": cohorts})
    ccnl = _CCNL.model_copy(update={"work_rules": work})

    issue = cohort_issue(_ctx(ccnl, _request(None, "agenzie_scommesse")))

    assert (issue is not None) is raised


def test_a_cohort_of_ferie_the_ccnl_accrues_asks_for_the_hire_date() -> None:
    """The days accrue by the month: the unstated hire date is reported."""
    ferie = _BETTING.model_copy(
        update={"sickness_rules": None, "seniority_increments": None}
    )
    context = _ctx(_with_cohorts(_CCNL, ferie), _request(None, "agenzie_scommesse"))

    issue = cohort_issue(context)

    assert issue is not None
    assert issue.fact == "seniority"


@pytest.mark.parametrize(
    ("level", "category", "held"),
    [
        ("5", WorkerCategory.QUADRO, True),
        ("5", WorkerCategory.OPERAIO, False),
        ("5", None, False),
        ("none", None, False),
    ],
)
def test_a_cohort_of_categories(
    level: str, category: WorkerCategory | None, held: bool
) -> None:
    """The stated category, else the one of the level; unknown is outside."""
    cohort = _BETTING.model_copy(
        update={"subsectors": (), "categories": (WorkerCategory.QUADRO,)}
    )
    request = _request(date(1999, 1, 1), level_code=level, category=category)

    got = cohort_of(_with_cohorts(_CCNL, cohort), request)

    assert (got is not None) is held


def _apprentice_to(
    level_code: str,
    hired: date | None,
    programme: ApprenticeshipProgramme = ApprenticeshipProgramme.PROFESSIONALISING,
) -> PeriodCalculationRequest:
    request = _request(hired, level_code=level_code)
    cast("SimpleNamespace", request).contract_type = Apprentice(2, programme=programme)
    return request


def test_the_tracks_of_a_cohort() -> None:
    """Lavanderie art. 45: they pay the apprentice to A2 hired before 2026."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    assert ccnl.work_rules is not None
    (cohort,) = ccnl.work_rules.hire_cohorts

    def tracks(request: PeriodCalculationRequest) -> object:
        return with_cohorts(ccnl, request, _PERIOD).apprenticeship

    before, after = date(2025, 12, 31), date(2026, 1, 1)
    first_level = ApprenticeshipProgramme.FIRST_LEVEL
    assert tracks(_apprentice_to("A2", before)) == cohort.apprenticeship
    for request in (
        _apprentice_to("A2", after),
        _apprentice_to("B1", before),
        _apprentice_to("A2", before, first_level),
    ):
        assert tracks(request) == ccnl.apprenticeship


def test_the_hire_date_of_a_cohort_of_tracks() -> None:
    """Asked only of the apprentice whose level the tracks cover."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    issue = cohort_issue(_ctx(ccnl, _apprentice_to("A2", None)))

    assert issue is not None
    assert (issue.code, issue.capability) == ("hire_cohort_unknown", "base_salary")
    assert cohort_issue(_ctx(ccnl, _apprentice_to("B1", None))) is None
    first_level = _apprentice_to("A2", None, ApprenticeshipProgramme.FIRST_LEVEL)
    assert cohort_issue(_ctx(ccnl, first_level)) is None


def test_the_tracks_of_a_cohort_name_levels_of_the_ccnl() -> None:
    """A level the CCNL does not have is a data error."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    data = ccnl.model_dump(mode="json")
    kept = data["work_rules"]["hire_cohorts"][0]["apprenticeship"][0]
    kept["destination_levels"] = ["Z9"]

    with pytest.raises(ValueError, match="'Z9' which does not exist"):
        type(ccnl).model_validate(data)
