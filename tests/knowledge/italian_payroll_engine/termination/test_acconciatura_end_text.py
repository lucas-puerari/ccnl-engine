"""Acconciatura: the notice, the end of an apprenticeship, the TFR.

- Art. 38, verbale of 21 May 2024 (PDF p. 3): 20 working days at levels 1, 2 and 3, 15
  at level 4, for a dismissal and for a resignation, from any day of the month.
- Art. 25 point 14 of the renewal of 20 May 2024 (PDF p. 9): at the end of the
  apprenticeship "ciascuna delle parti può recedere [...] con preavviso decorrente dal
  termine del suddetto periodo".
- Art. 39 of the CCNL of 3 October 2011 (PDF p. 43): the TFR "nella misura di 30/30".

By hand, level 3 with three increments, 1,495.25 a month and 1,619.85 with a twelfth
of the thirteenth.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice, TerminationCause, WorkerCategory
from italian_payroll_engine.pay_item.rounding.policies import money
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
    tfr_quota,
)

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_ID = "acconciatura-estetica-confartigianato"
_OPERAIO = WorkerCategory.OPERAIO
_DISMISSAL, _RESIGNATION = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.parametrize(
    ("level", "days"), [("1", 20), ("2", 20), ("3", 20), ("4", 15)]
)
def test_the_length_of_the_notice(level: str, days: int) -> None:
    """The same after one year and after eleven, whoever ends the employment."""
    for cause in (_DISMISSAL, _RESIGNATION):
        for months in (12, 132):
            assert length(_ID, level, months, _OPERAIO, cause) == (0, days)


def test_the_notice_not_worked() -> None:
    """The 20 working days after 31 March 2026 end on 29 April: 20 of its 22.

    1,619.854 x 20 / 22 = 1,472.59.  Monday 6 April is Easter Monday.
    """
    result = terminate(Leaver(_ID, "3", date(2020, 1, 1), _OPERAIO), date(2026, 3, 31))
    due = decision(result, "notice_indemnity_due").inputs

    assert (due["notice_last_day"], due["unworked_days"]) == ("2026-04-29", "20")
    assert money(Decimal(due["indemnity_months"]) * Decimal(due["monthly_pay"])) == (
        Decimal("1472.59")
    )


@pytest.mark.parametrize(
    ("cause", "reason"),
    [
        (_DISMISSAL, "notice_indemnity_due"),
        (_RESIGNATION, "notice_withheld_from_worker"),
    ],
    ids=["dismissal", "resignation"],
)
def test_the_notice_at_the_end_of_the_apprenticeship(
    cause: TerminationCause, reason: str
) -> None:
    """The act of 10 March, the end of the training on the 20th: whole, from the 21st.

    Of the twenty working days after the act, eight would end by the 20th.
    """
    apprentice = Apprentice(
        months_elapsed=59,
        track="gruppo_1",
        training_ends_on=date(2026, 3, 20),
        hired_on_unemployment_benefit=False,
    )
    worker = Leaver(_ID, "3", date(2021, 3, 21), _OPERAIO, apprentice)
    result = terminate(worker, date(2026, 3, 10), cause, ended=date(2026, 3, 20))
    due = decision(result, reason).inputs

    assert due["unworked_days"] == "20"


def test_the_tfr_of_a_month() -> None:
    """1,495.25 / 13.5 = 110.76, less 0.50% of the INPS base, 7.56.

    The base is the least of the law, 58.13 a day for 26 days, 1,511.
    """
    month = commercio_run(ccnl_id=_ID, level_code="3", category=_OPERAIO)

    assert tfr_quota(month) == Decimal("103.20")
