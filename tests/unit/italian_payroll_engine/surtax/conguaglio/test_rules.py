"""The conguaglio settles the surtax of the year less what it already withheld."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.balance.cash.account.models import TaxYtd
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.surtax.conguaglio.rules import (
    conguaglio_surtax,
    installment_decision,
)
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
    SurtaxPart,
)
from italian_payroll_engine.surtax.stage.rules import SurtaxOutcome
from italian_payroll_engine.tax_credit.recovery.models import PostedInstallment

_FRACTION = Decimal("0.30")


def _decision(capability: str, code: str, amount: Decimal) -> CalculationDecision:
    return CalculationDecision(
        capability=capability,
        status=CalculationStatus.FINAL,
        reason_code="table_applied",
        rule="surtax/2026",
        rule_version="2026",
        inputs={"code": code},
        amount=amount,
    )


def _annual(regional: str, municipal: str) -> SurtaxOutcome:
    r, m = Decimal(regional), Decimal(municipal)
    return SurtaxOutcome(
        regional=r,
        municipal=m,
        decisions=(
            _decision("addizionale_regionale", "IT-88", r),
            _decision("addizionale_comunale", "I452", m),
        ),
    )


def test_ordinary_conguaglio_defers_the_saldi_and_the_acconto() -> None:
    """300 regional, 200 municipal less 60 acconto: 300, 140 and 60 deferred."""
    tax = TaxYtd(surtax=Decimal(60), municipal_advance=Decimal(60))

    out = conguaglio_surtax(
        _annual("300", "200"), 2026, tax, final=False, fraction=_FRACTION
    )

    assert [(o.component, o.plan.original_amount) for o in out.obligations] == [
        (SurtaxComponent.REGIONAL_BALANCE, Decimal(300)),
        (SurtaxComponent.MUNICIPAL_BALANCE, Decimal(140)),
        (SurtaxComponent.MUNICIPAL_ADVANCE, Decimal(60)),
    ]
    assert (out.parts, out.refund) == ((), Decimal(0))
    assert [obligation.jurisdiction for obligation in out.obligations] == [
        "IT-88",
        "I452",
        "I452",
    ]
    assert [decision.rule_version for decision in out.decisions] == ["2026"] * 3
    assert [dict(decision.inputs) for decision in out.decisions] == [
        {
            "component": "regional_balance",
            "reference_year": "2026",
            "jurisdiction": "IT-88",
            "installments_total": Decimal(11),
        },
        {
            "component": "municipal_balance",
            "reference_year": "2026",
            "jurisdiction": "I452",
            "advance_withheld": Decimal(60),
            "installments_total": Decimal(11),
        },
        {
            "component": "municipal_advance",
            "reference_year": "2027",
            "jurisdiction": "I452",
            "installments_total": Decimal(9),
        },
    ]


def test_zero_components_are_neither_withheld_nor_deferred() -> None:
    """No regional and no municipal surtax: nothing to settle."""
    out = conguaglio_surtax(
        _annual("0", "0"), 2026, TaxYtd(), final=True, fraction=_FRACTION
    )

    assert (out.parts, out.obligations, out.decisions) == ((), (), ())


def test_second_conguaglio_refunds_what_it_withheld_above_the_due() -> None:
    """Regional 300 and saldo 150 already withheld, now 280 and 120 due.

    The regional refund is 20.  The municipal surtax falls to 120 against
    60 of acconto and 150 of saldo withheld: 90 is refunded, taken from the
    saldo first, so no acconto is given back.
    """
    tax = TaxYtd(
        surtax=Decimal(510),
        municipal_advance=Decimal(60),
        regional_settled=Decimal(300),
        municipal_settled=Decimal(150),
    )

    out = conguaglio_surtax(
        _annual("280", "120"), 2026, tax, final=True, fraction=_FRACTION
    )

    assert out.refund == Decimal(110)
    assert (out.regional_settled, out.municipal_settled) == (Decimal(-20), Decimal(-90))
    assert out.advance_refunded == Decimal(0)
    assert [(d.reason_code, d.amount) for d in out.decisions] == [
        ("surtax_refunded", Decimal(-20)),
        ("surtax_refunded", Decimal(-90)),
    ]
    assert "advance_withheld" not in out.decisions[0].inputs
    assert out.decisions[1].inputs["advance_withheld"] == Decimal(60)


def test_refund_above_the_saldo_comes_from_the_acconto() -> None:
    """Municipal due 20, acconto 60 and saldo 10 withheld: 50 refunded.

    10 comes from the saldo, 40 from the acconto.
    """
    tax = TaxYtd(
        surtax=Decimal(70),
        municipal_advance=Decimal(60),
        municipal_settled=Decimal(10),
    )

    out = conguaglio_surtax(
        _annual("0", "20"), 2026, tax, final=True, fraction=_FRACTION
    )

    assert (out.refund, out.municipal_settled, out.advance_refunded) == (
        Decimal(50),
        Decimal(-10),
        Decimal(40),
    )


def test_final_conguaglio_withholds_the_balances_now() -> None:
    """Withhold 300 regional and 200 - 60 = 140 municipal for 2026 only."""
    out = conguaglio_surtax(
        _annual("300", "200"),
        2026,
        TaxYtd(surtax=Decimal(60), municipal_advance=Decimal(60)),
        final=True,
        fraction=_FRACTION,
    )

    assert out.parts == (
        SurtaxPart(SurtaxComponent.REGIONAL_BALANCE, 2026, Decimal(300)),
        SurtaxPart(SurtaxComponent.MUNICIPAL_BALANCE, 2026, Decimal(140)),
    )
    assert out.obligations == ()
    assert [(d.reason_code, d.amount) for d in out.decisions] == [
        ("withheld_at_termination", Decimal(300)),
        ("withheld_at_termination", Decimal(140)),
    ]
    assert "advance_withheld" not in out.decisions[0].inputs
    assert out.decisions[1].inputs["advance_withheld"] == Decimal(60)


def test_installment_decision_carries_the_advance_year_and_residual() -> None:
    """From 90 over nine installments, the second takes 10 of the remaining 80."""
    obligation = SurtaxObligation.open(
        SurtaxComponent.MUNICIPAL_ADVANCE, 2026, "I452", Decimal(90)
    )
    plan = replace(obligation.plan, installments_posted=1)
    posted = PostedInstallment(Decimal(10), "installment_posted", None)

    decision = installment_decision(replace(obligation, plan=plan), posted)

    assert decision.rule_version == "2026"
    assert decision.amount == Decimal(10)
    assert dict(decision.inputs) == {
        "component": "municipal_advance",
        "reference_year": "2027",
        "jurisdiction": "I452",
        "installment_number": Decimal(2),
        "installments_total": Decimal(9),
        "residual_before": Decimal(80),
    }


def test_the_acconto_keeps_the_rate_of_the_year() -> None:
    """D.Lgs. 360/1998 art. 1 c. 4, as amended by D.Lgs. 175/2014 art. 8.

    The acconto of N+1 is 30% of the municipal surtax of N at the rate and
    threshold in force in N: a delibera of N+1, even one published by 20
    December, no longer changes it. Saldo 200.00, acconto 60.00.
    """
    out = conguaglio_surtax(
        _annual("300", "200"), 2026, TaxYtd(), final=False, fraction=_FRACTION
    )

    by_component = {o.component: o.plan.original_amount for o in out.obligations}
    assert by_component[SurtaxComponent.MUNICIPAL_BALANCE] == Decimal("200.00")
    assert by_component[SurtaxComponent.MUNICIPAL_ADVANCE] == Decimal("60.00")


def test_without_a_municipal_amount_only_the_regional_balance_settles() -> None:
    """An unknown municipal table defers no saldo and no acconto."""
    annual = _annual("300", "0")
    regional = replace(annual, decisions=annual.decisions[:1])

    out = conguaglio_surtax(regional, 2026, TaxYtd(), final=False, fraction=_FRACTION)

    assert [(o.component, o.plan.original_amount) for o in out.obligations] == [
        (SurtaxComponent.REGIONAL_BALANCE, Decimal(300))
    ]


def test_without_a_regional_amount_only_the_municipal_surtax_settles() -> None:
    """Unknown regional table: saldo 200 - 60 = 140 and acconto 30% of 200."""
    annual = _annual("0", "200")
    unknown = replace(annual.decisions[0], amount=None)
    annual = replace(annual, decisions=(unknown, annual.decisions[1]))
    tax = TaxYtd(surtax=Decimal(60), municipal_advance=Decimal(60))

    out = conguaglio_surtax(annual, 2026, tax, final=False, fraction=_FRACTION)

    assert [(o.component, o.plan.original_amount) for o in out.obligations] == [
        (SurtaxComponent.MUNICIPAL_BALANCE, Decimal(140)),
        (SurtaxComponent.MUNICIPAL_ADVANCE, Decimal(60)),
    ]
