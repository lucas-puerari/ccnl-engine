"""Issues of a cumulated sick-pay treatment: one per fact or rule that matters."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sickness.cumulation import handlers
from italian_payroll_engine.sickness.cumulation.dependants.models import (
    DependantsRate,
)
from italian_payroll_engine.sickness.cumulation.handlers import (
    BAND_CHANGES,
    DISABILITY_ACCRUAL,
    EXEMPTION_UNKNOWN,
    FIXED_TERM,
    HISTORY_UNKNOWN,
    HOSPITAL_STAY,
    HOSPITAL_STAY_UNKNOWN,
    SENIORITY_UNKNOWN,
    SERIOUS_ILLNESS_UNKNOWN,
    _messages,
    cumulation_inputs,
    cumulation_issues,
    year_issues,
)
from italian_payroll_engine.sickness.cumulation.hospital_issues.rules import (
    CONVALESCENCE_UNKNOWN,
)
from italian_payroll_engine.sickness.cumulation.past.rules import still_accrued
from italian_payroll_engine.sickness.cumulation.results import CumulationReport
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment

_EPISODE = SicknessEpisode("a", date(2026, 3, 2), date(2026, 3, 13))
_QUIET = CumulationReport(
    band=SicknessSeniorityBand(
        seniority_months_from=0, full_pay_days=122, comporto_days=183
    ),
    chain_days=12,
    window_days=40,
    reduced=False,
    seniority_reach=False,
    band_changes=False,
    history_reach=False,
    exemption_reach=False,
)


def test_a_report_without_doubt_raises_nothing() -> None:
    """Known facts and a permanent contract: no issue."""
    assert cumulation_issues(_EPISODE, _QUIET, SicknessTerms()) == ()


@pytest.mark.parametrize(
    ("flag", "code", "fact"),
    [
        ("history_reach", HISTORY_UNKNOWN, "sickness_known_from"),
        ("seniority_reach", SENIORITY_UNKNOWN, "seniority"),
        ("exemption_reach", EXEMPTION_UNKNOWN, "short_absence_exempt"),
        ("band_changes", BAND_CHANGES, None),
        ("reduced", HOSPITAL_STAY, None),
    ],
)
def test_each_doubt_is_a_provisional_issue(
    flag: str, code: str, fact: str | None
) -> None:
    """A fact names the public field that settles it."""
    report = replace(_QUIET, **{flag: True})  # type: ignore[arg-type]
    (issue,) = cumulation_issues(_EPISODE, report, SicknessTerms())
    assert (issue.code, issue.fact, issue.status, issue.capability) == (
        code,
        fact,
        CalculationStatus.PROVISIONAL,
        "sickness",
    )
    assert issue.message.startswith("sickness episode 'a': ")


def test_a_fixed_term_contract_is_not_scaled() -> None:
    """The CCNL scales the periods of a fixed-term contract."""
    (issue,) = cumulation_issues(_EPISODE, _QUIET, SicknessTerms(fixed_term=True))
    assert issue.code == FIXED_TERM


def test_the_decision_records_the_band_and_the_counts() -> None:
    """Band, chain and window counts on the last day paid."""
    assert cumulation_inputs(_QUIET) == {
        "band_seniority_months_from": Decimal(0),
        "band_full_pay_days": Decimal(122),
        "band_comporto_days": Decimal(183),
        "chain_days": Decimal(12),
        "window_days": Decimal(40),
    }


@pytest.mark.parametrize(
    ("flag", "code", "fact"),
    [
        ("history_reach", HISTORY_UNKNOWN, "sickness_known_from"),
        ("seniority_reach", SENIORITY_UNKNOWN, "seniority"),
        ("exemption_reach", EXEMPTION_UNKNOWN, "short_absence_exempt"),
    ],
)
def test_each_doubt_of_a_year_count_is_a_missing_fact(
    flag: str, code: str, fact: str
) -> None:
    """A count over the year or a window names the field that settles it."""
    flags = dict.fromkeys(
        ("history_reach", "seniority_reach", "exemption_reach"), False
    )
    rules = SimpleNamespace(short_absences=None)
    found = SimpleNamespace(**{**flags, flag: True}, band=None, rules=rules)
    year = cast("YearTreatment", found)

    (issue,) = year_issues(_EPISODE, year)
    assert (issue.code, issue.fact, issue.status, issue.capability) == (
        code,
        fact,
        CalculationStatus.PROVISIONAL,
        "sickness",
    )
    assert issue.message.startswith("sickness episode 'a': ")


def _ccnl_terms(
    *,
    serious: bool,
    hospital: bool,
    exclude: bool = False,
    convalescence: int | None = None,
    pay_count: bool = False,
    comporto: bool | None = None,
    year_cap_exempts_stays: bool = False,
    dependants: bool = False,
) -> SicknessTerms:
    cumulation = SimpleNamespace(
        serious_illness=object() if serious else None,
        hospital_stay=object() if hospital else None,
        hospital_excluded_from_counts=exclude,
        convalescence_max_days=convalescence,
        pay_count=object() if pay_count else None,
        no_hospital_clause=None,
        hospital_comporto=None
        if comporto is None
        else SimpleNamespace(pay_as_other_days=comporto),
        extra_months_within_comporto=False,
        leave_past_comporto=None,
        dependants_rate=DependantsRate(more_than=2, rate=Decimal(1))
        if dependants
        else None,
    )
    rules = SimpleNamespace(
        ccnl=SimpleNamespace(
            cumulation=cumulation,
            integration_year_hospital_exempt=year_cap_exempts_stays,
        )
    )
    return SicknessTerms(rules=rules)  # type: ignore[arg-type]


def test_disability_notice_uses_the_cumulation_that_governs_accruals(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The unpaid disability condition sends its own contract to the formatter."""
    terms = _ccnl_terms(serious=False, hospital=False)
    assert terms.rules is not None
    rendered = Mock(wraps=still_accrued)
    monkeypatch.setattr(handlers, "still_accrued", rendered)

    found = _messages(_EPISODE, replace(_QUIET, disability_unpaid=True), terms)

    rendered.assert_called_once_with(terms.rules.ccnl.cumulation)
    assert tuple((code, fact) for active, code, _, fact in found if active) == (
        (DISABILITY_ACCRUAL, None),
    )


