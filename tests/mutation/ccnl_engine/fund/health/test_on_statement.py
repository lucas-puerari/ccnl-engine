"""The funds posted only when the employer names them, Commercio art. 259.

Level 4 hired in 2025, 1257.46 + 524.22 = 1,781.68 a month.  The contributo
di assistenza contrattuale takes 1.20% of the gross pay from the employer,
21.38, and 0.10% from the worker, 1.78.  In Bolzano each pays 0.40% of paga
base and contingenza, 7.13.  In Lazio the 1.20% and the 0.10% are of paga base,
contingenza and terzo elemento: a superminimo of 200 EUR leaves them at 21.38
and 1.78, where the gross pay gives 23.78 and 1.98.  The worker's share comes
off the net pay after the tax: 1,525.43 with EBT and Fondo Est alone, 1,523.65
with it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.fund.health.default import ON_STATEMENT, by_default, statement_notice
from ccnl_engine.fund.health.models import ContractualFund
from ccnl_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from ccnl_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)
_NATIONAL = "ascom_covelco"
_BOLZANO = "ascom_covelco_bolzano"
_LAZIO = "ascom_covelco_lazio"
_USUAL = frozenset({"ebt", "fondo_est"})


def _run(
    funds: frozenset[str] | None,
    province: str | None = "IT-MI",
    run: PayrollRun | None = None,
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, 3),
            payment_date=date(2026, 12, 18) if run else date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
            facts=PeriodFacts(work_province=province),
        )
    )


def _shares(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith(_NATIONAL)
    }


def _fund(code: str) -> ContractualFund:
    funds = load_ccnl("commercio-confcommercio").parameters.health_funds
    return next(f for f in funds if f.code == code)


@pytest.mark.census("commercio-confcommercio")
def test_the_named_contribution_takes_both_shares() -> None:
    """1.20% and 0.10% of 1,781.68; the worker's share is off the net pay."""
    plain, named = _run(_USUAL), _run(_USUAL | {_NATIONAL})

    assert _shares(named) == {"er": Decimal("21.38"), "emp": Decimal("1.78")}
    assert plain.period_net == Decimal("1525.43")
    assert named.period_net == Decimal("1523.65")
    assert named.period_gross == plain.period_gross


@pytest.mark.census("commercio-confcommercio")
def test_the_contribution_on_the_thirteenth() -> None:
    """The extra months are gross pay of the worker too."""
    result = _run(_USUAL | {_NATIONAL}, run=PayrollRun.thirteenth(2026, 12))

    assert _shares(result) == {
        "er": (result.period_gross * Decimal("0.012")).quantize(Decimal("0.01")),
        "emp": (result.period_gross * Decimal("0.001")).quantize(Decimal("0.01")),
    }


@pytest.mark.census("commercio-confcommercio")
def test_the_shares_of_bolzano() -> None:
    """0.40% each of paga base and contingenza, in that province only."""
    named = _USUAL | {_BOLZANO}

    assert _shares(_run(named, "IT-BZ")) == {
        "er": Decimal("7.13"),
        "emp": Decimal("7.13"),
    }
    assert _shares(_run(named)) == {}


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("code", "expected"),
    [(_LAZIO, ("21.38", "1.78")), (_NATIONAL, ("24.01", "2.00"))],
    ids=["lazio", "gross-pay"],
)
def test_the_base_of_lazio(code: str, expected: tuple[str, str]) -> None:
    """The superminimo is in the gross pay and not in the base of Lazio.

    1,981.68 and the 19.00 owed for Sanimpresa, not paid: 2,000.68 x 1.2%.
    """
    superminimo = IndividualElement(
        "superminimo", Decimal(200), absorbable=True, as_of=date(2026, 1, 1)
    )
    result = _run(_USUAL | {code}, "IT-RM", elements=(superminimo,))

    assert _shares(result) == dict(
        zip(("er", "emp"), map(Decimal, expected), strict=True)
    )


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("province", "listed"),
    [
        ("IT-MI", _NATIONAL),
        ("IT-BZ", f"{_NATIONAL}, {_BOLZANO}"),
        ("IT-RM", f"{_NATIONAL}, {_LAZIO}"),
    ],
    ids=["milano", "bolzano", "roma"],
)
def test_unnamed_it_is_a_notice(province: str, listed: str) -> None:
    """No funds stated: nothing is withheld and a notice names the funds."""
    result = _run(None, province)

    assert _shares(result) == {}
    (notice,) = [i for i in result.issues if i.code == ON_STATEMENT]
    assert not notice.blocks
    assert notice.fact == "contractual_funds"
    assert notice.message == (
        f"the CCNL provides for {listed} and the measure or the payment depends "
        "on facts the run does not hold (a provincial agreement, the refusal of "
        "the worker): nothing is posted; name it in "
        "EmployerProfile.contractual_funds if the employer pays it"
    )


def test_funds_stated_without_it_leave_no_notice() -> None:
    """An employer that states its funds does not pay the others."""
    result = _run(_USUAL)

    assert _shares(result) == {}
    assert ON_STATEMENT not in {i.code for i in result.issues}


def test_the_province_notice_leaves_it_out() -> None:
    """Without a work province only Sanimpresa may be owed unasked."""
    result = _run(_USUAL, province=None)
    messages = " ".join(i.message for i in result.issues)

    assert "sanimpresa are owed only in some provinces" in messages
    assert _BOLZANO not in messages


def test_the_selection_of_the_funds() -> None:
    """Kept only when named; the others follow their own rule."""
    named, usual = _fund(_NATIONAL), _fund("fondo_est")
    funds = (named, usual)

    assert by_default(funds, None) == (usual,)
    assert by_default(funds, frozenset()) == (usual,)
    assert by_default(funds, frozenset({_NATIONAL})) == funds
    assert statement_notice(funds, frozenset()) == ()
    assert statement_notice((usual,), None) == ()


def test_it_has_no_alternative() -> None:
    """A fund the employer must name owes no element in its place."""
    data = _fund(_NATIONAL).model_dump() | {"group": "assistance"}
    with pytest.raises(ValidationError, match="no alternative or group"):
        ContractualFund.model_validate(data)
