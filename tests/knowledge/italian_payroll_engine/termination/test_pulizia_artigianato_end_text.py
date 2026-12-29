"""Pulizia artigianato: the end of the employment.

CCNL of 18 September 2014, PDF pages, and renewal of 17 December 2025.

- Art. 15 (2025, pp. 3-4): no notice in the probation; a dismissal past its
  second month at level 1, its first at level 2, is paid to the half or to the end
  of the month.
- Art. 49 (p. 29): impiegati and level 3 Super, from the half or the end of a
  month: 1 1/2, 2 and 2 1/2 months at levels 1, 2 and 3 Super, 1, 1 1/2 and 2 at
  levels 3 and 4.  Art. 50 (2025, p. 5): operai, 12, 16 and 20 days from 1
  February 2026, 6, 8 and 10 before.
- Art. 58 point 15 (2022, pp. 24-25): at the end of the apprenticeship the same
  notice, "decorrente dal termine del suddetto periodo", at the pay of an
  apprentice.
- Art. 47 (2022, p. 25): ten days of absence without reason end the employment and
  "tratterrà, a titolo di penale, una somma pari all'indennità sostitutiva".
- Art. 51 (p. 30): the closed list of the elements of the TFR.
- Arts. 60 and 61 (p. 36): a closure, a bankruptcy and a death owe the notice.
- Art. 52 (p. 30): the damages withheld by instalments, the rest at the end.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    DismissalGround,
    EmploymentPeriod,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    length,
    terminate,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_ID = "pulizia-artigianato-confartigianato"
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_DISMISSAL, _RESIGNATION = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_HIRED = date(2020, 1, 1)


def _notice(result: PeriodResult) -> list[Decimal]:
    return [
        i.amount
        for i in result.pay_items
        if i.kind == "notice_indemnity_item" or i.item_id.startswith("notice")
    ]


def _base(result: PeriodResult) -> Any:  # noqa: ANN401
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


@pytest.mark.parametrize(
    ("level", "category", "terms"),
    [
        ("1", _IMPIEGATO, ((1, 15), (2, 0), (2, 15))),
        ("2", _IMPIEGATO, ((1, 15), (2, 0), (2, 15))),
        ("3S", _OPERAIO, ((1, 15), (2, 0), (2, 15))),
        ("3", _IMPIEGATO, ((1, 0), (1, 15), (2, 0))),
        ("4", _IMPIEGATO, ((1, 0), (1, 15), (2, 0))),
        ("4", _OPERAIO, ((0, 12), (0, 16), (0, 20))),
        ("5", _OPERAIO, ((0, 12), (0, 16), (0, 20))),
    ],
)
def test_the_length_of_the_notice(
    level: str, category: WorkerCategory, terms: tuple[tuple[int, int], ...]
) -> None:
    """After 60, 61 and 121 months, whoever ends the employment."""
    for cause in (_DISMISSAL, _RESIGNATION):
        found = tuple(
            length(_ID, level, months, category, cause) for months in (60, 61, 121)
        )
        assert found == terms


@pytest.mark.parametrize(
    ("ground", "cause"),
    [
        (DismissalGround.CLOSURE, _DISMISSAL),
        (None, TerminationCause.DEATH),
    ],
    ids=["closure", "death"],
)
def test_the_ends_that_owe_the_notice(
    ground: DismissalGround | None, cause: TerminationCause
) -> None:
    """Level 5 after six years: the sixteen days of a dismissal."""
    worker = Leaver(_ID, "5", _HIRED, _OPERAIO)
    act = date(2026, 3, 31)

    assert _notice(terminate(worker, act, cause, ground=ground)) == _notice(
        terminate(worker, act)
    )


def test_what_an_operaio_leaves_with() -> None:
    """Level 5 after six years, dismissed on 31 March 2026.

    Notice: sixteen days, (1,444.26 + 1,356.09 / 12) x 16 / 30 = 830.54.  The TFR
    takes the month and its twelfths of the tredicesima, 1,444.26 + 339.02, and
    neither the notice nor the ferie: none is in the list of art. 51.
    """
    result = terminate(Leaver(_ID, "5", _HIRED, _OPERAIO), date(2026, 3, 31))

    assert _notice(result) == [Decimal("830.54")]
    assert _base(result) == Decimal("1783.28")


def test_the_notice_of_an_impiegato_counts_for_the_tfr() -> None:
    """Level 1, two months: 2 x (1,884.96 + 1,753.41 / 12) = 4,062.16.

    The month, three twelfths of the tredicesima, 438.35, and the notice.  Art.
    49: "anche se sostituito dalla corrispondente indennità".
    """
    result = terminate(Leaver(_ID, "1", _HIRED, _IMPIEGATO), date(2026, 3, 31))
    (notice,) = _notice(result)

    assert notice == Decimal("4062.16")
    assert _base(result) == Decimal("1884.96") + Decimal("438.35") + notice


def test_ten_days_of_absence_without_reason() -> None:
    """The firm withholds the indemnity of the notice: 830.54, off the net."""
    result = terminate(
        Leaver(_ID, "5", _HIRED, _OPERAIO), date(2026, 3, 31), _RESIGNATION
    )

    assert amounts(result, "notice_worker_debt") == [Decimal("830.54")]


@pytest.mark.parametrize(
    ("level", "hired", "days", "base"),
    [
        ("1", date(2026, 1, 2), 10, "1662.00"),
        ("1", date(2026, 1, 12), 7, "1662.00"),
        ("2", date(2026, 2, 2), 10, "1523.52"),
        ("5", date(2026, 2, 2), 7, "1304.97"),
    ],
    ids=["third-month", "second-month", "level-two", "operaio"],
)
def test_a_dismissal_in_the_probation(
    level: str, hired: date, days: int, base: str
) -> None:
    """10 March 2026 is the 7th working day, the 15th closes ten of 22.

    No notice; the pay runs to the half of the month where the clause says it.
    """
    category = _OPERAIO if level == "5" else _IMPIEGATO
    result = terminate(
        Leaver(_ID, level, hired, category),
        date(2026, 3, 10),
        probation_until=date(2026, 4, 30),
    )

    assert _notice(result) == []
    assert amounts(result, "base_salary") == [
        (Decimal(base) * days / 22).quantize(Decimal("0.01"))
    ]


@pytest.mark.parametrize(
    ("ended", "withheld"),
    [(None, "50"), (date(2026, 3, 31), "300")],
    ids=["a-month", "the-end"],
)
def test_the_damages_by_instalments(ended: date | None, withheld: str) -> None:
    """Fifty euro of three hundred a month, all that is left at the end."""
    period = EmploymentPeriod(_HIRED, ended, _RESIGNATION if ended else None)
    loss = PersonalWithholding(
        "d",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(300),
        Decimal(50),
        whole_at_end=True,
    )
    result = commercio_run(
        ccnl_id=_ID,
        level_code="5",
        employment_period=period,
        personal_withholdings=(loss,),
    )

    assert amounts(result, "personal_withholding") == [Decimal(withheld)]


@pytest.mark.parametrize(
    ("level", "category", "track", "hired", "owed"),
    [
        ("5", _OPERAIO, "1-gruppo-4anni-L5", date(2022, 3, 21), "579.28"),
        (
            "4",
            _IMPIEGATO,
            "4-gruppo-impiegati-30mesi-L4-L2",
            date(2023, 9, 21),
            "1408.13",
        ),
    ],
    ids=["operaio-12-days", "impiegato-one-month"],
)
@pytest.mark.parametrize("cause", [_DISMISSAL, _RESIGNATION])
def test_the_notice_at_the_end_of_the_apprenticeship(
    cause: TerminationCause,
    level: str,
    category: WorkerCategory,
    track: str,
    hired: date,
    owed: str,
) -> None:
    """The act of 10 March, the end of the training on the 20th: whole from the 21st.

    Level 5: (1,343.58 + 1,255.41 / 12) x 12 / 30 = 579.28; from the act only two
    days were left after the 20th.  Level 4 at 90%, a month: 1,213.29 + 93.73 +
    1,213.29 / 12 = 1,408.13; at the pay of the qualified worker, 1,498.60.
    """
    end = date(2026, 3, 20)
    apprentice = Apprentice(
        months_elapsed=30 if level == "4" else 48,
        track=track,
        training_ends_on=end,
        hired_on_unemployment_benefit=False,
    )
    worker = Leaver(_ID, level, hired, category, apprentice)
    result = terminate(worker, date(2026, 3, 10), cause, ended=end)
    (due,) = (
        d.inputs
        for d in result.decisions
        if d.reason_code in {"notice_indemnity_due", "notice_withheld_from_worker"}
    )
    amount = Decimal(due["indemnity_months"]) * Decimal(due["monthly_pay"])

    assert money(amount) == Decimal(owed)
