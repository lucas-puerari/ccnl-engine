"""Chimica affini PMI: what the tanneries (concia) have of their own.

The notes of arts. 16, 21 and 63 (CCNL 17 December 2009, PDF pp. 136, 149, 266) send
them to the CCNL of 5 October 2006 (CNEL deposit 3730).

Annex 8, ferie.  Operai: "4 settimane + 3 giorni" past ten years, "4 settimane + 4
giorni" past eighteen; the others "4 settimane + 4 giorni", then "5 settimane".  In days
of a week of five: 20, 23, 24 and 20, 24, 25.  The Chimica: 20, 23, 25 and 20, 25, with
27 for who was hired by 31 July 1990.  The renewal of 26 July 2016 (p. 8) moves the
limits of art. 21 by 12 months from 2017; those of the annex stay, a reading declared.
At the end of the employment, level D with five scatti of 13.94, a day is 2,336.70 x 7.5
/ 175 = 100.1443.  September matures a twelfth of the year: of 20 days 166.91, of 23
191.94, of 24 200.29, of 25 208.63, of 27 225.32.

Annex 10, discontinuous workers.  "Quote orarie maggiorate del 10% le ore comprese
rispettivamente tra le 48 e le 60 settimanali o quelle tra le 45 e 54 settimanali".
Level B, 1,830.43 / 175 = 10.4596: the ordinary hour 10.46, at 10% 11.51, at the 30% of
art. 17 13.60.

Annex 12, TFR.  The list of art. 63 without "aumenti di merito".  Level D with 100.00 of
merit: 2,267.00 / 13.5 = 167.93 for a tannery, 2,367.00 / 13.5 = 175.33 for the Chimica.
The worker's 0.5% on 2,267.00 + 100.00 + 12.92 (perequativo) = 2,380 is 11.90: 156.03
and 163.43.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from italian_payroll_engine.leave.balance.models import LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(_run, 9, ccnl="chimica-affini-pmi-unionchimica")
_DISCONTINUOUS = frozenset({"discontinuo"})


@pytest.mark.parametrize(
    ("category", "hired", "tannery", "chimica"),
    [
        pytest.param(
            WorkerCategory.OPERAIO, 2016, "191.94", "166.91", id="operaio-11th"
        ),
        pytest.param(WorkerCategory.OPERAIO, 2012, "191.94", "191.94", id="operaio-14"),
        pytest.param(
            WorkerCategory.OPERAIO, 2008, "200.29", "191.94", id="operaio-19th"
        ),
        pytest.param(WorkerCategory.OPERAIO, 2005, "200.29", "208.63", id="operaio-21"),
        pytest.param(
            WorkerCategory.IMPIEGATO, 2016, "200.29", "166.91", id="impiegato-11th"
        ),
        pytest.param(
            WorkerCategory.IMPIEGATO, 2012, "200.29", "208.63", id="impiegato-14"
        ),
        pytest.param(
            WorkerCategory.IMPIEGATO, 2008, "208.63", "208.63", id="impiegato-19th"
        ),
        pytest.param(
            WorkerCategory.IMPIEGATO, 2005, "208.63", "208.63", id="impiegato-21"
        ),
        pytest.param(
            WorkerCategory.IMPIEGATO, 1989, "208.63", "225.32", id="impiegato-1989"
        ),
    ],
)
def test_the_ferie_of_a_tannery(
    category: WorkerCategory, hired: int, tannery: str, chimica: str
) -> None:
    """The twelfth of September, paid at the end of the employment."""
    none_left = LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(0), Decimal(0))
    ends = partial(
        run,
        level="D",
        category=category,
        hired=date(hired, 1, 1),
        ended=date(2026, 9, 30),
        leave=(none_left,),
    )

    assert [
        paid(ends(subsector=sector), "leave_ferie_2026-09-regular")
        for sector in ("concia", "chimica")
    ] == [Decimal(tannery), Decimal(chimica)]


@pytest.mark.parametrize(
    ("week", "in_week", "tannery", "chimica"),
    [
        pytest.param(45, 45, "11.51", "10.46", id="45-hours-46th"),
        pytest.param(45, 48, "11.51", "11.51", id="45-hours-49th"),
        pytest.param(45, 54, "13.60", "11.51", id="45-hours-55th"),
        pytest.param(42, 44, "10.46", "10.46", id="42-hours-45th"),
        pytest.param(46, 46, "10.46", "10.46", id="46-hours-47th"),
        pytest.param(48, 48, "11.51", "11.51", id="48-hours-49th"),
        pytest.param(48, 54, "11.51", "11.51", id="48-hours-55th"),
        pytest.param(48, 60, "13.60", "13.60", id="48-hours-61st"),
    ],
)
def test_an_hour_of_a_discontinuous_worker(
    week: int, in_week: int, tannery: str, chimica: str
) -> None:
    """One hour past the worker's own week, after ``in_week`` hours."""
    hour = OvertimeEvent(
        date(2026, 9, 10),
        Decimal(1),
        weekly_hours_before=Decimal(in_week),
        daily_hours_before=Decimal(8),
    )
    works = partial(
        run,
        hour,
        level="B",
        week=(week, week),
        roles=_DISCONTINUOUS,
        hired=date(2026, 1, 1),
    )

    assert [
        paid(works(subsector=sector), "_evt0") for sector in ("concia", "chimica")
    ] == [Decimal(tannery), Decimal(chimica)]


@pytest.mark.parametrize(
    ("subsector", "tfr"),
    [("concia", "156.03"), ("chimica", "163.43"), (None, "163.43")],
)
def test_the_merit_in_the_tfr(subsector: str | None, tfr: str) -> None:
    """The tannery pays the 100.00 and leaves it out of the TFR."""
    merit = IndividualElement("aumento_di_merito", Decimal(100))
    month = run(
        level="D", hired=date(2026, 1, 1), elements=(merit,), subsector=subsector
    )

    assert paid(month, "aumento_di_merito_2026-09-regular") == Decimal(100)
    assert paid(month, "tfr_2026-09-regular") == Decimal(tfr)


@pytest.mark.parametrize("roles", [frozenset(), _DISCONTINUOUS])
@pytest.mark.parametrize(
    ("subsector", "noticed"),
    [(None, 1), ("chimica", 0), ("coibentazione", 0), ("concia", 0)],
)
def test_who_states_the_sector_sees_no_notice(
    roles: frozenset[str], subsector: str | None, noticed: int
) -> None:
    """Once a run, naming the field and the annexes; the month is paid the same."""
    month = run(level="B", hired=date(2026, 1, 1), roles=roles, subsector=subsector)
    notices = [i for i in month.issues if i.code == "subsector_default"]

    assert paid(month, "base_salary_2026-09-regular") == Decimal("1830.43")
    assert (
        month.limitations
        == run(
            level="B", hired=date(2026, 1, 1), roles=roles, subsector="chimica"
        ).limitations
    )
    assert [n.blocks for n in notices] == [False] * noticed
    assert all("EmployerProfile.subsector" in n.message for n in notices)
    assert all("annexes 8, 10 and 12 of the CCNL" in n.message for n in notices)
