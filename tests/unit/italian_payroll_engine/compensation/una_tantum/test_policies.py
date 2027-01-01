"""The shares, the level and the run of an una tantum, on crafted clauses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.models import (
    PartTimeShares,
    UnaTantum,
    UnaTantumInstallment,
)
from italian_payroll_engine.compensation.una_tantum.policies import (
    due_installments,
    exit_cause_missing,
    installment_level,
    level_amount,
    worker_share,
)
from italian_payroll_engine.compensation.una_tantum.rules import (
    reductions_missing,
    una_tantum_events,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    PriorYearTaxFacts,
    TerminationCause,
    WeeklyHours,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

_FIAIP = load_ccnl("agenti-immobiliari-fiaip")
_CLAUSE = _FIAIP.parameters.una_tantum[0]
_SHARES = PartTimeShares(
    share=Decimal("0.6"), above_monthly_hours=Decimal(78), above_share=Decimal("0.7")
)
_ZERO = Decimal(0)
_MARCH, _JUNE = date(2025, 3, 1), date(2025, 6, 1)


def _una(**fields: Any) -> UnaTantum:  # noqa: ANN401
    values: dict[str, Any] = {
        "code": "UT",
        "covers_from": date(2024, 1, 1),
        "covers_until": date(2024, 12, 31),
        "installments": tuple(
            UnaTantumInstallment(paid_in=day, amounts={"A": Decimal(12)})
            for day in (_MARCH, _JUNE)
        ),
        "provenance": _CLAUSE.provenance,
        "readings": _CLAUSE.readings,
        **fields,
    }
    return UnaTantum(**values)


def _request(
    month: int = 3,
    ended: date | None = None,
    hours: str = "40",
    contract: Permanent | Apprentice | FixedTerm | None = None,
    closed: frozenset[object] = frozenset(),
    lost: Decimal | None = _ZERO,
    hired: date = date(2020, 1, 1),
    cause: TerminationCause | None = None,
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2025, month=month),
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
            payment_date=date(2025, month, 27),
            level_code="A",
            roles=frozenset(),
            employment_period=EmploymentPeriod(hired, ended, ended_by=cause),
            weekly_hours=WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            contract_type=contract or Permanent(),
            category=None,
            prior_year=PriorYearTaxFacts(),
            una_tantum_reduced_months=lost,
            opening_state=SimpleNamespace(
                accrual=SimpleNamespace(competence_runs=closed)
            ),
        ),
    )


def _march_request(**facts: Any) -> PeriodCalculationRequest:  # noqa: ANN401
    data = {"ccnl_id": _FIAIP.meta.ccnl_id, "level_code": "IV", **facts}
    return PeriodCalculationRequest(
        period_id=PeriodId(2025, 3),
        payment_date=date(2025, 3, 27),
        employer=EmployerProfile(headcount=Headcount(20)),
        **data,
    )


def _months(una: UnaTantum, kind: RunKind = RunKind.REGULAR, **run: Any) -> list[int]:  # noqa: ANN401
    return [
        i.paid_in.month
        for i in due_installments(_request(**run), una, kind)
        if i.paid_in is not None
    ]


@pytest.mark.parametrize(
    ("hours", "share"),
    [("17", "0.6"), ("18", "0.6"), ("18.1", "0.7"), ("39", "0.7"), ("40", "1")],
)
def test_a_flat_share_replaces_the_hours(hours: str, share: str) -> None:
    """18 hours a week are 78 a month, not above the threshold."""
    una = _una(part_time_shares=_SHARES)
    assert worker_share(_request(hours=hours), una) == Decimal(share)
    lost = _una(part_time_shares=_SHARES, period_reductions=True)
    assert worker_share(_request(hours=hours), lost) == Decimal(share)


def test_without_a_flat_share_the_hours_count_once() -> None:
    """The ratio of the hours, or the months lost that carry the part time."""
    assert worker_share(_request(hours="10"), _una()) == Decimal("0.25")
    assert worker_share(_request(hours="10"), _una(period_reductions=True)) == 1


def test_the_share_of_an_apprentice_is_of_an_apprentice_alone() -> None:
    """70% to an apprentice, on top of the part time."""
    una = _una(apprentice_share=Decimal("0.7"))
    apprentice = Apprentice(months_elapsed=1)
    assert worker_share(_request(), una) == 1
    assert worker_share(_request(contract=apprentice), una) == Decimal("0.7")
    assert worker_share(_request(contract=apprentice), _una()) == 1
    half = _request(contract=apprentice, hours="20")
    assert worker_share(half, una) == Decimal("0.35")


@pytest.mark.parametrize(
    ("ended", "month", "due"),
    [
        (None, 3, [3]),
        (None, 4, []),
        # An exit still to come changes nothing.
        (date(2025, 4, 30), 3, [3]),
        (date(2025, 2, 28), 2, [3, 6]),
        (date(2025, 3, 1), 3, [3, 6]),
        (date(2025, 4, 30), 4, [6]),
        (date(2025, 6, 30), 6, [6]),
        # Settled at the exit: the later months pay none.
        (date(2025, 2, 28), 3, []),
        (date(2025, 7, 31), 7, []),
    ],
)
def test_the_last_month_pays_what_is_left(
    ended: date | None, month: int, due: list[int]
) -> None:
    """``paid_on_exit``: the installments of the month and those after it."""
    assert _months(_una(paid_on_exit=True), month=month, ended=ended) == due


@pytest.mark.parametrize(
    ("at_exit", "roles", "include_monthless"),
    [
        (False, None, False),
        (False, frozenset({"eligible"}), True),
        (True, frozenset({"other"}), False),
        (True, frozenset({"eligible"}), True),
    ],
)
def test_only_a_monthless_installment_can_be_requested_by_role(
    *, at_exit: bool, roles: frozenset[str] | None, include_monthless: bool
) -> None:
    """The role selects the undated payment but cannot bring forward June."""
    march = UnaTantumInstallment(paid_in=_MARCH, amounts={"IV": Decimal(12)})
    june = UnaTantumInstallment(
        paid_in=_JUNE, required_role="eligible", amounts={"IV": Decimal(15)}
    )
    monthless = UnaTantumInstallment(
        required_role="eligible", amounts={"IV": Decimal(20)}
    )
    una = _una(
        installments=(march, june, monthless),
        paid_on_exit=at_exit,
        exit_causes=(_DISMISSAL,) if at_exit else (),
    )
    request = _march_request(
        roles=roles,
        employment_period=EmploymentPeriod(
            date(2024, 1, 1),
            date(2025, 3, 20) if at_exit else None,
            ended_by=_RESIGNATION if at_exit else None,
        ),
    )

    expected = (march, monthless) if include_monthless else (march,)
    assert due_installments(request, una, RunKind.REGULAR) == expected


def test_without_the_clause_an_exit_brings_nothing_forward() -> None:
    """The installment stays in its month, for a worker gone as well."""
    gone = date(2025, 2, 28)
    assert _months(_una(), month=2, ended=gone) == []
    assert _months(_una(), month=3, ended=gone) == [3]


def test_one_run_of_the_month_pays_it() -> None:
    """A termination run pays only when the regular run is not closed."""
    regular = frozenset({PayrollRun.regular(2025, 3).identifier})
    ended = date(2025, 3, 20)
    for una, due in ((_una(), [3]), (_una(paid_on_exit=True), [3, 6])):
        assert _months(una, RunKind.TERMINATION, ended=ended) == due
        assert _months(una, RunKind.TERMINATION, ended=ended, closed=regular) == []
    assert _months(_una(), RunKind.THIRTEENTH) == []
    assert _months(_una(), RunKind.ADJUSTMENT) == []


def _events(una: UnaTantum, request: PeriodCalculationRequest) -> tuple[Any, Any]:
    parameters = _FIAIP.parameters.model_copy(update={"una_tantum": (una,)})
    ccnl = _FIAIP.model_copy(update={"parameters": parameters})
    return una_tantum_events(request, ccnl, RunKind.REGULAR)


def test_an_exit_dates_both_installments_in_its_run() -> None:
    """Two sums of the run month, and the una tantum met once."""
    una = _una(paid_on_exit=True)
    events, met = _events(una, _request(month=2, ended=date(2025, 2, 28)))
    assert [(e.event_date, e.amount) for e in events] == [
        (date(2025, 2, 1), Decimal("12.00")),
        (date(2025, 2, 1), Decimal("12.00")),
    ]
    assert met == (una,)


def test_a_permanent_una_tantum_leaves_out_the_fixed_term_alone() -> None:
    """The apprenticeship is a permanent contract (art. 41 D.Lgs. 81/2015)."""
    una = _una(permanent_only=True)
    assert _events(una, _request(contract=FixedTerm(renewals=0)))[0] == ()
    for contract in (Permanent(), Apprentice(months_elapsed=1)):
        events, _ = _events(una, _request(contract=contract))
        assert [e.amount for e in events] == [Decimal("12.00")]


def test_the_months_lost_are_asked_of_a_worker_owed_it_alone() -> None:
    """Not of a fixed term, of a later hire, nor of a clause without them."""
    una = _una(period_reductions=True, permanent_only=True)
    assert reductions_missing(_request(lost=None), (una,))
    assert not reductions_missing(_request(), (una,))
    fixed = _request(lost=None, contract=FixedTerm(renewals=0))
    assert not reductions_missing(fixed, (una,))
    assert not reductions_missing(_request(lost=None, hired=_MARCH), (una,))
    assert not reductions_missing(_request(lost=None), (_una(),))


@pytest.mark.parametrize(
    "condition",
    [
        {"apprentice_share": Decimal("0.7")},
        {"part_time_shares": _SHARES},
        {"paid_on_exit": True},
    ],
    ids=lambda c: next(iter(c)),
)
def test_a_whole_una_tantum_takes_none_of_them(condition: dict[str, Any]) -> None:
    """``whole_in_service`` names no condition and no reduction."""
    with pytest.raises(ValidationError, match="takes no other condition"):
        _una(whole_in_service=True, **condition)


def test_an_apprentice_has_one_rule() -> None:
    """A share of the amounts or the amount of a lower level."""
    share = Decimal("0.7")
    assert _una(apprentice_share=share).apprentice_share == share
    assert _una(apprentice_pay_level=True).apprentice_pay_level is True
    with pytest.raises(ValidationError, match="an apprentice is owed a share or"):
        _una(apprentice_share=share, apprentice_pay_level=True)


@pytest.mark.parametrize(
    ("category", "level"),
    [(WorkerCategory.IMPIEGATO, "7"), (WorkerCategory.OPERAIO, "6")],
)
def test_the_installment_uses_the_apprentice_ladder_of_the_worker_category(
    category: WorkerCategory, level: str
) -> None:
    """Two rungs below 4 gives 7 for clerks who skip 5, and 6 for operai."""
    ccnl = load_ccnl("cooperative-consorzi-agricoli")
    request = _march_request(
        ccnl_id=ccnl.meta.ccnl_id,
        level_code="4",
        category=category,
        contract_type=Apprentice(months_elapsed=0),
    )

    assert installment_level(request, ccnl, _una(apprentice_pay_level=True)) == level


@pytest.mark.parametrize(
    "tables",
    [
        {},
        {"amounts": {"A": Decimal(1)}, "subsector_amounts": {"x": {"A": Decimal(1)}}},
        {"subsector_amounts": {"x": {"A": Decimal(1)}, "y": {}}},
        {"subsector_amounts": {"x": {"A": Decimal(1), "B": _ZERO}}},
    ],
    ids=["none", "both", "empty", "zero"],
)
def test_an_installment_has_one_table_or_one_a_sub_sector(tables: Any) -> None:  # noqa: ANN401
    """Neither none nor both, and an amount above zero for each level."""
    with pytest.raises(ValidationError):
        UnaTantumInstallment(paid_in=_MARCH, **tables)


def test_a_table_of_the_sub_sector_pays_its_level() -> None:
    """That of the employer; zero when not stated; none out of the tables."""
    pays = UnaTantumInstallment(
        paid_in=_MARCH,
        subsector_amounts={"x": {"A": Decimal(12)}, "y": {"B": Decimal(5)}},
    )

    def amount(subsector: str | None, level: str) -> Decimal | None:
        request = cast(
            "PeriodCalculationRequest",
            SimpleNamespace(employer=SimpleNamespace(subsector=subsector)),
        )
        return level_amount(request, pays, level)

    assert (amount("x", "A"), amount("y", "B")) == (Decimal(12), Decimal(5))
    assert amount("y", "A") is None
    assert amount("z", "A") is None
    assert (amount(None, "A"), amount(None, "C")) == (_ZERO, None)


_DISMISSAL, _RESIGNATION = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.parametrize(
    ("cause", "ended", "month", "due"),
    [
        (_DISMISSAL, date(2025, 2, 28), 2, [3, 6]),
        (_DISMISSAL, date(2025, 3, 31), 3, [3, 6]),
        (_RESIGNATION, date(2025, 2, 28), 2, []),
        (None, date(2025, 2, 28), 2, []),
        # The installment of the last month is owed whatever the exit.
        (_RESIGNATION, date(2025, 3, 31), 3, [3]),
        (_RESIGNATION, date(2025, 2, 28), 3, []),
    ],
)
def test_only_some_ends_pay_what_is_left(
    cause: TerminationCause | None, ended: date, month: int, due: list[int]
) -> None:
    """``exit_causes``: a dismissal pays the balance, a resignation does not."""
    una = _una(paid_on_exit=True, exit_causes=(_DISMISSAL,))
    assert _months(una, month=month, ended=ended, cause=cause) == due


def test_the_cause_is_asked_when_it_decides() -> None:
    """The last month, installments to come, a clause on the cause: all three."""
    una = _una(paid_on_exit=True, exit_causes=(_DISMISSAL,))
    left = date(2025, 4, 30)

    def missing(clause: UnaTantum = una, **run: Any) -> bool:  # noqa: ANN401
        return exit_cause_missing(_request(**run), clause, RunKind.REGULAR)

    assert missing(month=4, ended=left)
    assert missing(month=3, ended=date(2025, 3, 31))
    assert not missing(month=4, ended=left, cause=_RESIGNATION)
    assert not missing(month=3, ended=left)
    assert not missing(month=4)
    assert not missing(month=4, ended=left, contract=FixedTerm())
    assert not missing(month=6, ended=date(2025, 6, 30))
    assert not missing(_una(paid_on_exit=True), month=4, ended=left)
    unstated = _request(month=4)
    unstated.employment_period = None  # type: ignore[misc]
    assert not exit_cause_missing(unstated, una, RunKind.REGULAR)
    extra = _request(month=4, ended=left)
    assert not exit_cause_missing(extra, una, RunKind.THIRTEENTH)
    termination = _march_request(
        employment_period=EmploymentPeriod(date(2024, 1, 1), date(2025, 3, 20))
    )
    assert exit_cause_missing(termination, una, RunKind.TERMINATION)


def test_the_ends_need_a_payment_on_exit() -> None:
    """The causes say which ends ``paid_on_exit`` is for."""
    with pytest.raises(ValidationError, match="which ends paid_on_exit is for"):
        _una(exit_causes=(_DISMISSAL,))
