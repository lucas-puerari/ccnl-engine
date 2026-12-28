"""The complete hourly percentage amounts and their clause decisions."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.compensation.hourly.services import (
    PercentageAmount,
    percentage_decisions,
    percentage_rules,
    run_percentages,
    upcoming_percentages,
)
from ccnl_engine.employment.inputs import FixedTerm, Permanent
from ccnl_engine.errors import MissingRuleError
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.withholding.schedule.models import WithholdingSlot

_DAY = date(2026, 1, 1)
_BASE = Decimal("1579.49")


def _context(
    *,
    hours: str = "173",
    roles: frozenset[str] = frozenset(),
    ccnl: CCNL | None = None,
    day: date = _DAY,
    contract_type: object = Permanent(),
) -> RunContext:
    """Use the Art. 24(3) base for an ANCE hourly worker in January 2026.

    Returns:
        A run context with stated hours and the requested roles.
    """
    ccnl = ccnl or load_ccnl("edilizia-ance")
    chain = MonthlyPayChain(_BASE, Decimal(0), ())
    paid = Decimal(hours)
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=ccnl, tctx=SimpleNamespace(competence=day)),
            chain=chain,
            full_time_chain=chain,
            request=SimpleNamespace(
                events=(), contract_type=contract_type, roles=roles
            ),
            proration=SimpleNamespace(
                hourly=SimpleNamespace(
                    hours=paid,
                    holiday_hours=Decimal(0),
                    levels=(),
                    level_hours=Decimal(0),
                )
            ),
        ),
    )


def test_ance_entire_percentage_amounts_and_decisions() -> None:
    """Art. 5 B and Art. 18 pay on the Art. 24(3) base.

    1579.49 x 4.95% = 78.18; 1579.49 x 18.5% = 292.21,
    with 14.2% = 224.29 withheld.
    Art. 21 B is reserved for the railway role. The contract identity
    and named elements belong to each decision, not just its gross.
    """
    ctx = _context()
    spec = ctx.contract.ccnl.parameters.hourly_pay
    assert spec is not None
    riposi, cassa, _rail = spec.percentages
    assert run_percentages(ctx) == (
        PercentageAmount(riposi, _BASE, Decimal("0.0495"), Decimal("78.18")),
        PercentageAmount(
            cassa,
            _BASE,
            Decimal("0.185"),
            Decimal("292.21"),
            Decimal("0.142"),
            Decimal("224.29"),
        ),
    )
    expected_allowances = "CONTINGENZA,CAPOSQUADRA,CAPOSQUADRA_ARMAMENTO_PIU_GRUPPI"
    decisions = percentage_decisions(ctx)
    assert len(decisions) == 2
    for decision, code, reason, rate, amount, extra in (
        (decisions[0], "RIPOSI_ANNUI", "hourly_percentage_paid", "0.0495", "78.18", {}),
        (
            decisions[1],
            "CASSA_EDILE",
            "cassa_edile_accrued",
            "0.185",
            "292.21",
            {"net_rate": Decimal("0.142"), "accrual": Decimal("224.29")},
        ),
    ):
        assert decision.capability == "base_salary"
        assert decision.status.value == "final"
        assert decision.reason_code == reason
        assert decision.rule == f"ccnl/edilizia-ance:hourly_pay.percentages[{code}]"
        assert decision.rule_version == "2026.2"
        assert decision.amount == Decimal(amount)
        assert decision.inputs == {
            "settlement": "cash" if code == "RIPOSI_ANNUI" else "cassa_edile",
            "base": _BASE,
            "rate": Decimal(rate),
            "base_allowances": expected_allowances,
            **extra,
        }
        assert (
            decision.source
            == (riposi if code == "RIPOSI_ANNUI" else cassa).provenance.location
        )
    assert percentage_rules(ctx) == (
        ("ccnl/edilizia-ance:hourly_pay.percentages[RIPOSI_ANNUI]", riposi.provenance),
        ("ccnl/edilizia-ance:hourly_pay.percentages[CASSA_EDILE]", cassa.provenance),
    )


def test_railway_percentage_is_only_due_for_railway_work() -> None:
    """Art. 21 B: 15% of the Art. 24(3) base, 1579.49 x 15% = 236.92.

    An ordinary worker earns only Art. 5 B and Art. 18; the railway role
    earns the additional amount for actual work, not for other workers.
    """
    ctx = _context(roles=frozenset({"armamento_ferroviario"}))
    (rail,) = [
        a for a in run_percentages(ctx) if a.percentage.code == "CANTIERE_FERROVIARIO"
    ]
    assert rail == PercentageAmount(
        rail.percentage, _BASE, Decimal("0.15"), Decimal("236.92")
    )
    assert len(percentage_decisions(ctx)) == 3


def test_upcoming_regular_months_count_only_due_percentages() -> None:
    """Art. 5 B, Art. 18 and Art. 21 B contribute to the projection.

    Monthly shares are 78.18, 292.21 and, for railway workers alone, 236.92.
    Two regular payments project 740.78 or 1214.62; none project zero.
    """
    ctx = _context()
    regular = cast(
        "WithholdingSlot",
        SimpleNamespace(run=SimpleNamespace(run_kind=RunKind.REGULAR)),
    )
    other = cast(
        "WithholdingSlot",
        SimpleNamespace(run=SimpleNamespace(run_kind=RunKind.THIRTEENTH)),
    )
    for roles, expected in (
        (frozenset(), "740.78"),
        (frozenset({"armamento_ferroviario"}), "1214.62"),
    ):
        assert upcoming_percentages(
            ctx.contract.ccnl,
            ctx.chain,
            _DAY,
            (regular, other, regular),
            Permanent(),
            roles,
        ) == Decimal(expected)
    assert (
        upcoming_percentages(
            ctx.contract.ccnl, ctx.chain, _DAY, (other,), Permanent(), frozenset()
        )
        == 0
    )


def test_railway_gate_does_not_skip_the_ordinary_percentages() -> None:
    """Art. 21 B is role-only; Art. 5 B and Art. 18 still pay 370.39.

    Clause ordering cannot make a railway-only 15% suppress the ordinary
    4.95% and 18.5% for a worker without the railway assignment.
    """
    ccnl = load_ccnl("edilizia-ance")
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    riposi, cassa, rail = spec.percentages
    reordered = spec.model_copy(update={"percentages": (rail, riposi, cassa)})
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(update={"hourly_pay": reordered})
        }
    )
    assert tuple(a.amount for a in run_percentages(_context(ccnl=ccnl))) == (
        Decimal("78.18"),
        Decimal("292.21"),
    )


def test_art_54_bis_projects_only_the_qualified_fixed_term_share() -> None:
    """Operai agricoli Art. 50 and Art. 54-bis, from 1 January 2027.

    On 1000 of contractual pay the 30.44% terzo elemento is 304.40;
    three qualifying years add 0.4%, or 4.00, in each regular slot.
    A permanent worker or two-year fixed term receives only 304.40.
    """
    ccnl = load_ccnl("operai-agricoli-florovivaisti")
    fixed = ccnl.parameters.fixed_term_pay
    assert fixed is not None
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"hourly_pay": fixed.hourly_pay}
            )
        }
    )
    chain = MonthlyPayChain(Decimal(1000), Decimal(0), ())
    slot = cast(
        "WithholdingSlot",
        SimpleNamespace(run=SimpleNamespace(run_kind=RunKind.REGULAR)),
    )
    for contract, expected in (
        (Permanent(), "304.40"),
        (FixedTerm(qualifying_years=2), "304.40"),
        (FixedTerm(qualifying_years=3), "308.40"),
    ):
        assert upcoming_percentages(
            ccnl, chain, date(2027, 1, 1), (slot,), contract, frozenset()
        ) == Decimal(expected)


def test_missing_net_rate_identifies_the_clause_and_the_date() -> None:
    """Art. 18 and Allegato D require the 14.2% net accrual on 1 January 2026.

    A missing net schedule cannot turn 292.21 gross into cash without
    identifying the salary rule and the applicable agreement.
    """
    ccnl = load_ccnl("edilizia-ance")
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    riposi, cassa, rail = spec.percentages
    late = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2027, 1, 1), valid_until=None, value=Decimal("0.142")
            ),
        )
    )
    cassa = cassa.model_copy(update={"net_rate": late})
    spec = spec.model_copy(update={"percentages": (riposi, cassa, rail)})
    ccnl = ccnl.model_copy(
        update={"parameters": ccnl.parameters.model_copy(update={"hourly_pay": spec})}
    )
    with pytest.raises(MissingRuleError) as raised:
        run_percentages(_context(ccnl=ccnl))
    assert raised.value.as_of == _DAY
    assert raised.value.feature == "base_salary"
    assert raised.value.ruleset == "edilizia-ance"
