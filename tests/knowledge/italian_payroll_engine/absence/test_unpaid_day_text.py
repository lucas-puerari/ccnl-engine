"""Whole-day deductions read from the signed wage clauses, before publication."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollEngine
from italian_payroll_engine.absence.policies import resolve_absence
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.absence.models import AbsenceRules
    from italian_payroll_engine.agreement.facade import CCNL


# These two clauses remain gated until independently read.
_LATERIZI = "laterizi-industria-f021"
_CEMENTO = "cemento-calce-gesso-industria"
_DAY = date(2026, 3, 9)
_FRIDAY = date(2026, 3, 13)
_CHAIN = MonthlyPayChain(base=Decimal(2000), seniority=Decimal(0), allowances=())
_OPERATOR = WorkerCategory.OPERAIO
_CLERK = WorkerCategory.IMPIEGATO
_HOURS = ("92.49", "462.43")  # 2,000 x 8 or 40 / 173
_MONTH = ("90.91", "454.55")  # 2,000 x 8 or 40 / 176

# EUR 2,000 monthly and, for the BCC articles, EUR 26,000 listed annual pay.
_CASES = (
    ("alimentaristi-cooperative-e016", None, None, 40, _HOURS),  # Art. 45 A b
    ("alimentari-pmi-unionalimentari", None, None, 40, _HOURS),  # Art. 45 b
    ("ceramica-industria-confindustria", None, None, 40, _HOURS),  # Art. 66
    ("ceramica-sanitaria-stoviglieria-confindustria", None, None, 40, _HOURS),
    ("orafi-argentieri-industria-federorafi", _OPERATOR, None, 40, _HOURS),
    ("vetro-meccanizzato-assovetro", _OPERATOR, None, 40, _HOURS),  # Art. 29 b
    ("vetro-meccanizzato-assovetro", _CLERK, None, 40, _HOURS),  # Art. 28
    # Art. 48: an approved unrecovered permit deducts one 25th per day.
    ("vetro-meccanizzato-assovetro", _CLERK, "unpaid_permit", 40, ("80.00", "400.00")),
    (
        "vetro-meccanizzato-assovetro",
        _OPERATOR,
        "unpaid_permit",
        40,
        ("80.00", "400.00"),
    ),
    # Art. 72 b: same month-hours calculation, with an explicit 174/175 factor.
    (_CEMENTO, _OPERATOR, None, 40, ("90.39", "451.95")),
    (_CEMENTO, _CLERK, None, 40, ("91.43", "457.14")),
    ("orafi-argentieri-industria-federorafi", _CLERK, None, 40, _HOURS),
    ("occhiali-occhialeria-industria", _CLERK, None, 40, _HOURS),  # Art. 44
    ("occhiali-occhialeria-industria", _OPERATOR, None, 40, _MONTH),  # Art. 75 b
    ("laterizi-industria-f021", _OPERATOR, None, 40, _MONTH),  # Art. 78 b
    # Art. 35(5): 2,000 / 167 x 38 / 5 per day.
    ("gas-acqua-utilitalia", None, None, 38, ("91.02", "455.09")),
    # Arts. 103 and 114: 26,000 / 12 x 0.9066 / 21.5 per day.
    ("bcc-credito-cooperativo", WorkerCategory.QUADRO, None, 37, ("91.36", "456.81")),
    ("bcc-credito-cooperativo", _CLERK, None, 37, ("91.36", "456.81")),
)


def _simulate_review(
    ccnl: CCNL, rules: AbsenceRules, *, read_once: bool = False
) -> CCNL:
    """Exercise the post-review calculation without signing bundle data.

    Returns:
        The in-memory agreement with only the independent clause enabled.
    """
    work = ccnl.work_rules
    assert work is not None
    assert rules.unpaid_day
    for clause in rules.unpaid_day:
        read_twice = ccnl.meta.ccnl_id != _LATERIZI and not read_once
        expected = ProvenanceStatus.VERIFIED if read_twice else ProvenanceStatus.DERIVED
        assert clause.provenance.status is expected
        extraction = clause.provenance.extraction
        assert extraction is not None
        assert extraction.verification_status == (
            "verified" if read_twice else "unverified"
        )
    reviewed = tuple(
        clause.model_copy(
            update={
                "provenance": clause.provenance.model_copy(
                    update={"status": ProvenanceStatus.VERIFIED}
                )
            }
        )
        for clause in rules.unpaid_day
    )
    absence = rules.model_copy(update={"unpaid_day": reviewed})
    return ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"absence_rules": absence})}
    )


@pytest.mark.parametrize(
    ("slug", "category", "reason", "weekly", "expected"),
    [
        pytest.param(
            *case,
            marks=pytest.mark.census(case[0]),
            id="-".join(str(part) for part in case[:3] if part is not None),
        )
        for case in _CASES
    ],
)
@pytest.mark.parametrize("days", [1, 5], ids=["day", "week"])
def test_day_and_week(
    slug: str,
    category: WorkerCategory | None,
    reason: str | None,
    weekly: int,
    expected: tuple[str, str],
    days: int,
) -> None:
    """Price missed hours or stated workdays; keep unsigned bundle rules gated."""
    ccnl = with_sickness_variant(load_ccnl(slug), category, Permanent())
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None
    rules = ccnl.work_rules.absence_rules
    terms = HourlyTerms(
        ccnl=ccnl,
        chain=_CHAIN,
        roles=frozenset(),
        full_time_week_days=5,
        full_time_weekly_hours=Decimal(weekly),
    )
    event = AbsenceEvent(
        _DAY,
        Decimal(weekly) * days / 5,
        working_days=days,
        end_date=_FRIDAY if days == 5 else None,
        reason=reason,
        contract_month_hours=Decimal(176),
        listed_annual_pay=Decimal(26000),
    )
    read_once = slug == _LATERIZI or (slug == _CEMENTO and category == _CLERK)
    if read_once:
        with pytest.raises(MissingRuleError, match="absence rule is not verified"):
            resolve_absence(event, terms)
    used = _simulate_review(ccnl, rules, read_once=read_once)
    quota = resolve_absence(event, replace(terms, ccnl=used))
    assert quota.amount == Decimal(expected[days == 5])
    if not read_once:
        assert resolve_absence(event, terms).amount == quota.amount
    assert used.work_rules is not None
    assert used.work_rules.absence_rules is not None
    assert (
        used.work_rules.absence_rules.daily_divisor_method == rules.daily_divisor_method
    )


@pytest.mark.parametrize(
    "slug",
    [
        "alimentari-pmi-unionalimentari",
        "ceramica-industria-confindustria",
        "ceramica-sanitaria-stoviglieria-confindustria",
    ],
)
@pytest.mark.parametrize(("hours", "expected"), [(8, "92.49"), (40, "462.43")])
def test_confirmed_hourly_path_already_prices_missed_hours(
    slug: str, hours: int, expected: str
) -> None:
    """The bundled rules already price a day or week explicitly stated as hours."""
    terms = HourlyTerms(
        ccnl=load_ccnl(slug),
        chain=_CHAIN,
        full_time_weekly_hours=Decimal(40),
        full_time_week_days=5,
    )
    event = AbsenceEvent(
        _DAY, Decimal(hours), end_date=_FRIDAY if hours == 40 else None
    )
    assert resolve_absence(event, terms).amount == Decimal(expected)


@pytest.mark.census("vetro-meccanizzato-assovetro")
@pytest.mark.parametrize("roles", [None, frozenset({"qualifica_speciale"})])
def test_vetro_group_three_is_not_inferred(roles: frozenset[str] | None) -> None:
    """The group 3 method cannot price group 2 or an unstated role."""
    ccnl = with_sickness_variant(
        load_ccnl("vetro-meccanizzato-assovetro"), _OPERATOR, Permanent()
    )
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None
    used = _simulate_review(ccnl, ccnl.work_rules.absence_rules)
    terms = HourlyTerms(ccnl=used, chain=_CHAIN, roles=roles)
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        resolve_absence(AbsenceEvent(_DAY, Decimal(8), working_days=1), terms)


class _ReviewedLaterizi(BundledKnowledgeRepository):
    """A test-only copy of Art. 78 after hypothetical independent review."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Load the agreement for the public payroll test.

        Returns:
            The agreement with its operaio clause enabled only in memory.
        """
        ccnl = super().load_ccnl(ccnl_id)
        work = ccnl.work_rules
        assert ccnl_id == _LATERIZI
        assert work is not None
        used = _simulate_review(ccnl, work.absence_rules_by_category[_OPERATOR])
        assert used.work_rules is not None
        category_rules = {_OPERATOR: used.work_rules.absence_rules}
        return ccnl.model_copy(
            update={
                "work_rules": work.model_copy(
                    update={"absence_rules_by_category": category_rules}
                )
            }
        )


@pytest.mark.census(_LATERIZI)
@pytest.mark.parametrize(("days", "expected"), [(1, "94.91"), (5, "474.55")])
def test_laterizi_posts_only_the_unpaid_quota(days: int, expected: str) -> None:
    """Art. 78: EUR 2,088.03 times 8 or 40 scheduled hours over 176."""
    worker = Employment(
        ccnl_id=_LATERIZI,
        level_code="CS",
        category=_OPERATOR,
        contract_type=Permanent(),
    )
    day = AbsenceEvent(
        _DAY, Decimal(8), working_days=1, contract_month_hours=Decimal(176)
    )
    event = (
        day
        if days == 1
        else replace(day, hours=Decimal(40), working_days=5, end_date=_FRIDAY)
    )
    result = regular_period(
        employment=worker,
        month=3,
        events=(event,),
        engine=PayrollEngine(repository=_ReviewedLaterizi()),
    )
    assert result.unpaid_absence_deduction == Decimal(expected)


@pytest.mark.census("cemento-calce-gesso-industria")
def test_generic_non_operator_day_stays_blocked() -> None:
    """The clause of the operai of Cemento does not price a clerk's day."""
    ccnl = with_sickness_variant(
        load_ccnl("cemento-calce-gesso-industria"), _CLERK, Permanent()
    )
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        resolve_absence(
            AbsenceEvent(_DAY, Decimal(8), working_days=1),
            HourlyTerms(ccnl=ccnl, chain=_CHAIN),
        )