_REDUCED = replace(_QUIET, reduced=True)


@pytest.mark.parametrize(
    ("serious", "hospital", "stated", "codes"),
    [
        (True, True, False, [SERIOUS_ILLNESS_UNKNOWN, HOSPITAL_STAY_UNKNOWN]),
        (True, True, True, []),
        (False, False, False, [HOSPITAL_STAY]),
    ],
)
def test_reduced_days_ask_for_what_the_ccnl_pays_in_full(
    serious: bool, hospital: bool, stated: bool, codes: list[str]
) -> None:
    """A serious illness and the hospital stays, when the CCNL pays them."""
    episode = (
        replace(_EPISODE, serious_illness=False, hospital_stays=())
        if stated
        else _EPISODE
    )
    issues = cumulation_issues(
        episode, _REDUCED, _ccnl_terms(serious=serious, hospital=hospital)
    )

    assert [i.code for i in issues] == codes
    assert {i.capability for i in issues} <= {"sickness"}
    facts = {i.code: i.fact for i in issues}
    assert facts.get(SERIOUS_ILLNESS_UNKNOWN, "serious_illness") == "serious_illness"
    assert facts.get(HOSPITAL_STAY_UNKNOWN, "hospital_stays") == "hospital_stays"
    assert all(i.cause is IssueCause.RULE for i in issues if i.fact is None)


def test_reduced_days_ask_for_the_dependants_the_ccnl_pays_more() -> None:
    """After the hospital stays; nothing once they are counted."""
    terms = _ccnl_terms(serious=False, hospital=False, dependants=True)

    asked = cumulation_issues(_EPISODE, _REDUCED, terms)
    counted = cumulation_issues(replace(_EPISODE, dependants=3), _REDUCED, terms)

    assert [i.code for i in asked] == [HOSPITAL_STAY, "sickness_dependants_unstated"]
    assert [i.code for i in counted] == [HOSPITAL_STAY]


def test_reduced_days_of_a_ccnl_without_those_rules_ask_nothing() -> None:
    """No serious-illness rule: no question about it, even if not stated."""
    issues = cumulation_issues(
        _EPISODE, _REDUCED, _ccnl_terms(serious=False, hospital=True)
    )

    assert [i.code for i in issues] == [HOSPITAL_STAY_UNKNOWN]


