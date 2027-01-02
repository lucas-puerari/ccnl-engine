"""Medical permits and marriage leaves the CCNL or the facts leave open.

Edilizia PMI has no rule on a medical permit, the impiegati of Edilizia ANCE none on a
marriage leave.  A PMI impiegato of level 1 in March 2026 has
1,087.99 of minimo, 513.46 of contingenza and 10.33 of EDR: 1,611.78.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.permit.allowance.handlers import (
    handle_marriage_leave,
    handle_medical_permit,
)
from italian_payroll_engine.absence.insured.permit.models import MarriageLeaveRules
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
)
from italian_payroll_engine.inputs import ContributableHours, EmploymentPeriod
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect

D = Decimal
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))
_CLAUSE_MISSING = "insured_absence_ccnl_not_modelled"
# June level 5 minimum plus the fixed EDR (Protocollo 31 July 1992).
_CONFAPI_HOUR = (D("2245.87") + D("10.33")) / 173

_FEDERMECCANICA = ("metalmeccanico-federmeccanica", "C3")


def test_the_hours_of_the_leave_are_in_the_month_or_apart() -> None:
    """A clause says one of the two."""
    rule = _marriage_rule()
    both = {**rule.model_dump(), "paid_hours": Decimal(104), "hours_in_month": True}
    with pytest.raises(ValidationError, match="or its hours_in_month, not both"):
        MarriageLeaveRules.model_validate(both)
    assert not rule.hours_in_month
    assert MarriageLeaveRules.model_validate({**both, "paid_hours": None})


def _marriage_rule() -> MarriageLeaveRules:
    """Return the clause of Metalmeccanica Federmeccanica.

    Returns:
        The rule of the bundle.
    """
    rules = present(load_ccnl(_FEDERMECCANICA[0]).work_rules)
    return present(present(rules.insured_absence).marriage_leave)


def _medical(*days: int, hours: str = "2") -> DisabilityPermitEvent:
    """Build a June medical permit with prior pay of EUR 2600.

    Returns:
        The event with 26 paid days in the month before and stated hours.
    """
    return DisabilityPermitEvent(
        (),
        tuple(LeaveHours(date(2026, 6, day), D(hours)) for day in days),
        kind=InsuredPermitKind.MEDICAL,
        permit_base_pay=InpsSicknessBase(D(2600), D(0), paid_days=26),
    )


def _med_effect(
    event: DisabilityPermitEvent,
    *,
    modelled: bool = True,
    hourly: bool = True,
    has_rules: bool = True,
) -> EventEffect:
    """Use the Confapi clause effective on 4 June 2026.

    Returns:
        The medical handler's effect, with or without the contract clause/base.
    """
    ctx = event_context(_req(6, event, slug="metalmeccanico-confapi", level="5"))
    terms = present(ctx.insured)
    rules = present(terms.rules)
    if not modelled:
        terms = replace(terms, rules=rules.model_copy(update={"medical_permit": None}))
    if not has_rules:
        terms = replace(terms, rules=None)
    if not hourly:
        ctx = replace(ctx, hourly=HourlyTerms())
    return handle_medical_permit(
        event, ctx, terms, present(terms.pay), (date(2026, 6, 1), date(2026, 6, 30))
    )


@pytest.mark.parametrize(
    ("days", "covered"), [((2, 3), 0), ((3, 4), 1), ((4, 5), 2), ((5, 8), 2)]
)
def test_only_hours_from_the_renewal_are_topped_up(
    days: tuple[int, int], covered: int
) -> None:
    """Art. 55 bis applies on 4 June and later; INPS pays all four hours."""
    effect = _med_effect(_medical(*days))
    # INPS circ. 152/2025: RMGG = 2600/26 + 2600/12/25, over 8 hours.
    advance = ((D(2600) / 26 + D(2600) / 300) / 8 * 4 * D(".6666")).quantize(D(".01"))
    owed = (_CONFAPI_HOUR * 4).quantize(D(".01"))
    top_up = ((owed - advance) * covered / 2).quantize(D(".01"))
    assert {i.kind: i.amount for i in effect.items} == {
        "absence_deduction": owed,
        "maternity_item": advance,
        **({"absence_integration_item": top_up} if covered else {}),
    }
    (decision,) = effect.decisions
    assert (decision.reason_code, decision.amount) == (
        "ccnl_treatment_applied",
        advance + top_up,
    )
    assert effect.cover is DayCover.INSURER
    assert effect.issues == []


@pytest.mark.parametrize("has_rules", [True, False])
def test_a_missing_medical_clause_does_not_remove_the_statutory_pay(
    *, has_rules: bool
) -> None:
    """Without a CCNL clause the employer advances only the statutory 66.66%."""
    effect = _med_effect(_medical(4), modelled=False, has_rules=has_rules)
    advance = ((D(2600) / 26 + D(2600) / 300) / 8 * 2 * D(".6666")).quantize(D(".01"))
    assert {i.kind: i.amount for i in effect.items} == {
        "absence_deduction": (_CONFAPI_HOUR * 2).quantize(D(".01")),
        "maternity_item": advance,
    }
    assert [(i.code, i.blocks) for i in effect.issues] == [(_CLAUSE_MISSING, True)]
    assert effect.decisions[0].reason_code == "statutory_only"
    assert effect.issues[0].capability == "disability_permits"


def test_unsourced_medical_hour_posts_nothing() -> None:
    """Without the hourly base the permit cannot be priced and blocks the result."""
    effect = _med_effect(_medical(4), hourly=False)
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.status, issue.blocks) == (
        "medical_permit_hours_underived",
        CalculationStatus.INCOMPLETE,
        True,
    )
    assert issue.capability == "disability_permits"


def test_one_medical_hour_posts_a_deduction_and_top_up() -> None:
    """One whole hour costs 2256.20/173 = 13.04; INPS pays 9.05, Confapi 3.99."""
    effect = _med_effect(_medical(4, hours="1"))
    assert [(i.item_id, i.amount, i.quantity) for i in effect.items] == [
        ("evt0_abshours", D("13.04"), D(1)),
        ("evt0_inpshours", D("9.05"), D(1)),
        ("evt0_intg", D("3.99"), D(1)),
    ]
    (decision,) = effect.decisions
    assert decision.inputs["deduction"] == D("13.04")


@pytest.mark.parametrize("hours", ["1.99", "2.01"])
def test_invalid_medical_hours(hours: str) -> None:
    """INPS circ. 152/2025 par. 4 requires whole hours, not fractions of hours."""
    with pytest.raises(InvalidInputError) as error:
        _med_effect(_medical(4, hours=hours))
    field = "DisabilityPermitEvent.hours"
    assert (error.value.field, error.value.feature) == (field, "disability_permits")
    assert str(error.value) == f"{field}: INPS pays a medical permit in whole hours"


def _wedding(
    start: date,
    *,
    slug: str = _FEDERMECCANICA[0],
    level: str = _FEDERMECCANICA[1],
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
    sector: TaxSector | None = None,
    hourly: bool = False,
    has_rules: bool = True,
    derived_hourly: bool = True,
    probation: date | None = None,
    after: tuple[WorkerCategory, ...] = (),
) -> EventEffect:
    """Build 15 days of leave and pass only the March span to the handler.

    Returns:
        The effect of the marriage allowance handler in March.
    """
    event = DisabilityPermitEvent(
        tuple(start + timedelta(days=n) for n in range(15)),
        kind=InsuredPermitKind.MARRIAGE,
    )
    req = replace(
        _req(3, event, slug=slug, level=level, category=category),
        employer=EmployerProfile(headcount=Headcount(50), inps_sector=sector),
        ordinary_hours_worked=ContributableHours(D(176)) if hourly else None,
        employment_period=None
        if probation is None
        else EmploymentPeriod(date(2026, 1, 1), probation_until=probation),
    )
    ctx = event_context(req)
    terms = present(ctx.insured)
    if after:
        rules = present(terms.rules)
        clause = present(rules.marriage_leave).model_copy(
            update={"after_probation": after}
        )
        terms = replace(
            terms, rules=rules.model_copy(update={"marriage_leave": clause})
        )
    if not has_rules:
        terms = replace(terms, rules=None)
    if not derived_hourly:
        ctx = replace(ctx, hourly=HourlyTerms())
    return handle_marriage_leave(event, ctx, terms, present(terms.pay), _MARCH)


@pytest.mark.parametrize("start", [date(2026, 3, 1), date(2026, 3, 2)])
def test_marriage_allowance_offsets_seven_days_on_a_net_basis(start: date) -> None:
    """INPS offsets 7/26 in the first month and the CCNL preserves take-home pay."""
    effect = _wedding(start)
    allowance = (D("2158.26") * 7 / 26).quantize(D(".01"))
    # Industry employee rate: 9.19% plus 0.30% at an employer of 50.
    replaced = (allowance / D(".9051")).quantize(D(".01"))
    assert {i.kind: i.amount for i in effect.items} == {
        "absence_deduction": replaced,
        "maternity_item": allowance,
    }
    assert effect.items[0].item_id == "evt0_abs"
    assert effect.decisions[0].amount == allowance
    assert effect.cover is DayCover.INSURER
    assert effect.issues == []


@pytest.mark.parametrize(
    ("start", "category", "sector", "code", "reason"),
    [
        (
            date(2026, 2, 28),
            WorkerCategory.OPERAIO,
            TaxSector.INDUSTRIA,
            None,
            "ccnl_treatment_applied",
        ),
        (
            date(2026, 3, 1),
            WorkerCategory.IMPIEGATO,
            TaxSector.INDUSTRIA,
            None,
            "ccnl_treatment_applied",
        ),
        (
            date(2026, 3, 1),
            WorkerCategory.OPERAIO,
            TaxSector.TERZIARIO,
            None,
            "ccnl_treatment_applied",
        ),
        (
            date(2026, 3, 1),
            None,
            TaxSector.INDUSTRIA,
            "marriage_leave_category_unknown",
            "ccnl_treatment_applied",
        ),
    ],
    ids=["continuation", "clerk", "sector", "missing-category"],
)
def test_allowance_requires_the_first_month_of_an_eligible_worker(
    start: date,
    category: WorkerCategory | None,
    sector: TaxSector,
    code: str | None,
    reason: str,
) -> None:
    """INPS pays industrial operai once, and blocks when their category is unknown."""
    effect = _wedding(start, category=category, sector=sector)
    assert effect.items == []
    assert (effect.decisions[0].reason_code, effect.decisions[0].amount) == (
        reason,
        D(0),
    )
    assert [(i.code, i.fact, i.blocks) for i in effect.issues] == (
        [] if code is None else [(code, "category", True)]
    )
    if code is not None:
        (issue,) = effect.issues
        assert (issue.status, issue.capability) == (
            CalculationStatus.INCOMPLETE,
            "disability_permits",
        )
        assert issue.message.startswith(
            "INPS pays seven days of the marriage leave of an operaio and the category"
        )


@pytest.mark.parametrize("has_rules", [True, False])
def test_marriage_without_a_ccnl_clause_records_the_gap(*, has_rules: bool) -> None:
    """ANCE clerks have no clause for the allowance: nothing is offset."""
    effect = _wedding(
        _MARCH[0],
        slug="edilizia-ance-impiegati",
        level="5",
        category=WorkerCategory.IMPIEGATO,
        has_rules=has_rules,
    )
    assert effect.items == []
    assert [(i.code, i.blocks) for i in effect.issues] == [(_CLAUSE_MISSING, True)]
    assert effect.decisions[0].reason_code == "statutory_only"
    assert effect.issues[0].capability == "disability_permits"


def test_hourly_marriage_is_paid_beside_hours_worked_and_counts_for_tfr() -> None:
    """ANCE art. 28 pays 104 hours; art. 33 preserves their entire wage for TFR."""
    effect = _wedding(_MARCH[0], slug="edilizia-ance", level="3", hourly=True)
    # Art. 24(3) includes the minimo and contingenza, but not the EDR.
    base = D("1452.56") + D("519.16")
    whole = (base / 173 * 104).quantize(D(".01"))
    advance = (base * 7 / 26).quantize(D(".01"))
    assert {i.kind: i.amount for i in effect.items} == {
        "maternity_item": advance,
        "absence_integration_item": whole - advance,
    }
    assert effect.items[1].item_id == "evt0_intg"
    assert effect.tfr_delta == whole
    assert effect.decisions[0].amount == whole


def test_hourly_marriage_reports_an_underived_rate_on_the_first_day() -> None:
    """The date to verify the hourly rate on is the start, not the next leave day."""
    start = date(2026, 3, 10)
    with pytest.raises(MissingRuleError) as error:
        _wedding(
            start, slug="edilizia-ance", level="3", hourly=True, derived_hourly=False
        )
    assert error.value.as_of == start


def test_marriage_deducts_the_offset_when_hours_are_already_paid() -> None:
    """Cooperative Edilizia art. 68 includes the leave hours in monthly pay."""
    effect = _wedding(
        _MARCH[0], slug="edilizia-cooperative-ancpl", level="3", hourly=True
    )
    allowance = ((D("1964.85") + D("10.33")) * 7 / 26).quantize(D(".01"))
    assert {i.kind: i.amount for i in effect.items} == {
        "absence_deduction": allowance,
        "maternity_item": allowance,
    }


_TEXTILE = "tessile-moda-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("start", "category", "items", "cover"),
    [
        (
            date(2026, 3, 2),
            WorkerCategory.OPERAIO,
            [("evt0_unpaid", "775.52"), ("evt0_inps", "417.59")],
            DayCover.INSURER,
        ),
        (
            date(2026, 3, 2),
            WorkerCategory.IMPIEGATO,
            [("evt0_unpaid", "775.52")],
            DayCover.NOBODY,
        ),
        (
            date(2026, 2, 20),
            WorkerCategory.OPERAIO,
            [("evt0_unpaid", "298.28")],
            DayCover.NOBODY,
        ),
    ],
    ids=["first-month", "clerk", "second-month"],
)
def test_in_the_probation_inps_alone_pays(
    start: date,
    category: WorkerCategory,
    items: list[tuple[str, str]],
    cover: DayCover,
) -> None:
    """Of 1,551.03, thirteen or five twenty-sixths off and seven of INPS."""
    effect = _wedding(
        start,
        slug=_TEXTILE,
        level="3",
        category=category,
        probation=_MARCH[1],
        after=(WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO),
    )
    paid = D(items[1][1]) if len(items) > 1 else D(0)
    assert [(i.item_id, i.amount) for i in effect.items] == [
        (name, D(amount)) for name, amount in items
    ]
    assert effect.cover is cover
    (decision,) = effect.decisions
    assert (decision.amount, decision.inputs["deduction"]) == (paid, D(items[0][1]))
    assert effect.issues == []


@pytest.mark.parametrize(
    ("start", "deducted", "cover"),
    [
        (date(2026, 3, 2), "489.31", DayCover.INSURER),  # 417.59 and 71.72
        (date(2026, 2, 23), "71.72", DayCover.EMPLOYER),
    ],
)
def test_the_hours_left_out_do_not_make_the_leave_unpaid(
    start: date, deducted: str, cover: DayCover
) -> None:
    """Eighty hours of eighty-eight: eight of 173 are off in the last month."""
    effect = _wedding(start, slug=_TEXTILE, level="3")
    off = [i.amount for i in effect.items if i.kind == "absence_deduction"]
    assert sum(off) == D(deducted)
    assert effect.cover is cover
    assert effect.decisions[0].inputs["deduction"] == D(deducted)


def test_an_hourly_worker_in_probation_has_no_top_up() -> None:
    """ANCE hours: the allowance of 530.85 alone, no pay taken off."""
    effect = _wedding(
        date(2026, 3, 2),
        slug="edilizia-ance",
        level="3",
        hourly=True,
        probation=_MARCH[1],
        after=(WorkerCategory.OPERAIO,),
    )
    assert [(i.kind, i.amount) for i in effect.items] == [
        ("maternity_item", D("530.85"))
    ]


def test_a_probation_not_stated_is_asked_once() -> None:
    """The pay runs on with a notice."""
    effect = _wedding(
        date(2026, 3, 2), slug=_TEXTILE, level="3", after=(WorkerCategory.OPERAIO,)
    )
    assert [i.code for i in effect.issues] == ["marriage_leave_probation_unknown"]
