"""Informatica PMI (Unimatica): an illness that starts in the notice worked.

Text signed on 9 July 2018, p. 77: "Se il lavoratore cade ammalato mentre
presta la propria opera durante il periodo di preavviso, il datore di lavoro
[...] corrisponderà la normale retribuzione per le ore lavorative mancanti al
compimento del periodo di preavviso, con la detrazione di quanto è dovuto, per
i giorni stessi, dall'INPS".

Level 5, 2,105.47 a month, a day of work 97.175.  The illness of Monday 8 June
2026 to Tuesday 30, the last day of the notice, takes off 17 days, 1,651.98.
For an operaio INPS pays 712.60 from the fourth day:

- in the notice the firm adds the rest, 939.38, as a gross amount, after no
  sick day as after nine illnesses of 28 days (252) or fourteen (392);
- out of it the firm tops up to the net pay: 712.60 / (1 - 9.49%) = 787.31 is
  set against 1,360.45, so 573.14 and the three waiting days, 291.53;
- past day 180 the half does not add to INPS: half the waiting days, 145.77;
- past the twelve months nothing.

An impiegato has no INPS sick pay: the whole 1,651.98 in the notice.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CODE = "sickness_during_notice_unstated"
_END = date(2026, 6, 30)

pytestmark = pytest.mark.census("informatica-pmi-unimatica")


def _run(
    during_notice: bool | None,
    earlier: int = 0,
    category: WorkerCategory = OPERAIO,
    ended: date | None = _END,
    ended_by: TerminationCause = TerminationCause.DISMISSAL,
    *,
    just_cause: bool = False,
    ccnl: str = "informatica-pmi-unimatica",
    level: str = "5",
) -> PeriodResult:
    starts = [date(2024, 1, 8) + timedelta(days=35 * n) for n in range(earlier)]
    return run(
        6,
        SicknessEpisode(
            "last",
            date(2026, 6, 8),
            _END,
            during_notice=during_notice,
            hospital_stays=(),
        ),
        ccnl=ccnl,
        level=level,
        category=category,
        hired=date(2020, 1, 1),
        week=(39, 39),
        ended=ended,
        ended_by=ended_by,
        just_cause=just_cause,
        earlier=tuple(
            SicknessEpisode(
                f"e{n}",
                first,
                first + timedelta(days=27),
                hospital_stays=(),
                serious_illness=False,
                excluded_comporto_days=(),
            )
            for n, first in enumerate(starts)
        ),
    )


def _firm(result: PeriodResult) -> Decimal:
    return sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.endswith(("_evt0_intg", "_evt0_crnz"))
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("category", "during_notice", "earlier", "expected"),
    [
        pytest.param(OPERAIO, True, 0, "939.38", id="operaio"),
        pytest.param(OPERAIO, True, 9, "939.38", id="operaio-past-180-days"),
        pytest.param(OPERAIO, True, 14, "939.38", id="operaio-past-the-comporto"),
        pytest.param(OPERAIO, False, 0, "864.67", id="operaio-no-notice"),
        pytest.param(OPERAIO, False, 9, "145.77", id="operaio-no-notice-past-180"),
        pytest.param(OPERAIO, False, 14, "0.00", id="operaio-no-notice-past-all"),
        pytest.param(IMPIEGATO, True, 9, "1651.98", id="impiegato-past-180-days"),
        pytest.param(IMPIEGATO, False, 9, "826.00", id="impiegato-no-notice"),
    ],
)
def test_the_pay_of_an_illness_of_the_notice(
    category: WorkerCategory, during_notice: bool, earlier: int, expected: str
) -> None:
    """The normal pay less INPS, whatever the days sick before."""
    result = _run(during_notice, earlier, category)

    assert _firm(result) == Decimal(expected)
    assert _CODE not in {i.code for i in result.issues}
    beyond = "sickness_beyond_comporto" in {i.code for i in result.issues}
    assert beyond == (earlier == 14 and not during_notice)


@pytest.mark.parametrize(
    ("facts", "asked"),
    [
        pytest.param({}, True, id="dismissal"),
        pytest.param({"ended_by": TerminationCause.RESIGNATION}, True, id="resigned"),
        pytest.param({"just_cause": True}, False, id="just-cause"),
        pytest.param({"ended_by": TerminationCause.DEATH}, False, id="death"),
        pytest.param({"ended": None}, False, id="employment-goes-on"),
        pytest.param(
            {"ccnl": "metalmeccanico-federmeccanica", "level": "C3"},
            False,
            id="ccnl-without-the-clause",
        ),
    ],
)
def test_the_run_asks_when_a_notice_may_run(
    facts: dict[str, object], asked: bool
) -> None:
    """An unstated fact pays the ordinary treatment, and says so."""
    result = _run(None, **facts)  # type: ignore[arg-type]

    found = [i for i in result.issues if i.code == _CODE]
    assert bool(found) == asked
    assert not any(i.blocks for i in found)
    if asked:
        assert _firm(result) == Decimal("864.67")


def test_another_ccnl_pays_its_ordinary_treatment() -> None:
    """The fact changes nothing without a clause that reads it."""
    other = {"ccnl": "metalmeccanico-federmeccanica", "level": "C3"}

    assert _firm(_run(True, **other)) == _firm(_run(False, **other))  # type: ignore[arg-type]
