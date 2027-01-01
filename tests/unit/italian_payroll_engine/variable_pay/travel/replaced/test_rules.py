"""The notice of the workers paid something else in place of the trasferta."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.replaced.rules import replaced_pay

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_EVENT = TravelAllowanceEvent(
    date(2026, 9, 8), days=1, outside_municipality=True, meals_lodging="none"
)


def _rules() -> CcnlTravelAllowance:
    work = load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.travel_allowance is not None
    return work.travel_allowance


def _terms(
    rules: CcnlTravelAllowance | None, roles: frozenset[str] | None
) -> TravelTerms:
    return cast(
        "TravelTerms",
        SimpleNamespace(
            roles=roles,
            resolved=lambda day: rules if day == _EVENT.event_date else None,
        ),
    )


@pytest.mark.parametrize(
    "roles",
    [pytest.param(None, id="not-stated"), pytest.param({"stesura_linee"}, id="held")],
)
def test_the_notice(roles: frozenset[str] | None) -> None:
    """Confapi art. 7 XI a): the line workers, and who may be one."""
    (issue,) = replaced_pay(_EVENT, _terms(_rules(), roles))

    assert (issue.code, issue.capability) == (
        "travel_allowance_replaced",
        "travel_allowance",
    )
    assert issue.message == (
        "the trasferta of the CCNL is not for workers hired only for a lot of "
        "works on pylons, power, telephone or cable lines (role 'stesura_linee' "
        "in Employment.roles), who are paid instead 30% of the minimo without the "
        "ex indennità di contingenza. With the role stated the run pays that "
        "amount every month and nothing for the event; without it, the trasferta"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False
    assert issue.source is not None


def test_who_has_no_notice() -> None:
    """No terms or rules, no such clause, another role, an amount of its own."""
    rules = _rules()
    stated = TravelAllowanceEvent(
        date(2026, 9, 8),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        daily_amount=Decimal(50),
    )

    assert replaced_pay(_EVENT, None) == ()
    assert replaced_pay(_EVENT, _terms(None, None)) == ()
    bare = rules.model_copy(update={"replaced": None})
    assert replaced_pay(_EVENT, _terms(bare, None)) == ()
    assert replaced_pay(_EVENT, _terms(rules, frozenset())) == ()
    assert replaced_pay(stated, _terms(rules, None)) == ()
