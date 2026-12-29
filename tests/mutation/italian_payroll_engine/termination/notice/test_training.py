"""A resignation after the training the employer gave owes a longer notice.

CED art. 194: "il lavoratore stesso è tenuto ad una prestazione aggiuntiva
del preavviso di cui all'art. 193".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.period.rules import period_terms
from italian_payroll_engine.termination.notice.service.rules import service_band
from italian_payroll_engine.termination.notice.services import NoticeTerms
from italian_payroll_engine.termination.notice.training.models import TrainingExtension
from italian_payroll_engine.termination.notice.training.rules import (
    by_role,
    extended,
    extension,
)

_CED = "ced-assoced"
_HIRED = date(2024, 1, 1)
_R, _D = TerminationCause.RESIGNATION, TerminationCause.DISMISSAL


def _terms(
    level: str, hired: date, hours: Decimal | None, cause: TerminationCause = _R
) -> NoticeTerms:
    rules = load_ccnl(_CED).work_rules
    assert rules is not None
    return NoticeTerms(
        rules=rules.notice,
        level=level,
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ended_on=date(2026, 3, 31),
        ended_by=cause,
        just_cause=False,
        permanent=True,
        monthly=Decimal(2000),
        yearly_payments=Decimal(14),
        rule="test",
        rule_version="test",
        training_hours=hours,
    )


@pytest.mark.parametrize(
    ("level", "hired", "hours", "days"),
    [
        ("3", date(2024, 1, 1), Decimal(0), 30),
        ("3", date(2024, 1, 1), Decimal(10), 45),
        ("3", date(2024, 1, 1), Decimal(16), 45),
        ("3", date(2024, 1, 1), Decimal(17), 55),
        ("3", date(2018, 1, 1), Decimal(8), 65),
        ("3", date(2014, 1, 1), Decimal(40), 95),
        ("1", date(2014, 1, 1), Decimal(40), 165),
        ("Q", date(2024, 1, 1), Decimal(40), 60),
        ("6", date(2024, 1, 1), Decimal(40), 20),
    ],
)
def test_the_training_adds_days_by_level_hours_and_service(
    level: str, hired: date, hours: Decimal, days: int
) -> None:
    """Level 3 (art. 194 IIIS/III), up to 16 hours 15 days, beyond 25."""
    band, _ = service_band(_terms(level, hired, hours), _R, date(2026, 3, 2))

    assert band is not None
    assert band.days == days


def test_a_dismissal_gains_nothing() -> None:
    """Art. 194 is about the resignation."""
    band, _ = service_band(
        _terms("3", date(2024, 1, 1), Decimal(40), _D), _D, date(2026, 3, 2)
    )

    assert band is not None
    assert band.days == 30


def test_a_stated_indemnity_grows_too() -> None:
    """A band of stated monthly pays gains the added days, a thirtieth each."""
    band = NoticeBand(
        levels=("1",), causes=(_R,), months=1, indemnity_months=Decimal(1)
    )
    added = TrainingExtension(levels=("1",), days=15)

    assert extended(band, added).indemnity_months == Decimal("1.5")


def test_an_extension_may_name_categories() -> None:
    """Tessile PMI: at the second level the impiegati alone, not the unknown."""
    named = TrainingExtension(
        levels=("2",), categories=(WorkerCategory.IMPIEGATO,), months=1
    )
    every = TrainingExtension(levels=("3",), months=1)

    def found(level: str, category: WorkerCategory | None) -> TrainingExtension | None:
        terms = replace(_terms(level, _HIRED, None), category=category)
        return extension((named, every), terms, Decimal(8), 12, date(2026, 3, 2))

    assert found("2", WorkerCategory.IMPIEGATO) is named
    assert found("2", WorkerCategory.OPERAIO) is None
    assert found("2", None) is None
    assert found("3", None) is every
    assert found("4", WorkerCategory.IMPIEGATO) is None


def test_an_extension_may_name_roles() -> None:
    """Informatica PMI: a certified training adds more; the role is then asked."""
    certified = TrainingExtension(levels=("3",), roles=("certified",), months=4)
    every = TrainingExtension(levels=("3", "4"), months=2)
    ced = _terms("3", _HIRED, None).rules
    assert ced is not None
    rules = ced.model_copy(update={"training_extensions": (certified, every)})

    def found(roles: frozenset[str] | None) -> TrainingExtension | None:
        terms = replace(_terms("3", _HIRED, None), roles=roles)
        return extension((certified, every), terms, Decimal(8), 12, date(2026, 3, 2))

    assert found(frozenset({"certified", "other"})) is certified
    assert found(frozenset({"other"})) is every
    assert found(None) is every
    asked = [
        by_role(rules, _terms(level, _HIRED, hours), cause)
        for level, hours, cause in (
            ("3", Decimal(1), _R),
            ("3", Decimal(0), _R),
            ("3", None, _R),
            ("4", Decimal(1), _R),
            ("3", Decimal(1), _D),
        )
    ]
    assert asked == [True, False, False, False, False]


def _issues(level: str, hours: Decimal | None) -> set[str]:
    hired, ended = date(2024, 1, 1), date(2026, 3, 31)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=ended,
            employment=Employment(
                ccnl_id=_CED,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, ended, _R, just_cause=False, training_hours=hours
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(ended),)),
        )
    )
    return {i.code for i in result.issues if i.code.startswith("notice_")}


@pytest.mark.parametrize(
    ("level", "hours", "asked"),
    [("3", None, True), ("3", Decimal(0), False), ("6", None, False)],
)
def test_the_hours_are_asked_where_the_level_gains(
    level: str, hours: Decimal | None, *, asked: bool
) -> None:
    """Level 6 gains nothing, so its hours are not asked."""
    assert ("notice_training_unknown" in _issues(level, hours)) is asked


def test_negative_hours_are_refused() -> None:
    """Hours of training are not below zero."""
    with pytest.raises(InvalidInputError, match="training_hours"):
        EmploymentPeriod(
            date(2024, 1, 1),
            date(2026, 3, 31),
            _R,
            just_cause=False,
            training_hours=Decimal(-1),
        )


def test_without_a_period_the_terms_state_nothing() -> None:
    """No employment period: no end, cause, ground or training, no parent."""
    terms = period_terms(None)

    assert terms.pop("protected_parent") is False
    assert set(terms.values()) == {None}
    assert "training_hours" in terms
