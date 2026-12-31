"""A recall to arms on a Commercio level 4 worker, 2026.

Level 4, hired in 2025: 1257.46 + 524.22 = 1781.68 a month, 14 payments.
The run deducts the recall days at 1/26 of each element, Mondays to
Saturdays (art. 182 and the daily quota of art. 214): five days are 342.63,
fourteen 959.36, thirteen 890.84, a whole month 1781.68.

INPS pays the impiegati of the commerce directly, so their payslip carries
the deduction alone.  To an operaio the employer advances the indemnity
(L. 653/1940 art. 1): the pay of the days with 1/12 of each extra month,
x 14/12, for the first two months; after them the part above the military
treatment, the monthly pay being 1781.68 x 14/12 = 2078.626667.

- Five days in March, operaio: 342.63 x 14/12 = 399.735 -> 399.74.
- 2 January to 31 March, military pay 1000: the whole pay runs to 1 March
  (a Sunday, no pay); 2-31 March are 1781.68 x (2078.626667 - 1000) /
  2078.626667 x 14/12 = 1078.63.
- 16 March to 15 April: March 959.36 x 14/12 = 1119.25, April 890.84 x
  14/12 = 1039.31, all within the two months.
- Two months used in the year: 342.63 x 1078.626667 / 2078.626667 x 14/12
  = 207.43.
"""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.legal_scenario

_HIRED = date(2025, 1, 1)
_FEATURE = "military_recall"
_WEEK = MilitaryRecallEvent(date(2026, 3, 2), date(2026, 3, 6))
_OPERAIO = WorkerCategory.OPERAIO


def _run(
    *events: WorkEvent,
    category: WorkerCategory | None = WorkerCategory.IMPIEGATO,
    month: int = 3,
    level: str = "4",
    engine: PayrollEngine | None = None,
) -> PeriodResult:
    return (engine or PayrollEngine.bundled()).calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


def _flat(value: object, prefix: str = "") -> dict[str, object]:
    if is_dataclass(value) and not isinstance(value, type):
        out: dict[str, object] = {}
        for item in fields(value):
            out.update(_flat(getattr(value, item.name), f"{prefix}{item.name}."))
        return out
    return {prefix.rstrip("."): value}


@pytest.mark.census("commercio-confcommercio")
def test_an_impiegato_recall_is_an_unpaid_absence_that_keeps_the_tfr() -> None:
    """INPS pays the impiegato: the run is the unpaid suspending absence, TFR kept.

    Net pay, INPS base, the art. 13 days, the ferie and the extra months are
    those of an AbsenceEvent with no_pay_due and suspends_accrual; the TFR
    quota alone differs, the recall keeping the normal pay in its base.
    """
    recall = _run(_WEEK)
    absence = _run(
        AbsenceEvent(
            date(2026, 3, 2),
            Decimal(40),
            end_date=date(2026, 3, 6),
            working_days=5,
            no_pay_due=True,
            suspends_accrual=True,
        )
    )

    assert _items(recall, "absence_deduction") == [Decimal("342.63")]
    assert _items(recall, "maternity_item") == []
    assert recall.period_net == absence.period_net == Decimal("1245.06")
    one, two = _flat(recall.closing_state), _flat(absence.closing_state)
    assert {k for k in one if one[k] != two.get(k)} == {"accrual.tfr_quotas"}
    (decision,) = [d for d in recall.decisions if d.capability == _FEATURE]
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.amount == Decimal(0)


@pytest.mark.census("commercio-confcommercio")
def test_a_whole_month_of_recall_still_accrues_the_tfr() -> None:
    """A month under arms: no pay, no INPS base, the TFR quota of a whole month.

    1781.68 / 13.5 = 131.98, with no 0.50% of an INPS base to net.
    """
    result = _run(MilitaryRecallEvent(date(2026, 3, 1), date(2026, 3, 31)))

    assert _items(result, "absence_deduction") == [Decimal("1781.68")]
    assert result.period_net == Decimal(0)
    assert result.contribution_breakdown.components[0].base == Decimal(0)
    (quota,) = result.closing_state.accrual.tfr_quotas
    assert quota.amount == Decimal("131.98")


@pytest.mark.census("commercio-confcommercio")
def test_an_operaio_is_advanced_the_whole_pay_with_the_extra_months() -> None:
    """342.63 x 14/12 = 399.74, advanced and offset against the contributions."""
    result = _run(_WEEK, category=_OPERAIO)

    assert _items(result, "absence_deduction") == [Decimal("342.63")]
    assert _items(result, "maternity_item") == [Decimal("399.74")]
    (decision,) = [d for d in result.decisions if d.capability == _FEATURE]
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.amount == Decimal("399.74")


