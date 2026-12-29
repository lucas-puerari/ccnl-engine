"""The leave of art. 24 D.Lgs. 80/2015 on a Commercio impiegata, March 2026.

Commercio level 4, hired in 2025: 1257.46 minimum + 524.22 contingenza =
1781.68 a month, 14 payments.  The INPS daily base of the month before (art.
23 D.Lgs. 151/2001 by INPS circ. 65/2016 par. 1): 1781.68 x 14 / 12 / 30 =
69.287556.  A whole day is deducted at 1/26 of each element (48.36 +
20.16 = 68.52 a day; 96.73 + 40.32 = 137.05 for two); an hourly day of 4
hours at 1781.68 / 168 = 10.605238 an hour, 42.42, and INPS pays it half
the daily indemnity.

- Five whole days (2-6 March) and one hourly day (9 March): indemnity
  5.5 x 69.287556 = 381.08; deductions 5 x 1781.68 / 26 = 342.63 and 42.42.
- After 89.5 days taken: 2 March is half INPS, half employer; 3 March is the
  employer's (art. 17: "prorogato per ulteriori 90 giorni con diritto al
  pagamento di un'indennità pari al 100% della retribuzione corrente").
  Indemnity 0.5 x 69.287556 = 34.64; employer 1.5 x 68.52 = 102.78;
  deduction 137.05.
"""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from datetime import date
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
from italian_payroll_engine.absence.insured.violence.models import GenderViolenceRules
from italian_payroll_engine.absence.insured.violence.rules import DayShare, split_leave
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.legal_scenario

_FEATURE = "gender_violence_leave"
_HIRED = date(2025, 1, 1)
_FEBRUARY = InpsSicknessBase(Decimal("1781.68"), Decimal(0))
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_HOURLY = (LeaveHours(date(2026, 3, 9), Decimal(4)),)


def _run(
    *events: WorkEvent,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    month: int = 3,
    engine: PayrollEngine | None = None,
) -> PeriodResult:
    return (engine or PayrollEngine.bundled()).calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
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


def _leave(**kwargs: object) -> GenderViolenceLeaveEvent:
    values: dict[str, object] = {"violence_base_pay": _FEBRUARY, **kwargs}
    return GenderViolenceLeaveEvent(**values)  # type: ignore[arg-type]


@pytest.mark.census("commercio-confcommercio")
def test_whole_and_hourly_days_are_paid_by_inps_through_the_employer() -> None:
    """5.5 days of indemnity; the days and the hours are deducted."""
    result = _run(_leave(days=_WEEK, hours=_HOURLY))

    assert _items(result, "maternity_item") == [Decimal("381.08")]
    assert sorted(_items(result, "absence_deduction")) == [
        Decimal("42.42"),
        Decimal("342.63"),
    ]
    assert _items(result, "absence_integration_item") == []
    (decision,) = [d for d in result.decisions if d.capability == _FEATURE]
    assert decision.amount == Decimal("381.08")
    assert decision.inputs["deduction"] == Decimal("385.05")
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.inputs["first_day"] == "2026-03-02"
    assert decision.inputs["last_day"] == "2026-03-09"
    assert "violence_base_pay_unknown" not in {i.code for i in result.issues}


def _flat(value: object, prefix: str = "") -> dict[str, object]:
    if is_dataclass(value) and not isinstance(value, type):
        out: dict[str, object] = {}
        for item in fields(value):
            out.update(_flat(getattr(value, item.name), f"{prefix}{item.name}."))
        return out
    return {prefix.rstrip("."): value}


@pytest.mark.census("commercio-confcommercio")
def test_the_leave_keeps_the_accruals_and_leaves_the_inps_base() -> None:
    """Ferie, ratei and the TFR base go on; the INPS base loses the days.

    Art. 24 c. 4: the period counts "ai fini [...] della maturazione delle
    ferie, della tredicesima mensilità e del trattamento di fine rapporto",
    and carries figurative contributions.  The TFR quota differs only by the
    0.50% of the lower INPS base it is net of (L. 297/1982 art. 3 c. 15).
    """
    plain = _flat(_run().closing_state)
    leave = _flat(_run(_leave(days=_WEEK, hours=_HOURLY)).closing_state)

    changed = {key for key in plain if plain[key] != leave.get(key)}
    assert changed == {
        "accrual.inps_bases",
        "accrual.tfr_quotas",
        "cash.earnings.gross",
        "cash.earnings.inps_employee",
        "cash.earnings.taxable",
        "cash.tax.irpef",
    }


@pytest.mark.census("commercio-confcommercio")
def test_the_ccnl_days_after_the_ninety_are_the_employers() -> None:
    """89.5 days before: half of 2 March is INPS's, the rest the employer's."""
    days = (date(2026, 3, 2), date(2026, 3, 3))
    result = _run(_leave(days=days, days_taken_before=Decimal("89.5")))

    assert _items(result, "maternity_item") == [Decimal("34.64")]
    assert _items(result, "absence_integration_item") == [Decimal("102.78")]
    assert _items(result, "absence_deduction") == [Decimal("137.05")]


def test_a_day_past_the_statutory_and_the_ccnl_days_is_refused() -> None:
    """180 days taken: neither INPS nor the employer pays another one."""
    with pytest.raises(InvalidInputError) as raised:
        _run(_leave(days=_WEEK[:1], days_taken_before=Decimal(180)))
    assert raised.value.field == "GenderViolenceLeaveEvent.days"
    assert "past the 90 days INPS pays and the 90 the CCNL adds" in str(raised.value)


def test_an_impiegata_without_the_pay_before_lacks_a_fact() -> None:
    """The base is a fact of the payroll history: its absence blocks."""
    result = _run(GenderViolenceLeaveEvent(days=_WEEK))

    assert ("missing_fact", "violence_base_pay") in {
        (b.code, b.detail) for b in result.blockers
    }


