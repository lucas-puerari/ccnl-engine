"""Role questions should be raised only when a specific pay rule needs them."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.roles.validators import (
    fixed_term_appointment_issue,
    piecework_issues,
    roles_issue,
)
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent, PieceworkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_METAL = "metalmeccanico-federmeccanica"
_DAY = date(2026, 12, 9)
_D = Decimal


def _context(
    *,
    slug: str = _METAL,
    level: str = "C3",
    month: int = 12,
    started: date | None = None,
    fixed_term: bool = False,
    roles: frozenset[str] | None = None,
    events: tuple[OvertimeEvent | NightShiftEvent | PieceworkEvent, ...] = (),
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
        ),
        bundled_repository(),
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
    assert issue.blocks
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.source is not None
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
    assert "the hour raised by the minimum profit" in issue.message
    assert "state 'cottimista' in Employment.roles" in issue.message
