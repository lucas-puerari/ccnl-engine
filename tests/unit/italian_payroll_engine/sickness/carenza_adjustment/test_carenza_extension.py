"""Certificate length, idempotency and the threshold for waiting pay."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock, call

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.carenza_adjustment import rules
from italian_payroll_engine.sickness.carenza_adjustment.rules import carenza_adjustment
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms
from italian_payroll_engine.types import present


def test_cut_remembers_largest_certificate_end() -> None:
    """A certificate to 6 February survives the cut at 31 January."""
    episode = SicknessEpisode("same", date(2026, 1, 28), date(2026, 2, 6))
    cut = episode.through(date(2026, 1, 31))
    assert cut.ended_on == date(2026, 1, 31)
    assert cut.certified_until == date(2026, 2, 6)
    assert cut.through(date(2026, 1, 30)).certified_until == date(2026, 2, 6)


@pytest.mark.parametrize("value", ["2026-02-06", date(2026, 1, 30)])
def test_invalid_certificate_end(value: object) -> None:
    """Reject non-date values and ends before the recorded episode."""
    with pytest.raises(InvalidInputError, match="certified_until"):
        SicknessEpisode(
            "same",
            date(2026, 1, 28),
            date(2026, 1, 31),
            certified_until=value,  # type: ignore[arg-type]
        )


@pytest.mark.parametrize("missing", ["employed", "rules", "quota", "chain"])
def test_without_the_terms_of_a_paid_run_nothing_is_adjusted(
    terms: SicknessTerms, missing: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each of the four facts independently prevents adjustment when absent."""
    pay = Mock()
    monkeypatch.setattr(rules, "episode_pay", pay)
    incomplete = {
        "employed": replace(terms, employed=None),
        "rules": replace(terms, rules=None),
        "quota": replace(terms, quota=None),
        "chain": replace(terms, chain=None),
    }
    assert carenza_adjustment(_EXTENDED, incomplete[missing]) is None
    pay.assert_not_called()


_START, _JAN_END = date(2026, 1, 28), date(2026, 1, 31)
_FEB_START, _FEB_END = date(2026, 2, 1), date(2026, 2, 28)
_OLD = SicknessEpisode("same", _START, date(2026, 2, 2))
_EXTENDED = SicknessEpisode(
    "same", _START, date(2026, 2, 3), certified_until=date(2026, 2, 6)
)


@pytest.fixture
def terms() -> SicknessTerms:
    """Set February terms with a January episode and a dated source.

    Returns:
        The terms passed to the closed-day adjustment.
    """
    ccnl = load_ccnl("acconciatura-estetica-confartigianato")
    clause = present(present(ccnl.work_rules).sickness_rules)
    return SicknessTerms(
        employed=(_FEB_START, _FEB_END),
        rules=SickPayRules(load_sick_pay_rates(), True, clause),
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        history=SicknessHistory((_OLD,)),
        counted=Decimal(5),
        source=present(clause.provenance).location,
    )


def test_carenza_adjustment_only_resettles_closed_days(
    terms: SicknessTerms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """€12 - €5 - (€20 - €14) is €1 for the original two waiting units."""
    segment = SickDaySegment(
        _START, _JAN_END, 1, SickDayKind.CARENZA, Decimal(0), Decimal(1)
    )
    paid = Mock(
        side_effect=[
            EpisodePay(
                (segment,), (Decimal(2),), carenza=Decimal(5), absence=Decimal(14)
            ),
            EpisodePay(
                (segment,), (Decimal(3),), carenza=Decimal(12), absence=Decimal(20)
            ),
        ]
    )
    monkeypatch.setattr(rules, "episode_pay", paid)
    amount, units, decision = present(carenza_adjustment(_EXTENDED, terms))
    close_terms = replace(terms, history=SicknessHistory(), counted=Decimal(0))
    assert paid.call_args_list == [
        call(
            replace(_EXTENDED, ended_on=date(2026, 2, 2)),
            (_START, _JAN_END),
            close_terms,
        ),
        call(_EXTENDED, (_START, _JAN_END), close_terms),
    ]
    assert (amount, units, decision.amount, decision.capability, decision.source) == (
        Decimal(1),
        Decimal(2),
        Decimal(1),
        "sickness",
        terms.source,
    )
    assert decision.inputs == {
        "episode_id": "same",
        "closed_from": "2026-01-28",
        "closed_until": "2026-01-31",
        "previous_certified_until": "2026-02-02",
        "certified_until": "2026-02-06",
        "previous_carenza": Decimal(5),
        "current_carenza": Decimal(12),
        "previous_deduction": Decimal(14),
        "current_deduction": Decimal(20),
    }


@pytest.mark.parametrize("already_closed", [True, False])
def test_no_resettlement_for_an_unchanged_certificate_or_a_current_start(
    terms: SicknessTerms, monkeypatch: pytest.MonkeyPatch, already_closed: bool
) -> None:
    """No replay without a later certificate for days before the employed span."""
    pay = Mock()
    monkeypatch.setattr(rules, "episode_pay", pay)
    if already_closed:
        episode = _OLD
    else:
        episode = replace(_EXTENDED, started_on=_FEB_START)
        terms = replace(
            terms, history=SicknessHistory((replace(_OLD, started_on=_FEB_START),))
        )
    assert carenza_adjustment(episode, terms) is None
    pay.assert_not_called()
