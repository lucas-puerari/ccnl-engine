"""Industria turistica: the notice and the early end of a fixed term.

CCNL of 14 November 2016 (PDF pages).  Level C2 in August 2026: 1,706.59, with
the extra months 1,706.59 x 14 / 12 = 1,991.02.

- Art. 138, pp. 136-137: C2 and C3 up to five years twenty days, up to ten
  thirty, then forty-five; D1 and D2 fifteen, twenty and twenty.
- Arts. 163 and 332, pp. 154 and 253 (hotels, open air; the ports on the hotel
  rules): the employer that ends a fixed term "senza giustificato motivo" owes
  the pay "dal giorno del licenziamento al termine del periodo di ingaggio";
  "Uguale indennizzo [...] spetterà al datore di lavoro in caso di constatato
  ingiusto allontanamento".  Hired on 1 June to 30 September, ended on
  15 August: 1.5 x 1,991.02 = 2,986.53.
- Arts. 255 and 256, p. 223 (pubblici esercizi), 228 and 229, pp. 199-200
  (beaches): the same sum for an unjustified end; "metà della retribuzione" when
  a just cause forces the firm to close early or to cut the staff: 1,493.27.
  Art. 255 stands under "aziende di stagione", whose pay has the 8% of art. 254:
  1,612.73.  The worker owes nothing here.
- Art. 226, p. 199: a beach worker who leaves a fixed term owes fifteen days,
  995.51.
- Art. 40, p. 72: thirty days at the end of the training of an apprentice.
- Art. 142, p. 138: a resignation "per giusta causa" has the "indennità sostitutiva
  del preavviso": on 5 March 2026, 1,671.59 x 14 / 12 x 20 / 30 = 1,300.13.
- Civil code art. 2110: the notice of a dismissal waits for the end of an injury
  or of the ferie: received on 5 March with an injury to the 15th, it runs from
  the 16th to 4 April, ten days left on the 25th, 650.06; twelve days of ferie to
  the 14th leave nine, 585.06.
- Art. 68, p. 96: no notice "durante il periodo di prova o alla fine di esso".
- Art. 138, p. 137: "due ore giornaliere" to look for work, paid.
- Art. 140, p. 137: the employer that ends the notice of a resignation early
  pays the days left.
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.period.inputs import DismissalGround
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    NoticeIndemnityEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    TerminationCause,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federturismo_cases import CCNL, amount, run
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_LAST = date(2026, 8, 15)
_GONE, _SENT = TerminationCause.RESIGNATION, TerminationCause.DISMISSAL
_BEACH, _LOW_BEACH = (
    "stabilimenti_balneari",
    "stabilimenti_balneari_terza_quarta_categoria",
)


@pytest.mark.parametrize(
    ("level", "months", "expected"),
    [
        ("A1", 24, (4, 0)),
        ("A2", 84, (5, 0)),
        ("A1", 130, (6, 0)),
        ("B1", 24, (2, 0)),
        ("B2", 24, (1, 0)),
        ("C1", 84, (0, 45)),
        ("C1", 24, (1, 0)),
        ("C2", 24, (0, 20)),
        ("C3", 84, (0, 30)),
        ("C2", 130, (0, 45)),
        ("D1", 24, (0, 15)),
        ("D2", 84, (0, 20)),
    ],
)
@pytest.mark.parametrize("cause", [_GONE, _SENT])
def test_the_notice_of_the_general_part(
    level: str, months: int, expected: tuple[int, int], cause: TerminationCause
) -> None:
    """The same for both sides."""
    assert length(CCNL, level, months, cause=cause) == expected


def _end(
    subsector: str,
    cause: TerminationCause = _SENT,
    *,
    closed: bool = False,
    business: str = "ordinary",
) -> PeriodResult:
    period = EmploymentPeriod(
        date(2026, 6, 1),
        _LAST,
        cause,
        just_cause=closed,
        dismissal_ground=DismissalGround.CLOSURE if closed else None,
    )
    return run(
        8,
        subsector,
        period=period,
        employment={"contract_type": FixedTerm(term_ends_on=date(2026, 9, 30))},
        employer={"options": {"seasonal_business": business}},
        events=(NoticeIndemnityEvent(_LAST, withheld_from_worker=True),),
    )


def _paid(result: PeriodResult) -> list[str]:
    kind = "fixed_term_indemnity_item"
    return [str(i.amount) for i in result.pay_items if i.kind == kind]


def _debt(result: PeriodResult) -> Decimal:
    held = [i.amount for i in result.pay_items if "notice_worker_debt" in i.item_id]
    left = [
        Decimal(found[1])
        for i in result.issues
        if i.code == "notice_worker_debt_residual"
        and (found := re.search(r"owes ([\d.]+) of", i.message))
    ]
    return sum([*held, *left], Decimal(0))


@pytest.mark.parametrize(
    ("subsector", "expected"),
    [
        ("strutture_alberghiere", "2986.53"),
        ("porti_turistici", "2986.53"),
        ("aria_aperta", "2986.53"),
        ("pubblici_esercizi", "2986.53"),
        (_BEACH, "2986.53"),
        (_LOW_BEACH, "2980.65"),
    ],
)
def test_an_unjustified_end_owes_the_pay_to_the_term(
    subsector: str, expected: str
) -> None:
    """A month and a half; on 1,703.23 in the lower beaches."""
    assert _paid(_end(subsector)) == [expected]


@pytest.mark.parametrize(
    ("subsector", "business", "expected"),
    [
        ("pubblici_esercizi", "seasonal", ["1612.73"]),
        ("pubblici_esercizi", "ordinary", []),
        (_BEACH, "seasonal", ["1493.27"]),
        (_BEACH, "ordinary", ["1493.27"]),
        ("strutture_alberghiere", "seasonal", []),
    ],
)
def test_a_closure_for_just_cause_owes_half(
    subsector: str, business: str, expected: list[str]
) -> None:
    """Of the seasonal pubblici esercizi and of every beach."""
    assert _paid(_end(subsector, closed=True, business=business)) == expected


@pytest.mark.parametrize("subsector", ["strutture_alberghiere", "aria_aperta"])
def test_the_worker_who_leaves_a_hotel_owes_the_same(subsector: str) -> None:
    """The pay left to the term."""
    assert _debt(_end(subsector, _GONE)) == Decimal("2986.53")


def test_the_worker_who_leaves_a_bar_owes_no_such_sum() -> None:
    """Art. 258 leaves a withholding to the provincial agreements."""
    assert _debt(_end("pubblici_esercizi", _GONE)) == 0


@pytest.mark.parametrize(
    "subsector", ["imprese_viaggi_turismo", "parchi", "aziende_intrattenimento"]
)
def test_the_other_special_parts_set_no_early_end(subsector: str) -> None:
    """The rule of the civil code, no sum of the CCNL."""
    with pytest.raises(InvalidInputError, match="open-ended"):
        _end(subsector)


def test_the_end_of_an_apprenticeship_has_thirty_days() -> None:
    """In place of the twenty days of a C2."""
    worker = Leaver(
        CCNL,
        "C2",
        date(2023, 9, 1),
        contract=Apprentice(
            months_elapsed=35,
            track="professionalizzante_1_sotto",
            training_ends_on=date(2026, 8, 31),
            hired_on_unemployment_benefit=False,
        ),
        subsector="strutture_alberghiere",
    )
    result = terminate(worker, date(2026, 8, 31))
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["indemnity_months"] == Decimal(1)


def test_an_employer_that_ends_the_notice_early_pays_the_days_left() -> None:
    """A C2 who resigned on 10 March gives twenty days and leaves on the 19th.

    Eleven days to 30 March: 1,671.59 x 14 / 12 x 11 / 30 = 715.07.
    """
    worker = Leaver(CCNL, "C2", date(2025, 1, 1), subsector="strutture_alberghiere")
    act, left = date(2026, 3, 10), date(2026, 3, 19)
    kind = "notice_indemnity_item"
    owed = terminate(worker, act, _GONE, ended=left, early_end=True)
    assert [i.amount for i in owed.pay_items if i.kind == kind] == [Decimal("715.07")]
    asked = terminate(worker, act, _GONE, ended=left, early_end=False)
    assert not [i for i in asked.pay_items if i.kind == kind]


@pytest.mark.parametrize("subsector", [_BEACH, _LOW_BEACH])
def test_a_beach_worker_owes_fifteen_days_on_a_fixed_term(subsector: str) -> None:
    """Resigned with no notice on 14 August: half of 1,991.02, or of 1,987.10."""
    worker = Leaver(
        CCNL,
        "C2",
        date(2026, 6, 1),
        contract=FixedTerm(renewals=0, term_ends_on=date(2026, 9, 30)),
        subsector=subsector,
    )
    result = terminate(worker, date(2026, 8, 14), _GONE)
    owed = decision(result, "notice_withheld_from_worker")
    assert owed.amount == Decimal("995.51" if subsector == _BEACH else "993.55")


_RECEIVED = date(2026, 3, 5)


def _indemnity(result: PeriodResult) -> list[Decimal]:
    kind = "notice_indemnity_item"
    return [i.amount for i in result.pay_items if i.kind == kind]


def test_a_resignation_for_just_cause_has_the_notice_paid() -> None:
    """The twenty days of a C2."""
    leaving = EmploymentPeriod(date(2025, 1, 1), _RECEIVED, _GONE, just_cause=True)
    result = run(3, period=leaving, events=(NoticeIndemnityEvent(_RECEIVED),))
    assert _indemnity(result) == [Decimal("1300.13")]


@pytest.mark.parametrize(
    ("absence", "due"),
    [
        (WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 15)), "650.06"),
        (LeaveTakenEvent(date(2026, 3, 2), LeaveBucket.FERIE, Decimal(12)), "585.06"),
    ],
    ids=["injury", "ferie"],
)
def test_a_dismissal_notice_waits_for_the_end_of_the_absence(
    absence: WorkEvent, due: str
) -> None:
    """The days of the twenty left after 25 March."""
    result = run(
        3,
        ended=date(2026, 3, 25),
        events=(NoticeIndemnityEvent(_RECEIVED), absence),
    )
    assert _indemnity(result) == [Decimal(due)]


def test_no_notice_is_owed_in_the_probation() -> None:
    """Dismissed on 10 March, in a probation to the 30th."""
    hired, ended = date(2026, 3, 1), date(2026, 3, 10)
    trial = EmploymentPeriod(
        hired, ended, _SENT, just_cause=False, probation_until=date(2026, 3, 30)
    )
    result = run(3, hired=hired, period=trial, events=(NoticeIndemnityEvent(ended),))
    assert _indemnity(result) == []
    assert "notice_not_owed_in_probation" in {d.reason_code for d in result.decisions}


def test_the_hours_to_look_for_work_are_paid() -> None:
    """The month of the notice of a dismissal has no deduction."""
    notice = NoticeIndemnityEvent(date(2026, 3, 1))
    result = run(3, ended=date(2026, 3, 31), events=(notice,))
    (month,) = [i for i in result.pay_items if i.item_id.startswith("base_salary")]
    assert month.amount == Decimal("1671.59")
    assert not [i for i in result.pay_items if "_abs" in i.item_id]


@pytest.mark.parametrize(
    ("subsector", "expected"),
    [
        ("strutture_alberghiere", "995.51"),
        ("aria_aperta", "995.51"),
        ("aria_aperta_minori", "991.60"),
    ],
)
def test_a_seasonal_business_gives_fifteen_days(subsector: str, expected: str) -> None:
    """Art. 158 (p. 153) and art. 331 (p. 253): 15 days in place of the 20 of a C2.

    A day is a thirtieth of 1,706.59 x 14 / 12 = 1,991.02: 995.51 for fifteen.
    The small campsites pay a C2 1,699.88: 991.60.
    """
    period = EmploymentPeriod(date(2025, 1, 1), _LAST, _SENT, just_cause=False)
    result = run(
        8,
        subsector,
        period=period,
        employer={"options": {"seasonal_business": "seasonal"}},
        events=(NoticeIndemnityEvent(_LAST),),
    )

    assert amount(result, "_evt0") == Decimal(expected)
