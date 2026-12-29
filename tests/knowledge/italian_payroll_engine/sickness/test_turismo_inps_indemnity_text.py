"""Turismo, the INPS indemnity in hospital and of the seasonal workers.

2010 scan pp. 183-184. Art. 228 c. 1 a) (art. 278, same words): the indemnity
is "anticipata dal datore di lavoro al lavoratore con contratto a tempo
indeterminato"; c. 4: "se l'indennità stessa è riconosciuta dall'INPS in misura
ridotta, il datore di lavoro non è tenuto ad integrare la parte di indennità
non corrisposta dall'Istituto". Art. 178 c. 10 of the renewal of 2024, p. 54:
"Nei confronti delle lavoratrici assunte a tempo determinato per i lavori
stagionali, l'INPS provvede direttamente al pagamento delle prestazioni di
maternità"; the parental leave by D.Lgs. 151/2001 art. 34. INPS circ. 132/2021
point 2.3: in hospital "ai lavoratori non aventi familiari a carico,
l'indennità di malattia viene ridotta a 2/5 delle misure normali", the day of
the discharge whole.

Level 4 operaio, 1,660.69 a month (small hotels 1,653.98), sick from Monday 2 to
Sunday 15 March 2026.  A day is 1660.69 / 26 = 63.8727, and the INPS base of the
day 63.8727 + 1660.69 x 2 / 300 = 74.9440 (63.6146 + 11.0265 = 74.6411).

- Waiting days: 191.62 (190.84).
- INPS on the nine days from Thursday 5, no Sunday: 9 x 74.9440 x 50% = 337.25
  (335.89).
- In hospital from 2 to 10 March: 4 days at 20% and 5 at 50%, the discharge
  among them, each part rounded: 59.96 + 187.36 = 247.32 (59.71 + 186.60 = 246.31).
- The integration stays 57.43 (57.21), but for the cent of its two parts.

A maternity leave of the whole month: 31 x 80% x 1660.69 x 14 / 12 / 30 = 1,601.64.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    FixedTerm,
    NaspiExclusion,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("turismo-federalberghi")

_MONTH = {MAIN: Decimal("1660.69"), SMALL: Decimal("1653.98")}
_STAY = ((date(2026, 3, 2), date(2026, 3, 10)),)
_SEASONAL = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL)
_PEAK = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE, peak_period=True)
_ORDINARY = FixedTerm(
    renewals=0, naspi_exclusion=NaspiExclusion.NONE, peak_period=False
)
_UNSTATED = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)
_PAYER = "inps_seasonal_payer_unknown"
_DEPENDANTS = "sickness_dependants_unknown"


def _sick(
    ccnl: str,
    contract: Permanent | FixedTerm,
    stays: tuple[tuple[date, date], ...] = (),
    dependants: bool | None = None,
    *,
    based: bool = True,
) -> PeriodResult:
    base = InpsSicknessBase(
        theoretical_pay=_MONTH[ccnl], recurring_annual=Decimal(0), paid_days=26
    )
    episode = SicknessEpisode(
        "s",
        date(2026, 3, 2),
        date(2026, 3, 15),
        prior_worked_days=200,
        inps_recognized=True,
        inps_base=base if based else None,
        hospital_stays=stays,
        has_dependants=dependants,
    )
    worker = {"category": WorkerCategory.OPERAIO, "contract_type": contract}
    return run("regular", 3, ccnl=ccnl, events=(episode,), employment=worker)


def _paid(result: PeriodResult) -> dict[str, str]:
    return {
        i.item_id.rsplit("_", 1)[1]: str(i.amount)
        for i in result.pay_items
        if "_evt0_" in i.item_id and not i.item_id.endswith("_abs")
    }


def _notices(result: PeriodResult) -> list[tuple[str, bool]]:
    return [
        (i.code, i.blocks) for i in result.issues if i.code in {_PAYER, _DEPENDANTS}
    ]


@pytest.mark.parametrize(
    ("ccnl", "dependants", "inps", "integration", "notices"),
    [
        (MAIN, False, "247.32", "57.42", []),
        (SMALL, False, "246.31", "57.22", []),
        (MAIN, True, "337.25", "57.43", []),
        (MAIN, None, "337.25", "57.43", [(_DEPENDANTS, False)]),
    ],
    ids=[f"{MAIN}-alone", f"{SMALL}-alone", "dependants", "unstated"],
)
def test_the_reduction_in_hospital_stays_on_the_worker(
    ccnl: str,
    dependants: bool | None,
    inps: str,
    integration: str,
    notices: list[tuple[str, bool]],
) -> None:
    """Two fifths until the day before the discharge, the integration whole."""
    result = _sick(ccnl, Permanent(), _STAY, dependants)
    paid = _paid(result)
    assert (paid["inps"], paid["intg"]) == (inps, integration)
    assert _notices(result) == notices


@pytest.mark.parametrize(
    ("ccnl", "contract", "expected", "notices"),
    [
        (MAIN, _SEASONAL, {"crnz": "191.62", "intg": "57.43"}, []),
        (SMALL, _SEASONAL, {"crnz": "190.84", "intg": "57.21"}, []),
        (MAIN, _PEAK, {"crnz": "191.62", "intg": "57.43"}, []),
        (MAIN, _ORDINARY, {"crnz": "191.62", "inps": "337.25", "intg": "57.43"}, []),
        (
            MAIN,
            _UNSTATED,
            {"crnz": "191.62", "inps": "337.25", "intg": "57.43"},
            [(_PAYER, False)],
        ),
    ],
    ids=["seasonal", f"{SMALL}-seasonal", "peak", "ordinary", "unstated"],
)
def test_inps_pays_the_sickness_of_a_seasonal_worker(
    ccnl: str,
    contract: FixedTerm,
    expected: dict[str, str],
    notices: list[tuple[str, bool]],
) -> None:
    """The employer keeps the waiting days and the integration."""
    result = _sick(ccnl, contract)
    assert _paid(result) == expected
    assert _notices(result) == notices


def test_the_integration_of_a_seasonal_worker_asks_for_the_inps_base() -> None:
    """The employer does not advance the indemnity, but measures its part on it."""
    result = _sick(MAIN, _SEASONAL, based=False)
    assert [i.code for i in result.issues if i.fact == "inps_base"] == [
        "sickness_inps_base_unknown"
    ]


_BASE = InpsSicknessBase(Decimal("1660.69"), Decimal(0))
_MATERNITY = MaternityLeaveEvent(
    date(2026, 3, 1), date(2026, 7, 31), maternity_base_pay=_BASE
)
_PATERNITY = PaternityLeaveEvent(
    (date(2026, 3, 9), date(2026, 3, 10)), paternity_base_pay=_BASE
)
_PARENTAL = ParentalLeaveEvent(
    date(2026, 3, 9),
    date(2026, 3, 10),
    date(2025, 12, 1),
    ParentalLeaveTaken(0, 0, 0),
    parental_base_pay=_BASE,
)
_HOURLY = HourlyParentalLeaveEvent(
    tuple(LeaveHours(date(2026, 3, d), Decimal(4)) for d in (9, 10)),
    date(2025, 12, 1),
    ParentalLeaveTaken(0, 0, 0),
    Decimal(8),
    parental_base_pay=_BASE,
)
_VIOLENCE = GenderViolenceLeaveEvent(
    days=(date(2026, 3, 9), date(2026, 3, 10)),
    days_taken_before=Decimal(0),
    violence_base_pay=_BASE,
)


@pytest.mark.parametrize(
    ("event", "capability", "rate"),
    [
        (_MATERNITY, "maternity_leave", "1601.64"),
        (_PATERNITY, "paternity_leave", "129.16"),
        (_PARENTAL, "parental_leave", "103.33"),
        (_HOURLY, "parental_leave", "51.67"),
        (_VIOLENCE, "gender_violence_leave", "129.16"),
    ],
    ids=["maternity", "paternity", "parental", "hourly", "violence"],
)
@pytest.mark.parametrize(
    ("contract", "advanced", "notices"),
    [
        (Permanent(), True, []),
        (_SEASONAL, False, []),
        (_UNSTATED, True, [(_PAYER, False)]),
    ],
    ids=["permanent", "seasonal", "unstated"],
)
def test_inps_pays_the_leaves_of_a_seasonal_worker(
    event: WorkEvent,
    capability: str,
    rate: str,
    contract: Permanent | FixedTerm,
    advanced: bool,
    notices: list[tuple[str, bool]],
) -> None:
    """Two days of 64.5824, at 100% or 80%; two half days are one."""
    worker = {"category": WorkerCategory.IMPIEGATO, "contract_type": contract}
    result = run("regular", 3, events=(event,), employment=worker)
    (decision,) = (d for d in result.decisions if d.capability == capability)
    assert decision.inputs["indemnity"] == Decimal(rate)
    assert decision.inputs["indemnity_advanced"] == ("yes" if advanced else "no")
    assert _paid(result).get("inps") == (rate if advanced else None)
    assert _notices(result) == notices
