"""Pulizia artigianato: the illness, the study hours, the recall, the fines.

CCNL of 18 September 2014, PDF pages.

- Art. 44 (p. 26): "fino al 100% della retribuzione globale netta comprensiva
  dell'indennità speciale [...] a partire dal 1° giorno di malattia", for 180 days
  of the calendar year.  The place is kept 9 months, 10 in 24 (pp. 25-26).
- Art. 14 (p. 7): 150 hours of study in three years.
- Art. 55 (p. 31): the recall to arms as the law pays it.
- Art. 47 (renewal of 2022, p. 25): "multa non superiore a 3 ore di retribuzione
  base", 1,304.97 / 173 x 3 = 22.63.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisciplinaryFineEvent,
    MilitaryRecallEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_ID = "pulizia-artigianato-confartigianato"


def _run(*events: WorkEvent, **worker: Any) -> PeriodResult:  # noqa: ANN401
    fields: dict[str, Any] = {"category": WorkerCategory.OPERAIO} | worker
    return commercio_run(*events, ccnl_id=_ID, level_code="5", **fields)


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}


def test_an_illness_from_the_first_day() -> None:
    """9 to 20 March 2026, eleven days of a 26th, 55.5485 each.

    Three waiting days whole, 166.64.  INPS pays half of the other eight, 222.20;
    the firm the rest to the net of 444.39: 444.39 - 222.20 / 0.9056 = 199.03.
    Here 0.9056 = 1 - 0.0919 INPS - 0.0025 FSBA (20 employees).
    """
    found = _items(_run(sickness_episode("s", date(2026, 3, 9), date(2026, 3, 20))))

    assert found["abs"] == Decimal("611.03")
    assert found["crnz"] == Decimal("166.64")
    assert found["inps"] == Decimal("222.20")
    assert found["intg"] == Decimal("199.03")


def test_a_check_that_does_not_find_the_worker() -> None:
    """Art. 44 (p. 25): the integration is lost for the days INPS does not pay.

    9 to 27 March, the first ten days to the 18th: no waiting days and nothing to
    the 18th, then eight days of a 26th, 444.39 - 222.20 / 0.9056 = 199.03.
    Here 0.9056 = 1 - 0.0919 INPS - 0.0025 FSBA (20 employees).
    """
    episode = replace(
        sickness_episode("s", date(2026, 3, 9), date(2026, 3, 27)),
        missed_check_on=date(2026, 3, 9),
    )
    found = _items(_run(episode))

    assert "crnz" not in found
    assert found["intg"] == Decimal("199.03")


def test_the_hundred_and_eightieth_day_of_the_year() -> None:
    """From 1 January the 180th day is 29 June: 30 June has no integration.

    The INPS indemnity ends that day too: the month is short of one 26th of
    1,444.26, 55.55, and holds what 29 days give.
    """
    whole, short = (
        _items(
            _run(
                sickness_episode("s", date(2026, 1, 1), last),
                month=6,
            )
        )
        for last in (date(2026, 6, 29), date(2026, 6, 30))
    )

    assert short["intg"] == whole["intg"]
    assert short["abs"] - whole["abs"] == Decimal("55.55")


def test_the_months_the_place_is_kept() -> None:
    """Nine months for one illness, ten in 24 months for more than one."""
    work = load_ccnl(_ID).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    (window,) = work.sickness_rules.comporto_windows

    assert work.sickness_rules.max_duration_days == 274
    assert (window.window_months, window.comporto_days) == (24, 304)


def _study(before: int) -> StudyPermitEvent:
    return StudyPermitEvent(
        date(2026, 3, 10), StudyPermitKind.RIGHT_TO_STUDY, Decimal(8), Decimal(before)
    )


def test_the_hours_of_study() -> None:
    """Eight hours to the 150th stay in the month; an hour past them is refused."""
    assert _run(_study(142)).period_gross == Decimal("1444.26")
    with pytest.raises(InvalidInputError, match="150 the CCNL pays"):
        _run(_study(143))


def test_a_month_of_recall_to_arms() -> None:
    """The month is not worked; INPS owes at least the pay and its extra month.

    1,444.26 + 1,356.09 / 12 = 1,557.27, the special allowance being no part of
    the tredicesima.  The run takes a twelfth of the whole month, 7.35 more.
    """
    found = _items(_run(MilitaryRecallEvent(date(2026, 3, 1), date(2026, 3, 31))))

    assert found["abs"] == Decimal("1444.26")
    assert found["inps"] >= Decimal("1557.27")


@pytest.mark.parametrize(
    ("fine", "withheld"), [("20", "20"), ("100", "22.63")], ids=["whole", "cut"]
)
def test_the_most_of_a_fine(fine: str, withheld: str) -> None:
    """Three hours of the tabellare, off the net pay."""
    result = _run(DisciplinaryFineEvent(date(2026, 3, 10), Decimal(fine)))

    assert result.period_gross == Decimal("1444.26")
    assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]
