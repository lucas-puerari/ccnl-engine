"""One March 2026 payroll per public injury clause, with each possible payer.

Comparto Funzioni Centrali 2016-2018, p. 45 Art. 39: EUR 2,227.99 fixed,
4/30 deducted (297.07), 3/30 paid for waiting (222.80). Day four: 74.27,
less 2,227.99 / 156 x 36/6 x 13/12 x 60% = 55.70 if ordinarily insured.
Area Funzioni Centrali 2016-2018, pp. 27-28 Art. 21: EUR 5,001.62 fixed,
4/30 deducted (666.88), 3/30 paid (500.17). Day four: 166.71, less
5,001.62 / 165 x 40/6 x 13/12 x 60% = 131.36 if ordinarily insured.
Area Funzioni Locali 2016-2018, pp. 31-32 Art. 22: EUR 3,885.07 fixed,
4/30 deducted (518.01), 3/30 paid (388.51). Day four: 129.50, less
3,885.07 / 165 x 40/6 x 13/12 x 60% = 102.03 if ordinarily insured.

The manager examples use a stated 40-hour reference week and the bundle's
existing daily quota. DM 10 October 1985 Art. 2 (p. 1), "esclusa l'indennità
giornaliera per inabilità temporanea": no offset in State management.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.contribution.inail.types import InailCoverage
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_STAFF = "funzioni-centrali-aran"
_CENTRAL = "dirigenza-funzioni-centrali-aran"
_LOCAL = "dirigenza-funzioni-locali-aran"
_ORDINARY = Decimal(4)
_STATE = InailCoverage.STATE_MANAGED
_START = date(2026, 3, 2)
_END = date(2026, 3, 6)


def _run(
    agreement: str, position: Decimal | InailCoverage | None, injury: WorkInjuryEvent
) -> PeriodResult:
    """Calculate an injury in the March payroll.

    Returns:
        The payslip and closing accrual history.
    """
    level = {_STAFF: "FUNZIONARI", _CENTRAL: "SECONDA_FASCIA", _LOCAL: "DIRIGENTE"}
    return commercio_run(
        injury,
        ccnl_id=agreement,
        level_code=level[agreement],
        category=(
            WorkerCategory.IMPIEGATO
            if agreement == _STAFF
            else WorkerCategory.DIRIGENTE
        ),
        employer=EmployerProfile(Headcount(20), inail_rate=position),
        full_time_weekly_hours=WeeklyHours(Decimal(36 if agreement == _STAFF else 40)),
    )


@pytest.mark.parametrize(
    ("agreement", "deduction", "waiting", "target", "ordinary_offset"),
    [
        pytest.param(
            _STAFF,
            "297.07",
            "222.80",
            "74.27",
            "55.70",
            id=_STAFF,
            marks=pytest.mark.census(_STAFF),
        ),
        pytest.param(
            _CENTRAL,
            "666.88",
            "500.17",
            "166.71",
            "131.36",
            id=_CENTRAL,
            marks=pytest.mark.census(_CENTRAL),
        ),
        pytest.param(
            _LOCAL,
            "518.01",
            "388.51",
            "129.50",
            "102.03",
            id=_LOCAL,
            marks=pytest.mark.census(_LOCAL),
        ),
    ],
)
@pytest.mark.parametrize("position", [_ORDINARY, _STATE], ids=["ordinary", "state"])
def test_fixed_injury_pay_and_separate_history(
    agreement: str,
    deduction: str,
    waiting: str,
    target: str,
    ordinary_offset: str,
    position: Decimal | InailCoverage,
) -> None:
    """Check the payer, the employer lines and the actual sickness history."""
    result = _run(agreement, position, WorkInjuryEvent(_START, _END))
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    offset = Decimal(0) if position == _STATE else Decimal(ordinary_offset)
    assert decision.inputs["indemnity"] == offset
    assert decision.inputs["indemnity_advanced"] == "no"
    lines = {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }
    assert lines == {
        "abs": Decimal(deduction),
        "crnz": Decimal(waiting),
        "intg": Decimal(target) - offset,
    }
    assert result.closing_state.accrual.sickness_episodes == ()
    assert not any(i.capability == "workplace_injury" for i in result.issues)


@pytest.mark.census(_STAFF)
def test_unknown_position_does_not_waive_the_offset() -> None:
    """Silence preserves ordinary INAIL and flags the employer fact."""
    result = _run(_STAFF, None, WorkInjuryEvent(_START, _END))
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["indemnity"] == Decimal("55.70")
    (issue,) = [i for i in result.issues if i.capability == "workplace_injury"]
    assert issue.code == "injury_inail_position_unknown"
    assert issue.fact == "inail_rate"
    assert not issue.blocks


@pytest.mark.census(_LOCAL)
@pytest.mark.parametrize("end_day", [2, 3])
@pytest.mark.parametrize("position", [_ORDINARY, _STATE], ids=["ordinary", "state"])
def test_local_extension_requires_employer_review(
    end_day: int, position: Decimal | InailCoverage
) -> None:
    """Art. 20(2) p. 28 and Art. 22(1), (6) pp. 31-32: no automatic extension.

    March 1-2 are the last two paid days; March 3 adds 129.51 of deduction
    but no employer replacement. Ordinary INAIL still pays 127.54 per day.
    """
    injury = WorkInjuryEvent(date(2024, 9, 2), date(2026, 3, end_day))
    result = _run(_LOCAL, position, injury)
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    extension = end_day == 3
    assert decision.inputs["deduction"] == Decimal("388.51" if extension else "259.00")
    assert decision.inputs["integration"] == Decimal(
        "259.00" if position == _STATE else "3.92"
    )
    assert decision.inputs["indemnity"] == (
        Decimal(0) if position == _STATE else Decimal("127.54") * end_day
    )
    assert [i.code for i in result.issues if i.capability == "workplace_injury"] == (
        ["injury_top_up_open"] if extension else []
    )
