"""Complete renewal minimum decisions under L. 199/2025 art. 1 c. 7."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.renewal_minimum.models import RenewalAgreement
from italian_payroll_engine.compensation.renewal_minimum.rules import (
    INCREMENT_TAXED,
    INCREMENT_UNQUANTIFIED,
    RenewalMinimum,
    RenewalMinimumAssessment,
    assess_renewal_minimum,
    pre_renewal_minimum,
    renewal_table_from,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.regime.requirement.rules import RegimeFacts
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules

_REGIME = load_variable_pay_rules(2026).rinnovo
_RULESET = _REGIME.ruleset
_TABLE_DATE = date(2024, 1, 1)
_BASE: dict[str, Decimal | str] = {
    "paid_in": "minimum",
    "tax_year": "2026",
    "minimum": Decimal(2100),
    "table_from": "2024-01-01",
    "prior_income": Decimal(32000),
    "sector": "private",
    "waived": "false",
}


def _decision(
    reason: str,
    status: CalculationStatus,
    inputs: dict[str, Decimal | str],
    amount: Decimal,
    *,
    taxed: bool = False,
) -> CalculationDecision:
    """Describe the public decision.

    Returns:
        The complete expected decision with provenance and the tax amount.
    """
    assert _RULESET is not None
    return CalculationDecision(
        capability="rinnovo_substitute_tax",
        status=status,
        reason_code=reason,
        rule=_RULESET.id,
        rule_version=_RULESET.version,
        inputs=inputs,
        source=(_REGIME.increment_source or _REGIME.source)
        if taxed
        else _REGIME.source,
        amount=amount,
    )


def test_taxed_increment_records_every_input_and_five_percent_tax() -> None:
    """Art. 1 c. 7: EUR 80 of renewal pay at 5% owes EUR 4, not 5% of EUR 2,100."""
    paid = RenewalMinimum(
        minimum=Decimal(2100),
        table_from=_TABLE_DATE,
        increment=Decimal(80),
        pre_renewal=Decimal(2000),
        allowances=Decimal(15),
    )
    actual = assess_renewal_minimum(
        _REGIME,
        RegimeFacts(prior_income=Decimal(32000), sector=EmploymentSector.PRIVATE),
        2026,
        paid,
    )
    assert actual == RenewalMinimumAssessment(
        decision=_decision(
            INCREMENT_TAXED,
            CalculationStatus.FINAL,
            {
                **_BASE,
                "increment": Decimal(80),
                "pre_renewal_minimum": Decimal(2000),
                "allowance_increment": Decimal(15),
                "eligibility": "eligible",
                "eligible_amount": Decimal(80),
            },
            Decimal("4.00"),
            taxed=True,
        ),
        issues=(),
        taxed_increment=Decimal(80),
    )


@pytest.mark.parametrize(
    ("increment", "pre_renewal", "extra"),
    [
        (None, Decimal(2000), {}),
        (
            Decimal(80),
            None,
            {"eligibility": "eligible", "eligible_amount": Decimal(80)},
        ),
    ],
)
def test_incomplete_measurement_does_not_invent_a_baseline(
    increment: Decimal | None,
    pre_renewal: Decimal | None,
    extra: dict[str, Decimal | str],
) -> None:
    """Circ. 2/E par. 1: cite the baseline only when both figures are known."""
    paid = RenewalMinimum(
        minimum=Decimal(2100),
        table_from=_TABLE_DATE,
        increment=increment,
        pre_renewal=pre_renewal,
    )
    facts = RegimeFacts(prior_income=Decimal(32000), sector=EmploymentSector.PRIVATE)
    actual = assess_renewal_minimum(_REGIME, facts, 2026, paid)
    if increment is not None:
        assert actual == RenewalMinimumAssessment(
            decision=_decision(
                INCREMENT_TAXED,
                CalculationStatus.FINAL,
                {**_BASE, **extra},
                Decimal("4.00"),
                taxed=True,
            ),
            issues=(),
            taxed_increment=Decimal(80),
        )
    else:
        assert actual == RenewalMinimumAssessment(
            decision=_decision(
                INCREMENT_UNQUANTIFIED, CalculationStatus.PROVISIONAL, _BASE, Decimal(0)
            ),
            issues=(
                CalculationIssue(
                    code="rinnovo_minimum_increment_unquantified",
                    capability="rinnovo_substitute_tax",
                    message=(
                        "the minimo may carry increments of a renewal signed within "
                        "the window of the rinnovo regime and the worker meets its "
                        "requirements: the part of the minimo taxed at the substitute "
                        "rate is not quantified, so ordinary taxation was used "
                        "on all of it"
                    ),
                    status=CalculationStatus.PROVISIONAL,
                    source=_REGIME.source,
                    cause=IssueCause.RULE,
                ),
            ),
            taxed_increment=None,
        )


def test_missing_income_reports_the_complete_provisional_issue() -> None:
    """Art. 1 c. 7: without 2025 income the EUR 33,000 limit cannot be tested."""
    paid = RenewalMinimum(minimum=Decimal(2100), table_from=_TABLE_DATE)
    actual = assess_renewal_minimum(
        _REGIME,
        RegimeFacts(sector=EmploymentSector.PRIVATE),
        2026,
        paid,
    )
    assert actual == RenewalMinimumAssessment(
        decision=_decision(
            "prior_income_unknown",
            CalculationStatus.PROVISIONAL,
            {**_BASE, "prior_income": "unknown"},
            Decimal(0),
        ),
        issues=(
            CalculationIssue(
                code="rinnovo_eligibility_unknown",
                capability="rinnovo_substitute_tax",
                message=(
                    "rinnovo substitute tax on the renewal increments of the minimo "
                    "undetermined (prior_income_unknown): ordinary taxation used "
                    "until the missing fact is provided"
                ),
                status=CalculationStatus.PROVISIONAL,
                source=_REGIME.source,
                fact="employment_income",
            ),
        ),
        taxed_increment=None,
    )


def test_renunciation_excludes_the_worker_with_a_complete_decision() -> None:
    """Art. 1 c. 7: renouncing the EUR 80 increment means zero substitute tax."""
    actual = assess_renewal_minimum(
        _REGIME,
        RegimeFacts(
            prior_income=Decimal(32000),
            sector=EmploymentSector.PRIVATE,
            waived_regimes=frozenset({"rinnovo"}),
        ),
        2026,
        RenewalMinimum(
            minimum=Decimal(2100),
            table_from=_TABLE_DATE,
            increment=Decimal(80),
            pre_renewal=Decimal(2000),
        ),
    )
    assert actual == RenewalMinimumAssessment(
        decision=_decision(
            "waived_by_worker",
            CalculationStatus.FINAL,
            {
                **_BASE,
                "waived": "true",
                "increment": Decimal(80),
                "pre_renewal_minimum": Decimal(2000),
            },
            Decimal(0),
        ),
        issues=(),
        taxed_increment=None,
    )


def test_first_day_of_signing_window_is_a_table_date() -> None:
    """Art. 1 c. 7 includes 1 January 2024, not just later signing dates."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2023, 12, 1),
                valid_until=_TABLE_DATE,
                value=Decimal(2000),
            ),
            ValidityPeriod(
                valid_from=_TABLE_DATE, valid_until=None, value=Decimal(2100)
            ),
        )
    )
    assert renewal_table_from(series, _REGIME, date(2026, 1, 1)) == _TABLE_DATE


def test_pre_renewal_table_is_the_day_immediately_before_first_tranche() -> None:
    """Circ. 2/E par. 1: a 1 July 2024 tranche uses EUR 2,000 from 30 June."""
    first = date(2024, 7, 1)
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2024, 6, 29),
                valid_until=date(2024, 6, 30),
                value=Decimal(1900),
            ),
            ValidityPeriod(
                valid_from=date(2024, 6, 30), valid_until=first, value=Decimal(2000)
            ),
            ValidityPeriod(valid_from=first, valid_until=None, value=Decimal(2100)),
        )
    )
    source = SourceLocation(
        source_document=SourceDocument(
            document_id="renewal", title="Renewal", kind=SourceKind.ASSOCIAZIONE
        ),
        quote="minimo dal 1 luglio",
    )
    renewal = RenewalAgreement(
        signed_on=date(2024, 6, 15), tables_from=first, source=source
    )
    assert pre_renewal_minimum(
        series, (renewal,), _REGIME, date(2026, 1, 1), "D1"
    ) == Decimal(2000)
