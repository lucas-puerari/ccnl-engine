"""The days a worker with tuberculosis is paid a monthly sum for."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.pay.tuberculosis.models import (
    TuberculosisAllowance,
)
from italian_payroll_engine.sickness.pay.tuberculosis.rules import (
    tuberculosis_allowance,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_TBC = SeriousIllnessKind.TUBERCULOSIS_CARE
_CLAUSE = TuberculosisAllowance(
    monthly=Decimal(31),
    kept_months=2,
    after_discharge_months=1,
    provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
)


def _terms(clause: TuberculosisAllowance | None = _CLAUSE) -> SicknessTerms:
    ccnl = SicknessRules(
        carenza_integration_rate=Decimal(0),
        full_pay_integration_rate=Decimal(1),
        tuberculosis_allowance=clause,
    )
    rules = SickPayRules(load_sick_pay_rates(), True, ccnl)
    return SicknessTerms(quota=None, rules=rules)


def _segment(
    first: int, last: int, kind: SickDayKind = SickDayKind.BEYOND_COMPORTO
) -> SickDaySegment:
    days = date(2026, 3, first), date(2026, 3, last)
    return SickDaySegment(*days, 1, kind, Decimal(0), Decimal(0))


def _episode(
    started: date = date(2026, 2, 1),
    kind: SeriousIllnessKind | None = _TBC,
    stays: tuple[tuple[date, date], ...] | None = None,
) -> SicknessEpisode:
    return SicknessEpisode(
        "a", started, date(2026, 4, 30), serious_illness_kind=kind, hospital_stays=stays
    )


def _due(
    episode: SicknessEpisode, *segments: SickDaySegment, terms: SicknessTerms
) -> Decimal:
    pay = EpisodePay(segments, tuple(Decimal(1) for _ in segments))
    return tuberculosis_allowance(episode, pay, terms)


def test_each_day_past_the_comporto_is_a_share_of_the_month() -> None:
    """31 a month in March is 1 a day: 3 and 2 days, not the paid ones."""
    segments = (
        _segment(1, 9, SickDayKind.INDEMNIFIED),
        _segment(10, 12),
        _segment(20, 21),
    )
    assert _due(_episode(), *segments, terms=_terms()) == Decimal(5)


@pytest.mark.parametrize(
    ("started", "stays", "due"),
    [
        (date(2026, 2, 1), None, 31),
        (date(2026, 1, 31), None, 30),
        (date(2026, 1, 11), None, 10),
        (date(2026, 1, 2), None, 1),
        (date(2026, 1, 1), None, 0),
        (date(2025, 12, 1), None, 0),
        (date(2026, 1, 1), ((date(2026, 2, 1), date(2026, 2, 9)),), 9),
        (date(2026, 1, 11), ((date(2026, 1, 12), date(2026, 2, 2)),), 10),
    ],
    ids=[
        "to-the-end",
        "but-the-last-day",
        "ten-days",
        "one-day",
        "over",
        "long-over",
        "after-a-discharge",
        "discharge-not-later",
    ],
)
def test_the_sum_ends_with_the_right_to_the_job(
    started: date, stays: tuple[tuple[date, date], ...] | None, due: int
) -> None:
    """Two months from the illness, or one from the discharge when later."""
    episode = _episode(started, stays=stays)
    assert _due(episode, _segment(1, 31), terms=_terms()) == Decimal(due)


@pytest.mark.parametrize(
    ("kind", "terms"),
    [
        (SeriousIllnessKind.ONCOLOGICAL, _terms()),
        (None, _terms()),
        (_TBC, _terms(None)),
        (_TBC, SicknessTerms(quota=None, rules=None)),
    ],
    ids=["another-diagnosis", "none-stated", "no-clause", "no-rules"],
)
def test_nothing_without_the_diagnosis_or_the_clause(
    kind: SeriousIllnessKind | None, terms: SicknessTerms
) -> None:
    """The sum is of this illness and of a CCNL that grants it."""
    assert _due(_episode(kind=kind), _segment(1, 31), terms=terms) == Decimal(0)
