"""A separate diagnosis window only continues job protection."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.comporto.diagnosis.models import (
    DiagnosisProtection,
)
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay, SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.cumulation.year.serious.rules import (
    protect_diagnosis,
)
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.integration.share.models import FixedTermDailyShare
from italian_payroll_engine.sickness.models import SicknessEpisode

_ONE = Decimal(1)
_ONCOLOGY = SeriousIllnessKind.ONCOLOGICAL
_CLAUSE = DiagnosisProtection(
    diagnosis=_ONCOLOGY,
    permanent_only=True,
    protected_months=12,
    lookback_months=18,
    provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
)


@pytest.mark.parametrize(
    ("clause", "condition", "term", "apprentice", "beyond", "previous", "protected"),
    [
        (_CLAUSE, _ONCOLOGY, False, False, True, False, True),
        (_CLAUSE, _ONCOLOGY, False, False, True, True, False),
        (None, _ONCOLOGY, False, False, True, False, False),
        (_CLAUSE, None, False, False, True, False, False),
        (_CLAUSE, _ONCOLOGY, True, False, True, False, False),
        (_CLAUSE, _ONCOLOGY, False, True, True, False, False),
        (_CLAUSE, _ONCOLOGY, False, False, False, False, False),
    ],
)
def test_only_added_protection_is_unpaid(
    clause: DiagnosisProtection | None,
    condition: SeriousIllnessKind | None,
    term: bool,
    apprentice: bool,
    beyond: bool,
    previous: bool,
    protected: bool,
) -> None:
    """The last 18 months can include an older absence outside the ordinary window."""
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        diagnosis_protection=clause,
    )
    day = date(2026, 7, 15)
    illness = SicknessEpisode(
        "a", date(2026, 1, 1), day, serious_illness_kind=condition
    )
    earlier = (
        (SicknessEpisode("b", date(2025, 1, 16), date(2025, 7, 14)),)
        if previous
        else ()
    )
    year = YearTreatment(
        rules,
        illness,
        earlier,
        SicknessWorker(fixed_term=term, apprentice=apprentice),
        lambda _: _ONE,
    )
    original = CcnlDay(beyond, _ONE, _ONE)
    result = protect_diagnosis(year, day, original)
    assert result == (
        CcnlDay(False, _ONE, Decimal(0), employer_unpaid=True)
        if protected
        else original
    )


def test_work_streak_does_not_follow_the_hiring_date() -> None:
    """A missing or too-short certified streak is not thirty days of work."""
    paid = FixedTermDailyShare(from_day=31, annual_max_days=45, continuous_work_days=30)
    assert not paid.has_work_streak(None)
    assert not paid.has_work_streak(29)
    assert paid.has_work_streak(30)
    assert FixedTermDailyShare(from_day=31, annual_max_days=45).has_work_streak(None)
