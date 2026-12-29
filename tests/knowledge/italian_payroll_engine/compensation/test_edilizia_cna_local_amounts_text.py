"""Building crafts: the amounts of the local agreements, stated by the employer.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.
Art. 42 (pp. 72-75) leaves the EVR, the ITS in force, the mensa, the transport, the
availability, the tools, the moves and the driving to the local agreements: 86.50 a
month here, 0.50 an hour of 173.

- Arts. 15 and 50 (pp. 36-37 and 85): at most 6% of the minimi; "non avrà incidenza
  sui singoli istituti [...] ivi compreso il trattamento di fine rapporto": neither
  the 4.95% nor the 18.5% of an operaio, nor an extra month of an impiegato; the TFR
  loses only the 0.50% of L. 297/1982 on it;
- art. 42 (pp. 74-75): half of it with one negative indicator of the firm, nothing
  with two; a new firm pays it whole;
- arts. 48 n. 10, 55 and 63 (pp. 85, 87 and 91-92): the mensa of an impiegato is in
  the tredicesima;
- art. 25 point 3 (p. 53): the ITS enters both percentages, 4.28 and 16.00; an
  allowance for meals or transport does not, but art. 38 (p. 63) has it in the TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import SecondLevelAgreement, SecondLevelElement
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_THIRD = "edilizia-artigianato-cna 3 operaio"
_FIFTH = "edilizia-artigianato-cna 5 impiegato"
_LOCAL = ("reperibilita", "attrezzi", "spostamenti", "guida_pulmini")


def _local(
    code: str, amount: str = "86.50", *, tfr: bool = False, extra: bool = False
) -> SecondLevelElement:
    return SecondLevelElement(
        code=code,
        monthly=Decimal(amount),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=date(2025, 1, 1),
        extra_months=extra,
        tfr_relevant=tfr,
    )


def _more(worker: str, *elements: SecondLevelElement) -> tuple[Decimal, Decimal]:
    """Return what the elements add to the pay of March and to the TFR.

    Returns:
        The two differences with the month without them.
    """
    hours = 173 if worker == _THIRD else None
    plain = building_payslip(worker, hours=hours)
    paid = building_payslip(worker, hours=hours, elements=elements)
    return (
        paid.period_gross - plain.period_gross,
        tfr_quota(paid) - tfr_quota(plain),
    )


@pytest.mark.parametrize(
    ("worker", "amount", "tfr"),
    [
        (_THIRD, "86.50", "-0.43"),
        (_THIRD, "43.25", "-0.21"),
        (_FIFTH, "86.50", "-0.43"),
        (_FIFTH, "43.25", "-0.22"),
    ],
    ids=["operaio", "operaio_half", "impiegato", "impiegato_half"],
)
def test_the_evr_has_no_incidence(worker: str, amount: str, tfr: str) -> None:
    """The amount alone, half of it with one negative indicator of the firm."""
    assert _more(worker, _local("evr", amount)) == (Decimal(amount), Decimal(tfr))


def test_the_evr_is_not_in_the_extra_months() -> None:
    """The tredicesima of an impiegato stays 2,179.28 with it."""
    run = PayrollRun.thirteenth(2026, 12)

    def paid(*elements: SecondLevelElement) -> PeriodResult:
        return building_payslip(_FIFTH, 12, run=run, elements=elements)

    assert paid(_local("evr")).period_gross == paid().period_gross


def test_the_meals_of_an_impiegato_are_in_the_tredicesima() -> None:
    """Art. 48 n. 10 is one of the elements 1 to 12 of Art. 63: 86.50 more."""
    run = PayrollRun.thirteenth(2026, 12)
    meals = _local("mensa", tfr=True, extra=True)
    plain = building_payslip(_FIFTH, 12, run=run)
    paid = building_payslip(_FIFTH, 12, run=run, elements=(meals,))
    assert paid.period_gross - plain.period_gross == Decimal("86.50")


@pytest.mark.parametrize("code", _LOCAL)
def test_an_allowance_of_the_place_is_paid_alone(code: str) -> None:
    """The amount of the local agreement on the hours of the month."""
    assert _more(_THIRD, _local(code))[0] == Decimal("86.50")


def test_the_meals_and_the_transport_are_in_the_tfr() -> None:
    """2 x 86.50: out of the percentages, 173.00 / 13.5 less 0.87 in the TFR."""
    paid, tfr = _more(_THIRD, _local("mensa", tfr=True), _local("trasporto", tfr=True))
    assert (paid, tfr) == (Decimal("173.00"), Decimal("11.96"))


def test_the_its_enters_both_percentages() -> None:
    """86.50 + 4.95% + 18.5% of it."""
    assert _more(_THIRD, _local("its", tfr=True))[0] == Decimal("106.78")
