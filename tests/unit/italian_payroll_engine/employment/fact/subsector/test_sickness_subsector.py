"""The notice of a sickness paid without the sub-sector of the employer."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.subsector.validators import (
    sickness_subsector_issue,
    subsector_issues,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_SICK = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 6))
_APART = SimpleNamespace(sickness_rules=object())
_SAME = SimpleNamespace(sickness_rules=None, short_absence_deductions=None)
_SHORT = SimpleNamespace(sickness_rules=None, short_absence_deductions=object())
_SECTIONS = {"spas": _APART, "bars": _SAME, "agencies": _APART}


def _ctx(
    events: tuple[object, ...] = (object(), _SICK),
    subsector: str | None = None,
    sections: dict[str, SimpleNamespace] | None = _SECTIONS,
    options: dict[str, str] | None = None,
) -> RunContext:
    work = (
        None
        if sections is None
        else SimpleNamespace(
            subsector_rules=sections, travel_allowance=None, time_supplements=None
        )
    )
    ccnl = SimpleNamespace(work_rules=work, parameters=SimpleNamespace(health_funds=()))
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                employer=SimpleNamespace(
                    subsector=subsector, inps_sector=None, options=options or {}
                ),
                events=events,
            ),
            contract=SimpleNamespace(ccnl=ccnl, subsector_unknown=False),
        ),
    )


def test_the_notice_names_the_sections_apart() -> None:
    """It does not block, and leaves out a section with the general rule."""
    issue = sickness_subsector_issue(_ctx())

    assert issue is not None
    assert issue.code == "sickness_subsector_default"
    assert issue.capability == "sickness"
    assert issue.message == (
        "the CCNL pays the sickness of some sub-sectors apart (agencies, spas), "
        "with other amounts, and the employer states none: the sickness is paid "
        "with the general rule of the CCNL, which is wrong for those; an employer "
        "of one of them has to state it in EmployerProfile.subsector"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "subsector"
    assert not issue.blocks
    assert issue.blocks is False


def test_the_run_collects_the_notice() -> None:
    """The one issue of a run with a sickness and no other event."""
    issues = [i for i in subsector_issues(_ctx()) if i is not None]
    assert [i.code for i in issues] == ["sickness_subsector_default"]


@pytest.mark.parametrize(
    ("options", "notice"),
    [
        ({}, False),
        ({"short_sickness_deductions": "not_applied"}, False),
        ({"short_sickness_deductions": "applied"}, True),
    ],
)
def test_the_short_events_apart(options: dict[str, str], notice: bool) -> None:
    """Servizi ambientali, Appendix B: only an employer that deducts."""
    issue = sickness_subsector_issue(_ctx(sections={"old": _SHORT}, options=options))
    assert (issue is not None and "(old)" in issue.message) is notice


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(events=()),
        _ctx(subsector="spas"),
        _ctx(sections={"bars": _SAME}),
        _ctx(sections={}),
        _ctx(sections=None),
    ],
    ids=["no-sickness", "stated", "same-rule", "no-section", "no-work-rules"],
)
def test_no_notice(ctx: RunContext) -> None:
    """Nothing to say when one rule alone can apply."""
    assert sickness_subsector_issue(ctx) is None
