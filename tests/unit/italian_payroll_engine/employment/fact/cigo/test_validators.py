"""A missing activity blocks only if the agreement supplies no CIGO default."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.cigo.validators import cigo_activity_issue
from italian_payroll_engine.inputs import EmployerActivity
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

_BUILDING = "edilizia-artigianato-cna"
_WOOD_STONE = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("slug", "level", "activity", "blocks", "words"),
    [
        (_BUILDING, "1", None, False, "is charged the CIGO of construction"),
        (
            _WOOD_STONE,
            "B",
            None,
            True,
            "sector rate shown does not include that difference",
        ),
        (_BUILDING, "1", EmployerActivity.OTHER, None, ""),
    ],
)
def test_cigo_activity_is_only_defaulted_when_the_agreement_says_which(
    slug: str,
    level: str,
    activity: EmployerActivity | None,
    blocks: bool | None,
    words: str,
) -> None:
    """Building has a default; wood/stone needs the activity under D.Lgs. 148/2015."""
    request = PeriodCalculationRequest(
        ccnl_id=slug,
        level_code=level,
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        employer=EmployerProfile(headcount=Headcount(20), activity=activity),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    issue = cigo_activity_issue(ctx)
    if blocks is None:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "cigo_activity_unknown"
    assert issue.fact == "activity"
    assert issue.capability == "inps_employer"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is blocks
    assert words in issue.message
    assert "state EmployerProfile.activity" in issue.message
    if blocks:
        assert issue.message == (
            "the employer may owe an activity-dependent CIGO contribution; "
            "the sector rate shown does not include that difference: "
            "state EmployerProfile.activity"
        )
