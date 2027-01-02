"""Joint AIOP-ARIS CCNL of 8 October 2020, Arts. 62-64, pp. 92-95.

Art. 62: 'euro 129,11 per tredici mensilità'. Art. 63: 'da ripartire in 12
mesi'. Art. 64: 'annue, ripartite per 12 mesi'. Annex 6 (p. 134) gives the
professional amount for the director of the full-service rehabilitation centre.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodResult
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

_CCNL = "sanita-privata-aiop-aris"
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def _run(level: str, role: str, hired: date, *, extra: bool = False) -> PeriodResult:
    """Calculate one month for the declared qualifying worker profile.

    Returns:
        The March regular result or the December thirteenth result.
    """
    return commercio_run(
        ccnl_id=_CCNL,
        level_code=level,
        roles=frozenset({role}),
        employment_period=EmploymentPeriod(hired),
        month=12 if extra else 3,
        run=PayrollRun.thirteenth(2026, 12) if extra else None,
    )


@pytest.mark.parametrize(
    ("level", "role", "hired", "base", "annual", "monthly"),
    [
        pytest.param(
            "D2",
            "specific_qualified_office",
            2025,
            "2084.77",
            "87.79",
            "7.32",
            id="specific-office",
        ),
        pytest.param(
            "C3",
            "specific_c_care",
            2025,
            "1984.10",
            "516.45",
            "43.04",
            id="specific-c-care",
        ),
        pytest.param(
            "D1",
            "specific_legacy_midwife",
            2000,
            "2022.94",
            "1239.50",
            "103.29",
            id="legacy-midwife",
        ),
        pytest.param(
            "D",
            "specific_d_care",
            2025,
            "1953.87",
            "428.66",
            "35.72",
            id="specific-d-care",
        ),
        pytest.param(
            "DS1",
            "specific_ds_care_lead",
            2000,
            "2180.26",
            "428.66",
            "35.72",
            id="specific-ds-lead",
        ),
        pytest.param(
            "E1",
            "scientific_coadjutor",
            2025,
            "2936.33",
            "5438.29",
            "453.19",
            id="coadjutor",
        ),
        pytest.param(
            "E1",
            "classified_hospital_coadjutor",
            2025,
            "2936.33",
            "7194.24",
            "599.52",
            id="hospital-coadjutor",
        ),
        pytest.param(
            "E2",
            "qualifying_senior_office",
            2025,
            "3554.39",
            "5877.28",
            "489.77",
            id="senior-office",
        ),
        pytest.param(
            "E2",
            "midsize_administrative_director",
            2025,
            "3554.39",
            "4141.98",
            "345.17",
            id="midsize-director",
        ),
        pytest.param(
            "E2",
            "large_or_classified_administrative_director",
            2025,
            "3554.39",
            "6765.58",
            "563.80",
            id="large-director",
        ),
        pytest.param(
            "E2",
            "scientific_director",
            2025,
            "3554.39",
            "7571.26",
            "630.94",
            id="scientific-director",
        ),
        pytest.param(
            "E",
            "scientific_assistant",
            2022,
            "2410.22",
            "4018.03",
            "334.84",
            id="scientific-assistant",
        ),
        pytest.param(
            "E",
            "scientific_assistant",
            2021,
            "2410.22",
            "4901.17",
            "408.43",
            id="scientific-assistant-five-years",
        ),
        pytest.param(
            "E",
            "qualifying_administrative_lead",
            2022,
            "2410.22",
            "2003.85",
            "166.99",
            id="admin-lead",
        ),
        pytest.param(
            "E1",
            "qualifying_administrative_lead",
            2021,
            "2936.33",
            "2871.50",
            "239.29",
            id="admin-lead-five-years",
        ),
        pytest.param(
            "E1",
            "full_service_rehab_director",
            2025,
            "2936.33",
            "5438.29",
            "453.19",
            id="rehab-director",
        ),
    ],
)
def test_annual_allowance_paid_in_twelve_months(
    level: str, role: str, hired: int, base: str, annual: str, monthly: str
) -> None:
    """A qualifying worker gets one twelfth in March, none in the thirteenth."""
    started = date(hired, 3, 1)
    expected = Decimal(monthly)
    assert (Decimal(annual) / 12).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    ) == expected
    march = _run(level, role, started)
    assert march.period_gross == Decimal(base) + expected
    (tfr,) = (d for d in march.decisions if d.capability == "tfr")
    assert tfr.inputs["base"] == Decimal(base) + expected  # Art. 73 p. 99.
    assert _run(level, role, started, extra=True).period_gross == Decimal(base)


def test_fixed_coordination_in_march_and_thirteenth() -> None:
    """D earns 1,953.87 + 129.11 = 2,082.98; only protected pay is in TFR."""
    started = date(2000, 3, 1)
    plain = _run("D", "unrelated_profile", started)
    ordinary = _run("D", "healthcare_coordinator", started)
    protected = _run("D", "protected_healthcare_coordinator", started)
    assert plain.period_gross == Decimal("1953.87")
    assert ordinary.period_gross == protected.period_gross == Decimal("2082.98")
    assert _run(
        "D", "healthcare_coordinator", started, extra=True
    ).period_gross == Decimal("2082.98")
    assert amounts(ordinary, "allowance_HEALTHCARE_COORDINATION") == [Decimal("129.11")]
    # The IVS deduction is on the whole-euro INPS base: 2,083 x 0.50% = 10.42.
    assert tfr_quota(plain) == Decimal("134.96")  # 1,953.87 / 13.5 - 9.77.
    assert tfr_quota(ordinary) == Decimal("134.31")  # 1,953.87 / 13.5 - 10.42.
    assert tfr_quota(protected) == Decimal("143.87")  # 2,082.98 / 13.5 - 10.42.


def test_variable_coordination_is_the_approved_amount_not_the_ceiling() -> None:
    """Art. 62 p. 92: D 1,953.87 + fixed 129.11 + awarded 100 = 2,182.98.

    This is cash remuneration in INPS and ordinary tax, but the revocable
    variable amount is not TFR pay or part of the thirteenth.
    """
    roles = frozenset({"healthcare_coordinator"})
    awarded = (IndividualElement("coordination_variable", Decimal(100)),)
    plain = commercio_run(ccnl_id=_CCNL, level_code="D", roles=roles)
    paid = commercio_run(
        ccnl_id=_CCNL, level_code="D", roles=roles, individual_elements=awarded
    )
    extra = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        roles=roles,
        individual_elements=awarded,
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
    )
    assert plain.period_gross == extra.period_gross == Decimal("2082.98")
    assert paid.period_gross == Decimal("2182.98")
    (tfr,) = (d for d in paid.decisions if d.capability == "tfr")
    (inps,) = (d for d in paid.decisions if d.capability == "inps_employee")
    (tax,) = (d for d in paid.decisions if d.capability == "irpef")
    (plain_tax,) = (d for d in plain.decisions if d.capability == "irpef")
    assert tfr.inputs["base"] == Decimal("1953.87")
    assert inps.inputs["base"] == Decimal(2183)
    assert tax.amount is not None
    assert plain_tax.amount is not None
    assert tax.amount > plain_tax.amount


def test_variable_coordination_ceiling_cannot_be_exceeded() -> None:
    """Art. 62 p. 92: a local award of 129.12 is above the national maximum."""
    with pytest.raises(InvalidInputError, match=r"monthly ceiling of 129\.11"):
        commercio_run(
            ccnl_id=_CCNL,
            level_code="D",
            roles=frozenset({"healthcare_coordinator"}),
            individual_elements=(
                IndividualElement("coordination_variable", Decimal("129.12")),
            ),
        )
