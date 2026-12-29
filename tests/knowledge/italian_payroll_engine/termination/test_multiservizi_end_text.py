"""Multiservizi arts. 8, 55 and 57: the notice, the probation, the TFR.

CCNL of 8 June 2021, PDF pages:

- art. 57 (p. 69): impiegati up to 5 years, up to 10, beyond, the 7th level
  and the quadri 2 1/2, 3 1/2, 4 1/2 months, the 6th 1 1/2, 2, 2 1/2, the
  others 1, 1 1/2, 2; operai 15 days at any service; a resignation half of
  it, 7 days for the operai;
- art. 8 (p. 21): in the probation the employment ends "senza preavviso né
  indennità per la risoluzione stessa";
- arts. 56 and 58 (pp. 68 and 70): a death, a closure and a bankruptcy owe the
  notice "come per il caso di licenziamento", and so do a pay over fifteen days
  late, a transfer refused and a stop of more than eight days (arts. 18, 29 and
  34, pp. 41, 46 and 53) to the worker who resigns for them;
- art. 55 (p. 68): the elements "tassativamente sotto indicati" of the TFR;
  the overtime is not among them, "indennità che abbiano carattere non
  occasionale" are, and art. 38 (p. 56) adds the premium of the night work
  done with continuity.  The EDR stays in, as a pay of every month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    DismissalGround,
    EmploymentPeriod,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    dismissed,
    notice_paid,
)
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    IMPIEGATO,
    OPERAIO,
    QUADRO,
    month,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    length,
    terminate,
)

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]

_FIRED, _LEFT = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_BOTH = pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])
_DAY, _HOURS = date(2026, 3, 10), Decimal(8)


@_BOTH
@pytest.mark.parametrize(
    ("levels", "category", "dismissal", "resignation"),
    [
        (("7",), IMPIEGATO, "2.15 3.15 4.15", "1.07 1.22 2.07"),
        (("Q",), QUADRO, "2.15 3.15 4.15", "1.07 1.22 2.07"),
        (("6",), IMPIEGATO, "1.15 2.00 2.15", "0.22 1.00 1.07"),
        (("5", "4", "3", "2"), IMPIEGATO, "1.00 1.15 2.00", "0.15 0.22 1.00"),
    ],
    ids=["seventh", "quadri", "sixth", "fifth-to-second"],
)
def test_the_notice_of_the_impiegati(
    ccnl: str,
    levels: tuple[str, ...],
    category: WorkerCategory,
    dismissal: str,
    resignation: str,
) -> None:
    """Months and days up to 5 years, up to 10 and beyond."""
    for level in levels:
        for cause, terms in ((_FIRED, dismissal), (_LEFT, resignation)):
            found = [
                length(ccnl, level, months, category, cause)
                for months in (60, 120, 121)
            ]
            assert found == [
                (int(t.split(".")[0]), int(t.split(".")[1])) for t in terms.split()
            ]


@_BOTH
@pytest.mark.parametrize("level", ["1", "2", "2par115", "3", "4par125", "4", "5", "6"])
def test_the_notice_of_the_operai(ccnl: str, level: str) -> None:
    """Fifteen days, seven on a resignation, at one or twenty years."""
    for months in (12, 240):
        assert length(ccnl, level, months, OPERAIO, _FIRED) == (0, 15)
        assert length(ccnl, level, months, OPERAIO, _LEFT) == (0, 7)


@pytest.mark.parametrize(
    ("level", "category", "amount"),
    [("3", OPERAIO, "857.96"), ("6", IMPIEGATO, "5153.66")],
    ids=["operaio", "impiegato"],
)
def test_the_indemnity_of_the_cooperatives(
    level: str, category: WorkerCategory, amount: str
) -> None:
    """In service since January 2018, dismissed in March 2026.

    Operaio: 1,412.60 + 58.18 = 1,470.78 x 14 / 12 / 2.  Impiegato of level 6,
    two months: 1,842.82 and the scatti 87.23 x 2 + 92.22 + 99.21 = 365.89,
    2,208.71 x 14 / 12 x 2.
    """
    assert notice_paid(dismissed(COOP, level, category)) == [Decimal(amount)]


@pytest.mark.parametrize(
    ("ccnl", "amount"),
    [(ANIP, "792.10"), (COOP, "815.44")],
    ids=["anip", "cooperative"],
)
@pytest.mark.parametrize(
    "end",
    [
        {"cause": TerminationCause.DEATH},
        {"ground": DismissalGround.CLOSURE},
        {"cause": _LEFT, "just_cause": True},
    ],
    ids=["death", "closure", "resignation-for-cause"],
)
def test_the_ends_that_owe_the_notice(
    ccnl: str, amount: str, end: dict[str, Any]
) -> None:
    """Fifteen days: 1,357.89 x 14 / 12 / 2 = 792.10, with the seniority of 54.39."""
    worker = Leaver(ccnl, "2", date(2020, 1, 1), OPERAIO)

    assert notice_paid(terminate(worker, date(2026, 3, 31), **end)) == [Decimal(amount)]


@pytest.mark.parametrize(
    ("ccnl", "penalty"),
    [(ANIP, "792.10"), (COOP, "815.44")],
    ids=["anip", "cooperative"],
)
def test_the_penalty_of_ten_days_of_absence(ccnl: str, penalty: str) -> None:
    """Art. 48 C (p. 62): dismissed without notice, the firm keeps the indemnity.

    "Una somma pari all'indennità sostitutiva del preavviso dovuta per il
    licenziamento": the fifteen days, not the seven of a resignation.
    """
    hired, last = date(2020, 1, 1), date(2026, 3, 31)
    kept = PersonalWithholding(
        "art-48-c",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(penalty),
        Decimal(penalty),
        whole_at_end=True,
    )
    result = commercio_run(
        ccnl_id=ccnl,
        level_code="2",
        category=OPERAIO,
        full_time_week_days=5,
        employment_period=EmploymentPeriod(hired, last, _FIRED, just_cause=True),
        personal_withholdings=(kept,),
    )

    assert not notice_paid(result)
    assert amounts(result, "personal_withholding") == notice_paid(
        terminate(Leaver(ccnl, "2", hired, OPERAIO), last)
    )


@_BOTH
@pytest.mark.parametrize("cause", [_FIRED, _LEFT], ids=["dismissal", "resignation"])
def test_no_indemnity_in_the_probation(ccnl: str, cause: TerminationCause) -> None:
    """Hired on 2 March, out on the 18th, the probation to 1 April."""
    worker = Leaver(ccnl, "2", date(2026, 3, 2), OPERAIO)
    result = terminate(
        worker, date(2026, 3, 18), cause, probation_until=date(2026, 4, 1)
    )

    assert not notice_paid(result)
    assert not [b for b in result.blockers if "notice" in b.code]


@pytest.mark.parametrize(
    ("events", "more"),
    [
        ((), "0"),
        ((NightShiftEvent(_DAY, hours=_HOURS, regular=True),), "17.94"),
        ((NightShiftEvent(_DAY, hours=_HOURS, regular=False),), "0"),
        ((HolidayWorkEvent(_DAY, hours=_HOURS, regular=False),), "0"),
        ((OvertimeEvent(_DAY, _HOURS, non_occasional=True),), "0"),
    ],
    ids=["month", "regular-night", "a-night", "a-holiday", "regular-overtime"],
)
def test_the_base_of_the_tfr(events: tuple[WorkEvent, ...], more: str) -> None:
    """1,303.50, the EDR in; 1,293.17 x 8 x 30% / 173 of regular night work."""
    result = month(ANIP, 3, "2", OPERAIO, *events)
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")

    assert tfr.inputs["base"] == Decimal("1303.50") + Decimal(more)


def test_the_tfr_of_the_cooperatives() -> None:
    """1,343.50 / 13.5 = 99.52, the quota before the 0.50% of L. 297/1982."""
    result = month(COOP, 3, "2", OPERAIO, OvertimeEvent(_DAY, _HOURS))
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")

    assert (tfr.inputs["base"], tfr.inputs["quota"]) == (
        Decimal("1343.50"),
        Decimal("99.52"),
    )