def test_a_quadro_is_paid_by_inps_as_an_impiegato() -> None:
    """L. 190/1985 art. 2 c. 3: the quadri take the rules of the impiegati."""
    result = _run(_WEEK, category=WorkerCategory.QUADRO, level="Q")

    assert _items(result, "maternity_item") == []
    assert _items(result, "absence_deduction") == [Decimal("573.90")]


@pytest.mark.census("commercio-confcommercio")
def test_after_two_months_the_indemnity_tops_up_the_military_pay() -> None:
    """2 January to 31 March: March is past the months at the whole pay."""
    recall = MilitaryRecallEvent(
        date(2026, 1, 2), date(2026, 3, 31), military_pay=Decimal(1000)
    )
    result = _run(recall, category=_OPERAIO)

    assert _items(result, "absence_deduction") == [Decimal("1781.68")]
    assert _items(result, "maternity_item") == [Decimal("1078.63")]


def test_the_two_parts_of_a_split_month_make_its_deduction() -> None:
    """The two months end on 15 July 2026, a month of 27 working days.

    The month is deducted at 26/26, 1781.68: 13 days at the whole pay,
    890.84, and the other 890.84 (not 14/26, 959.36) above the military
    pay: (890.84 + 890.84 x 1078.626667 / 2078.626667) x 14/12 = 1578.63.
    """
    recall = MilitaryRecallEvent(
        date(2026, 5, 16), date(2026, 7, 31), military_pay=Decimal(1000)
    )
    result = _run(recall, category=_OPERAIO, month=7)

    assert _items(result, "absence_deduction") == [Decimal("1781.68")]
    assert _items(result, "maternity_item") == [Decimal("1578.63")]


def test_a_military_pay_above_the_civil_pay_tops_up_nothing() -> None:
    """A military treatment above 2078.63 leaves no difference to pay."""
    recall = MilitaryRecallEvent(
        date(2026, 1, 2), date(2026, 3, 31), military_pay=Decimal(2500)
    )
    result = _run(recall, category=_OPERAIO)

    assert _items(result, "maternity_item") == []
    assert _items(result, "absence_deduction") == [Decimal("1781.68")]


def test_without_the_military_pay_the_days_after_lack_a_fact() -> None:
    """Past the two months the military treatment is a fact of the recall."""
    recall = MilitaryRecallEvent(date(2026, 1, 2), date(2026, 3, 31))
    result = _run(recall, category=_OPERAIO)

    assert _items(result, "maternity_item") == []
    assert "military_pay_unknown" in {i.code for i in result.issues}
    assert ("missing_fact", "military_pay") in {
        (b.code, b.detail) for b in result.blockers
    }


def test_the_months_used_in_the_year_shorten_the_whole_pay() -> None:
    """Two months used before: 342.63 x 1078.63 / 2078.63 x 14/12 = 207.43."""
    recall = MilitaryRecallEvent(
        date(2026, 3, 2),
        date(2026, 3, 6),
        military_pay=Decimal(1000),
        full_pay_months_used=2,
    )
    result = _run(recall, category=_OPERAIO)

    assert _items(result, "maternity_item") == [Decimal("207.43")]


@pytest.mark.parametrize(
    ("month", "deducted", "advanced"),
    [
        (3, Decimal("959.36"), Decimal("1119.25")),
        (4, Decimal("890.84"), Decimal("1039.31")),
    ],
    ids=["march", "april"],
)
def test_a_recall_across_two_months_pays_each_month_its_days(
    month: int, deducted: Decimal, advanced: Decimal
) -> None:
    """16 March to 15 April: each run deducts and advances its own days."""
    recall = MilitaryRecallEvent(
        date(2026, 3, 16), date(2026, 4, 15), military_pay=Decimal(1000)
    )
    result = _run(recall, category=_OPERAIO, month=month)

    assert _items(result, "absence_deduction") == [deducted]
    assert _items(result, "maternity_item") == [advanced]


def test_an_unknown_category_is_advanced_with_an_issue() -> None:
    """Who pays depends on the category: unstated, the employer advances."""
    result = _run(_WEEK, category=None)

    assert _items(result, "maternity_item") == [Decimal("399.74")]
    (issue,) = [
        i for i in result.issues if i.code == "military_recall_category_unknown"
    ]
    assert (issue.fact, issue.status) == ("category", "incomplete")


def test_two_recalls_sharing_a_day_are_refused() -> None:
    """A day in two recalls would be deducted and paid twice."""
    other = MilitaryRecallEvent(date(2026, 3, 6), date(2026, 3, 10))
    with pytest.raises(InvalidInputError, match="are in another such event"):
        _run(_WEEK, other)


