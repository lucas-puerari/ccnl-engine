"""DMO Federdistribuzione arts. 4, 169 and 180 (Testo Unico of 29 September 2025).

- Art. 169 (PDF p. 51): "conservazione del posto per un periodo massimo di 180
  giorni in un anno solare", the words of the CCNL of Confcommercio, on which
  Cass. 20 February 2023 n. 5288, point 29, takes "l'anno solare
  (trecentosessantacinque giorni)" from any absence for illness.  Level IV, ill
  without a break from 1 September 2025: 30 + 31 + 30 + 31 + 31 + 27 days are the
  180, to 27 February 2026.  February has 24 days from Monday to Saturday, 23 of
  them topped up: 439.76 x 23 / 24 = 421.44.  March is not topped up.
- Art. 180 c. 9 (PDF p. 54): the top-up "per i soli periodi indicati nel primo e
  secondo comma", two months before the birth and three after it.  A leave of 10
  January has its fifth month on 9 June: nine days of June at 0.255 are 2.30.
- Art. 4 cc. 6-7 (PDF p. 11): "dopo un periodo di sei mesi dalla data di scadenza
  del CCNL", 31 March 2027, the indennità di vacanza contrattuale: the runs from
  1 October 2027 carry the limitation.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.events import MaternityLeaveEvent, SicknessEpisode
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = "dmo-federdistribuzione"


def _top_up(event: SicknessEpisode | MaternityLeaveEvent, month: int) -> Decimal:
    """Return the employer's top-up of a run of level IV, 1,823.00 a month.

    Returns:
        The amount, zero without the item.
    """
    result = commercio_run(
        event,
        month=month,
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_intg")), Decimal(0)
    )


@pytest.mark.parametrize(
    ("month", "last", "paid"),
    [(1, 31, "476.41"), (2, 28, "421.44"), (3, 31, "0")],
    ids=["january", "february", "march"],
)
def test_the_year_of_art_169(month: int, last: int, paid: str) -> None:
    """The top-up ends on 27 February and does not start again on 1 January."""
    episode = SicknessEpisode("long", date(2025, 9, 1), date(2026, month, last))

    assert _top_up(episode, month) == Decimal(paid)


def test_the_maternity_is_topped_up_for_five_months() -> None:
    """Nine days of June, and not the eight that end the 150 days."""
    leave = MaternityLeaveEvent(date(2026, 1, 10), date(2026, 6, 10))

    assert _top_up(leave, 6) == Decimal("2.30")


@pytest.mark.parametrize(("month", "marked"), [(9, False), (10, True)])
def test_the_vacancy_allowance_is_marked_from_october_2027(
    month: int, *, marked: bool
) -> None:
    """The limitation of art. 4 is in the runs from 1 October 2027 only."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, month),
            payment_date=date(2027, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="IV",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), None),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )

    assert ("vacancy_allowance_2027" in repr(result)) is marked
