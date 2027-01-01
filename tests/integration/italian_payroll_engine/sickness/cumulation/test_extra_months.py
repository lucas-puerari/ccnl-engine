"""The three extra months several illnesses add to the comporto of one.

Edilizia Art. 66 (impiegati): one illness keeps the job 6, 9 or 12 months
by seniority, several illnesses 9, 12 or 15 within the window; "Per i tre
mesi aggiuntivi [...] l'impiegato ha diritto alla corresponsione
dell'intero trattamento economico per il primo mese e del 50% per i mesi
restanti".  The days of the comporto count past the comporto of one
illness take that rate, not the one of their illness.

Up to two years of seniority, an illness of 150 days from 1 January 2026,
a day of work, then a second illness from 2 June: its day ``k`` is day
``150 + k`` of the comporto.  The artigianato text counts the first extra
month as 31 days (184-214 of the 274), the industry text months of 30
(181-210 of the 270).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_FIRST = SicknessEpisode("a", date(2026, 1, 1), date(2026, 5, 30))
_SECOND = SicknessEpisode("b", date(2026, 6, 2), date(2026, 10, 31))


@pytest.mark.parametrize(
    ("month", "absence", "integration"),
    [(8, "2763.57", "1509.58"), (9, "2763.57", "1381.79")],
    ids=["august", "september"],
)
def test_cna_impiegato_second_illness(
    month: int, absence: str, integration: str
) -> None:
    """Level 7, hired 1 June 2025.

    September: days 92-121 of the second illness, 242-271 of the comporto,
    all at 50%: 2,763.57 / 2 = 1,381.79.  August: days 211-214 in full,
    Monday 3 and Tuesday 4 of them working days of 2,763.57 x 8 / 173 =
    127.79 each; the rest at 50%: 2,763.57 / 2 + 127.79 / 2 x 2 = 1,509.58.
    """
    state = PeriodState.zero()
    state = replace(
        state,
        accrual=replace(
            state.accrual,
            sickness_episodes=(_FIRST,),
            sickness_known_from=date(2025, 6, 1),
        ),
    )
    employment = Employment(
        ccnl_id="edilizia-artigianato-cna",
        level_code="7",
        category=WorkerCategory.IMPIEGATO,
        seniority=SeniorityFact.since(
            date(2025, 6, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )

    result = regular_period(
        employment=employment,
        month=month,
        current_year=employment_only(),
        events=(_SECOND,),
        opening_state=state,
    )

    prefix = f"2026-{month:02d}-regular_evt0_"
    items = {
        i.item_id.removeprefix(prefix): i.amount
        for i in result.pay_items
        if i.item_id.startswith(prefix)
    }
    assert items == {"abs": Decimal(absence), "intg": Decimal(integration)}
