"""Direct hand oracle for the home-worker pension substitute."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.step.input.services import _home_pension_bases

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_ern_substitute_is_two_percent_of_the_ern_tariff_only() -> None:
    """An ERN tariff of 800 transfers 16, not 20 from the gross tariff."""
    ccnl = load_ccnl("tessile-smi")
    enrolment = PensionFundEnrolment("PREVIMODA", Decimal("0.01"), True)
    request = SimpleNamespace(
        roles=frozenset({"home_worker_pre_1993_public_insurance"}),
        pension_fund=enrolment,
        home_work=HomeWorkFacts(Decimal(1000), ern_tariff_pay=Decimal(800)),
    )
    ctx = SimpleNamespace(
        request=request,
        contract=SimpleNamespace(
            ccnl=ccnl, tctx=SimpleNamespace(competence=date(2026, 1, 31))
        ),
    )
    assert _home_pension_bases(cast("RunContext", ctx)) == (
        Decimal(800),
        Decimal(16),
        Decimal("0.0174"),
    )


def test_a_clause_without_a_substitute_share_keeps_only_the_ern_base() -> None:
    """The tariff and employer rate survive when no TFR percentage is set."""
    ccnl = load_ccnl("tessile-smi")
    rules = ccnl.parameters.home_work
    assert rules is not None
    without_share = rules.model_copy(update={"pre_1993_pension_tfr_share": None})
    modified = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"home_work": without_share}
            )
        }
    )
    ctx = SimpleNamespace(
        request=SimpleNamespace(
            roles=frozenset({"home_worker_pre_1993_public_insurance"}),
            pension_fund=PensionFundEnrolment("PREVIMODA", Decimal("0.01"), True),
            home_work=HomeWorkFacts(Decimal(1000), ern_tariff_pay=Decimal(800)),
        ),
        contract=SimpleNamespace(
            ccnl=modified, tctx=SimpleNamespace(competence=date(2026, 1, 31))
        ),
    )
    assert _home_pension_bases(cast("RunContext", ctx)) == (
        Decimal(800),
        None,
        Decimal("0.0174"),
    )
