"""2013 art. 108, PDF p. 75: GPG daily allowances enter only the thirteenth.

Ten nights of road-zone service at EUR 5.61 and ten risk days at EUR 3.12
per month for twelve months give (10 * 5.61 + 10 * 3.12) = EUR 87.30.
The employer supplies the monthly average earned in the thirteenth year.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.employment.fact.shift.rules import presence_average_issue
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.run.models import PayrollRun, RunKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _run(ccnl: str, month: int, kind: str, average: Decimal | None) -> PeriodResult:
    """Return a year-long worker's requested monthly or extra-month run.

    Returns:
        The payroll result for the specified run.
    """
    run = (
        PayrollRun.thirteenth(2026, month)
        if kind == "thirteenth"
        else PayrollRun.fourteenth(2026, month)
        if kind == "fourteenth"
        else PayrollRun.regular(2026, month)
    )
    return commercio_run(
        month=month,
        run=run,
        ccnl_id=ccnl,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"gpg_night_road", "gpg_risk_road"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(thirteenth_presence_average=average),
    )


def test_only_the_thirteenth_holds_the_gpg_average() -> None:
    """Twelve months of EUR 87.30 daily allowances pay EUR 87.30 once."""
    thirteenth = _run("vigilanza-privata-assiv", 12, "thirteenth", Decimal("87.30"))
    fourteenth = _run("vigilanza-privata-assiv", 6, "fourteenth", Decimal("87.30"))
    regular = _run("vigilanza-privata-assiv", 4, "regular", Decimal("87.30"))
    assert amounts(thirteenth, "allowance_thirteenth_presence_average") == [
        Decimal("87.30")
    ]
    assert amounts(fourteenth, "allowance_thirteenth_presence_average") == []
    assert amounts(regular, "allowance_thirteenth_presence_average") == []


def test_missing_average_only_on_a_gpg_thirteenth() -> None:
    """December needs the average; June and the fourteenth do not."""
    for month, kind, expected in (
        (12, "thirteenth", True),
        (6, "regular", False),
        (6, "fourteenth", False),
    ):
        result = _run("vigilanza-privata-assiv", month, kind, None)
        issues = [i for i in result.issues if i.fact == "thirteenth_presence_average"]
        assert bool(issues) is expected
        if expected:
            assert issues[0].blocks
            assert issues[0].code == "thirteenth_presence_average_unknown"
    assert not [
        i
        for i in _run("vigilanza-privata-assiv", 12, "thirteenth", Decimal(0)).issues
        if i.fact == "thirteenth_presence_average"
    ]


def test_administrative_and_unstated_roles() -> None:
    """The administrative allowance is outside art. 108 points 1 and 2."""

    def run(roles: frozenset[str] | None) -> PeriodResult:
        return commercio_run(
            month=12,
            run=PayrollRun.thirteenth(2026, 12),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            category=WorkerCategory.OPERAIO,
            roles=roles,
            facts=PeriodFacts(),
        )

    assert not [
        i
        for i in run(frozenset({"amministrativo"})).issues
        if i.fact == "thirteenth_presence_average"
    ]
    (issue,) = [i for i in run(None).issues if i.fact == "thirteenth_presence_average"]
    assert "role is not stated" in issue.message


def test_termination_pays_the_presence_average_in_twelfths() -> None:
    """March exit after three accrued months: 87.30 * 3 / 12 = 21.825."""
    result = commercio_run(
        month=3,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"gpg_night_road", "gpg_risk_road"}),
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), date(2026, 3, 31), TerminationCause.RESIGNATION
        ),
        facts=PeriodFacts(thirteenth_presence_average=Decimal("87.30")),
    )
    zero = commercio_run(
        month=3,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"gpg_night_road", "gpg_risk_road"}),
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), date(2026, 3, 31), TerminationCause.RESIGNATION
        ),
        facts=PeriodFacts(thirteenth_presence_average=Decimal(0)),
    )
    assert amounts(result, "extra_month_thirteenth")[0] - amounts(
        zero, "extra_month_thirteenth"
    )[0] == Decimal("21.83")
    missing = commercio_run(
        month=3,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"gpg_night_road"}),
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), date(2026, 3, 31), TerminationCause.RESIGNATION
        ),
    )
    assert any(i.fact == "thirteenth_presence_average" for i in missing.issues)


def test_presence_issue_guards_and_unaccrued_settlements() -> None:
    """No clause, no paid ratei, or an explicit average needs no blocker."""

    def issue(
        work: object,
        *,
        kind: RunKind = RunKind.REGULAR,
        accrued: int = 0,
        average: Decimal | None = None,
    ) -> object:
        ctx = SimpleNamespace(
            contract=SimpleNamespace(ccnl=SimpleNamespace(work_rules=work)),
            request=SimpleNamespace(
                thirteenth_presence_average=average,
                held_roles=frozenset({"gpg_night_road"}),
            ),
            run_kind=kind,
            settlements=(
                SimpleNamespace(
                    kind=SimpleNamespace(value="thirteenth"), accrued=accrued
                ),
            ),
        )
        return presence_average_issue(cast("RunContext", ctx))

    clause = SimpleNamespace(thirteenth_presence_allowances=object())
    assert issue(None, kind=RunKind.THIRTEENTH) is None
    assert (
        issue(
            SimpleNamespace(thirteenth_presence_allowances=None),
            kind=RunKind.THIRTEENTH,
        )
        is None
    )
    assert issue(clause) is None
    assert issue(clause, accrued=1) is not None
    assert issue(clause, kind=RunKind.THIRTEENTH, average=Decimal(0)) is None


def test_other_agreements_cannot_accept_this_average() -> None:
    """A daily GPG-only thirteenth input cannot alter another agreement."""
    with pytest.raises(InvalidInputError, match="no clause puts daily presence"):
        _run("uneba-uneba", 12, "thirteenth", Decimal("87.30"))
