"""Poste arts. 19, 24 and 83, pp. 45, 71 and 150-152: the end of the work.

Art. 19 c. VIII: a dismissal in the trial after the first month pays "la
retribuzione fino alla metà o alla fine del mese in corso"; in the first month,
and on a resignation, only the service.  Art. 24: at the end of the training
of an apprentice either party gives "un preavviso di 15 giorni".  Art. 83: on a
dismissal two, three and four months of notice; on a death the heirs are paid
the indemnity.

September 2026, level C 1,957.42 (annex 9, p. 177): half a month 978.71; 17
days 1,957.42 / 26 x 17 = 1,279.85.  Three months with the twelfths of the 13th
and 14th: 1,957.42 x 14 / 12 x 3 = 6,850.97.  An apprentice for level E is paid
level F: 1,598.04 x 14 / 12 / 2 = 932.19.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("poste-italiane-k700")

_AGREEMENT = "poste-italiane-k700"
_START = date(2026, 9, 1)
_END = date(2026, 9, 30)
_CAUSE = TerminationCause


@pytest.mark.parametrize(
    ("ended", "cause", "paid"),
    [
        (date(2026, 9, 20), _CAUSE.DISMISSAL, "1279.85"),
        (date(2026, 10, 9), _CAUSE.DISMISSAL, "978.71"),
        (date(2026, 10, 20), _CAUSE.DISMISSAL, "1957.42"),
        (date(2026, 10, 9), _CAUSE.RESIGNATION, "602.29"),
    ],
    ids=["first-month", "first-half", "second-half", "resignation"],
)
def test_an_end_in_the_trial(ended: date, cause: TerminationCause, paid: str) -> None:
    """Art. 19 c. VIII: half a month, the month, or 17 and 8 days served."""
    result = run(
        "regular",
        ended.month,
        hired=_START,
        ccnl=_AGREEMENT,
        period=EmploymentPeriod(
            _START, ended, ended_by=cause, probation_until=date(2026, 11, 30)
        ),
        employment={"level_code": "C", "category": WorkerCategory.IMPIEGATO},
    )
    fixed = [
        i.amount
        for i in result.pay_items
        if i.kind in {"base_salary_earning", "fixed_allowance_earning"}
    ]
    assert sum(fixed, Decimal(0)) == Decimal(paid)


def test_the_end_of_an_apprenticeship() -> None:
    """Art. 24, Preavviso c. I: 15 days at the level the apprentice is paid."""
    start = date(2023, 10, 1)
    result = run(
        "regular",
        9,
        hired=start,
        ccnl=_AGREEMENT,
        period=EmploymentPeriod(
            start, _END, ended_by=_CAUSE.DISMISSAL, just_cause=False
        ),
        employment={
            "level_code": "E",
            "category": WorkerCategory.IMPIEGATO,
            "contract_type": Apprentice(
                months_elapsed=35, programme_months=36, training_ends_on=_END
            ),
        },
        events=(NoticeIndemnityEvent(received_on=_END),),
    )
    assert amount(result, "_evt0") == Decimal("932.19")


@pytest.mark.parametrize(
    "cause", [_CAUSE.DISMISSAL, _CAUSE.DEATH], ids=["dismissal", "death"]
)
def test_the_indemnity_of_eight_years(cause: TerminationCause) -> None:
    """Art. 83 cc. I, IV and VII: three months between five and ten years."""
    start = date(2018, 1, 1)
    result = run(
        "regular",
        9,
        hired=start,
        ccnl=_AGREEMENT,
        period=EmploymentPeriod(
            start,
            _END,
            ended_by=cause,
            just_cause=False if cause is _CAUSE.DISMISSAL else None,
        ),
        employment={"level_code": "C", "category": WorkerCategory.IMPIEGATO},
        events=(NoticeIndemnityEvent(received_on=_END),),
    )
    assert amount(result, "_evt0") == Decimal("6850.97")


def test_no_notice_in_the_trial() -> None:
    """Art. 19 c. VII, p. 45: "senza obbligo di preavviso"."""
    ended = date(2026, 10, 9)
    result = run(
        "regular",
        10,
        hired=_START,
        ccnl=_AGREEMENT,
        period=EmploymentPeriod(
            _START,
            ended,
            ended_by=_CAUSE.DISMISSAL,
            just_cause=False,
            probation_until=date(2026, 11, 30),
        ),
        employment={"level_code": "C", "category": WorkerCategory.IMPIEGATO},
        events=(NoticeIndemnityEvent(received_on=ended),),
    )
    assert not any(i.kind == "notice_indemnity_item" for i in result.pay_items)


def test_an_illness_in_the_trial_is_paid() -> None:
    """Art. 19 c. V, p. 44: the pay of a worker out of the trial."""
    result = run(
        "regular",
        9,
        hired=_START,
        ccnl=_AGREEMENT,
        period=EmploymentPeriod(_START, None, probation_until=date(2026, 11, 30)),
        employment={"level_code": "C", "category": WorkerCategory.IMPIEGATO},
        events=(SicknessEpisode("s", date(2026, 9, 7), date(2026, 9, 18)),),
    )
    assert result.paid_gross == Decimal("1957.42")
