"""An advance on the TFR of a domestic worker.

CCNL lavoro domestico of 28 October 2025, art. 41 c. 2: "I datori di lavoro
anticiperanno, a richiesta del lavoratore e per non più di una volta
all'anno, il T.F.R. nella misura massima del 70% di quanto maturato."  Level
BS in 2026, hired on 1 January 2025: the global pay over 13.5 is the quota of
a month, 1253.19 / 13.5 = 92.83 live-in, 937.19 / 13.5 = 69.42 live-in of
art. 14 c. 2, 1291.33 / 13.5 = 95.65 non convivente.  The household
withholds no tax on it (art. 23 c. 1 DPR 600/1973).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.serializers import (
    period_state_from_json,
    period_state_to_json,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TerminationTFREvent, TfrAdvanceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PeriodState,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    TfrFundBalance,
)
from italian_payroll_engine.severance.provision.models import (
    TfrAdvancePaid,
    TfrQuotaYtd,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"
_HIRED = date(2025, 1, 1)
_FUND = TfrFundBalance(2025, Decimal(1000), advances=Decimal(0))


def _month(
    ccnl_id: str,
    month: int,
    *events: WorkEvent,
    opening: PeriodState | None = None,
    ended: date | None = None,
    fund: TfrFundBalance | None = _FUND,
) -> PeriodResult:
    period = (
        EmploymentPeriod(_HIRED)
        if ended is None
        else EmploymentPeriod(_HIRED, ended, TerminationCause.DISMISSAL, False)
    )
    return domestic_month(
        ccnl_id,
        "BS",
        month,
        *events,
        period=period,
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        tfr_fund=fund,
        opening=opening,
    )


def _advance(month: int, amount: str) -> TfrAdvanceEvent:
    return TfrAdvanceEvent(date(2026, month, 20), Decimal(amount))


def _codes(result: PeriodResult) -> set[tuple[str, bool]]:
    return {(i.code, i.blocks) for i in result.issues if "tfr" in i.code}


def _paid(result: PeriodResult, reason: str) -> Decimal | None:
    (decision,) = (d for d in result.decisions if d.reason_code == reason)
    return decision.amount


@pytest.mark.parametrize(
    ("ccnl_id", "limit"),
    [
        pytest.param(_LIVE_IN, "764.98", marks=pytest.mark.census(_LIVE_IN)),
        pytest.param(_REDUCED, "748.59", marks=pytest.mark.census(_REDUCED)),
        pytest.param(_HOURLY, "766.96", marks=pytest.mark.census(_HOURLY)),
    ],
)
def test_the_worker_may_ask_for_seventy_per_cent(ccnl_id: str, limit: str) -> None:
    """In January 70% of 1000 + 92.83 = 764.98; a cent more has a notice.

    Live-in of art. 14 c. 2: 70% of 1069.42 = 748.59; non convivente: 70% of
    1095.65 = 766.96.  The run pays it whole and nothing else moves.
    """
    plain = _month(ccnl_id, 1)
    asked = _month(ccnl_id, 1, _advance(1, limit))
    above = _month(ccnl_id, 1, _advance(1, str(Decimal(limit) + Decimal("0.01"))))

    assert asked.period_net == plain.period_net + Decimal(limit)
    assert asked.period_gross == plain.period_gross
    assert asked.contribution_breakdown == plain.contribution_breakdown
    assert _codes(asked) == set()
    assert _paid(asked, "tfr_advance_paid") == Decimal(limit)
    assert _codes(above) == {("tfr_advance_above_share", False)}
    assert above.period_net == asked.period_net + Decimal("0.01")


@pytest.mark.parametrize("ccnl_id", [_LIVE_IN, _REDUCED, _HOURLY])
def test_a_second_advance_of_the_year_has_a_notice(ccnl_id: str) -> None:
    """The employer may pay another in February: the run pays and says so."""
    january = _month(ccnl_id, 1, _advance(1, "100"))
    february = _month(ccnl_id, 2, _advance(2, "100"), opening=january.closing_state)

    assert _codes(february) == {("tfr_advance_second_of_year", False)}
    assert _paid(february, "tfr_advance_paid") == Decimal(100)


def test_an_advance_above_the_tfr_accrued_is_refused() -> None:
    """1000 + 92.83 are accrued in January: 1092.83 is paid, a cent more not."""
    assert _paid(
        _month(_LIVE_IN, 1, _advance(1, "1092.83")), "tfr_advance_paid"
    ) == Decimal("1092.83")
    with pytest.raises(InvalidInputError, match=r"above the TFR accrued, 1092\.83"):
        _month(_LIVE_IN, 1, _advance(1, "1092.84"))


def _end(ccnl_id: str, *events: WorkEvent) -> tuple[Decimal, Decimal]:
    """Return an end on 31 March 2026, the state of January saved and read.

    Returns:
        The revaluation of the year and the TFR paid.
    """
    state = _month(ccnl_id, 1, *events).closing_state
    state = period_state_from_json(period_state_to_json(state, envelope={})).state
    state = _month(ccnl_id, 2, opening=state).closing_state
    ended = date(2026, 3, 31)
    result = _month(ccnl_id, 3, TerminationTFREvent(ended), opening=state, ended=ended)
    revaluation = _paid(result, "revalued")
    payout = _paid(result, "tfr_due")
    assert revaluation is not None
    assert payout is not None
    return revaluation, payout


@pytest.mark.parametrize("ccnl_id", [_LIVE_IN, _REDUCED, _HOURLY])
def test_the_end_of_the_same_year_pays_the_rest(ccnl_id: str) -> None:
    """The 700 keep the revaluation up to January, the month they were paid in.

    Art. 41 c. 1: "dell'1,5% annuo, mensilmente riproporzionato, e del 75%
    dell'aumento del costo della vita"; art. 2120 c. 9: "detratta, a tutti gli
    effetti", from the payment on.  To March: 1.5% x 3 / 12 + 75% x (101.5 x
    1.214 / 121.5 - 1) = 1.437346%, 14.37 on 1000 and 4.312 on the 300 left; to
    January: 1.5% / 12 + 75% x (100.4 x 1.214 / 121.5 - 1) = 0.363025%, 2.541
    on 700.  Together 6.85: the settlement pays 700 + 14.37 - 6.85 less.
    """
    whole, due = _end(ccnl_id)
    rest, left = _end(ccnl_id, _advance(1, "700"))

    assert (whole, rest) == (Decimal("14.37"), Decimal("6.85"))
    assert due - left == Decimal("707.52")


def test_two_advances_stop_each_at_its_own_month() -> None:
    """300 paid in January and 200 in February, out on 31 March.

    500 x 1.437346% + 300 x 0.363025% + 200 x 0.862716% = 7.187 + 1.089 +
    1.725 = 10.00; February: 1.5% / 6 + 75% x (100.9 x 1.214 / 121.5 - 1).
    The worker owes 17% of the whole, 1.70, with the tax return.
    """
    state = _month(_LIVE_IN, 1, _advance(1, "300")).closing_state
    state = _month(_LIVE_IN, 2, _advance(2, "200"), opening=state).closing_state
    ended = date(2026, 3, 31)
    result = _month(_LIVE_IN, 3, TerminationTFREvent(ended), opening=state, ended=ended)

    assert _paid(result, "revalued") == Decimal("10.00")
    (revalued,) = (d for d in result.decisions if d.capability == "tfr_revaluation")
    assert revalued.inputs["worker_substitute_tax"] == Decimal("1.70")


@pytest.mark.parametrize(("day", "lost"), [(20, "0.00"), (10, "2.54")])
def test_an_advance_in_the_month_of_the_end(day: int, lost: str) -> None:
    """From the 15th January counts whole, so 700 paid then lose nothing.

    Art. 2120 c. 5: "Le frazioni di mese uguali o superiori a quindici giorni
    si computano come mese intero."  Paid on the 10th no month counts: 3.63 on
    1000 becomes 1.09 on 300.
    """
    ended = date(2026, 1, 31)
    settle = TerminationTFREvent(ended)
    advance = TfrAdvanceEvent(date(2026, 1, day), Decimal(700))
    whole = _month(_LIVE_IN, 1, settle, ended=ended)
    split = _month(_LIVE_IN, 1, advance, settle, ended=ended)

    assert whole.period_net - split.period_net == Decimal(lost)


def test_the_end_of_the_next_year_takes_nothing_twice() -> None:
    """The fund at 31 December 2025 is net of the 700 paid in 2025.

    ``TfrFundBalance.advances`` states them again and so does the state of
    2025: the end of January 2026 revalues the 1000 left, 3.63, and pays the
    TFR of a worker who had none.
    """
    ended = date(2026, 1, 31)
    zero = PeriodState.zero()
    paid = TfrAdvancePaid(date(2025, 6, 20), Decimal(700))
    advanced = replace(
        zero,
        accrual=replace(
            zero.accrual,
            tfr_quotas=(TfrQuotaYtd(2025, Decimal("1100.00"), (paid,)),),
        ),
    )
    stated = TfrFundBalance(2025, Decimal(1000), advances=Decimal(700))
    settle = TerminationTFREvent(ended)
    after = _month(_LIVE_IN, 1, settle, ended=ended, fund=stated, opening=advanced)
    never = _month(_LIVE_IN, 1, settle, ended=ended)

    assert _paid(after, "revalued") == Decimal("3.63")
    assert _paid(after, "tfr_due") == _paid(never, "tfr_due")
