"""The sick days past the comporto, and those a certified disability adds.

Informatica Unimatica: 365 days, and the 90 of an absence over a month, from 1 July
2025 end on 28 September 2026; a certified disability adds 90 days, to 27 December.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.past.rules import (
    DaysPastComporto,
    days_past_comporto,
    still_accrued,
)
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present

_RULES = present(
    present(load_ccnl("informatica-pmi-unimatica").work_rules).sickness_rules
)
_COUNT = present(_RULES.cumulation)
_FIRST_PAST = date(2026, 9, 29)


def _ill(ended: date) -> SicknessEpisode:
    return SicknessEpisode(
        "long",
        date(2025, 7, 1),
        ended,
        hospital_stays=(),
        serious_illness=False,
        excluded_comporto_days=(),
    )


def _days(first: date, last: date) -> frozenset[date]:
    return frozenset(first + timedelta(days=n) for n in range((last - first).days + 1))


_END = date(2027, 1, 10)


@pytest.mark.parametrize(
    ("worker", "added"),
    [
        (SicknessWorker(disabled=True), _days(_FIRST_PAST, date(2026, 12, 27))),
        (SicknessWorker(disabled=False), frozenset()),
        (SicknessWorker(), frozenset()),
        (None, frozenset()),
    ],
    ids=["disabled", "not-disabled", "not-stated", "no-worker"],
)
def test_the_days_a_disability_adds_are_told_apart(
    worker: SicknessWorker | None, added: frozenset[date]
) -> None:
    """Every day from 29 September is past the comporto; 90 of them are added."""
    for events, recorded in (([_ill(_END)], []), ([], [_ill(_END)])):
        found = days_past_comporto(events, recorded, _RULES, _COUNT, worker)

        assert found.every == _days(_FIRST_PAST, _END)
        assert found.disability == added


def test_an_illness_within_the_comporto_has_none() -> None:
    """The last day of the comporto."""
    found = days_past_comporto([_ill(date(2026, 9, 28))], [], _RULES, _COUNT)

    assert found == DaysPastComporto()
    assert found.every == found.disability == frozenset()


def test_what_a_run_still_accrues() -> None:
    """By the clauses of the CCNL on the ratei and on the leave."""
    leave = present(_COUNT.leave_past_comporto)
    ratei = "stops the ratei and goes on accruing ferie, permits, TFR"
    ferie_alone = leave.model_copy(update={"disability_days": False})

    assert still_accrued(_COUNT) == (
        "stops the ratei, the permits and the ferie above the four weeks of the law "
        "and goes on accruing TFR"
    )
    for clause in (None, ferie_alone):
        count = _COUNT.model_copy(update={"leave_past_comporto": clause})
        assert still_accrued(count) == ratei
    plain = _COUNT.model_copy(
        update={"leave_past_comporto": None, "extra_months_within_comporto": False}
    )
    for none in (None, plain):
        assert still_accrued(none) == "goes on accruing ratei, ferie, permits, TFR"