@pytest.mark.parametrize(
    ("stated", "codes"), [(False, [HOSPITAL_STAY_UNKNOWN]), (True, [])]
)
def test_a_year_cap_that_exempts_stays_asks_for_them(
    *, stated: bool, codes: list[str]
) -> None:
    """CED apprentices: a capped day could be a hospital day paid in full."""
    episode = replace(_EPISODE, hospital_stays=()) if stated else _EPISODE
    terms = _ccnl_terms(serious=False, hospital=False, year_cap_exempts_stays=True)

    assert [i.code for i in cumulation_issues(episode, _REDUCED, terms)] == codes


def test_excluded_hospital_days_require_stays_even_at_full_pay() -> None:
    """Unknown stays block a EUR 100 day count even without reduced days."""
    terms = _ccnl_terms(serious=False, hospital=False, exclude=True)
    (issue,) = cumulation_issues(_EPISODE, _QUIET, terms)
    assert (issue.code, issue.fact) == (HOSPITAL_STAY_UNKNOWN, "hospital_stays")
    stated = replace(_EPISODE, hospital_stays=())
    assert cumulation_issues(stated, _QUIET, terms) == ()


@pytest.mark.parametrize(
    ("stays", "convalescence", "max_days", "codes"),
    [
        (((date(2026, 3, 2), date(2026, 3, 5)),), None, 120, [CONVALESCENCE_UNKNOWN]),
        (((date(2026, 3, 2), date(2026, 3, 5)),), (), 120, []),
        (((date(2026, 3, 2), date(2026, 3, 13)),), None, 120, []),
        (((date(2026, 3, 2), date(2026, 3, 5)),), None, None, []),
        ((), None, 120, []),
    ],
    ids=["unstated", "none", "stay-to-the-end", "no-rule", "no-stay"],
)
def test_a_stay_ending_early_asks_for_the_convalescence(
    stays: tuple[tuple[date, date], ...],
    convalescence: tuple[tuple[date, date], ...] | None,
    max_days: int | None,
    codes: list[str],
) -> None:
    """Assaeroporti G34 point 6: a stay before the end may be followed by one."""
    terms = _ccnl_terms(
        serious=False, hospital=False, exclude=True, convalescence=max_days
    )
    episode = replace(_EPISODE, hospital_stays=stays, convalescence=convalescence)
    issues = cumulation_issues(episode, _QUIET, terms)
    assert [i.code for i in issues] == codes
    assert all(i.fact == "convalescence" for i in issues)
    assert all(i.status is CalculationStatus.PROVISIONAL for i in issues)


def test_a_pay_count_on_hospital_stays_asks_for_them() -> None:
    """Confapi art. 55 leaves long stays out of the pay count: state them."""
    terms = _ccnl_terms(serious=False, hospital=False, pay_count=True)
    (issue,) = cumulation_issues(_EPISODE, _REDUCED, terms)
    assert (issue.code, issue.fact) == (HOSPITAL_STAY_UNKNOWN, "hospital_stays")


@pytest.mark.parametrize(
    ("as_other_days", "reduced", "reach", "codes"),
    [
        (True, True, False, []),
        (True, False, True, [HOSPITAL_STAY_UNKNOWN]),
        (False, True, False, [HOSPITAL_STAY]),
        (False, False, True, []),
    ],
)
def test_stays_paid_as_other_days_matter_past_the_comporto(
    as_other_days: bool, reduced: bool, reach: bool, codes: list[str]
) -> None:
    """Unionchimica: a reduced day asks nothing, a day past the comporto does."""
    report = replace(_QUIET, reduced=reduced, stays_reach=reach)
    terms = _ccnl_terms(serious=False, hospital=False, comporto=as_other_days)
    issues = cumulation_issues(_EPISODE, report, terms)

    assert [i.code for i in issues] == codes
    if as_other_days and issues:
        (issue,) = issues
        assert (issue.fact, issue.capability, issue.status) == (
            "hospital_stays",
            "sickness",
            CalculationStatus.PROVISIONAL,
        )
        assert issue.message.startswith("sickness episode 'a': days are past the")
