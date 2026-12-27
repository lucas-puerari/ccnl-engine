"""Operai agricoli e florovivaisti: rights that last through an absence.

- Art. 41 (renewal of 28 May 2026, PDF p. 25): the national holidays are due "anche
  se detti lavoratori siano sospesi dal lavoro", the midweek ones "entro le prime due
  settimane dalla sospensione".
- Art. 50 (p. 29): the value of the lodging not granted counts "ai fini del calcolo
  della tredicesima e quattordicesima mensilità e del trattamento di fine rapporto".
- Allegato 15 (CCNL of 23 May 2022, PDF p. 152): the contributions to Agrifondo are
  due "anche in caso di mancata prestazione lavorativa dovuta a malattia, nell'ambito
  del periodo di comporto, infortunio, astensione obbligatoria per maternità".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun
from ccnl_engine.events import (
    AbsenceEvent,
    MaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from ccnl_engine.inputs import IndividualElement, PensionFundEnrolment
from tests.knowledge.ccnl_engine.employment.agri_builders import agri_run, posted

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_FIRST, _LAST = date(2026, 9, 1), date(2026, 9, 30)


def test_a_holiday_of_a_suspended_worker() -> None:
    """Suspended from 3 to 30 June: 1 June and 2 June stay, 1,432.17 x 2 / 26 = 110.17.

    The 24 days taken off leave the holiday out: 1,432.17 / 26 x 24 = 1,322.00.
    """
    stop = AbsenceEvent(
        date(2026, 6, 3), D(156), end_date=date(2026, 6, 30), working_days=24
    )
    found = posted(agri_run(stop, month=6))

    assert found["base_salary"] + found["seniority"] == D("1432.17")
    assert found["evt0"] == D("1322.00")


@pytest.mark.parametrize(
    ("run", "month"),
    [
        (PayrollRun.regular(2026, 3), 3),
        (PayrollRun.fourteenth(2026, 4), 4),
        (PayrollRun.thirteenth(2026, 12), 12),
    ],
    ids=["month", "fourteenth", "thirteenth"],
)
def test_the_value_of_the_lodging(run: PayrollRun, month: int) -> None:
    """60.00 a month, whole on both extra months; 4.61 more of TFR in March."""
    lodging = IndividualElement("alloggio", D(60))
    found = posted(agri_run(run=run, month=month, individual_elements=(lodging,)))
    without = posted(agri_run(run=run, month=month))

    assert found["allowance_alloggio"] == D(60)
    assert found["tfr"] > without["tfr"]


@pytest.mark.parametrize(
    ("event", "base"),
    [
        (WorkInjuryEvent(date(2026, 9, 2), _LAST), "1432.17"),
        (
            SicknessEpisode(
                "a", date(2026, 9, 2), date(2026, 9, 20), inps_recognized=True
            ),
            "1432.17",
        ),
        (MaternityLeaveEvent(_FIRST, date(2027, 1, 31)), "1432.17"),
        (AbsenceEvent(_FIRST, D(169), end_date=_LAST, working_days=26), "0.00"),
    ],
    ids=["injury", "sickness", "maternity", "unpaid"],
)
def test_agrifondo_in_an_absence(
    event: AbsenceEvent | MaternityLeaveEvent | SicknessEpisode | WorkInjuryEvent,
    base: str,
) -> None:
    """1% each of the whole pay, 14.32, and nothing in a month without pay."""
    member = PensionFundEnrolment("AGRIFONDO", D("0.01"), tfr_to_fund=False)
    result = agri_run(event, month=9, pension_fund=member)
    (decision,) = (
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    )

    assert decision.inputs["base"] == D(base)
    assert decision.inputs["employer"] == round(D(base) / 100, 2)
    assert decision.inputs["employee"] == round(D(base) / 100, 2)
