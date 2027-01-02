"""Assurance for sick pay that depends on hospital stays or convalescence."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sickness.cumulation.hospital_issues.rules import (
    CONVALESCENCE_UNKNOWN,
    HOSPITAL_STAY,
    HOSPITAL_STAY_UNKNOWN,
    hospital_issue,
)
from italian_payroll_engine.sickness.cumulation.results import CumulationReport
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_FIRST = date(2026, 3, 2)
_LAST = date(2026, 3, 5)
_BAND = SicknessSeniorityBand(
    seniority_months_from=0, full_pay_days=4, comporto_days=10
)


@pytest.mark.parametrize(
    ("clause", "admitted", "days", "code", "fact", "cause"),
    [
        pytest.param(
            {"hospital_excluded_from_counts": True},
            None,
            4,
            HOSPITAL_STAY_UNKNOWN,
            "hospital_stays",
            IssueCause.FACT,
            id="stays-can-change-the-count-even-at-full-pay",
        ),
        pytest.param(
            {"hospital_excluded_from_counts": True, "convalescence_max_days": 120},
            ((_FIRST, _FIRST),),
            3,
            CONVALESCENCE_UNKNOWN,
            "convalescence",
            IssueCause.FACT,
            id="recovery-can-change-the-count-after-discharge",
        ),
        pytest.param(
            {"hospital_stay": {"more_than_days": 1, "max_full_days": 7}},
            None,
            5,
            HOSPITAL_STAY_UNKNOWN,
            "hospital_stays",
            IssueCause.FACT,
            id="known-clause-may-restore-full-pay",
        ),
        pytest.param(
            {}, None, 5, HOSPITAL_STAY, None, IssueCause.RULE, id="unmodelled-clause"
        ),
    ],
)
def test_hospital_uncertainty_is_provisional_for_sickness(
    clause: dict[str, object],
    admitted: tuple[tuple[date, date], ...] | None,
    days: int,
    code: str,
    fact: str | None,
    cause: IssueCause,
) -> None:
    """The issue identifies the fact or rule holding up provisional sick pay."""
    cumulation = SicknessCumulation.model_validate({
        "window_years": 1,
        "reduced_integration_rate": "0.5",
        "bands": [_BAND],
        **clause,
    })
    ccnl = SicknessRules(
        carenza_integration_rate=Decimal(1),
        full_pay_integration_rate=Decimal(1),
        cumulation=cumulation,
    )
    terms = SicknessTerms(rules=SickPayRules(load_sick_pay_rates(), True, ccnl))
    episode = SicknessEpisode("sick", _FIRST, _LAST, hospital_stays=admitted)
    report = CumulationReport(
        band=_BAND,
        chain_days=days,
        window_days=days,
        reduced=days > _BAND.full_pay_days,
        seniority_reach=False,
        band_changes=False,
        history_reach=False,
        exemption_reach=False,
    )

    issue = hospital_issue(episode, report, terms)

    assert issue is not None
    assert (issue.code, issue.fact, issue.cause) == (code, fact, cause)
    assert issue.capability == "sickness"
    assert issue.status is CalculationStatus.PROVISIONAL
