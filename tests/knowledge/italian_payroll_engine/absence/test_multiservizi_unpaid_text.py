"""Multiservizi: the days without pay, a missed check, a recall, higher duties.

CCNL of 8 June 2021, PDF pages; March 2026 at level 2, 1,303.50 for ANIP and
1,343.50 for the cooperatives, a day a 22nd.

- Art. 51 (p. 64): four months without pay once the job is no longer kept,
  "senza decorrenza della retribuzione e di alcun istituto contrattuale".
- Art. 51 (p. 65): absent at a check, the worker "decade dal diritto
  all'integrazione da parte dell'azienda" for the days INPS does not pay, the
  first ten (D.L. 463/1983 art. 5 c. 14).
- Art. 43 (p. 59): a recall to arms keeps the job; the pay is that of the law.
- Art. 17 (p. 41): higher duties are paid "per la durata dell'incarico" as "il
  trattamento corrispondente all'attività svolta".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    AbsenceEvent,
    MilitaryRecallEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    HIRED,
    IMPIEGATO,
    OPERAIO,
    month,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]


@pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])
def test_a_month_of_the_leave_after_the_illness(ccnl: str) -> None:
    """Nothing to pay, no TFR, no twelfth of the extra months or of the leave."""
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        working_days=22,
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = month(ccnl, 3, "2", OPERAIO, leave)
    accrual = result.closing_state.accrual

    assert amount(result, "_evt0") == month(ccnl).period_gross
    assert amount(result, "tfr_2026-03-regular") == 0
    assert {b.accrued_twelfths for b in accrual.leave.balances} == {Decimal(0)}
    assert [w.matured for w in accrual.extra_month_windows] == [Decimal(2), Decimal(2)]


@pytest.mark.parametrize(
    ("ccnl", "category", "integration"),
    [
        (ANIP, OPERAIO, "184.95"),
        (ANIP, IMPIEGATO, "207.37"),
        (COOP, OPERAIO, "190.63"),
        (COOP, IMPIEGATO, "213.74"),
    ],
    ids=[
        "anip-operaio",
        "anip-impiegato",
        "cooperative-operaio",
        "cooperative-impiegato",
    ],
)
def test_a_check_that_does_not_find_the_worker(
    ccnl: str, category: WorkerCategory, integration: str
) -> None:
    """Ill from 9 to 27 March: nothing from the firm to the 18th.

    Then seven days, 59.25 each: 414.75 less the INPS half, 207.38, for an
    impiegato, and less its net, 207.38 / 0.90243 = 229.80, for an operaio.
    Cooperatives: 427.48 less 213.74 or 213.74 / 0.90243 = 236.85.
    """
    ill = SicknessEpisode(
        "ill",
        date(2026, 3, 9),
        date(2026, 3, 27),
        missed_check_on=date(2026, 3, 9),
    )
    result = month(ccnl, 3, "2", category, ill)

    assert not [i for i in result.pay_items if i.item_id.endswith("_crnz")]
    assert amount(result, "_intg") == Decimal(integration)


@pytest.mark.parametrize(
    ("ccnl", "indemnity"),
    [(ANIP, "1520.75"), (COOP, "1567.42")],
    ids=["anip", "cooperative"],
)
def test_a_month_of_recall_to_arms(ccnl: str, indemnity: str) -> None:
    """The month and a twelfth of each extra month: 1,303.50 x 14 / 12."""
    recall = MilitaryRecallEvent(date(2026, 3, 1), date(2026, 3, 31))
    result = month(ccnl, 3, "2", OPERAIO, recall)

    assert amount(result, "_abs") == month(ccnl).period_gross
    assert amount(result, "_inps") == Decimal(indemnity)


@pytest.mark.parametrize(
    ("ccnl", "gross"),
    [(ANIP, "1330.41"), (COOP, "1371.76")],
    ids=["anip", "cooperative"],
)
def test_nine_working_days_of_higher_duties(ccnl: str, gross: str) -> None:
    """Level 3 from 10 to 20 March: 9 of the 22 days, each element to the cent.

    ANIP 779.21 x 13 / 22 + 843.55 x 9 / 22 = 805.53, the contingenza 514.55 and
    10.33; cooperatives 819.21 and 886.85, 846.88.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl,
            level_code="2",
            category=OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(HIRED, None),
            month_segments=(
                MonthSegment(date(2026, 3, 1), "2"),
                MonthSegment(date(2026, 3, 10), "3"),
                MonthSegment(date(2026, 3, 21), "2"),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert result.period_gross == Decimal(gross)
