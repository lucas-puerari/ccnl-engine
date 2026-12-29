"""FISM: what is owed at the end of the employment.

CCNL of 28 May 2025, read on the page images.  Level VI hired in 2024: 1,659.55 a
month, 1,797.85 with the twelfth of the 13th (art. 2121 c.c.).

- Art. 88 (p. 54): the indemnity of the notice not served, two months at level VI,
  3,595.69; a month for who resigns from a fixed term, at any level, 1,797.85, or the
  days left to the term: ten thirtieths, 599.28.  The employer who lets go who has
  resigned owes nothing.
- Same article: "Il preavviso non può essere dato al lavoratore assente per malattia,
  né può coincidere con il periodo di ferie".  Dismissed on 13 March, ill to the 20th:
  the two months run from 21 March to 20 May and not from 14 March.
- Art. 90 (p. 55): two monthly pays on a death.  Level I 1,447.95 x 2 x 13 / 12 =
  3,137.23; levels VII and VIII keep the three months of their notice (art. 2122
  c.c.), 5,928.62 and 6,062.75.
- Art. 27.5 (p. 23): three days from either party in the probation of an apprentice,
  at 90%: 1,493.60 x 13 / 12 x 3 / 30 = 161.81.
- Annex 4 item 13 (p. 76): a tenth of the hours of the last year for an intermittent
  worker, 40 of 400: 11.939209 x 13 / 12 x 40 = 517.37.
- Annex 6 A 3 (p. 82): who resigns in the protected period of a birth has the
  indemnity of a dismissal.
- Art. 21.6 (p. 17): a fixed term that goes on is paid 20% more for ten days and 40%
  after: May after a term of 30 April, 10.4 thirtieths, 575.31.
- Annex 4 items 5 and 9 (pp. 74-75): an intermittent worker is paid by the hour, with
  the 13th, a month and 4 / 26 of ferie and the four days on the same hours: 40 x
  11.939209 = 477.57, and 1 / 12, 30 / 26 / 12 and 4 / 26 / 12 of it.  No call, no pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    SicknessEpisode,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NaspiCase,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.fism_cases import (
    NO_ROLES,
    item,
    school,
)
from tests.knowledge.italian_payroll_engine.termination.builders import decision

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("scuole-materne-fism")

_ACT = date(2026, 3, 31)
_DISMISSED = TerminationCause.DISMISSAL
_RESIGNED = TerminationCause.RESIGNATION
_ON_CALL = frozenset({"lavoro_intermittente"})


def _leave(
    cause: TerminationCause,
    *events: WorkEvent,
    level: str = "VI",
    act: date = _ACT,
    freed: bool | None = None,
    contract: Apprentice | FixedTerm | None = None,
    hired: date = date(2024, 1, 1),
    probation_until: date | None = None,
    naspi_case: NaspiCase | None = None,
    roles: frozenset[str] = NO_ROLES,
    worked: Decimal | None = None,
) -> PeriodResult:
    """Return the run of an employment that ends on ``act``, no notice served.

    Returns:
        The regular run of the month of the act.
    """
    notice = NoticeIndemnityEvent(
        act,
        withheld_from_worker=cause is _RESIGNED and not freed and naspi_case is None,
        ended_by_employer=freed,
        hours_worked_last_year=worked,
    )
    stated = None if cause is TerminationCause.DEATH or naspi_case else False
    worker: dict[str, Any] = {} if contract is None else {"contract_type": contract}
    return school(
        notice,
        *events,
        level=level,
        month=act.month,
        week=32 if level == "VI" else 37,
        roles=roles,
        employment_period=EmploymentPeriod(
            hired,
            act,
            cause,
            stated,
            probation_until=probation_until,
            naspi_case=naspi_case,
        ),
        **worker,
    )


@pytest.mark.parametrize(
    ("level", "paid"),
    [("I", "3137.23"), ("VI", "3595.69"), ("VII", "5928.62"), ("VIII", "6062.75")],
)
def test_a_death(level: str, paid: str) -> None:
    """Two monthly pays with their 13th, three at the levels VII and VIII."""
    result = _leave(TerminationCause.DEATH, level=level)

    assert decision(result, "notice_indemnity_due").amount == Decimal(paid)


def test_the_notice_not_served() -> None:
    """The employer owes two months at level VI, or the worker does."""
    dismissed = decision(_leave(_DISMISSED), "notice_indemnity_due")
    resigned = decision(_leave(_RESIGNED), "notice_withheld_from_worker")

    assert dismissed.amount == resigned.amount == Decimal("3595.69")


def test_an_employer_who_lets_go_who_has_resigned() -> None:
    """No indemnity: 'senza obbligo di corresponsione'."""
    result = _leave(_RESIGNED, freed=True)

    assert decision(result, "notice_not_owed").amount == 0
    assert "notice_early_end_rule_missing" not in {i.code for i in result.issues}


def test_a_dismissal_in_a_sickness() -> None:
    """The notice starts the day after the illness."""
    ill = SicknessEpisode("ill", date(2026, 3, 9), date(2026, 3, 20))
    result = _leave(_DISMISSED, ill, act=date(2026, 3, 13))
    due = decision(result, "notice_indemnity_due")

    assert due.inputs["notice_last_day"] == "2026-05-20"


@pytest.mark.parametrize(
    ("term", "owed"),
    [(date(2026, 8, 31), "1797.85"), (date(2026, 4, 10), "599.28")],
    ids=["a-month", "to-the-term"],
)
def test_who_resigns_from_a_fixed_term(term: date, owed: str) -> None:
    """One month, never past the term."""
    result = _leave(
        _RESIGNED,
        contract=FixedTerm(renewals=0, term_ends_on=term),
        hired=date(2025, 9, 1),
    )

    assert decision(result, "notice_withheld_from_worker").amount == Decimal(owed)


@pytest.mark.parametrize(
    ("cause", "code"),
    [
        (_DISMISSED, "notice_indemnity_due"),
        (_RESIGNED, "notice_withheld_from_worker"),
    ],
)
def test_the_probation_of_an_apprentice(cause: TerminationCause, code: str) -> None:
    """Three days, and the 13th, the ferie and the TFR of the month (art. 18)."""
    result = _leave(
        cause,
        contract=Apprentice(months_elapsed=0, track="livelli_4_8"),
        hired=date(2026, 3, 2),
        probation_until=date(2026, 4, 30),
    )

    assert decision(result, code).amount == Decimal("161.81")
    assert item(result, "extra_month_thirteenth") == Decimal("124.47")
    assert item(result, "leave_ferie") == Decimal("143.62")
    assert item(result, "tfr_") > 0


def test_a_probation_owes_no_notice_to_the_others() -> None:
    """Art. 18 (p. 13): either party is free, without notice."""
    result = _leave(
        _DISMISSED, hired=date(2026, 3, 2), probation_until=date(2026, 4, 30)
    )

    assert decision(result, "notice_not_owed_in_probation").amount == 0


def test_the_notice_of_an_intermittent_worker() -> None:
    """A tenth of the hours of the last year, or the question of how many."""
    paid = _leave(_DISMISSED, roles=_ON_CALL, worked=Decimal(400))
    asked = _leave(_DISMISSED, roles=_ON_CALL)

    assert decision(paid, "notice_indemnity_due").amount == Decimal("517.37")
    assert "notice_intermittent_hours_unknown" in {i.code for i in asked.issues}
    (end,) = (d for d in paid.decisions if d.reason_code == "leave_paid_with_hours")
    assert end.amount == 0


def test_a_resignation_in_the_protected_period() -> None:
    """The indemnity of a dismissal, two months."""
    result = _leave(_RESIGNED, naspi_case=NaspiCase.PROTECTED_MATERNITY)

    assert decision(result, "notice_indemnity_due").amount == Decimal("3595.69")


def test_a_fixed_term_that_goes_on() -> None:
    """May, after a term of 30 April: 20% for ten days, 40% for the others."""
    result = school(
        month=5,
        hired=date(2025, 9, 1),
        contract_type=FixedTerm(renewals=0, term_ends_on=date(2026, 4, 30)),
    )

    assert item(result, "fixed_term_overrun") == Decimal("575.31")


@pytest.mark.parametrize(
    ("hours", "paid"),
    [(40, ["477.57", "39.80", "45.92", "6.12"]), (0, ["0.00"])],
)
def test_an_intermittent_worker(hours: int, paid: list[str]) -> None:
    """The hours worked, with the 13th, the ferie and the four days on them."""
    facts = PeriodFacts(ordinary_hours_worked=ContributableHours(Decimal(hours)))
    result = school(roles=_ON_CALL, facts=facts)

    assert result.period_gross == sum(Decimal(amount) for amount in paid)
    assert result.leave_balances == ()
