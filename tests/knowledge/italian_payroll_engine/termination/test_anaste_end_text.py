"""ANASTE: the end of the employment, the probation, the notice and the ratei.

CCNL 2026-2028, signed on 9 October 2026 (sha256 e02bac8a5fd3587d...), PDF
pages.  Level 4, March 2026: 1,562.10 a month, 1,692.275 with the rateo of the
13th.  Hired on 1 March 2024, no increment yet.

- Art. 98 (pp. 79-80): calendar days by level "dalla data di ricezione", the
  same for both; "comprensiva dei ratei di 13° mensilità".  Received on the last
  day worked, which is the first of the forty: 1,692.275 / 30 x 39 = 2,199.96 at
  level 4.  A fixed term too, to its end (declared).
- Art. 96 c. 3 (p. 79) and art. 46 c. 22 (p. 51): a resignation for a just
  cause, or in the protected period of a mother, has the indemnity.
- Art. 24 (pp. 28-29): no notice in the prova; the pay of the days worked and
  the ratei.  2 to 20 March: 17 days of 26.
- Art. 22 c. 16 (p. 25): the end of an apprenticeship "con preavviso [...] secondo
  quanto previsto [...] dal presente CCNL": 95% of level 4, 1,484.00.
- Arts. 56, 74 and 99 (pp. 56, 66, 80-81): fifteen days of March are a twelfth of
  ferie, ROL, 13th and a month of TFR; the TFR leaves out the ferie not taken,
  the overtime and the work on holidays.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    FixedTerm,
    NaspiCase,
    TerminationCause,
)
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from tests.knowledge.italian_payroll_engine.anaste_cases import CCNL, HIRED, anaste_run
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)

pytestmark = pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")

_END, _DAY = date(2026, 3, 31), date(2026, 3, 10)
_WORKER = Leaver(CCNL, "4", HIRED)
_RESIGNED = TerminationCause.RESIGNATION


@pytest.mark.parametrize("cause", [TerminationCause.DISMISSAL, _RESIGNED])
@pytest.mark.parametrize(
    ("level", "days", "owed"),
    [
        ("Q", "90", "7095.05"),
        ("10", "90", "6338.21"),
        ("9", "60", "4034.16"),
        ("8", "60", "3770.21"),
        ("7", "40", "2468.71"),
        ("6", "40", "2389.05"),
        ("5", "40", "2305.53"),
        ("4", "40", "2199.96"),
        ("3S", "30", "1597.05"),
        ("3", "25", "1289.57"),
        ("2", "25", "1204.77"),
        ("1", "15", "654.91"),
    ],
)
def test_the_notice_not_given(
    level: str, days: str, owed: str, cause: TerminationCause
) -> None:
    """The month and a twelfth over 30, for each day but the last worked."""
    result = terminate(Leaver(CCNL, level, HIRED), _END, cause)
    dismissed = cause is TerminationCause.DISMISSAL
    due = decision(
        result,
        "notice_indemnity_due" if dismissed else "notice_withheld_from_worker",
    )

    assert int(due.inputs["unworked_days"]) == int(days) - 1
    assert due.amount == Decimal(owed)


@pytest.mark.parametrize(
    ("term", "owed"),
    [(date(2026, 8, 31), "2199.96"), (date(2026, 4, 10), "564.09")],
    ids=["whole", "to-the-term"],
)
def test_who_resigns_from_a_fixed_term(term: date, owed: str) -> None:
    """The 39 days left, or the ten to the term."""
    contract = FixedTerm(renewals=0, term_ends_on=term)
    result = terminate(_WORKER._replace(contract=contract), _END, _RESIGNED)

    assert decision(result, "notice_withheld_from_worker").amount == Decimal(owed)


def test_the_end_of_an_apprenticeship() -> None:
    """From the day after the training: 1,484.00 x 13 / 12 / 30 x 40."""
    contract = Apprentice(
        months_elapsed=11,
        training_ends_on=_END,
        hired_on_unemployment_benefit=False,
    )
    worker = Leaver(CCNL, "4", date(2025, 4, 1), contract=contract)
    due = decision(terminate(worker, _END), "notice_indemnity_due")

    assert due.inputs["notice_days"] == "40"
    assert due.amount == Decimal("2143.56")


@pytest.mark.parametrize("protected", [True, False], ids=["mother", "just-cause"])
def test_a_resignation_with_the_indemnity(*, protected: bool) -> None:
    """That of a dismissal."""
    result = terminate(
        _WORKER,
        _END,
        _RESIGNED,
        just_cause=not protected,
        naspi_case=NaspiCase.PROTECTED_MATERNITY if protected else None,
    )

    assert decision(result, "notice_indemnity_due").amount == Decimal("2199.96")


def test_an_end_in_the_probation() -> None:
    """17/26 of the month, a twelfth of each institute, no notice."""
    worker = Leaver(CCNL, "4", date(2026, 3, 2))
    result = terminate(worker, date(2026, 3, 20), probation_until=date(2026, 5, 30))

    assert amounts(result, "base_salary") == [Decimal("1021.37")]
    assert amounts(result, "extra_month_thirteenth") == [Decimal("130.18")]
    assert amounts(result, "leave_ferie") == [Decimal("130.18")]
    assert decision(result, "notice_not_owed_in_probation").amount == 0


def test_a_dismissal_for_a_cause_pays_no_notice() -> None:
    """The ratei and the TFR stay due."""
    assert (
        decision(terminate(_WORKER, _END, just_cause=True), "notice_not_owed").amount
        == 0
    )


@pytest.mark.parametrize(
    ("day", "ferie", "rol", "thirteenth"),
    [
        (14, [], [], "260.35"),
        (15, ["130.18"], ["20.64"], "390.53"),
    ],
    ids=["14-days", "15-days"],
)
def test_the_fraction_of_the_last_month(
    day: int, ferie: list[str], rol: list[str], thirteenth: str
) -> None:
    """26/12 of a day at 60.08 and 26/12 hours at 9.53 for March."""
    result = terminate(_WORKER, date(2026, 3, day), just_cause=True)

    assert amounts(result, "leave_ferie") == [Decimal(amount) for amount in ferie]
    assert amounts(result, "leave_rol") == [Decimal(amount) for amount in rol]
    assert amounts(result, "extra_month_thirteenth") == [Decimal(thirteenth)]


def test_the_ferie_not_taken_are_out_of_the_tfr() -> None:
    """The month, 390.53 of 13th and 20.64 of ROL over 13.5: 146.17.

    Less 0.50% of the whole pay, 2,103.45 with the ferie: 10.52.
    """
    assert tfr_quota(terminate(_WORKER, _END, just_cause=True)) == Decimal("135.65")


@pytest.mark.parametrize(
    ("event", "quota"),
    [
        (None, "107.90"),
        (
            OvertimeEvent(
                _DAY, Decimal(10), kind=OvertimeKind.WEEKDAY, non_occasional=True
            ),
            "107.30",
        ),
        (
            HolidayWorkEvent(
                _DAY, hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY, regular=True
            ),
            "107.46",
        ),
        (
            HolidayWorkEvent(
                date(2026, 3, 8),
                hours=Decimal(8),
                kind=HolidayWorkKind.SUNDAY,
                regular=True,
            ),
            "108.69",
        ),
    ],
    ids=["pay", "overtime", "holiday", "sunday"],
)
def test_what_enters_the_tfr(
    event: OvertimeEvent | HolidayWorkEvent | None, quota: str
) -> None:
    """The regular Sunday premium alone; what is out pays its 0.50% all the same."""
    events = () if event is None else (event,)
    assert tfr_quota(anaste_run(*events)) == Decimal(quota)
