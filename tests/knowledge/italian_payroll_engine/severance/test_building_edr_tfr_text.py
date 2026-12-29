"""Edilizia, three CCNLs: the EDR and the base of the TFR.

Cooperative, art. 36: "La retribuzione annua da prendere in considerazione agli
effetti del TFR è costituita esclusivamente dai seguenti elementi": neither the
list of the operai nor the one of the impiegati names the EDR.  The 13th month
and the premio annuo are on the list and enter it whole.  PMI, arts. 33 and 72: the
same two lists.  Artigianato: art. 70 names the EDR for the impiegati, art. 38
does not for the operai.

The quota is the pay over 13.5 less 0.50% of the pay: the EDR of 10.33 is worth
0.77 of it, the 0.05 of contribution staying.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census(
    "edilizia-artigianato-cna",
    "edilizia-cooperative-ancpl",
    "edilizia-pmi-confapi-aniem",
)

_CLERK = "edilizia-cooperative-ancpl 4 impiegato"


def _quota(
    worker: str, *, run: PayrollRun | None = None, hours: int | None = None
) -> Decimal | None:
    month = 3 if run is None else run.month
    (decision,) = (
        d
        for d in building_payslip(worker, month, run=run, hours=hours).decisions
        if d.capability == "tfr"
    )
    return decision.amount


@pytest.mark.parametrize(
    ("worker", "hours", "quota"),
    [
        pytest.param("edilizia-cooperative-ancpl 1 impiegato", None, "113.84", id="1"),
        pytest.param(_CLERK, None, "143.31", id="4"),
        pytest.param("edilizia-cooperative-ancpl 8 impiegato", None, "233.58", id="8"),
        pytest.param("edilizia-cooperative-ancpl 4 operaio", 168, "171.81", id="op"),
    ],
)
def test_the_month_has_no_edr(worker: str, hours: int | None, quota: str) -> None:
    """(2,085.77 - 10.33) / 13.5 - 10.43 = 143.31 at level 4."""
    assert _quota(worker, hours=hours) == Decimal(quota)


@pytest.mark.parametrize(
    "run",
    [
        pytest.param(PayrollRun.thirteenth(2026, 12), id="tredicesima"),
        pytest.param(PayrollRun.fourteenth(2026, 6), id="premio-annuo"),
    ],
)
def test_the_extra_months_enter_it_whole(run: PayrollRun) -> None:
    """2,085.77 / 13.5 - 10.43 = 144.07."""
    assert _quota(_CLERK, run=run) == Decimal("144.07")


@pytest.mark.parametrize(
    ("worker", "hours", "gross", "quota"),
    [
        pytest.param(
            "edilizia-pmi-confapi-aniem 4 impiegato", None, "2055.65", "141.23", id="p"
        ),
        pytest.param(
            "edilizia-pmi-confapi-aniem 3 operaio", 168, "2329.00", "160.14", id="po"
        ),
        pytest.param(
            "edilizia-artigianato-cna 4 impiegato", None, "2064.33", "142.59", id="c"
        ),
        pytest.param(
            "edilizia-artigianato-cna 3 operaio", 168, "2341.22", "160.95", id="co"
        ),
    ],
)
def test_pmi_and_artigianato(
    worker: str, hours: int | None, gross: str, quota: str
) -> None:
    """Out for both categories of the PMI and the operai of the artigianato.

    (2,055.65 - 10.33) / 13.5 - 10.28 = 141.23; 2,064.33 / 13.5 - 10.32 =
    142.59; an operaio leaves out the 10.03 of 168 hours.
    """
    result = building_payslip(worker, 3, hours=hours)
    assert result.period_gross == Decimal(gross)
    assert _quota(worker, hours=hours) == Decimal(quota)
