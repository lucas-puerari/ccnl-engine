"""The quota nazionale di adesione contrattuale of the building operai.

CCNL edilizia industria, coordinated text of 2025, art. 36 lett. c (PDF p. 37):
"Con l'iscrizione alla Cassa Edile i lavoratori e le imprese sono vincolati al
versamento delle quote di adesione contrattuale": "0,18% degli elementi della
retribuzione di cui al punto 3) dell'art. 24, maggiorati del 18,5% e del 4,95%",
from the firm "ed in egual misura a carico degli operai", "trattenuto dal datore
di lavoro sulla retribuzione di ogni singolo periodo di paga".

0.18% x 1.2345 = 0.22221% of the hours paid, March 2026, 176 hours, level 3:
minimo 1,452.56 and ex contingenza 519.16 over 173, Napoli ITS 1.439 an hour.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")


def _shares(worker: str, hours: int, province: str | None) -> dict[str, Decimal]:
    result = building_payslip(worker, hours=hours, province=province)
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("quota_nazionale_")
    }


@pytest.mark.parametrize(
    ("worker", "province", "expected"),
    [
        # 1,971.72 / 173 x 176 = 2,005.9117; x 0.22221% = 4.4573
        ("3 operaio", None, "4.46"),
        # plus 1.439 x 176 = 253.264: 2,259.1757 x 0.22221% = 5.0201
        ("3 operaio", "IT-NA", "5.02"),
        # the 10% of the caposquadra is not of point 3: as without the role
        ("3 operaio caposquadra", None, "4.46"),
    ],
)
def test_the_firm_and_the_worker_pay_the_same_quota(
    worker: str, province: str | None, expected: str
) -> None:
    """No EDR in the base; the provincial ITS joins it."""
    shares = _shares(f"edilizia-ance {worker}", 176, province)
    assert shares == {"er": Decimal(expected), "emp": Decimal(expected)}


def test_the_quota_does_not_lower_the_contributions() -> None:
    """9.49% of 2,487: the gross of 2,486.80 without a cent of the quota off."""
    result = building_payslip("edilizia-ance 3 operaio", hours=176)
    paid = {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}
    assert paid["inps_employee"] == Decimal("236.02")


def test_the_default_payment_is_said() -> None:
    """The registration with the Cassa Edile is not stated: a notice names the fund."""
    result = building_payslip("edilizia-ance 3 operaio", hours=176)
    notice = next(n for n in result.notices if n.code == "contractual_funds_by_default")
    assert "quota_nazionale" in notice.message


def test_a_month_without_pay_withholds_nothing() -> None:
    """The base of the quota is the pay of the hours, without a floor."""
    assert _shares("edilizia-ance 3 operaio", 0, None) == {}
