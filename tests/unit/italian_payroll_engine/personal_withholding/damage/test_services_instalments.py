"""What one run withholds of the damages, by the clause of each CCNL."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.inputs import (
    DamageClaim,
    DamagedThing,
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.services import _make_entry
from italian_payroll_engine.personal_withholding.damage.services import (
    FACTS_UNKNOWN,
    NOT_CHARGED,
    post_with_damages,
)
from italian_payroll_engine.personal_withholding.models import WithheldToDate
from italian_payroll_engine.personal_withholding.services import (
    post_personal_withholdings,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.personal_withholding.services import (
        PersonalWithholdingPostings,
    )

_LOGISTICS = "logistica-trasporto-confetra"
_RUBBER = "gomma-plastica-federazione-gomma-plastica"
_WOOD = "legno-lapidei-artigianato-confartigianato"
_PAID = date(2026, 3, 27)
_OTHER = DamageClaim(DamagedThing.OTHER, gross_fault=False)
#: 2,000 of base salary, 100 of seniority and 300 of allowances.
_CHAIN = MonthlyPayChain(
    base=Decimal(2000),
    seniority=Decimal(100),
    allowances=((cast("Allowance", SimpleNamespace(in_kind=False)), Decimal(300)),),
)


def _damage(
    key: str,
    cost: int = 2000,
    *,
    day: int = 1,
    starts: date | None = None,
    installment: int | None = None,
    claim: DamageClaim | None = _OTHER,
) -> PersonalWithholding:
    told = date(2026, 3, day)
    return PersonalWithholding(
        key,
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        told,
        starts or told,
        Decimal(cost),
        None if installment is None else Decimal(installment),
        damage=claim,
    )


def _ctx(
    *stated: PersonalWithholding,
    ccnl: str = _LOGISTICS,
    level: str = "3",
    withheld: tuple[WithheldToDate, ...] = (),
    **fields: Any,  # noqa: ANN401
) -> RunContext:
    zero = PeriodState.zero()
    obligations = replace(zero.cash.obligations, personal_withholdings=withheld)
    opening = replace(zero, cash=replace(zero.cash, obligations=obligations))
    ctx = run_context(
        ccnl,
        level,
        personal_withholdings=stated,
        opening_state=opening,
        **fields,
    )
    return replace(ctx, regular_chain=_CHAIN)


def _pay(ctx: RunContext) -> tuple[LedgerEntry, ...]:
    return (
        _make_entry(
            "pay",
            "pay",
            "base_salary_earning",
            ctx.cp,
            _PAID,
            AccountKind.CASH_EARNINGS,
            Decimal(20000),
        ),
    )


def _taken(posted: PersonalWithholdingPostings) -> dict[str, Decimal]:
    return {
        str(d.inputs["withholding_id"]): present(d.amount) for d in posted.decisions
    }


def _post(
    *stated: PersonalWithholding,
    **facts: Any,  # noqa: ANN401
) -> dict[str, Decimal]:
    ctx = _ctx(*stated, **facts)
    return _taken(post_with_damages(ctx, _pay(ctx)))


def test_without_a_damage_the_withholdings_are_posted_as_they_are() -> None:
    """A plain advance asks nothing of the CCNL, here one with no clause."""
    advance = _damage("a", 900, installment=150, claim=None)
    ctx = _ctx(advance, ccnl="metalmeccanico-federmeccanica", level="C3")

    posted = post_with_damages(ctx, _pay(ctx))

    assert posted == post_personal_withholdings(ctx, _pay(ctx))
    assert _taken(posted) == {"a": Decimal(150)}


@pytest.mark.parametrize(
    ("ccnl", "level", "subsector"),
    [
        ("metalmeccanico-federmeccanica", "C3", None),
        (_WOOD, "5", "lapidei"),
    ],
)
def test_a_damage_without_a_clause_for_the_worker_is_refused(
    ccnl: str, level: str, subsector: str | None
) -> None:
    """No clause at all, or one of other subsectors: the caller states the sum."""
    employer = EmployerProfile(headcount=Headcount(50), subsector=subsector)
    ctx = _ctx(_damage("a"), ccnl=ccnl, level=level, employer=employer)

    with pytest.raises(MissingRuleError, match="no sourced measure") as error:
        post_with_damages(ctx, _pay(ctx))

    assert error.value.feature == "personal_withholdings"
    assert error.value.as_of == date(2026, 3, 1)
    assert error.value.remediation == (
        "State the sum charged as total_due, without damage."
    )


def test_the_instalment_is_a_fifth_of_the_base_salary() -> None:
    """Logistica: 1/5 of 2,000 base, seniority and allowances left out."""
    assert _post(_damage("a")) == {"a": Decimal(400)}


@pytest.mark.parametrize(
    ("ccnl", "level", "subsector", "instalment"),
    [
        # 10% of the 2,000 of base salary.
        (_RUBBER, "F", None, Decimal(200)),
        # 10% of the normal pay: 2,000 + 100 + 300.
        (_WOOD, "D", "legno", Decimal(240)),
        (_WOOD, "D", "legno_pmi", Decimal(240)),
    ],
)
def test_a_limit_of_instalments_alone_bounds_the_sum_stated(
    ccnl: str, level: str, subsector: str | None, instalment: Decimal
) -> None:
    """The cost is charged as documented: the CCNL only limits the month."""
    employer = EmployerProfile(headcount=Headcount(50), subsector=subsector)
    ctx = _ctx(_damage("a"), ccnl=ccnl, level=level, employer=employer)

    posted = post_with_damages(ctx, _pay(ctx))

    (decision,) = posted.decisions
    assert decision.amount == instalment
    assert decision.inputs["residual_before"] == Decimal(2000)
    assert posted.issues == ()


def test_the_oldest_damage_takes_the_room_of_the_month_first() -> None:
    """400 of room: the damage told first takes it, the later one waits."""
    later, older = _damage("a", day=2), _damage("b", day=1)

    assert _post(later, older) == {"b": Decimal(400)}


def test_damages_of_one_day_are_taken_by_their_reference() -> None:
    """The order of the request does not matter."""
    assert _post(_damage("b"), _damage("a")) == {"a": Decimal(400)}


@pytest.mark.parametrize(
    ("installment", "first", "second"),
    [(150, 150, 250), (399, 399, 1)],
)
def test_a_smaller_instalment_stated_leaves_room_to_the_next(
    installment: int, first: int, second: int
) -> None:
    """The room of 400 is of all the damages together."""
    taken = _post(_damage("a", installment=installment), _damage("b", day=2))

    assert taken == {"a": Decimal(first), "b": Decimal(second)}


def test_a_larger_instalment_stated_is_cut_to_the_room() -> None:
    """500 stated, 400 of room."""
    assert _post(_damage("a", installment=500)) == {"a": Decimal(400)}


@pytest.mark.parametrize(
    ("repaid", "taken"),
    [
        # 1,500 charged on a cost of 2,000: 100 are left, 300 of room remain.
        (1400, {"a": Decimal(100), "b": Decimal(300)}),
        # Nothing left of the first: the second has the whole room.
        (1500, {"b": Decimal(400)}),
    ],
)
def test_what_was_withheld_before_frees_the_room(
    repaid: int, taken: dict[str, Decimal]
) -> None:
    """The opening state holds what each damage has already paid."""
    carried = (WithheldToDate("a", Decimal(repaid)),)

    assert _post(_damage("a"), _damage("b", day=2), withheld=carried) == taken


@pytest.mark.parametrize(
    ("starts", "taken"),
    [
        (date(2026, 3, 27), {"a": Decimal(400)}),
        (date(2026, 3, 28), {"b": Decimal(400)}),
    ],
)
def test_a_damage_that_starts_after_the_payment_takes_no_room(
    starts: date, taken: dict[str, Decimal]
) -> None:
    """On the day of the payment it is already due."""
    assert _post(_damage("a", starts=starts), _damage("b", day=2)) == taken


def test_the_run_that_ends_the_employment_takes_all_that_is_left() -> None:
    """Three quarters of 2,000, with no monthly bound."""
    ended = EmploymentPeriod(date(2025, 1, 1), ended_on=date(2026, 3, 31))
    ctx = _ctx(_damage("a"), employment_period=ended)

    assert _taken(post_with_damages(ctx, _pay(ctx))) == {"a": Decimal(1500)}


def test_another_withholding_is_kept_beside_the_damage() -> None:
    """A plain advance takes its own instalment, outside the room."""
    plain = _damage("z", 900, installment=150, claim=None)

    assert _post(plain, _damage("a")) == {
        "z": Decimal(150),
        "a": Decimal(400),
    }


def test_a_damage_the_clause_does_not_charge_is_noticed_and_not_withheld() -> None:
    """The first damage of the year to a light vehicle."""
    claim = DamageClaim(DamagedThing.LIGHT_VEHICLE, gross_fault=False, event_in_year=1)
    ctx = _ctx(_damage("a", claim=claim))

    posted = post_with_damages(ctx, _pay(ctx))

    assert posted.items == ()
    assert posted.decisions == ()
    (issue,) = posted.issues
    assert issue.code == NOT_CHARGED
    assert issue.blocks is False
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.message == (
        "the CCNL does not charge the damage a: nothing is withheld"
    )


def test_a_damage_without_its_facts_is_charged_and_noticed() -> None:
    """Without the thing and the fault the general measure applies."""
    ctx = _ctx(_damage("a", claim=DamageClaim()))

    posted = post_with_damages(ctx, _pay(ctx))

    assert _taken(posted) == {"a": Decimal(400)}
    (issue,) = posted.issues
    assert issue.code == FACTS_UNKNOWN
    assert issue.blocks is False
    assert issue.message == (
        "the damage a charges 1500.00 without DamageClaim.gross_fault, "
        "DamageClaim.thing: state them"
    )
