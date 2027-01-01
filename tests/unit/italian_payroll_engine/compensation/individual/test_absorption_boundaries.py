"""Boundary cases for individual absorption against a CCNL allowance."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.rules import (
    with_individual_elements,
)
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.inputs import IndividualElement


def test_twelve_month_allowance_has_no_extra_month_replacement() -> None:
    """Turismo art. 145: a 50 EUR allowance paid 12 times loses 20 in December.

    Its 30 EUR remainder and the 20 EUR twelve-month element are ordinary
    monthly pay only; neither generates an extra-month replacement line.
    """
    ccnl = load_ccnl("commercio-confcommercio")
    allowance = Allowance(
        code="supplement",
        description="12-month supplement",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date.min, valid_until=None, value=Decimal(50)
                ),
            )
        ),
        months_per_year=12,
        absorbed_by_individual_excess=True,
    )
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                lv.model_copy(
                    update={"fixed_allowances": (*lv.fixed_allowances, allowance)}
                )
                for lv in ccnl.levels
            )
        }
    )
    level = with_individual_elements(
        ccnl,
        "4",
        (IndividualElement("merit", Decimal(20), extra_months=False),),
        date(2026, 12, 1),
    ).level_by_code("4")
    assert level.fixed_allowances[-2:] == (
        allowance.model_copy(
            update={
                "monthly": TimeSeries(
                    periods=(
                        ValidityPeriod(
                            valid_from=date.min, valid_until=None, value=Decimal(30)
                        ),
                    )
                )
            }
        ),
        Allowance(
            code="merit",
            description="individual element merit",
            monthly=TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=date.min, valid_until=None, value=Decimal(20)
                    ),
                )
            ),
            months_per_year=12,
            apprenticeship_pct_relevant=False,
            individual=True,
        ),
    )


def test_allowance_not_yet_in_force_cannot_be_absorbed() -> None:
    """Art. 145: a 50 EUR supplement effective in January is not December pay.

    The worker's 20 EUR element is still paid in December; the future
    tranche remains 50 EUR, with no replacement for a nonexistent allowance.
    """
    ccnl = load_ccnl("commercio-confcommercio")
    allowance = Allowance(
        code="supplement",
        description="future supplement",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2027, 1, 1), valid_until=None, value=Decimal(50)
                ),
            )
        ),
        absorbed_by_individual_excess=True,
    )
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                lv.model_copy(
                    update={"fixed_allowances": (*lv.fixed_allowances, allowance)}
                )
                for lv in ccnl.levels
            )
        }
    )
    level = with_individual_elements(
        ccnl, "4", (IndividualElement("merit", Decimal(20)),), date(2026, 12, 1)
    ).level_by_code("4")
    assert level.fixed_allowances[-2:] == (
        allowance,
        Allowance(
            code="merit",
            description="individual element merit",
            monthly=TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=date.min, valid_until=None, value=Decimal(20)
                    ),
                )
            ),
            apprenticeship_pct_relevant=False,
            individual=True,
        ),
    )