def test_the_same_recall_twice_in_one_run_is_refused() -> None:
    """Two equal copies in one run."""
    with pytest.raises(InvalidInputError, match="is stated twice in one run"):
        _run(_WEEK, _WEEK)


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        (
            {"started_on": date(2026, 3, 6), "ended_on": date(2026, 3, 2)},
            "MilitaryRecallEvent.ended_on",
        ),
        (
            {"started_on": "2026-03-02", "ended_on": date(2026, 3, 6)},
            "MilitaryRecallEvent.started_on",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": date(2026, 3, 6),
                "military_pay": Decimal(-1),
            },
            "MilitaryRecallEvent.military_pay",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": date(2026, 3, 6),
                "full_pay_months_used": 3,
            },
            "MilitaryRecallEvent.full_pay_months_used",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": datetime(2026, 3, 6, tzinfo=UTC),
            },
            "MilitaryRecallEvent.ended_on",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": date(2026, 3, 6),
                "full_pay_months_used": -1,
            },
            "MilitaryRecallEvent.full_pay_months_used",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": date(2026, 3, 6),
                "full_pay_months_used": True,
            },
            "MilitaryRecallEvent.full_pay_months_used",
        ),
    ],
    ids=[
        "ends_before",
        "not_a_date",
        "negative_pay",
        "three_months",
        "datetime_end",
        "negative_months",
        "bool_months",
    ],
)
def test_an_invalid_recall_is_rejected(kwargs: dict[str, object], field: str) -> None:
    """Days in order, a non-negative military pay, at most two months used."""
    with pytest.raises(InvalidInputError) as raised:
        MilitaryRecallEvent(**kwargs)  # type: ignore[arg-type]
    assert (raised.value.code, raised.value.field, raised.value.feature) == (
        "invalid_input",
        field,
        "military_recall",
    )


def test_the_recall_spans_its_days() -> None:
    """The run takes the days in common with its month."""
    assert _WEEK.event_date == date(2026, 3, 2)
    assert _WEEK.within(date(2026, 3, 4), date(2026, 3, 31)) == (
        date(2026, 3, 4),
        date(2026, 3, 6),
    )
    assert _WEEK.within(date(2026, 4, 1), date(2026, 4, 30)) is None
    assert (_WEEK.military_pay, _WEEK.full_pay_months_used) == (None, 0)
    day = date(2026, 3, 6)
    assert _WEEK.within(day, date(2026, 3, 10)) == (day, day)
    assert _WEEK.within(date(2026, 2, 28), date(2026, 3, 4)) == (
        date(2026, 3, 2),
        date(2026, 3, 4),
    )
    one = MilitaryRecallEvent(day, day, military_pay=Decimal(0), full_pay_months_used=2)
    assert (one.event_date, one.military_pay, one.full_pay_months_used) == (
        day,
        Decimal(0),
        2,
    )
    assert one.within(day, day) == (day, day)


class _NoRecallRule(BundledKnowledgeRepository):
    """Commercio without its art. 182 rule."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        assert ccnl.work_rules is not None
        insured = ccnl.work_rules.insured_absence
        assert insured is not None
        rules = ccnl.work_rules.model_copy(
            update={
                "insured_absence": insured.model_copy(update={"military_recall": None})
            }
        )
        return ccnl.model_copy(update={"work_rules": rules})


class _NoAbsenceRules(BundledKnowledgeRepository):
    """Commercio with no absence rule, so no daily quota."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        assert ccnl.work_rules is not None
        rules = ccnl.work_rules.model_copy(update={"absence_rules": None})
        return ccnl.model_copy(update={"work_rules": rules})


def test_a_ccnl_without_a_recall_rule_posts_nothing() -> None:
    """The treatment of the recall is the CCNL's: without it the run is incomplete."""
    result = _run(_WEEK, engine=PayrollEngine(repository=_NoRecallRule()))

    assert _items(result, "absence_deduction") == []
    (issue,) = [i for i in result.issues if i.capability == _FEATURE]
    assert (issue.code, issue.status) == ("military_recall_not_modelled", "incomplete")
    assert not any(d.capability == _FEATURE for d in result.decisions)


def test_without_a_daily_quota_the_recall_posts_nothing() -> None:
    """No absence rule: the days cannot be deducted."""
    result = _run(_WEEK, engine=PayrollEngine(repository=_NoAbsenceRules()))

    issue = next(
        i for i in result.issues if i.code == "insured_absence_without_daily_quota"
    )
    assert issue.capability == _FEATURE
