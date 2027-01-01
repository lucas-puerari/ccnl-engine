"""Medical permits and marriage leaves the CCNL or the facts leave open.

Edilizia PMI has no rule on a medical permit, the impiegati of Edilizia ANCE none on a
marriage leave.  A PMI impiegato of level 1 in March 2026 has
1,087.99 of minimo, 513.46 of contingenza and 10.33 of EDR: 1,611.78.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.absence.insured.handlers import _decision
from italian_payroll_engine.absence.insured.issue.rules import NOT_MODELLED
from italian_payroll_engine.absence.insured.permit.allowance import handlers
from italian_payroll_engine.absence.insured.permit.allowance.handlers import (
    MARRIAGE_CATEGORY_UNKNOWN,
    MEDICAL_HOURS_UNDERIVED,
)
from italian_payroll_engine.absence.insured.permit.models import MarriageLeaveRules
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InsuredPermitKind,
    LeaveHours,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.mutation.italian_payroll_engine.absence.insured.permit.test_handlers import (
    NO_HOURLY_BASE,
    NoHourlyBase,
)
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)
_FEDERMECCANICA = ("metalmeccanico-federmeccanica", "C3")
_ANCE_CLERKS = ("edilizia-ance-impiegati", "5")
_MEDICAL = DisabilityPermitEvent(
    (),
    (LeaveHours(date(2026, 3, 3), Decimal(4)),),
    kind=InsuredPermitKind.MEDICAL,
)
_MARRIAGE = DisabilityPermitEvent(
    tuple(date(2026, 3, day) for day in range(2, 17)), kind=InsuredPermitKind.MARRIAGE
)


def _run(
    event: DisabilityPermitEvent,
    ccnl: tuple[str, str] = NO_HOURLY_BASE,
    *,
    category: WorkerCategory | None = WorkerCategory.IMPIEGATO,
    repo: BundledKnowledgeRepository | None = None,
    sector: TaxSector | None = None,
) -> PeriodResult:
    engine = PayrollEngine(repository=repo or BundledKnowledgeRepository())
    return engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl[0],
                level_code=ccnl[1],
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), inps_sector=sector),
            facts=PeriodFacts(events=(event,)),
        )
    )


def _posted(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id
    }


def _issues(result: PeriodResult) -> set[tuple[str, str | None, CalculationStatus]]:
    return {(issue.code, issue.capability, issue.status) for issue in result.issues}


def test_a_medical_permit_without_a_rule_has_the_inps_share_alone() -> None:
    """Four hours are 1,601.45 x 4 / 173 = 37.03, not topped up.

    INPS: 1,611.78 / 30 and two extra months, 1,611.78 x 2 / 360, are 62.6803
    a day; / 8 x 4 x 66.66% = 20.89.
    """
    result = _run(_MEDICAL)

    assert _posted(result) == {
        "abshours": Decimal("37.03"),
        "inpshours": Decimal("20.89"),
    }
    assert (
        NOT_MODELLED,
        "disability_permits",
        CalculationStatus.PROVISIONAL,
    ) in _issues(result)


def test_inps_does_not_pay_part_of_an_hour() -> None:
    """An hour and a half is of a public employer alone."""
    event = DisabilityPermitEvent(
        (),
        (LeaveHours(date(2026, 3, 3), Decimal("1.5")),),
        kind=InsuredPermitKind.MEDICAL,
    )

    with pytest.raises(InvalidInputError) as error:
        _run(event)

    assert str(error.value) == (
        "DisabilityPermitEvent.hours: INPS pays a medical permit in whole hours"
    )
    assert error.value.field == "DisabilityPermitEvent.hours"
    assert error.value.feature == "disability_permits"


def test_the_hours_of_an_unsourced_base_post_nothing() -> None:
    """An hour with no sourced value is not deducted, and the run says so."""
    result = _run(_MEDICAL, repo=NoHourlyBase())

    assert _posted(result) == {}
    assert (
        MEDICAL_HOURS_UNDERIVED,
        "disability_permits",
        CalculationStatus.INCOMPLETE,
    ) in _issues(result)


def test_a_marriage_leave_without_a_rule_is_not_offset() -> None:
    """The month is paid whole and the missing CCNL rule is declared."""
    result = _run(_MARRIAGE, _ANCE_CLERKS)

    assert _posted(result) == {}
    assert (
        NOT_MODELLED,
        "disability_permits",
        CalculationStatus.PROVISIONAL,
    ) in _issues(result)


def test_a_marriage_leave_asks_for_the_category() -> None:
    """INPS owes the seven days to an operaio alone: none without it."""
    result = _run(_MARRIAGE, _FEDERMECCANICA, category=None)

    assert _posted(result) == {}
    assert (
        MARRIAGE_CATEGORY_UNKNOWN,
        "disability_permits",
        CalculationStatus.INCOMPLETE,
    ) in _issues(result)


def test_a_marriage_leave_is_offset_by_the_sector() -> None:
    """INPS pays the operai of industry and craft: 7 / 26 of the month, once.

    Logistica divides a day of absence by 22; the days of the allowance are
    twenty-sixths all the same.
    """
    worker = ("logistica-trasporto-confetra", "3")
    offset, borne = (
        _posted(_run(_MARRIAGE, worker, category=WorkerCategory.OPERAIO, sector=sector))
        for sector in (TaxSector.INDUSTRIA, TaxSector.TERZIARIO)
    )
    assert offset == {"abs": Decimal("524.15"), "inps": Decimal("524.15")}
    assert borne == {}


def test_the_allowance_beside_the_hours_or_in_their_place() -> None:
    """Edilizia cooperative art. 68 counts the hours of the leave in the month.

    Level 3, 176 hours: 1,964.85 and 10.33 x 7 / 26 = 531.78 of INPS.
    """
    events = (_MARRIAGE,)
    worker = "edilizia-cooperative-ancpl 3 operaio"
    lines = _posted(building_payslip(worker, hours=176, events=events))
    assert lines == {"abs": Decimal("531.78"), "inps": Decimal("531.78")}
    pmi = "edilizia-pmi-confapi-aniem 3 operaio"
    assert "abs" not in _posted(building_payslip(pmi, hours=88, events=events))


def test_the_hours_of_the_leave_are_in_the_month_or_apart() -> None:
    """A clause says one of the two."""
    rule = _marriage_rule()
    both = {**rule.model_dump(), "paid_hours": Decimal(104), "hours_in_month": True}
    with pytest.raises(ValidationError, match="or its hours_in_month, not both"):
        MarriageLeaveRules.model_validate(both)
    assert not rule.hours_in_month
    assert MarriageLeaveRules.model_validate({**both, "paid_hours": None})


@pytest.mark.parametrize("modelled", [True, False])
def test_medical_top_up_starts_on_the_clause_date(
    monkeypatch: pytest.MonkeyPatch, *, modelled: bool
) -> None:
    """Of EUR 30 - 10, two of three hours qualify: EUR 13.33."""
    ctx = context()
    terms = present(ctx.insured)
    contract = load_ccnl(_FEDERMECCANICA[0])
    rules = present(present(contract.work_rules).insured_absence)
    first, last = date(2026, 3, 3), date(2026, 3, 4)
    medical = present(rules.medical_permit).model_copy(update={"from_day": last})
    event = replace(
        _MEDICAL,
        hours=(
            LeaveHours(first, Decimal(1)),
            LeaveHours(last, Decimal(2)),
            LeaveHours(date(2026, 3, 5), Decimal(4)),
        ),
    )
    monkeypatch.setattr(handlers, "hours_pay", Mock(return_value=Decimal(30)))
    monkeypatch.setattr(handlers, "medical_base", Mock(return_value=(Decimal(5), ())))
    effect = handlers.handle_medical_permit(
        event,
        ctx,
        replace(
            terms,
            rules=rules.model_copy(update={"medical_permit": medical})
            if modelled
            else None,
        ),
        present(terms.pay),
        (first, last),
    )
    expected = [("abshours", Decimal(30)), ("inpshours", Decimal(10))]
    if modelled:
        expected.append(("intg", Decimal("13.33")))
    assert [
        (item.item_id.rsplit("_", 1)[-1], item.amount) for item in effect.items
    ] == expected
    (decision,) = effect.decisions
    assert decision.status is (
        CalculationStatus.FINAL if modelled else CalculationStatus.PROVISIONAL
    )
    assert decision.inputs["deduction"] == Decimal(30)
    assert decision.amount == Decimal("23.33" if modelled else "10")


@pytest.mark.parametrize("insured", [False, True])
def test_hourly_marriage_preserves_posting_and_composes_tfr(
    monkeypatch: pytest.MonkeyPatch, *, insured: bool
) -> None:
    """The EUR 420 advance and EUR 140 top-up add to the posting's EUR 2."""
    ctx = context()
    terms = present(ctx.insured)
    contract = load_ccnl("edilizia-pmi-confapi-aniem")
    rules = present(present(contract.work_rules).insured_absence)
    adjusted = replace(
        terms,
        rules=rules if insured else None,
        category=WorkerCategory.OPERAIO,
        sector=TaxSector.INDUSTRIA,
        paid_by_the_hour=True,
    )
    post = Mock(return_value=EventEffect(tfr_delta=Decimal(2)))
    hourly_pay = Mock(return_value=(Decimal(7), Decimal(420), Decimal(140)))
    decide = Mock(wraps=_decision)
    monkeypatch.setattr(handlers, "post_lines", post)
    monkeypatch.setattr(handlers, "hourly_marriage_pay", hourly_pay)
    monkeypatch.setattr(handlers, "_decision", decide)
    span = (date(2026, 3, 1), date(2026, 3, 31))
    effect = handlers.handle_marriage_leave(
        _MARRIAGE, ctx, adjusted, present(terms.pay), span
    )
    (decision,) = effect.decisions
    if insured:
        hourly_pay.assert_called_once_with(
            ctx.hourly,
            adjusted,
            terms.rates.marriage_leave,
            Decimal(104),
            date(2026, 3, 2),
        )
        assert effect.tfr_delta == Decimal(562)
        assert decision.amount == Decimal(560)
        assert decide.call_args.args[3].days == 7
        assert not effect.issues
    else:
        hourly_pay.assert_not_called()
        assert effect.tfr_delta == Decimal(2)
        assert decision.status is CalculationStatus.PROVISIONAL
        assert [(issue.code, issue.capability) for issue in effect.issues] == [
            (NOT_MODELLED, "disability_permits")
        ]
    assert post.call_args.kwargs == {"hours_in_month": False}


