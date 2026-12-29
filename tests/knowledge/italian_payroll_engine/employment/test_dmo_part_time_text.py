"""DMO arts. 85, 86 and 89: the added hours and the notice of the part time.

Testo Unico of 29 September 2025, PDF pp. 30-32.  Supplementary hours: the hourly
quota and "la maggiorazione forfettariamente e convenzionalmente determinata nella
misura del 35%, comprensiva di tutti gli istituti differiti".  Hours moved by an
elastic clause: "in misura non inferiore alla sola maggiorazione dell'1,5%"; hours
added: "36,5% (35%+1,5%)".  All on the retribuzione di fatto.  In place of the 1.5%
an allowance "pari ad almeno 155 euro non cumulabili, da corrispondere per quote
mensili, a decorrere dal 1° gennaio 2025".

Level IV on 20 of 40 hours, March 2026: the hour is 1,823.00 / 168 = 10.8512, ten
hours are 108.51.

- supplementary: 108.51 x 1.35 = 146.49;
- moved: 108.51 x 1.5% = 1.63, nothing with the allowance;
- added: 108.51 x 1.365 = 148.12, 146.49 with the allowance;
- the allowance is 155 / 12 = 12.92 a month, whole on a part time; 154 is below the
  least the parties may agree.

Art. 89 (p. 32): the notice of a part-time worker has "la stessa durata", "in giorni
di calendario", and runs "dal primo e dal sedicesimo giorno".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "dmo-federdistribuzione"


def _run(kind: OvertimeKind, allowance: str | None = None) -> PeriodResult:
    return commercio_run(
        OvertimeEvent(date(2026, 3, 10), Decimal(10), kind=kind),
        ccnl_id=_CCNL,
        level_code="IV",
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        elastic_clause_allowance=None if allowance is None else Decimal(allowance),
    )


@pytest.mark.census("dmo-federdistribuzione")
@pytest.mark.parametrize(
    ("kind", "allowance", "pay"),
    [
        (OvertimeKind.SUPPLEMENTARY, None, "146.49"),
        (OvertimeKind.ELASTIC_PLACEMENT, None, "1.63"),
        (OvertimeKind.ELASTIC_PLACEMENT, "155", "0"),
        (OvertimeKind.ELASTIC_INCREASE, None, "148.12"),
        (OvertimeKind.ELASTIC_INCREASE, "155", "146.49"),
    ],
    ids=["supplementary", "moved", "moved-allowance", "added", "added-allowance"],
)
def test_the_hours_of_the_part_time(
    kind: OvertimeKind, allowance: str | None, pay: str
) -> None:
    """35%, 1.5% and 36.5%; with the allowance nothing and 35%."""
    result = _run(kind, allowance)
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]

    assert sum(paid, Decimal(0)) == Decimal(pay)


@pytest.mark.census("dmo-federdistribuzione")
def test_the_allowance_in_place_of_the_premium() -> None:
    """155 a year by monthly quotas, whole on a part time."""
    result = _run(OvertimeKind.ELASTIC_PLACEMENT, "155")
    (quota,) = amounts(result, "allowance_indennita_clausole")

    assert quota.quantize(Decimal("0.01")) == Decimal("12.92")
    with pytest.raises(InvalidInputError):
        _run(OvertimeKind.ELASTIC_PLACEMENT, "154")


@pytest.mark.census("dmo-federdistribuzione")
def test_the_notice_of_art_89() -> None:
    """Calendar days from the 1st or the 16th; no band reads the hours."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.notice is not None

    assert work.notice.starts == "first_or_sixteenth"
    assert not any(
        b.weekly_hours_from or b.weekly_hours_below or b.working_days
        for b in work.notice.bands
    )
