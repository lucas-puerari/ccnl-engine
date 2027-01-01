"""Complete FPLS contribution postings under the daily and annual ceilings."""

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.contribution.rules import resolve_contributions
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.sector.models import YearRules
from tests.unit.italian_payroll_engine.builders import make_year_rules

_D = Decimal


def _fpls_rules() -> YearRules:
    """Use circ. 6/2026 FPLS bands with explicit whole-rate example rates.

    Returns:
        The FPLS year rules with simple whole-rate example rates.
    """
    rules = make_year_rules(
        inps={
            "employee_rate": "0.0919",
            "employee_ivs_rate": "0.0919",
            "employer_rate": "0.2898",
            "employer_ivs_rate": "0.2381",
            "ceiling": "122295.00",
        }
    )
    published = load_year_rules(2026, TaxSector.SPETTACOLO, 10)
    assert rules.inps is not None
    assert published.inps is not None
    return rules.model_copy(
        update={
            "sector": TaxSector.SPETTACOLO,
            "inps": rules.inps.model_copy(update={"fpls": published.inps.fpls}),
        }
    )


def test_fpls_daily_band_posts_both_solidarity_shares() -> None:
    """INPS circ. 6/2026 par. 10: 24,000 / 26 exceeds 892 per day.

    IVS base = 892 * 26 = 23,192; excess = 808. The worker pays
    23,192 * 9.19% = 2,131.34 plus 808 * 3% = 24.24. The whole
    contribution is 23,192 * 38.17% + 808 * 5.17% = 8,894.16;
    employer share before solidarity = 8,894.16 - 2,131.34 = 6,762.82.
    Its IVS part is 23,192 * 23.81% = 5,522.02 and its remaining part
    is 1,240.80. Employer solidarity is 808 * 2.5% = 20.20.
    """
    result = resolve_contributions(
        _D(24000),
        _fpls_rules(),
        Permanent(),
        None,
        ytd_inps_base=_D(0),
        ivs_ceiling_applies=False,
    )
    assert result == ContributionBreakdown(
        employee=_D("2155.58"),
        employer=_D("6783.02"),
        components=(
            ContributionComponent(
                "ivs_employee", _D(23192), _D("0.0919"), _D("2131.34")
            ),
            ContributionComponent(
                "ivs_employer", _D(23192), _D("0.2381"), _D("5522.02")
            ),
            ContributionComponent(
                "non_ivs_employer", _D(24000), _D("0.0517"), _D("1240.80")
            ),
            ContributionComponent(
                "fpls_solidarity_employee", _D(808), _D("0.03"), _D("24.24")
            ),
            ContributionComponent(
                "fpls_solidarity_employer", _D(808), _D("0.025"), _D("20.20")
            ),
        ),
    )


def test_fpls_annual_ceiling_takes_precedence_over_the_daily_band() -> None:
    """Art. 2 c. 18 L. 335/1995 and INPS circ. 6/2026 par. 10.

    YTD 120,000 leaves 2,295 under the 122,295 annual ceiling, less
    than the daily band's 23,192. Excess = 24,000 - 2,295 = 21,705.
    Worker IVS = 2,295 * 9.19% = 210.91; solidarity = 21,705 * 3%
    = 651.15. Employer IVS = 2,295 * 23.81% = 546.44; minor rates
    = 24,000 * 5.17% = 1,240.80; solidarity = 21,705 * 2.5% = 542.63.
    The whole-rate rounding gives employer 1,787.24 before solidarity.
    """
    result = resolve_contributions(
        _D(24000),
        _fpls_rules(),
        Permanent(),
        None,
        ytd_inps_base=_D(120000),
        ivs_ceiling_applies=True,
    )
    assert result == ContributionBreakdown(
        employee=_D("862.06"),
        employer=_D("2329.87"),
        components=(
            ContributionComponent("ivs_employee", _D(2295), _D("0.0919"), _D("210.91")),
            ContributionComponent("ivs_employer", _D(2295), _D("0.2381"), _D("546.44")),
            ContributionComponent(
                "non_ivs_employer", _D(24000), _D("0.0517"), _D("1240.80")
            ),
            ContributionComponent(
                "fpls_solidarity_employee", _D(21705), _D("0.03"), _D("651.15")
            ),
            ContributionComponent(
                "fpls_solidarity_employer", _D(21705), _D("0.025"), _D("542.63")
            ),
        ),
    )


def test_no_inps_rates_rejects_a_standard_contribution() -> None:
    """Domestic flat-hour work has no standard INPS rates or euro contribution."""
    rules = make_year_rules().model_copy(update={"inps": None})
    with pytest.raises(TypeError, match="requires standard INPS rates"):
        resolve_contributions(
            _D(100),
            rules,
            Permanent(),
            None,
            ytd_inps_base=_D(0),
            ivs_ceiling_applies=False,
        )
