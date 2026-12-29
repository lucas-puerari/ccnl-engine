"""Federalberghi signed texts, PDFs 47f71f5f3f9e and a84052fc9e30.

Art. 129, p. 124: "Tutto il personale ha diritto ad un periodo di ferie
nella misura di ventisei giorni" (scan, OCR corrected).
Art. 111, p. 114: "viene concordata una riduzione dell'orario annuale
per Alberghi ... pari a 104 ore" (scan, OCR corrected); another applicable
schedule specifies 108 hours including former holidays.
Renewal art. 180(4), p. 55: "I congedi parentali possono essere frazionati,
anche a ore ... in misura pari alla metà dell'orario medio giornaliero"
(scan, OCR corrected).
Renewal art. 161, p. 46: parental leave counts for the fourteenth month
from December 2027 (scan, OCR corrected).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
from italian_payroll_engine.catalog.loaders import load_ccnl

_C = load_ccnl("turismo-federalberghi")


def _work() -> CCNLWorkRules:
    work = _C.work_rules
    if work is None:
        pytest.fail("missing work rules")
    return work


@pytest.mark.census("turismo-federalberghi")
def test_annual_leave_is_26_days() -> None:
    """Ordinary annual leave is 26 days."""
    leave = _work().leave_rules
    if leave is None:
        pytest.fail("missing leave rules")
    assert leave.default_annual_days == Decimal(26)


@pytest.mark.census("turismo-federalberghi")
def test_parental_leave_counts_for_fourteenth_from_december_2027() -> None:
    """Parental leave accrues the fourteenth month from December 2027."""
    accrual = _C.parameters.parental_leave_accrual
    if accrual is None:
        pytest.fail("missing parental accrual")
    assert accrual.accrues_from == date(2027, 12, 1)
    assert {k.value for k in accrual.kinds} == {"fourteenth"}


@pytest.mark.census("turismo-federalberghi")
def test_rol_includes_former_holidays_and_104_or_108_hours() -> None:
    """Annual ROL covers 104 or 108 hours, including former holidays."""
    leave = _work().leave_rules
    if leave is None:
        pytest.fail("missing leave rules")
    rol = next(p for p in leave.permits if p.bucket == "rol")
    assert [h.hours for h in rol.annual_hours] == [Decimal(104), Decimal(108)]
    assert rol.includes_ex_festivita


@pytest.mark.census("turismo-federalberghi")
def test_parental_leave_can_be_taken_hourly() -> None:
    """Parental leave can be taken hourly from the 2024 renewal."""
    hourly = _work().parental_hourly
    if hourly is None:
        pytest.fail("missing hourly parental leave")
    assert hourly.effective_from == date(2024, 7, 1)
