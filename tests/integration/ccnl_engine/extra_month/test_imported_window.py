"""The quattordicesima of a window imported from another payroll.

Commercio level 4, taken over on 31 March 2026 with the window of the June
quattordicesima imported.  The ratei the import states replace the months
the rule counts up to its day; the weight it records is a weight of those
ratei, and the days the engine records after it count on both sides.

- One rateo imported, weighing one: April to June make four ratei at full
  time, 594.58, with or without the weight.
- Three ratei imported, May suspended: five ratei, 743.23, as a window
  counted from January with the same absence.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollEngine
from ccnl_engine.events import AbsenceEvent
from ccnl_engine.extra_month.balance.models import ExtraMonthWindow
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind
from ccnl_engine.inputs import InpsBaseYtd, OpeningBalances, PaymentId
from tests.knowledge.ccnl_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)
from tests.knowledge.ccnl_engine.paths import four_paths

_MAY = AbsenceEvent(
    event_date=date(2026, 5, 1),
    end_date=date(2026, 5, 31),
    hours=Decimal(140),
    hourly_rate=Decimal(10),
    suspends_accrual=True,
)


def _imported(matured: int, weighted: Decimal | None) -> object:
    window = ExtraMonthWindow(
        ExtraMonthKind.FOURTEENTH,
        2026,
        date(2026, 3, 31),
        Decimal(matured),
        weighted=weighted,
    )
    return PayrollEngine.bundled().import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            payments=tuple(
                PaymentId.parse(f"2026-0{m}-regular@2026-0{m}-28") for m in (1, 2, 3)
            ),
            inps_bases=(InpsBaseYtd(2026, Decimal(6000), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
            extra_month_windows=(window,),
        )
    )


@pytest.mark.parametrize(
    ("matured", "weighted", "absent", "gross"),
    [
        (1, Decimal(1), False, Decimal("594.58")),
        (1, None, False, Decimal("594.58")),
        (3, None, True, Decimal("743.23")),
        (3, Decimal(3), True, Decimal("743.23")),
    ],
    ids=["weighted", "unweighted", "absent", "absent-weighted"],
)
def test_the_imported_ratei_are_paid_once(
    matured: int, weighted: Decimal | None, absent: bool, gross: Decimal
) -> None:
    """The quattordicesima on the four paths, with the same state."""
    periods = {5: replace(RESIDENT_ALGHERO, events=(_MAY,))} if absent else None
    plan = year(
        commercio_l4(),
        opening_state=_imported(matured, weighted),  # type: ignore[arg-type]
        **({"periods": periods} if periods else {}),
    )
    paths = four_paths(plan, "2026-06-fourteenth")

    assert set(paths.gross().values()) == {gross}
    summaries = paths.summaries()
    assert all(s == summaries["competence"] for s in summaries.values())
