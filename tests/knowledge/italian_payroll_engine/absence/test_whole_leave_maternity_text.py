"""The maternity top-up of the CCNLs that owe it for the whole compulsory leave.

"Per il periodo di astensione obbligatoria" and the like set no length.  The
leave here runs from 10 January to 20 June 2026: the birth, expected on 10
March, comes ten days late (D.Lgs. 151/2001 art. 16 c. 1 b).  In June the
twenty days are topped up to the pay deducted for them, less the INPS
indemnity: 1,530.99 - 1,277.72 = 253.27 for Federmeccanica.  A top-up on the
net pay (Legno, Igiene ambientale) sets the indemnity against the pay over 1
less the worker's INPS rate: 1,396.14 / (1 - 9.49%) = 1,542.53, so 1,672.89 -
1,542.53 = 130.36.  A top-up of 150 days would end on 8 June.

The INPS day holds the ratei of the extra months (D.Lgs. 151/2001 art. 23 c. 2):
the Cooperative sociali pay half a month in June (CCNL 2023-2025 art. 79 bis),
so 1,637.57 x 13.5 / 12 / 30 x 80% x 20 = 982.54.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_LEAVE = MaternityLeaveEvent(date(2026, 1, 10), date(2026, 6, 20))


@pytest.mark.parametrize(
    ("ccnl_id", "level", "deducted", "inps", "top_up"),
    [
        ("metalmeccanico-federmeccanica", "C3", "1530.99", "1277.72", "253.27"),
        ("metalmeccanico-confapi", "4", "1458.63", "1217.33", "241.30"),
        ("cooperative-sociali", "C3", "1133.70", "982.54", "151.16"),
        ("elettrico-elettricita-futura", "BS", "1806.72", "1623.82", "182.90"),
        ("energia-petrolio-confindustria", "3-2", "2158.52", "1940.01", "218.51"),
        ("igiene-ambientale-utilitalia", "D1", "1292.92", "1162.02", "10.24"),
        ("laterizi-industria-f021", "C", "1392.97", "1162.54", "230.43"),
        ("legno-arredamento-federlegno", "AC2", "1672.89", "1396.14", "130.36"),
        ("poste-italiane-k700", "C", "1319.82", "1186.22", "133.60"),
        ("telecomunicazioni-asstel", "C3", "1604.38", "1338.97", "265.41"),
    ],
    ids=[
        "metalmeccanico-federmeccanica",
        "metalmeccanico-confapi",
        "cooperative-sociali",
        "elettrico-elettricita-futura",
        "energia-petrolio-confindustria",
        "igiene-ambientale-utilitalia",
        "laterizi-industria-f021",
        "legno-arredamento-federlegno",
        "poste-italiane-k700",
        "telecomunicazioni-asstel",
    ],
)
def test_a_late_birth_is_topped_up_to_its_end(
    ccnl_id: str, level: str, deducted: str, inps: str, top_up: str
) -> None:
    """The twenty days of June, whole."""
    assert _june(ccnl_id, level) == {
        "abs": Decimal(deducted),
        "inps": Decimal(inps),
        "intg": Decimal(top_up),
    }


@pytest.mark.census("edilizia-ance")
def test_the_building_worker_paid_by_the_hour() -> None:
    """No deduction for an operaio: 1,453.80 of hours lost less 1,117.81 of INPS.

    The 18.5% of Art. 18 on the hours of the leave goes to the Cassa Edile: the
    top-up is on the direct pay alone, so nothing is paid twice.
    """
    assert _june("edilizia-ance", "4") == {
        "inps": Decimal("1117.81"),
        "intg": Decimal("335.99"),
        "maternity0": Decimal("249.79"),
        "accrual": Decimal("208.27"),
    }


def _june(ccnl_id: str, level: str) -> dict[str, Decimal]:
    result = run(
        "regular", 6, ccnl=ccnl_id, events=(_LEAVE,), employment={"level_code": level}
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id
    }
