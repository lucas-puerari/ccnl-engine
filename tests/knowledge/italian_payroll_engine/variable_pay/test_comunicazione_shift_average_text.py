"""Area comunicazione: the premiums of the shifts in the institutes.

Signed text of 2018, art. 34 (p. 31): "Le maggiorazioni per lavoro a turno [...],
salvo i casi in cui le stesse siano state corrisposte per prestazioni occasionali,
saranno computate nei vari istituti contrattuali [...]: per la tredicesima mensilità e
la gratifica natalizia, in base alla media maturata nell'anno".  The bases of the
others are the pay in fact: "mensilità globale di fatto" (art. 61, p. 52), "paga
globale di fatto" (art. 62), "retribuzione di fatto netta" (art. 44, p. 43).

Eight third shifts a month at level 4 in March 2026: 8 x 8 x 1,808.56 / 156 x 24% =
178.08.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import (
    InpsSicknessBase,
    MaternityLeaveEvent,
    NoticeIndemnityEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan, issues

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_AVERAGE = Decimal("178.08")
_HIRED = date(2020, 1, 1)
_FIRST, _LAST = date(2026, 3, 2), date(2026, 3, 31)
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_ILL = SicknessEpisode(
    "ill",
    _FIRST,
    _LAST,
    hospital_stays=(),
    serious_illness=False,
    excluded_comporto_days=(),
    inps_base=InpsSicknessBase(Decimal("1808.56"), Decimal(0)),
)


def _more(*events: WorkEvent, **worker: Any) -> Decimal:  # noqa: ANN401
    """Return what the average adds to the gross pay of a run.

    Returns:
        The run with the average less the one with none.
    """
    fields: dict[str, Any] = {"hired": _HIRED} | worker
    paid, none = (
        artisan(
            *events,
            facts=PeriodFacts(shift_premium_average=average),
            **fields,
        ).period_gross
        for average in (_AVERAGE, Decimal(0))
    )
    return paid - none


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
def test_the_thirteenth_holds_the_average_of_the_year(category: WorkerCategory) -> None:
    """Whole in December."""
    run = PayrollRun.thirteenth(2026, 12)

    assert _more(category=category, month=12, run=run) == _AVERAGE


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
@pytest.mark.parametrize(
    ("away", "more"),
    [
        (_ILL, "178.08"),
        (WorkInjuryEvent(_FIRST, _LAST), "171.23"),
        (MaternityLeaveEvent(date(2026, 2, 1), date(2026, 6, 30)), "178.08"),
    ],
    ids=["sickness", "injury", "maternity"],
)
def test_an_absence_is_paid_on_the_average(
    away: WorkEvent, more: str, category: WorkerCategory
) -> None:
    """A month away; 25 days of 26 for the injury, whose first day is of work."""
    assert _more(away, category=category) == Decimal(more)


def test_the_notice_and_the_end_hold_the_average() -> None:
    """25 working days, 25 x 8 / 173 of 178.08 x 13 / 12: 223.03.

    Beside them six twelfths of the thirteenth, 89.04, and the ferie left, 19.56.
    """
    end = date(2026, 6, 30)
    period = EmploymentPeriod(_HIRED, end, TerminationCause.DISMISSAL, just_cause=False)
    more = _more(NoticeIndemnityEvent(end), month=6, employment_period=period)

    assert more == Decimal("223.03") + Decimal("89.04") + Decimal("19.56")


def test_a_month_of_work_pays_the_shifts_as_such() -> None:
    """The average is of the institutes, the worked shifts are events."""
    assert _more(month=5) == 0


def test_a_worker_on_shifts_is_asked_for_the_average() -> None:
    """Never a lower thirteenth in silence."""
    run = PayrollRun.thirteenth(2026, 12)

    assert "shift_premium_average_unknown" in issues(
        artisan(hired=_HIRED, month=12, run=run, weekly_shifts=10)
    )
