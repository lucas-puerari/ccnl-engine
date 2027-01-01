"""Assurance of a CCNL ruleset from its identity and verification."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.agreement.facade import CCNLVerification
from italian_payroll_engine.catalog.models import ccnl_axes, ccnl_ruleset_assurance
from italian_payroll_engine.provenance.ruleset.assurance.models import RulesetKind
from italian_payroll_engine.provenance.ruleset.models import RulesetReadiness
from tests.unit.italian_payroll_engine.builders import make_minimal_ccnl
from tests.unit.italian_payroll_engine.provenance.ruleset.builders import (
    ruleset_identity,
)


def test_readiness_and_review_date_come_from_the_verification() -> None:
    """The tier and review date are those a reviewer recorded."""
    identity = ruleset_identity("ccnl/minimal")
    verification = CCNLVerification(
        readiness=RulesetReadiness.AI_VERIFIED,
        review_due=date(2027, 1, 31),
        generated_cases=1,
    )
    ccnl = make_minimal_ccnl().model_copy(
        update={"ruleset": identity, "verification": verification}
    )

    assurance = ccnl_ruleset_assurance(ccnl)

    assert assurance is not None
    assert assurance.identity == identity
    assert assurance.kind is RulesetKind.CCNL
    assert assurance.readiness is RulesetReadiness.AI_VERIFIED
    assert assurance.review_due == date(2027, 1, 31)
    assert assurance.axes is not None
    assert assurance.axes.program_compared
    assert not assurance.axes.externally_compared
    assert assurance.is_verified


def test_a_ccnl_without_identity_has_no_assurance() -> None:
    """Nothing identifies the file, so nothing can be reported."""
    assert ccnl_ruleset_assurance(make_minimal_ccnl()) is None


def test_a_generated_payslip_is_not_reported_as_a_real_one() -> None:
    """A case on another program's output sets its own axis alone."""
    generated = make_minimal_ccnl().model_copy(
        update={"verification": CCNLVerification(generated_cases=1)}
    )
    paid = make_minimal_ccnl().model_copy(
        update={"verification": CCNLVerification(verified_cases=1)}
    )

    assert ccnl_axes(generated).program_compared
    assert not ccnl_axes(generated).externally_compared
    assert ccnl_axes(paid).externally_compared
    assert not ccnl_axes(paid).program_compared
