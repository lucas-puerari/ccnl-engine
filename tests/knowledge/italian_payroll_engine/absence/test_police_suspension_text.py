"""Suspended police officer: assegno alimentare, thirteenth and dismissal.

D.P.R. 3/1957 art. 82, which its art. 92 and D.P.R. 737/1981 art. 31 apply to who is
suspended for a criminal case: "un assegno alimentare in misura non superiore alla
metà dello stipendio, oltre gli assegni per carichi di famiglia". L. 34/1984 art. 3:
the pensionable allowance counts "agli effetti dell'assegno alimentare".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")

_CCNL = "forze-polizia-ordinamento-civile"


@pytest.mark.parametrize(
    ("hired", "family", "paid"),
    [
        pytest.param(2022, 0, "1209.53", id="agente"),
        pytest.param(2022, 40, "1249.53", id="with-family-allowance"),
        pytest.param(2005, 0, "1209.53", id="without-the-functional-one"),
    ],
)
def test_half_of_the_stipend_and_of_the_pensionable_allowance(
    hired: int, family: int, paid: str
) -> None:
    """March 2026, whole month: (1,801.53 + 617.52) / 2 = 1,209.53.

    DECLARED READING: the whole half, as D.P.R. 737/1981 art. 6 fixes for the
    disciplinary suspension of the police: "importo pari alla metà dello stipendio
    e degli altri eventuali emolumenti valutabili a tal fine". No text names the
    functional allowance. The family allowance of 40.00 is added whole.
    """
    suspension = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(160),
        end_date=date(2026, 3, 31),
        reason="criminal_case_suspension",
        ria_monthly=Decimal(0),
    )
    bonus = BonusEvent(date(2026, 3, 10), Decimal(family), kind="family_allowance")
    result = commercio_run(
        *((suspension, bonus) if family else (suspension,)),
        ccnl_id=_CCNL,
        level_code="AGENTE",
        employment_period=EmploymentPeriod(date(hired, 1, 1)),
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal(paid)


def test_a_month_at_half_pay_costs_half_a_rateo() -> None:
    """D.Lgs.C.P.S. 263/1946 art. 7: the rateo is cut "nella stessa proporzione".

    The thirteenth of an agente is 1,801.53 + 617.52 = 2,419.05: half of a
    twelfth is 100.79.
    """
    whole, cut = (
        gross_before_public_tfr(
            commercio_run(
                month=12,
                run=PayrollRun.thirteenth(2026, 12),
                ccnl_id=_CCNL,
                level_code="AGENTE",
                employment_period=EmploymentPeriod(date(2022, 1, 1)),
                facts=PeriodFacts(thirteenth_reduced_ratei=Decimal(lost)),
            )
        )
        for lost in ("0", "0.5")
    )
    assert whole == Decimal("2419.05")
    assert whole - cut == Decimal("100.79")


@pytest.mark.parametrize(
    ("disciplinary", "paid"), [(True, "0"), (False, "604.76")], ids=["yes", "no"]
)
def test_dismissal_for_discipline_takes_the_ratei(
    *, disciplinary: bool, paid: str
) -> None:
    """Art. 7 c. 3: no thirteenth to who is "cessato [...] per motivi disciplinari".

    Exit on 31 March 2026 of an agente: 2,419.05 x 3 / 12 = 604.76, or nothing.
    """
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="AGENTE",
        employment_period=EmploymentPeriod(
            date(2026, 1, 1),
            date(2026, 3, 31),
            ended_by=TerminationCause.DISMISSAL,
            disciplinary_dismissal=disciplinary,
        ),
    )
    ratei = [i.amount for i in result.pay_items if i.kind == "extra_month_earning"]
    assert sum(ratei, Decimal(0)) == Decimal(paid)