_RULES = GenderViolenceRules(
    employer_days=2,
    employer_rate=Decimal("0.7"),
    provenance=RuleProvenance.model_validate({"status": "missing"}),
)


@pytest.mark.parametrize(
    ("before", "rules", "expected"),
    [
        (
            Decimal(0),
            None,
            [(True, Decimal(1), Decimal(0)), (False, Decimal("0.5"), Decimal(0))],
        ),
        (
            Decimal("89.5"),
            _RULES,
            [
                (True, Decimal("0.5"), Decimal("0.5")),
                (False, Decimal(0), Decimal("0.5")),
            ],
        ),
        (
            Decimal(90),
            _RULES,
            [(True, Decimal(0), Decimal(1)), (False, Decimal(0), Decimal("0.5"))],
        ),
    ],
    ids=["within_the_ninety", "across_the_end", "employer_only"],
)
def test_the_days_split_between_inps_and_the_employer(
    before: Decimal,
    rules: GenderViolenceRules | None,
    expected: list[tuple[bool, Decimal, Decimal]],
) -> None:
    """A whole day is two halves, an hourly day one, counted in order."""
    event = GenderViolenceLeaveEvent(
        days=(date(2026, 3, 2),),
        hours=(LeaveHours(date(2026, 3, 3), Decimal(4)),),
        days_taken_before=before,
    )
    shares = split_leave(event, 90, rules)

    assert [(not s.hourly, s.inps, s.employer) for s in shares] == expected
    assert [s.day for s in shares] == [date(2026, 3, 2), date(2026, 3, 3)]


def test_a_share_counts_its_days_of_leave() -> None:
    """The INPS part and the employer part make the day."""
    share = DayShare(date(2026, 3, 2), False, Decimal("0.5"), Decimal("0.5"))
    assert share.leave == Decimal(1)


def test_the_split_refuses_a_half_day_past_the_end() -> None:
    """90 + 2 days, 92 taken: an hourly day has no one to pay it."""
    event = GenderViolenceLeaveEvent(
        hours=(LeaveHours(date(2026, 3, 3), Decimal(4)),),
        days_taken_before=Decimal(92),
    )
    with pytest.raises(InvalidInputError, match="past the 90 days INPS pays and the 2"):
        split_leave(event, 90, _RULES)


def test_the_last_days_the_ccnl_adds_are_paid() -> None:
    """90 + 2 days, 91 taken: one whole day is left, and no half day after it."""
    last = GenderViolenceLeaveEvent(
        days=(date(2026, 3, 2),), days_taken_before=Decimal(91)
    )
    past = GenderViolenceLeaveEvent(
        days=(date(2026, 3, 2),),
        hours=(LeaveHours(date(2026, 3, 3), Decimal(4)),),
        days_taken_before=Decimal(91),
    )

    assert split_leave(last, 90, _RULES) == (
        DayShare(date(2026, 3, 2), False, Decimal(0), Decimal(1)),
    )
    with pytest.raises(InvalidInputError) as refused:
        split_leave(past, 90, _RULES)
    assert str(refused.value).endswith(
        "GenderViolenceLeaveEvent: the leave on 2026-03-03 is past the 90 days INPS "
        "pays and the 2 the CCNL adds, counting 91 taken before: no one pays it"
    )
    assert refused.value.field == "GenderViolenceLeaveEvent.days"
    assert refused.value.feature == _FEATURE


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        ({}, "GenderViolenceLeaveEvent.days"),
        (
            {"days": (date(2026, 3, 3), date(2026, 3, 2))},
            "GenderViolenceLeaveEvent.days",
        ),
        (
            {"days": (date(2026, 3, 2), date(2026, 3, 2))},
            "GenderViolenceLeaveEvent.days",
        ),
        (
            {
                "days": (date(2026, 3, 2),),
                "hours": (LeaveHours(date(2026, 3, 2), Decimal(4)),),
            },
            "GenderViolenceLeaveEvent.hours",
        ),
        (
            {"days": (date(2026, 3, 2),), "days_taken_before": Decimal("0.3")},
            "GenderViolenceLeaveEvent.days_taken_before",
        ),
        (
            {"days": (date(2026, 3, 2),), "days_taken_before": Decimal(-1)},
            "GenderViolenceLeaveEvent.days_taken_before",
        ),
        ({"days": [date(2026, 3, 2)]}, "GenderViolenceLeaveEvent.days"),
    ],
    ids=[
        "no_day",
        "out_of_order",
        "twice",
        "whole_and_hourly",
        "a_third",
        "negative",
        "list",
    ],
)
def test_an_invalid_leave_is_rejected(kwargs: dict[str, object], field: str) -> None:
    """Days in order and once, none both whole and hourly, halves before."""
    with pytest.raises(InvalidInputError) as raised:
        GenderViolenceLeaveEvent(**kwargs)  # type: ignore[arg-type]
    assert raised.value.field == field


def test_the_leave_spans_its_whole_and_hourly_days() -> None:
    """The first and last day count the hourly days too."""
    event = GenderViolenceLeaveEvent(
        days=(date(2026, 3, 3),), hours=(LeaveHours(date(2026, 3, 9), Decimal(4)),)
    )
    assert (event.started_on, event.ended_on) == (date(2026, 3, 3), date(2026, 3, 9))
    assert event.event_date == date(2026, 3, 3)
    assert event.within(date(2026, 3, 4), date(2026, 3, 31)) == (
        date(2026, 3, 9),
        date(2026, 3, 9),
    )
    assert event.within(date(2026, 4, 1), date(2026, 4, 30)) is None
