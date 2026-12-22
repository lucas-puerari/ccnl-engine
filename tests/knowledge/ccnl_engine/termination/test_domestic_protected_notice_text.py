"""The notice of a domestic worker the CCNL protects, or owes none.

CCNL lavoro domestico of 28 October 2025, arts. 12, 25 and 40.  The month of
level BS with its tredicesima rateo is 1253.19 x 13 / 12 = 1357.62 live-in,
937.19 x 13 / 12 = 1015.29 live-in of art. 14 c. 2 and 1291.33 x 13 / 12 =
1398.94 non convivente: 15 days of it are the notice up to five years.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import NoticeIndemnityEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    LodgingHeating,
    NaspiCase,
    SeniorityFact,
    SenioritySource,
    ServiceLodging,
    TerminationCause,
)
from tests.knowledge.ccnl_engine.compensation.builders import domestic_month

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"
_CCNLS = (_LIVE_IN, _REDUCED, _HOURLY)
_ENDED = date(2026, 3, 10)
_DWELLING = ServiceLodging(LodgingHeating.CENTRAL)


def _notice(
    ccnl_id: str,
    cause: TerminationCause = TerminationCause.DISMISSAL,
    *,
    just_cause: bool | None = False,
    hired: date = date(2025, 1, 1),
    maternity_ended: date | None = None,
    probation: date | None = None,
    roles: frozenset[str] | None = frozenset(),
    lodging: ServiceLodging | None = None,
    case: NaspiCase | None = None,
) -> tuple[list[tuple[str, Decimal | None]], set[str]]:
    """Return what a run decides on the notice.

    Returns:
        The reason and amount of each decision, and the issue codes.
    """
    result = domestic_month(
        ccnl_id,
        "BS",
        3,
        NoticeIndemnityEvent(_ENDED, maternity_leave_ended_on=maternity_ended),
        period=EmploymentPeriod(
            hired,
            _ENDED,
            cause,
            just_cause,
            probation_until=probation,
            naspi_case=case,
        ),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        roles=roles,
        lodging=lodging,
    )
    paid = [
        (d.reason_code, d.amount)
        for d in result.decisions
        if d.capability == "termination_notice"
        and d.reason_code != "not_withholding_agent"
    ]
    return paid, {i.code for i in result.issues}


def _due(amount: str) -> list[tuple[str, Decimal]]:
    return [("notice_indemnity_due", Decimal(amount))]


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_a_protected_resignation_owes_no_notice(ccnl_id: str) -> None:
    """Art. 25 c. 5, D.Lgs. 151/2001 art. 62: neither party owes the notice.

    Art. 62 does not give domestic work the dismissal indemnity of art. 55.
    """
    paid, issues = _notice(
        ccnl_id,
        TerminationCause.RESIGNATION,
        just_cause=None,
        case=NaspiCase.PROTECTED_MATERNITY,
    )

    assert paid == [("notice_not_owed_protected_resignation", Decimal(0))]
    assert "notice_just_cause_unknown" not in issues


@pytest.mark.parametrize(
    ("ccnl_id", "amount"),
    [(_LIVE_IN, "678.81"), (_REDUCED, "507.64"), (_HOURLY, "699.47")],
)
def test_a_protected_resignation_for_just_cause_keeps_the_indemnity(
    ccnl_id: str, amount: str
) -> None:
    """Art. 40 c. 6: the just cause of the worker owes the notice, 15 days."""
    paid, _ = _notice(
        ccnl_id,
        TerminationCause.RESIGNATION,
        just_cause=True,
        case=NaspiCase.PROTECTED_MATERNITY,
    )

    assert paid == _due(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "ended", "amount"),
    [
        (_LIVE_IN, "2026-02-08", "1357.62"),
        (_REDUCED, "2026-02-08", "1015.29"),
        (_HOURLY, "2026-02-08", "1398.94"),
        (_LIVE_IN, "2026-02-07", "678.81"),
        (_REDUCED, "2026-02-07", "507.64"),
        (_HOURLY, "2026-02-07", "699.47"),
    ],
)
def test_a_dismissal_soon_after_the_maternity_doubles_the_notice(
    ccnl_id: str, ended: str, amount: str
) -> None:
    """Art. 40 c. 2: "prima del trentunesimo giorno successivo", 30 days for 15.

    Dismissed on 10 March: the 30th day after a leave ended on 8 February,
    the 31st after one ended on the 7th.
    """
    leave_end = date.fromisoformat(ended)
    assert _notice(ccnl_id, maternity_ended=leave_end)[0] == _due(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "amount"),
    [(_LIVE_IN, "135.76"), (_REDUCED, "101.53"), (_HOURLY, "139.89")],
)
def test_a_worker_from_another_region_has_three_days_on_probation(
    ccnl_id: str, amount: str
) -> None:
    """Art. 12 c. 4: three days, 1357.62 x 3 / 30 = 135.76.

    None for another worker on probation (c. 3) nor for just cause; not
    knowing the roles leaves the indemnity out, with the fact asked.
    """
    role = frozenset({"first_hire_other_region"})
    nil = [("notice_not_owed_in_probation", Decimal(0))]

    assert _notice(ccnl_id, probation=_ENDED, roles=role)[0] == _due(amount)
    assert _notice(ccnl_id, probation=_ENDED)[0] == nil
    assert _notice(ccnl_id, probation=_ENDED, roles=role, just_cause=True)[0] == nil
    paid, issues = _notice(ccnl_id, probation=_ENDED, roles=None)
    assert paid == []
    assert "notice_probation_role_unknown" in issues


@pytest.mark.parametrize(
    ("ccnl_id", "hired", "amount"),
    [
        (_LIVE_IN, "2025-03-11", "1357.62"),
        (_HOURLY, "2025-03-11", "1398.94"),
        (_LIVE_IN, "2025-01-01", "2715.25"),
        (_HOURLY, "2025-01-01", "2797.88"),
    ],
)
def test_a_worker_housed_apart_has_thirty_or_sixty_days(
    ccnl_id: str, hired: str, amount: str
) -> None:
    """Art. 40 c. 3: 30 days up to a year of service, 60 beyond it.

    1253.19 x 13 / 12 x 2 = 2715.25.  A leave just ended doubles the terms of
    c. 1 alone.
    """
    start = date.fromisoformat(hired)
    assert _notice(ccnl_id, hired=start, lodging=_DWELLING)[0] == _due(amount)
    doubled = _notice(
        ccnl_id, hired=start, lodging=_DWELLING, maternity_ended=date(2026, 2, 8)
    )
    assert doubled[0] == _due(amount)