@pytest.mark.parametrize(
    ("from_day", "top_up"),
    [(None, "20.67"), (date(2026, 3, 4), "17.72")],
)
def test_the_medical_top_up_covers_the_hours_from_its_start(
    monkeypatch: pytest.MonkeyPatch, from_day: date | None, top_up: str
) -> None:
    """INPS 2 x 7 x 66.66% = 9.33 of the 30 deducted: 20.67 is topped up.

    From 4 March six of the seven hours: 20.67 x 6 / 7 = 17.72.
    """
    ctx = context()
    terms = present(ctx.insured)
    rules = present(present(load_ccnl(_FEDERMECCANICA[0]).work_rules).insured_absence)
    medical = present(rules.medical_permit).model_copy(update={"from_day": from_day})
    event = replace(
        _MEDICAL,
        hours=(
            LeaveHours(date(2026, 3, 3), Decimal(1)),
            LeaveHours(date(2026, 3, 4), Decimal(2)),
            LeaveHours(date(2026, 3, 5), Decimal(4)),
        ),
    )
    monkeypatch.setattr(handlers, "hours_pay", Mock(return_value=Decimal(30)))
    monkeypatch.setattr(handlers, "medical_base", Mock(return_value=(Decimal(2), ())))

    effect = handlers.handle_medical_permit(
        event,
        ctx,
        replace(terms, rules=rules.model_copy(update={"medical_permit": medical})),
        present(terms.pay),
        (date(2026, 3, 3), date(2026, 3, 5)),
    )

    amounts = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in effect.items}
    assert amounts["intg"] == Decimal(top_up)
    assert effect.cover is DayCover.INSURER
    assert [p.entry_id.split("_", 1)[0] for p in effect.intents] == [
        "deduction",
        "cash",
        "cash",
    ]


def _marriage_rule() -> MarriageLeaveRules:
    """Return the clause of Metalmeccanica Federmeccanica.

    Returns:
        The rule of the bundle.
    """
    rules = present(load_ccnl(_FEDERMECCANICA[0]).work_rules)
    return present(present(rules.insured_absence).marriage_leave)
