"""FIPE: INPS pays the sickness and the maternity of a seasonal worker.

Art. 190 c. 3 a) of the 2018 text, p. 134: the indemnity "è anticipata dal datore
di lavoro al lavoratore con contratto a tempo indeterminato".  Art. 199 c. 10 of
the renewal of 2024, p. 21: "Nei confronti delle lavoratrici assunte a tempo
determinato per i lavori stagionali, l'Inps provvede direttamente al pagamento
delle prestazioni di maternità".

Level 4 operaio, 1,652.69 a month, sick from Monday 2 to Sunday 15 March 2026:
three waiting days, 190.70, the employer's; nine days of INPS at 80% of 63.565 +
1,652.69 x 2 / 300 = 74.5829, 537.00, on the payslip of a permanent worker only.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    InpsSicknessBase,
    MaternityLeaveEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    FixedTerm,
    NaspiExclusion,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, MAIN, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

_SEASONAL = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL)
_CASES = pytest.mark.parametrize(
    ("ccnl", "contract", "advanced"),
    [
        (MAIN, Permanent(), True),
        (MAIN, _SEASONAL, False),
        (CATERING, _SEASONAL, False),
    ],
    ids=[f"{MAIN}-permanent", f"{MAIN}-seasonal", f"{CATERING}-seasonal"],
)


def _run(ccnl: str, contract: Permanent | FixedTerm, event: WorkEvent) -> PeriodResult:
    worker = {"category": WorkerCategory.OPERAIO, "contract_type": contract}
    return run(3, ccnl=ccnl, events=(event,), employment=worker)


def _paid(result: PeriodResult, part: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.endswith(f"_evt0_{part}")]


@_CASES
def test_inps_pays_the_sickness_of_a_seasonal_worker(
    ccnl: str, contract: Permanent | FixedTerm, advanced: bool
) -> None:
    """The waiting days stay with the employer."""
    episode = SicknessEpisode(
        "s",
        date(2026, 3, 2),
        date(2026, 3, 15),
        prior_worked_days=200,
        inps_recognized=True,
        inps_base=InpsSicknessBase(
            theoretical_pay=Decimal("1652.69"),
            recurring_annual=Decimal(0),
            paid_days=26,
        ),
    )
    result = _run(ccnl, contract, episode)
    assert _paid(result, "crnz") == [Decimal("190.70")]
    assert _paid(result, "inps") == ([Decimal("537.00")] if advanced else [])


@_CASES
def test_inps_pays_the_maternity_of_a_seasonal_worker(
    ccnl: str, contract: Permanent | FixedTerm, advanced: bool
) -> None:
    """The indemnity of a seasonal worker is not on the payslip."""
    leave = MaternityLeaveEvent(
        date(2026, 3, 1),
        date(2026, 7, 31),
        maternity_base_pay=InpsSicknessBase(
            Decimal("1652.69"), Decimal(0), paid_days=26
        ),
    )
    result = _run(ccnl, contract, leave)
    (decision,) = (d for d in result.decisions if d.capability == "maternity_leave")
    assert decision.inputs["indemnity_advanced"] == ("yes" if advanced else "no")
    assert bool(_paid(result, "inps")) is advanced
