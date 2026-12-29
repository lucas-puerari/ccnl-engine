"""Area Meccanica artigianato: notice in Odontotecnica, Orafi and Restauro.

Odontotecnica art. 91 (EBNA p. 232): 45, 50, 60 calendar days for 1S, 1 and 2, 25, 40,
45 for 3 and 4, 8, 12, 18 for 5 and 6; impiegati art. 99 (p. 242): from a month and
a half to two and a half.  Orafi arts. 75 and 80 (pp. 212, 222) as the
metalmeccanica sector.  Restauro art. 81 (signed text pp. 132-133): Quadro Super and
Quadro 3 months, 1 two months and two weeks, 2 and 3 two months, 4 and 5 a month and
two weeks, 6 one month, whatever the service.

Dismissed on 31 March 2026 with no notice: the pay of the month, thirteenth
included (x 13 / 12), for the months and the days over 30.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    crafts_run,
    posted,
)

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_END = date(2026, 3, 31)
_OPERAIO = WorkerCategory.OPERAIO
_IMPIEGATO = WorkerCategory.IMPIEGATO
_QUADRO = WorkerCategory.QUADRO


@pytest.mark.parametrize(
    ("sector", "level", "category", "hired", "month", "notice"),
    [
        ("odontotecnica", "1", _OPERAIO, 2023, "1994.68", "1.5"),
        ("odontotecnica", "1", _OPERAIO, 2010, "2114.48", "2"),
        ("odontotecnica", "4", _OPERAIO, 2010, "1683.20", "1.5"),
        ("odontotecnica", "1S", _IMPIEGATO, 2010, "2349.55", "2.5"),
        ("odontotecnica", "4", _IMPIEGATO, 2023, "1603.84", "1"),
        ("odontotecnica", "4", _IMPIEGATO, 2010, "1683.20", "2"),
        ("orafi", "2", _IMPIEGATO, 2023, "1969.53", "1.5"),
        ("restauro", "1QS", _QUADRO, 2023, "2837.42", "3"),
        ("restauro", "1Q", _QUADRO, 2018, "2956.24", "3"),
        ("restauro", "3", _OPERAIO, 2023, "1872.98", "2"),
    ],
)
def test_the_months_of_the_notice(
    sector: str,
    level: str,
    category: WorkerCategory,
    hired: int,
    month: str,
    notice: str,
) -> None:
    """The month is the minimum, the increments and the fixed allowance."""
    paid = _dismissed(sector, level, category, hired)
    due = Decimal(month) * Decimal(notice) * 13 / 12
    assert paid == due.quantize(Decimal("0.01"))


@pytest.mark.parametrize(
    ("sector", "level", "category", "hired", "paid"),
    [
        # 1643.52 + 19.84, 40 days: x 4 / 3 x 13 / 12.
        ("odontotecnica", "4", _OPERAIO, 2018, "2402.63"),
        # The sixth pays the fifth after 10 months: (1517.02 + 18.14) x 8 / 30.
        ("odontotecnica", "6", _OPERAIO, 2023, "443.49"),
        # 1682.95 x 25 / 30 x 13 / 12.
        ("orafi", "4", _OPERAIO, 2023, "1519.33"),
        # 2615.50 x (2 + 14 / 30) x 13 / 12.
        ("restauro", "1", _IMPIEGATO, 2023, "6989.20"),
        # 1845.27 x (1 + 14 / 30) x 13 / 12.
        ("restauro", "4", _OPERAIO, 2023, "2931.93"),
        # The sixth is the fifth after 24 months, notice included: 1729.51.
        ("restauro", "6", _OPERAIO, 2023, "2748.00"),
    ],
)
def test_the_days_of_the_notice(
    sector: str, level: str, category: WorkerCategory, hired: int, paid: str
) -> None:
    """Calendar days over 30, two weeks being 14."""
    assert _dismissed(sector, level, category, hired) == Decimal(paid)


def _dismissed(
    sector: str, level: str, category: WorkerCategory, hired: int
) -> Decimal:
    """Return the notice indemnity of a dismissal of 31 March 2026.

    Returns:
        The amount of the event.
    """
    period = EmploymentPeriod(
        date(hired, 1, 1),
        _END,
        ended_by=TerminationCause.DISMISSAL,
        just_cause=False,
    )
    result = crafts_run(
        NoticeIndemnityEvent(_END),
        sector=sector,
        level=level,
        category=category,
        employment_period=period,
    )
    return posted(result)["evt0"]
