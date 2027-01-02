"""When the run that closes an employment owes no amount, or cannot compute it.

The contribution of L. 92/2012 art. 2 c. 31: 41% of the NASpI monthly
maximum for twelve months of service.  2026: 41% x 1,584.70 = 649.73.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.period.inputs import (
    CollectiveDismissal,
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.termination.naspi.services import (
    NaspiDismissal,
    naspi_dismissal,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_STARTED = date(2025, 3, 10)
_ENDED = date(2026, 3, 10)
_DISMISSED = EmploymentPeriod(_STARTED, _ENDED, TerminationCause.DISMISSAL, False)


def _settled(
    period: EmploymentPeriod | None = _DISMISSED,
    *,
    sector: TaxSector = TaxSector.INDUSTRIA,
    closed: bool = False,
    closes: bool = True,
) -> NaspiDismissal:
    ended = _ENDED if period is None or period.ended_on is None else period.ended_on
    runs = (PayrollRunId(2026, 3, RunKind.TERMINATION),) if closed else ()
    ctx = SimpleNamespace(
        request=SimpleNamespace(employment_period=period, contract_type=Permanent()),
        contract=SimpleNamespace(
            year_rules=load_year_rules(2026, sector, 20),
            tctx=SimpleNamespace(payment=ended),
        ),
        cp=CompetencePeriod(year=ended.year, month=ended.month),
        resolver=bundled_policies(),
        policy_context=PolicyContext(2026, _ENDED),
        opening=PeriodState(accrual=EmploymentAccrualState(competence_runs=runs)),
        fiscal_year=2026,
        run_id="march",
        closes_employment=closes,
    )
    return naspi_dismissal(cast("RunContext", ctx))


@pytest.mark.parametrize(
    ("closes", "closed"),
    [(False, False), (True, True)],
    ids=["another_run", "closed_earlier"],
)
def test_the_contribution_is_owed_once_by_the_closing_run(
    closes: bool, closed: bool
) -> None:
    """Nothing at all, not even a decision."""
    assert _settled(closes=closes, closed=closed) == NaspiDismissal()


@pytest.mark.parametrize(
    ("sector", "employment"),
    [
        (TaxSector.LAVORO_DOMESTICO, "domestic"),
        (TaxSector.PUBBLICA_AMMINISTRAZIONE, "public_administration"),
    ],
)
def test_some_employments_never_owe_it(sector: TaxSector, employment: str) -> None:
    """A final nil decision that names why, even without a stated end."""
    result = _settled(None, sector=sector)

    (decision,) = result.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "not_due",
        Decimal(0),
    )
    assert decision.inputs == {"employment": employment}
    assert result.entries == ()


@pytest.mark.parametrize(
    ("period", "code", "fact", "cause"),
    [
        (None, "naspi_dismissal_end_unknown", None, IssueCause.CONDITION),
        (
            EmploymentPeriod(_STARTED, None),
            "naspi_dismissal_end_unknown",
            None,
            IssueCause.CONDITION,
        ),
        (
            EmploymentPeriod(_STARTED, _ENDED),
            "naspi_dismissal_cause_unknown",
            "ended_by",
            None,
        ),
        (
            EmploymentPeriod(_STARTED, _ENDED, TerminationCause.RESIGNATION),
            "naspi_dismissal_just_cause_unknown",
            "just_cause",
            None,
        ),
        (
            EmploymentPeriod(
                _STARTED, date(2027, 3, 10), TerminationCause.DISMISSAL, False
            ),
            "naspi_dismissal_rule_missing",
            None,
            IssueCause.RULE,
        ),
    ],
    ids=["no_period", "no_end", "no_cause", "no_just_cause", "year_without_rules"],
)
def test_what_is_not_known_leaves_the_contribution_incomplete(
    period: EmploymentPeriod | None,
    code: str,
    fact: str | None,
    cause: IssueCause | None,
) -> None:
    """One blocking issue and no decision."""
    result = _settled(period)

    assert result.decisions == ()
    assert result.entries == ()
    (issue,) = result.issues
    assert (issue.code, issue.status, issue.fact, issue.blocks) == (
        code,
        CalculationStatus.INCOMPLETE,
        fact,
        True,
    )
    assert cause is None or issue.cause is cause
    assert issue.capability == "naspi_dismissal"


def test_a_collective_dismissal_without_agreement_is_owed_three_times() -> None:
    """649.73 x 3 = 1,949.19, and the decision names the case."""
    period = EmploymentPeriod(
        _STARTED,
        _ENDED,
        TerminationCause.DISMISSAL,
        False,
        CollectiveDismissal(union_agreement=False, cigs_employer=False),
    )

    (decision,) = _settled(period).decisions

    assert decision.amount == Decimal("1949.19")
    assert decision.inputs["multiplier"] == Decimal(3)
    assert {
        key: decision.inputs[key]
        for key in ("naspi_case", "union_agreement", "cigs_employer")
    } == {
        "naspi_case": "collective_dismissal",
        "union_agreement": "false",
        "cigs_employer": "false",
    }
