"""Commercio, operatori di vendita: the diaria fissa in the pay of an illness.

Protocol art. 12 (2026 text, PDF p. 498): "Per il trattamento economico
durante il periodo di malattia o di infortunio si fa riferimento alla
retribuzione di fatto", full and then "di mezza retribuzione mensile"; art. 11
(PDF p. 497): "La diaria fissa costituirà ad ogni effetto per il 50% parte
integrante della retribuzione", for the istituti riflessi.  The text does not
list them: that the illness is one is the reading more favourable to the
worker.

By hand, OV1, 1,717.04 a month (1,187.00 and 530.04), a day 1/26.

Average diaria 1,000, half 500.  Sick from Monday 2 to Friday 6 March 2026:
three waiting days, 2,217.04 x 3 / 26 = 255.81 (198.12 without the diaria);
two days INPS pays 50% of 132.08 = 66.04, topped up to 132.08 + 500 x 2 / 26 =
170.54: 104.50 (66.04 without).

Average 3,000, half 1,500.  Sick since 1 October 2025, March is past the 152
days of full pay: 1,717.04 + 1,500 = 3,217.04, half 1,608.52, less the INPS
66.66% of 1,717.04, 1,144.58, which has its own 180 days in 2026: 463.94.
Nothing without the diaria, the half pay being below the INPS.

Injured on 9 January 2026, the INAIL day is 68.1365 x 14 / 12 for the 13th
and 14th, without rounding it. Average 1,000: January, two waiting days
2,217.04 x 2 / 26 = 170.54 (132.08 without); March, 60% of 31 days is
1,478.56. The top-up is 2,217.04 - 1,478.56 = 738.48 (238.48 without).
Average 3,000, July at half pay: 3,217.04 / 2 = 1,608.52 is below INAIL's
75% of 31 days, 1,848.20, so there is no top-up.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("commercio-confcommercio")

_HIRED = date(2025, 1, 1)
_WEEK = SicknessEpisode("week", date(2026, 3, 2), date(2026, 3, 6))
_LONG = SicknessEpisode("long", date(2025, 10, 1), date(2026, 3, 31))
_INJURY = WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31))
_NOTICE = "agreed_diaria_average_unknown"


def _run(
    month: int, event: WorkEvent, average: Decimal | None, *others: WorkEvent
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="OV1",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event, *others), agreed_diaria_average=average),
        )
    )


def _lines(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


@pytest.mark.parametrize(
    ("average", "expected"),
    [
        (0, {"abs": "330.20", "crnz": "198.12", "inps": "66.04", "intg": "66.04"}),
        (1000, {"abs": "330.20", "crnz": "255.81", "inps": "66.04", "intg": "104.50"}),
    ],
    ids=["no-diaria", "diaria"],
)
def test_a_sickness_at_full_pay(average: int, expected: dict[str, str]) -> None:
    """The waiting days and the top-up grow; the INPS and the deduction do not."""
    lines = _lines(_run(3, _WEEK, Decimal(average)))

    assert lines == {k: Decimal(v) for k, v in expected.items()}


@pytest.mark.parametrize(
    ("average", "expected"),
    [(0, None), (3000, "463.94")],
    ids=["no-diaria", "diaria"],
)
def test_a_sickness_at_half_pay(average: int, expected: str | None) -> None:
    """Half of the whole pay less the INPS, which stays 1,144.58."""
    lines = _lines(_run(3, _LONG, Decimal(average)))

    assert (lines["abs"], lines["inps"]) == (Decimal("1717.04"), Decimal("1144.58"))
    assert lines.get("intg") == (None if expected is None else Decimal(expected))


@pytest.mark.parametrize(
    ("month", "average", "line", "expected"),
    [
        (1, 0, "crnz", "132.08"),
        (1, 1000, "crnz", "170.54"),
        (3, 0, "intg", "238.48"),
        (3, 1000, "intg", "738.48"),
        (7, 1000, "intg", None),
        (7, 3000, "intg", None),
    ],
)
def test_an_injury(month: int, average: int, line: str, expected: str | None) -> None:
    """The waiting days, the full and the half pay, the INAIL set against them."""
    amount = _lines(_run(month, _INJURY, Decimal(average))).get(line)

    assert amount == (None if expected is None else Decimal(expected))


@pytest.mark.parametrize(("month", "event"), [(3, _WEEK), (3, _INJURY)])
def test_an_unstated_average_pays_none_and_is_noticed(
    month: int, event: SicknessEpisode | WorkInjuryEvent
) -> None:
    """The lines of a zero average, with a notice that does not block."""
    unstated, zero = _run(month, event, None), _run(month, event, Decimal(0))

    assert _lines(unstated) == _lines(zero)
    (notice,) = (i for i in unstated.issues if i.code == _NOTICE)
    assert notice.blocks is False
    assert _NOTICE not in {i.code for i in zero.issues}
