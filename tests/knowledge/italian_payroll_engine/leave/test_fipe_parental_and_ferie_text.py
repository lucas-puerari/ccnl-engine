"""FIPE ANGEM renewal b133dcca1351, pp. 15 and 17.

Art. 184, p. 17: "i periodi di congedo di maternità e di paternità
... devono essere computati ai fini della integrale maturazione e
corresponsione della quattordicesima mensilità" (scan, OCR corrected).
Art. 135, p. 15: "un rateo mensile per ogni trenta giorni di calendario,
nonché per la eventuale frazione residua pari o superiore a quindici
giorni" (scan, OCR corrected). Thus 30 days earn one rateo and a
remaining 15 earn another.
"""

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_C = load_ccnl("pubblici-esercizi-fipe-angem")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_parental_leave_accrues_fourteenth_from_december_2027() -> None:
    """Parental leave counts towards the fourteenth from December 2027."""
    accrual = _C.parameters.parental_leave_accrual
    if accrual is None:
        pytest.fail("missing parental accrual")
    assert accrual.accrues_from == date(2027, 12, 1)
    assert [k.value for k in accrual.kinds] == ["fourteenth"]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_ferie_credits_cumulate_calendar_day_fractions() -> None:
    """Ferie count each 30 calendar days and residual fractions of at least 15."""
    work = _C.work_rules
    if (
        work is None
        or work.leave_rules is None
        or work.leave_rules.ferie_accrual is None
    ):
        pytest.fail("missing ferie accrual")
    credit = work.leave_rules.ferie_accrual.month_credit
    if credit is None:
        pytest.fail("missing month credit")
    assert credit.value == "cumulated"
