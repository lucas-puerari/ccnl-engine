"""Direct hand oracle for the home-worker pension substitute."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.errors import InvalidInputError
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


_ENROLLED = PensionFundEnrolment("PREVIMODA", Decimal("0.01"), True)
_STATED = HomeWorkFacts(Decimal(1000), ern_tariff_pay=Decimal(800))


@pytest.mark.parametrize(
    ("enrolment", "home_work", "field", "message"),
    [
        (
            PensionFundEnrolment("PREVIMODA", Decimal("0.01"), False),
            _STATED,
            "Employment.pension_fund.tfr_to_fund",
            "enrolled home-worker cohort must transfer its TFR substitute",
        ),
        (
            PensionFundEnrolment(
                "PREVIMODA", Decimal("0.01"), True, tfr_share=Decimal("0.5")
            ),
            _STATED,
            "Employment.pension_fund.tfr_share",
            (
                "home-worker cohort transfers its stated ERN-based amount, "
                "not a TFR fraction"
            ),
        ),
        (
            _ENROLLED,
            None,
            "PeriodFacts.home_work.ern_tariff_pay",
            "ERN-only tariff must be stated for this pension cohort",
        ),
        (
            _ENROLLED,
            HomeWorkFacts(Decimal(1000)),
            "PeriodFacts.home_work.ern_tariff_pay",
            "ERN-only tariff must be stated for this pension cohort",
        ),
    ],
    ids=["tfr-kept", "tfr-fraction", "no-facts", "no-tariff"],
)
def test_an_enrolment_the_substitute_cannot_serve_is_refused(
    enrolment: PensionFundEnrolment,
    home_work: HomeWorkFacts | None,
    field: str,
    message: str,
) -> None:
    """The cohort transfers 2% of the ERN tariff, whole and stated."""
    ctx = SimpleNamespace(
        request=SimpleNamespace(
            roles=frozenset({"home_worker_pre_1993_public_insurance"}),
            pension_fund=enrolment,
            home_work=home_work,
        ),
        contract=SimpleNamespace(
            ccnl=load_ccnl("tessile-smi"),
            tctx=SimpleNamespace(competence=date(2026, 1, 31)),
        ),
    )

    with pytest.raises(InvalidInputError) as raised:
        _home_pension_bases(cast("RunContext", ctx))

    assert (raised.value.field, raised.value.feature) == (
        field,
        "pension_fund_contribution",
    )
    assert message in str(raised.value)
