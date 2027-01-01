"""The comporto of a fixed-term contract as a part of its planned length.

Multiservizi art. 11: "limitata ad un periodo massimo pari ad un terzo della
durata del contratto iniziale", months of 30 days, against the 365 days of a
permanent contract.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.sickness.comporto.models import (
    ApprenticeWindow,
    ComportoWindow,
)
from italian_payroll_engine.sickness.comporto.rules import for_worker
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.contract_length.rules import (
    contract_length_issues,
)
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_START = date(2026, 1, 1)


def _rules() -> SicknessRules:
    work = load_ccnl("multiservizi-anip").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    return work.sickness_rules


_SHARE = _rules().comporto_windows[0].fixed_term_share
_WINDOW = ComportoWindow(
    seniority_months_from=0,
    window_months=36,
    window_days=1095,
    comporto_days=365,
    fixed_term_share=_SHARE,
)


def _fixed(months: int | None) -> SicknessWorker:
    return SicknessWorker(fixed_term=True, contract_months=months)


@pytest.mark.parametrize(
    ("worker", "days"),
    [
        (_fixed(1), 10),
        (_fixed(6), 60),
        (_fixed(36), 360),
        (_fixed(37), 365),
        (_fixed(None), 365),
        (SicknessWorker(contract_months=6), 365),
    ],
    ids=["one", "six", "thirty-six", "thirty-seven", "unstated", "permanent"],
)
def test_a_third_of_the_contract_at_most(worker: SicknessWorker, days: int) -> None:
    """The shorter of the two; the window of the others is kept."""
    own = for_worker(_WINDOW, worker)

    assert own is not None
    assert own.comporto_days == days
    assert (own is _WINDOW) is (not worker.fixed_term or worker.contract_months is None)


def test_a_window_without_a_share_is_kept() -> None:
    """The other CCNLs: the length of the contract changes nothing."""
    plain = _WINDOW.model_copy(update={"fixed_term_share": None})
    assert for_worker(plain, _fixed(6)) is plain


def test_an_apprentice_keeps_the_own_window() -> None:
    """An apprentice comporto of its own wins over the part of the contract."""
    window = _WINDOW.model_copy(
        update={"apprentice": ApprenticeWindow(comporto_days=240)}
    )
    worker = SicknessWorker(fixed_term=True, contract_months=6, apprentice=True)
    own = for_worker(window, worker)

    assert own is not None
    assert own.comporto_days == 240


def _year(days: int, worker: SicknessWorker, rules: SicknessRules) -> YearTreatment:
    last = _START + timedelta(days=days - 1)
    ill = SicknessEpisode("ill", _START, last)
    return YearTreatment(rules, ill, (), worker, lambda _: Decimal(1))


def test_the_unstated_length_is_asked_past_ten_days() -> None:
    """A contract of a month keeps the job ten days: on the eleventh it counts."""
    rules = _rules()
    assert contract_length_issues(_year(10, _fixed(None), rules)) == ()
    (issue,) = contract_length_issues(_year(11, _fixed(None), rules))

    assert issue.code == "sickness_contract_length_unknown"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert (issue.fact, issue.capability) == ("planned_months", "sickness")
    assert issue.message == (
        "sickness episode 'ill': the CCNL keeps the job of a fixed-term worker "
        "for 1/3 of the length of the contract at most, and pays no integration "
        "past it; state its planned length (FixedTerm.planned_months), the "
        "comporto of a permanent contract holds meanwhile"
    )


def test_nothing_is_asked_when_the_length_changes_nothing() -> None:
    """A stated length, a permanent contract, a CCNL without the clause."""
    rules = _rules()
    windows = tuple(
        w.model_copy(update={"fixed_term_share": None}) for w in rules.comporto_windows
    )
    plain = rules.model_copy(update={"comporto_windows": windows})
    none = rules.model_copy(update={"comporto_windows": ()})

    for worker, own in (
        (_fixed(6), rules),
        (SicknessWorker(), rules),
        (_fixed(None), plain),
        (_fixed(None), none),
    ):
        assert contract_length_issues(_year(90, worker, own)) == ()
