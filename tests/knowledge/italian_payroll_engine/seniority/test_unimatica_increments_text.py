"""Informatica PMI (Unimatica): the biennial increments and the staff of 2001.

Printed edition of 9 March 2021, art. 45 (pp. 93-95): "per ogni biennio [...] e
fino ad un massimo di 5 bienni" an amount by level.  On a change of level "si farà
luogo alla rivalutazione degli scatti maturati al valore valevole per il livello di
acquisizione e la frazione di biennio in corso di maturazione sarà utile"; "Tale
norma [...] non si applica ai passaggi di livello che avvengono in forma automatica",
such as from 10 to 9 after 24 months (p. 161).

Annex 14, agreement of 11 December 2001 for the workers of other CCNLs (pp. 216-217):
the pay above the contractual one "verrà mantenuto quale superminimo ad personam";
with fewer than three increments "verranno mantenuti in cifra gli importi già
percepiti [...] nell'ambito dei complessivi cinque", with three or more "nell'ambito
di sei scatti complessivi".

Art. 22 (p. 41): "permessi retribuiti nella misura di 15 giorni annui"; art. 18
(p. 31): "5 ore annue retribuite per partecipare alle assemblee".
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
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_FIRST = date(2026, 9, 1)


def _run(
    seniority: SeniorityFact,
    level: str = "5",
    *events: AbsenceEvent,
    kept: tuple[IndividualElement, ...] = (),
    thirteenth: bool = False,
) -> PeriodResult:
    make = PayrollRun.thirteenth if thirteenth else PayrollRun.regular
    month = 12 if thirteenth else 9
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=make(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="informatica-pmi-unimatica",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(1998, 1, 1)),
                seniority=seniority,
                roles=frozenset(),
                individual_elements=kept,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _increments(result: PeriodResult) -> Decimal:
    (found,) = (d for d in result.decisions if d.capability == "seniority")
    return found.amount or Decimal(0)


def _served(months: int, earned: EarnedIncrements | None = None) -> SeniorityFact:
    return SeniorityFact(months, _FIRST, SenioritySource.PAYSLIP, earned=earned)


@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("Q", "16.01"),
        ("1", "16.01"),
        ("2", "16.01"),
        ("3", "14.46"),
        ("4", "13.94"),
        ("5", "13.43"),
        ("6", "13.17"),
        ("7", "12.91"),
        ("8", "12.39"),
        ("9", "11.88"),
        ("10", "11.62"),
    ],
)
def test_an_increment_for_each_biennium_and_five_at_most(
    level: str, amount: str
) -> None:
    """One after 24 months, none a month before, five after 120 and after 144."""
    one = Decimal(amount)
    found = [_increments(_run(_served(m), level)) for m in (23, 24, 47, 120, 144)]

    assert found == [0, one, one, 5 * one, 5 * one]


@pytest.mark.parametrize(
    ("months", "earned", "amount"),
    [
        pytest.param(30, None, "11.88", id="promoted"),
        pytest.param(47, None, "11.88", id="promoted-a-month-before-the-second"),
        pytest.param(48, None, "23.76", id="promoted-the-fraction-counts"),
        pytest.param(
            30, EarnedIncrements(1, Decimal("11.62")), "11.62", id="automatic"
        ),
    ],
)
def test_a_change_from_level_10_to_9(
    months: int, earned: EarnedIncrements | None, amount: str
) -> None:
    """A promotion reprices the increment of 11.62; the automatic one keeps it."""
    assert _increments(_run(_served(months, earned), "9")) == Decimal(amount)


@pytest.mark.parametrize(
    ("earned", "amount"),
    [
        pytest.param(EarnedIncrements(6, Decimal("112.35")), "112.35", id="six"),
        pytest.param(EarnedIncrements(5, Decimal("93.95")), "93.95", id="five"),
        pytest.param(None, "67.15", id="always-under-this-ccnl"),
    ],
)
def test_the_increments_kept_in_2001(
    earned: EarnedIncrements | None, amount: str
) -> None:
    """Three of 24.02 and three of 13.43, or two of 26.83 and three; five of 13.43."""
    assert _increments(_run(_served(344, earned))) == Decimal(amount)


def test_the_superminimo_kept_in_2001() -> None:
    """150 a month above the minimo, not absorbed, in the thirteenth too."""
    kept = (IndividualElement("superminimo_ad_personam", Decimal(150)),)

    for thirteenth in (False, True):
        with_it = _run(_served(344), kept=kept, thirteenth=thirteenth)
        without = _run(_served(344), thirteenth=thirteenth)
        assert with_it.period_gross - without.period_gross == Decimal(150)


@pytest.mark.parametrize(
    ("first", "last", "hours", "value"),
    [
        pytest.param(7, 25, 117, "1429.74", id="union-officer-fifteen-days"),
        pytest.param(9, 9, 5, "61.10", id="assembly-five-hours"),
    ],
)
def test_the_union_permits_keep_the_month_whole(
    first: int, last: int, hours: int, value: str
) -> None:
    """2,065.18 without an event; the same hours without a right take ``value``."""
    whole = _run(_served(0))
    unpaid = AbsenceEvent(
        date(2026, 9, first),
        Decimal(hours),
        end_date=date(2026, 9, last),
        hourly_rate=whole.period_gross / 169,
        suspends_accrual=False,
        no_pay_due=False,
    )
    taken = [i.amount for i in _run(_served(0), "5", unpaid).pay_items]

    assert whole.period_gross == Decimal("2065.18")
    assert Decimal(value) in taken
