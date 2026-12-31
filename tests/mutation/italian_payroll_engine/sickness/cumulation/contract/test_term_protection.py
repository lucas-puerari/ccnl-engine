"""Direct tests of job retention bounded separately from the paid tiers."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.cumulation.contract.rules import fixed_term_issues
from italian_payroll_engine.sickness.cumulation.results import cumulation_report
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.contract.paid.models import (
    PaidPeriodProportion,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules

_HIRE = date(2026, 1, 1)
_EXPIRY = date(2026, 3, 31)
_EARLY = date(2026, 3, 20)
_NEXT = date(2026, 4, 1)
_EPISODE = SicknessEpisode("sick", date(2026, 3, 30), _NEXT)


@pytest.mark.parametrize(
    ("worker", "duration", "end"),
    [
        (SicknessWorker(hired_on=_HIRE, contract_months=3), 90, _EXPIRY),
        (SicknessWorker(hired_on=_HIRE, term_ends_on=_EXPIRY), 90, _EXPIRY),
        (SicknessWorker(hired_on=_HIRE, employment_ends_on=_EARLY), 79, _EARLY),
        (
            SicknessWorker(
                hired_on=_HIRE, contract_months=3, employment_ends_on=_EARLY
            ),
            90,
            _EARLY,
        ),
        (SicknessWorker(hired_on=_HIRE), None, None),
        (SicknessWorker(term_ends_on=_EXPIRY), None, _EXPIRY),
    ],
)
def test_contract_duration_and_calendar_end(
    worker: SicknessWorker, duration: int | None, end: date | None
) -> None:
    """Use months for pay when given, but do not protect past an actual end."""
    assert worker.contract_days() == duration
    assert worker.protection_ends_on() == end


def _treatment(worker: SicknessWorker, scale: bool | None) -> CumulativeTreatment:
    paid = (
        None
        if scale is None
        else PaidPeriodProportion(
            reference_days=540,
            minimum_days=30,
            maximum_days=180,
            full_under_months=2,
            scale_by_contract=scale,
            provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
        )
    )
    cumulation = SicknessCumulation(
        window_years=3,
        reduced_integration_rate=Decimal(0),
        bands=(
            SicknessSeniorityBand(
                seniority_months_from=0, full_pay_days=270, comporto_days=540
            ),
        ),
        fixed_term_paid_period=paid,
    )
    rules = SicknessRules(
        carenza_integration_rate=Decimal(1),
        full_pay_integration_rate=Decimal(1),
        cumulation=cumulation,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    return CumulativeTreatment(rules, cumulation, _EPISODE, (), worker)


@pytest.mark.parametrize(
    ("fixed", "scale", "past_end"),
    [
        (True, True, True),
        (True, False, False),
        (False, True, False),
        (True, None, False),
    ],
)
def test_job_protection_ends_after_the_last_contract_date(
    fixed: bool, scale: bool | None, past_end: bool
) -> None:
    """The last day is still protected; other modes ignore the contract date."""
    worker = SicknessWorker(fixed_term=fixed, hired_on=_HIRE, term_ends_on=_EXPIRY)
    t = _treatment(worker, scale)
    assert not t.day(2, _EXPIRY).beyond_comporto
    after = t.day(3, _NEXT)
    assert after.beyond_comporto is past_end
    assert after.rate == Decimal(0 if past_end else 1)


@pytest.mark.parametrize(
    ("worker", "missing"),
    [
        (SicknessWorker(fixed_term=True), True),
        (SicknessWorker(fixed_term=True, contract_months=3), True),
        (SicknessWorker(fixed_term=True, hired_on=_HIRE, contract_months=3), False),
    ],
)
def test_request_facts_if_the_length_or_end_is_unknown(
    worker: SicknessWorker, missing: bool
) -> None:
    """A provisional calculation identifies the missing term facts."""
    t = _treatment(worker, True)
    rules = cast("SickPayRules", SimpleNamespace(ccnl=t.rules, worker=worker))
    terms = SicknessTerms(fixed_term=True, rules=rules)
    report = cumulation_report(t, (_EXPIRY, _NEXT))
    issues = fixed_term_issues(_EPISODE, report, terms)
    assert [issue.code for issue in issues] == (
        ["sickness_contract_months_unknown"] if missing else []
    )
