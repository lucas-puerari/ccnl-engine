"""A CCNL read and found without a clause on hospital stays."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.cumulation.handlers import (
    HOSPITAL_STAY,
    cumulation_issues,
)
from italian_payroll_engine.sickness.cumulation.results import CumulationReport
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules

_BAND = SicknessSeniorityBand(
    seniority_months_from=0, full_pay_days=180, comporto_days=365
)
_READ = RuleProvenance(
    status=ProvenanceStatus.DERIVED,
    location=SourceLocation(
        source_document=SourceDocument(
            document_id="text", title="The text", kind=SourceKind.ALTRO
        ),
        page="18",
    ),
)
_REDUCED = CumulationReport(
    band=_BAND,
    chain_days=200,
    window_days=200,
    reduced=True,
    seniority_reach=False,
    band_changes=False,
    history_reach=False,
    exemption_reach=False,
)


def _cumulation(**rules: object) -> SicknessCumulation:
    return SicknessCumulation.model_validate({
        "window_years": 2,
        "reset_after_days": 1,
        "reduced_integration_rate": "0.5",
        "bands": [_BAND],
        **rules,
    })


@pytest.mark.parametrize(
    ("read", "codes"), [(None, [HOSPITAL_STAY]), (_READ, [])], ids=["unread", "read"]
)
def test_only_an_unread_text_leaves_the_stays_open(
    read: RuleProvenance | None, codes: list[str]
) -> None:
    """A reduced day of a text without the clause is paid as it stands."""
    ccnl = SimpleNamespace(
        cumulation=_cumulation(no_hospital_clause=read),
        integration_year_hospital_exempt=False,
    )
    rules: SickPayRules = SimpleNamespace(ccnl=ccnl)  # type: ignore[assignment]
    episode = SicknessEpisode("a", date(2025, 9, 1), date(2026, 3, 31))

    issues = cumulation_issues(episode, _REDUCED, SicknessTerms(rules=rules))

    assert [issue.code for issue in issues] == codes


@pytest.mark.parametrize(
    "rule",
    [
        {"hospital_stay": {"more_than_days": 10, "max_full_days": 61}},
        {"hospital_comporto": {"more_than_days": 7, "max_days": 40}},
        {"hospital_excluded_from_counts": True},
        {"hospital_restart_day": 15},
        {"exhausted_restart_stay_days": 10},
    ],
    ids=lambda rule: next(iter(rule)),
)
def test_the_declaration_excludes_a_rule_on_stays(rule: dict[str, object]) -> None:
    """A text cannot have the clause and not have it."""
    with pytest.raises(ValidationError, match="goes with no rule on hospital stays"):
        _cumulation(no_hospital_clause=_READ, **rule)


def test_the_declaration_names_what_was_read() -> None:
    """A guess without a page does not settle the stays."""
    guess = RuleProvenance(status=ProvenanceStatus.ASSUMED)

    with pytest.raises(ValidationError, match="names the articles read"):
        _cumulation(no_hospital_clause=guess)
