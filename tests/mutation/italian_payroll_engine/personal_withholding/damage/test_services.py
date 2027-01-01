"""The instalments of the damages of a month, their end and their notices."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.inputs import (
    DamageClaim,
    DamagedThing,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PersonalWithholding,
    PersonalWithholdingKind,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.personal_withholding.damage.services import (
    _measured,
    post_with_damages,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)
_ADVANCE = PersonalWithholdingKind.EMPLOYER_ADVANCE
_OTHER = DamageClaim(DamagedThing.OTHER, gross_fault=False)


def _one(
    key: str,
    cost: int,
    *,
    day: int = 1,
    starts: date | None = None,
    installment: Decimal | None = None,
    claim: DamageClaim | None = _OTHER,
) -> PersonalWithholding:
    told = date(2026, 6, day)
    return PersonalWithholding(
        key, _ADVANCE, told, starts or told, Decimal(cost), installment, damage=claim
    )


def _june(
    *stated: PersonalWithholding,
    ccnl_id: str = "logistica-trasporto-confetra",
    ended: date | None = None,
    level_code: str | None = None,
    subsector: str | None = None,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level_code or ("I" if ccnl_id.startswith("gomma-") else "3"),
                category=category,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, ended),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                personal_withholdings=stated,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        )
    )


def _taken(result: PeriodResult) -> dict[object, Decimal | None]:
    return {
        d.inputs["withholding_id"]: d.amount
        for d in result.decisions
        if "withholding_id" in d.inputs
    }


def test_measured_damage_uses_the_clause_charge() -> None:
    """The clause charges three quarters of a 2,000 EUR loss."""
    rules = load_ccnl("logistica-trasporto-confetra").work_rules
    assert rules is not None
    assert rules.damage_charge is not None

    measured, _ = _measured(rules.damage_charge, _one("a", 2000))

    assert measured is not None
    assert measured.total_due == Decimal(2000) * Decimal("0.75")


def test_measured_damage_is_due_in_full_at_the_end() -> None:
    """A measured damage takes its remaining balance from the last pay."""
    rules = load_ccnl("logistica-trasporto-confetra").work_rules
    assert rules is not None
    assert rules.damage_charge is not None

    measured, _ = _measured(rules.damage_charge, _one("a", 2000))

    assert measured is not None
    assert measured.whole_at_end is True


def test_the_oldest_takes_the_room_first() -> None:
    """383.37 a month: 300 of the older, 83.37 of the next, none of the last."""
    result = _june(_one("c", 300, day=3), _one("b", 300, day=2), _one("a", 300, day=1))

    assert _taken(result) == {"a": Decimal(300), "b": Decimal("83.37")}


def test_a_cap_without_a_damage_measure_keeps_the_caller_cost() -> None:
    """The rubber contract caps two 300 EUR losses together at 161.47."""
    result = _june(
        _one("a", 300),
        _one("b", 300),
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
    )
    assert _taken(result) == {"a": Decimal("161.47")}
    charged = next(d for d in result.decisions if d.inputs.get("withholding_id") == "a")
    assert charged.inputs["residual_before"] == Decimal(300)


def test_the_instalment_stated_is_kept_within_the_room() -> None:
    """100.00 stated leaves 283.37 to the next, stated at 500.00."""
    result = _june(
        _one("a", 900, installment=Decimal(100)),
        _one("b", 900, installment=Decimal(500)),
    )

    assert _taken(result) == {"a": Decimal(100), "b": Decimal("283.37")}


def test_a_damage_not_started_takes_no_room() -> None:
    """Starting in July, the older one leaves June to the other."""
    late = _one("a", 900, starts=date(2026, 7, 1))

    assert _taken(_june(late, _one("b", 900, day=2))) == {"b": Decimal("383.37")}


def test_an_advance_that_is_no_damage_keeps_its_instalment() -> None:
    """A loan of 400.00 a month beside a damage."""
    loan = _one("loan", 900, installment=Decimal(400), claim=None)

    assert _taken(_june(_one("a", 900), loan)) == {
        "loan": Decimal(400),
        "a": Decimal("383.37"),
    }


def test_the_end_takes_all_of_them() -> None:
    """No limit on the last pay."""
    result = _june(_one("a", 900), _one("b", 800), ended=date(2026, 6, 30))

    assert _taken(result) == {"a": Decimal(900), "b": Decimal(800)}


def test_the_facts_left_out_are_a_notice() -> None:
    """The charge without them, their names and no block."""
    result = _june(_one("a", 2000, claim=DamageClaim()))
    notice = next(i for i in result.issues if i.code == "damage_facts_unknown")

    assert notice.message == (
        "the damage a charges 1500.00 without DamageClaim.gross_fault, "
        "DamageClaim.thing: state them"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.CONDITION
    assert notice.capability == "personal_withholdings"
    assert notice.blocks is False
    known = {i.code for i in _june(_one("a", 2000)).issues}
    assert "damage_facts_unknown" not in known


def test_a_damage_not_charged_is_a_notice() -> None:
    """The first of the year to a van."""
    claim = DamageClaim(DamagedThing.LIGHT_VEHICLE, gross_fault=False, event_in_year=1)
    result = _june(_one("a", 2000, claim=claim))
    notice = next(i for i in result.issues if i.code == "damage_not_charged")

    assert notice.message == (
        "the CCNL does not charge the damage a: nothing is withheld"
    )
    assert notice.blocks is False
    assert _taken(result) == {}


def test_a_ccnl_without_the_clause_refuses_the_facts() -> None:
    """The caller states the sum charged there."""
    with pytest.raises(MissingRuleError, match="no sourced measure") as error:
        _june(_one("a", 2000), ccnl_id="commercio-confcommercio")
    assert error.value.feature == "personal_withholdings"
    assert error.value.as_of == date(2026, 6, 1)
    assert error.value.remediation == (
        "State the sum charged as total_due, without damage."
    )


def test_outside_instalment_subsectors_without_charge_is_missing_rule() -> None:
    """The wood cap does not supply a damage rule for the stone subsector."""
    with pytest.raises(MissingRuleError, match="no sourced measure"):
        _june(
            _one("a", 2000),
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code="5",
            subsector="lapidei",
            category=WorkerCategory.OPERAIO,
        )


def test_a_ccnl_without_work_rules_refuses_them_too() -> None:
    """No rules, no measure."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(personal_withholdings=(_one("a", 2000),)),
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(work_rules=None),
                tctx=SimpleNamespace(competence=date(2026, 6, 1)),
            ),
        ),
    )
    with pytest.raises(MissingRuleError):
        post_with_damages(ctx, ())


def test_the_facts_are_of_an_advance() -> None:
    """A garnishment has none, and the instalment is optional with them alone."""
    day = date(2026, 6, 1)
    with pytest.raises(InvalidInputError, match="only to an employer_advance"):
        PersonalWithholding(
            "a",
            PersonalWithholdingKind.ORDINARY,
            day,
            day,
            Decimal(900),
            damage=_OTHER,
        )
    with pytest.raises(InvalidInputError, match=r"PersonalWithholding\.installment"):
        _one("a", 900, claim=None)
    with pytest.raises(InvalidInputError, match=r"PersonalWithholding\.damage"):
        _one("a", 900, claim="van")  # type: ignore[arg-type]
