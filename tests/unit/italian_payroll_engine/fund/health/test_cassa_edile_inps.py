"""The sums paid to the Cassa Edile in the INPS base (L. 153/1969 art. 12 c. 6).

Level 2 operaio, Milano, March 2026, 160 hours.  The table funds read the
minimo 1,209.60, the ex contingenza 478.40 and the indennità territoriale
216.00 of the hours: 1,904.00.  Employer: Cassa Edile 1.875% 35.70, MIPI
0.10% 1.90, istruzione professionale 1% 19.04, giovani imprenditori 0.15%
2.86, qualificazione 0.20% 3.81, prepensionamenti 0.20% 3.81; worker: Cassa
Edile 0.375% 7.14.  Sum 74.26, of which 15% (11.139) enters the INPS base
and the worker's 7.14 leaves it: 3.999, 4.00 to the cent.

The INPS base without it: the earnings 2,702.89 (minimo, contingenza, EDR
9.60, ITS, EVR 46.40, mensa 200.00, trasporto 96.40, riposi 94.25 and the
Cassa Edile 18.5% 352.24) less the exempt mensa 5.29 x 20 = 105.80 is
2,597.09, 2,597 to the euro; with it 2,601.09, 2,601.  Worker IVS 9.19%:
238.66 and 239.03.  Sanedil (11.48) is not a Cassa sum and adds nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.fund.health.models import (
    ContractualFund,
    cassa_edile_share,
    check_share,
)
from italian_payroll_engine.period.services import bundled_repository

_CCNL = "edilizia-ance"
_MARCH = date(2026, 3, 1)


def _series(*values: str | None) -> TimeSeries:
    return TimeSeries(
        periods=tuple(
            ValidityPeriod(
                valid_from=date(2020 + i, 1, 1),
                valid_until=None if i == len(values) - 1 else date(2021 + i, 1, 1),
                value=None if value is None else Decimal(value),
                gap_kind=None if value is not None else SalaryGapKind.NOT_APPLICABLE,
            )
            for i, value in enumerate(values)
        )
    )


def test_the_bundled_share_is_fifteen_percent() -> None:
    """The statute's 15% from 1998; zero without a Cassa Edile."""
    parameters = bundled_repository().load_ccnl(_CCNL).parameters

    assert cassa_edile_share(parameters.cassa_edile_inps_base_share, _MARCH) == (
        Decimal("0.15")
    )
    assert cassa_edile_share(None, _MARCH) == Decimal(0)
    assert cassa_edile_share(_series("0.5"), _MARCH) == Decimal("0.5")


@pytest.mark.parametrize("value", ["0", "1", "0.15"])
def test_a_share_within_the_bounds_is_kept(value: str) -> None:
    """0 and 1 are shares; a gap period is no value."""
    check_share(_series(value))
    check_share(_series(None, value))
    check_share(None)


@pytest.mark.parametrize("value", ["-0.01", "1.01"])
def test_a_share_outside_the_bounds_is_rejected(value: str) -> None:
    """Below 0 or above 1 is no share, in any period."""
    with pytest.raises(ValueError, match=f"within 0 and 1, not {value}"):
        check_share(_series(value))
    with pytest.raises(ValueError, match="within 0 and 1"):
        check_share(_series("0.15", value))
    parameters = bundled_repository().load_ccnl(_CCNL).parameters
    with pytest.raises(ValidationError, match="within 0 and 1"):
        type(parameters).model_validate(
            parameters.model_dump() | {"cassa_edile_inps_base_share": _series(value)}
        )


def test_the_fund_share_bounds() -> None:
    """A fund takes a share from 0 to 1, none by default."""
    sanedil = bundled_repository().load_ccnl(_CCNL).parameters.health_funds[0]
    data = sanedil.model_dump()

    assert sanedil.inps_base_share == 0
    for value in ("0", "1"):
        fund = ContractualFund.model_validate(data | {"inps_base_share": value})
        assert fund.inps_base_share == Decimal(value)
    for value in ("-0.01", "1.01"):
        with pytest.raises(ValidationError):
            ContractualFund.model_validate(data | {"inps_base_share": value})
