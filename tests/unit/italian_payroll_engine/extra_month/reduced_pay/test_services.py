"""The shares of a parental leave, a named absence and a sickness."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.extra_month.days.rules import absence_days
from italian_payroll_engine.extra_month.reduced_pay.services import (
    _absence_shares,
    _parental_shares,
    _sickness_shares,
    reduced_shares,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_SCHOOL = load_ccnl("istruzione-ricerca-aran")
_FIRST, _LAST = date(2026, 6, 1), date(2026, 6, 30)


def _leave(
    taken: ParentalLeaveTaken | None = None, before: int | None = 0
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        _FIRST,
        _LAST,
        date(2026, 1, 1),
        taken or ParentalLeaveTaken(0, 0, 0),
        protection_ended_on=date(2026, 2, 1),
        topped_up_days_before=before,
        individual_income=Decimal(100000),
    )


def _june(share: str) -> dict[date, Decimal]:
    return dict.fromkeys(absence_days(_FIRST, _LAST), Decimal(share))


@pytest.mark.parametrize("preserve", [False, True])
def test_reduced_pay_rule_can_preserve_parental_ratei(*, preserve: bool) -> None:
    """The opt-in protects all parental days, without changing other agreements."""
    clause = _SCHOOL.parameters.thirteenth_reduced_pay
    assert clause is not None
    edited = clause.model_copy(update={"preserve_parental": preserve})
    parameters = _SCHOOL.parameters.model_copy(
        update={"thirteenth_reduced_pay": edited}
    )
    ccnl = _SCHOOL.model_copy(update={"parameters": parameters})
    july = date(2026, 7, 1)
    suspension = AbsenceEvent(
        july,
        hours=Decimal(6),
        reason="criminal_case_suspension",
        suspends_accrual=False,
    )
    assert reduced_shares(ccnl, (_leave(before=None), suspension), "ASSISTENTE") == (
        ({} if preserve else _june("0.8")) | {july: Decimal("0.5")}
    )


def test_the_days_the_clause_pays_whole_reduce_nothing() -> None:
    """Art. 34 c. 3: the first 30 days of the child are paid 100%."""
    assert _parental_shares(_SCHOOL, _leave()) == {}


def test_without_stated_days_the_clause_counts_as_used_up() -> None:
    """Days already topped up unknown: the law's 80% applies to June."""
    assert _parental_shares(_SCHOOL, _leave(before=None)) == _june("0.8")


def test_without_a_clause_the_days_keep_the_share_of_the_law() -> None:
    """The first months of the leave are paid 80% (D.Lgs. 151/2001 art. 34)."""
    bare = _SCHOOL.model_copy(update={"work_rules": None})
    assert _parental_shares(bare, _leave()) == _june("0.8")


def test_days_beyond_the_indemnified_months_keep_nothing() -> None:
    """All the months used and the income above the limit: no indemnity."""
    bare = _SCHOOL.model_copy(update={"work_rules": None})
    used = ParentalLeaveTaken(own_days=90, enhanced_days=90, shared_days=90)
    assert _parental_shares(bare, _leave(used)) == _june("0")


def test_a_sickness_without_work_rules_has_no_reduced_share() -> None:
    """No rules, no band to fall into."""
    bare = _SCHOOL.model_copy(update={"work_rules": None})
    episode = SicknessEpisode("one", date(2026, 1, 1), date(2026, 12, 31))
    assert _sickness_shares(bare, episode, (episode,)) == {}


def test_a_named_absence_takes_the_share_of_its_reason_on_the_day() -> None:
    """Sanita': the paid precautionary suspension holds from 22 May 2018."""
    event = AbsenceEvent(
        _FIRST,
        hours=Decimal(6),
        reason="paid_precautionary_suspension",
        suspends_accrual=False,
    )
    assert _absence_shares(load_ccnl("sanita-aran"), event) == {_FIRST: Decimal(1)}
