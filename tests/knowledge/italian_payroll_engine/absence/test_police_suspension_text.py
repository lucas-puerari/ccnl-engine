"""Suspended police officer: assegno alimentare, thirteenth and dismissal.

D.P.R. 3/1957 art. 82, which its art. 92 and D.P.R. 737/1981 art. 31 apply to who is
suspended for a criminal case: "un assegno alimentare in misura non superiore alla
metà dello stipendio, oltre gli assegni per carichi di famiglia". L. 34/1984 art. 3:
the pensionable allowance counts "agli effetti dell'assegno alimentare".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from italian_payroll_engine.extra_month.reduced_pay.services import reduced_shares
from italian_payroll_engine.extra_month.services import run_accrual
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")

_CCNL = "forze-polizia-ordinamento-civile"
_SUSPENSION = AbsenceEvent(
    date(2026, 3, 1),
    Decimal(160),
    end_date=date(2026, 3, 31),
    reason="criminal_case_suspension",
    ria_monthly=Decimal(0),
)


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
    e degli altri eventuali emolumenti valutabili a tal fine". The functional
    allowance stays out: D.P.R. 226/2026 art. 2 c. 4, "Nello stipendio di cui al
    comma 1 non confluiscono [...] l'assegno funzionale". The family allowance of
    40.00 is added whole.
    """
    bonus = BonusEvent(date(2026, 3, 10), Decimal(family), kind="family_allowance")
    result = commercio_run(
        *((_SUSPENSION, bonus) if family else (_SUSPENSION,)),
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


def test_the_suspended_month_cuts_the_rateo_by_itself() -> None:
    """March 2026 at half pay: 2,419.05 x 11.5 / 12 = 2,318.26."""
    paid_on = date(2026, 12, 15)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 12),
        payment_date=paid_on,
        ccnl_id=_CCNL,
        level_code="AGENTE",
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(date(2022, 1, 1)),
        events=(replace(_SUSPENSION, suspends_accrual=False),),
    )
    accrual = run_accrual(request, load_ccnl(_CCNL), paid_on)
    assert accrual is not None
    assert round(accrual.fraction * Decimal("2419.05"), 2) == Decimal("2318.26")


@pytest.mark.parametrize(("before", "share"), [(300, None), (400, "0.5")])
def test_an_illness_at_half_pay_cuts_its_days(before: int, share: str | None) -> None:
    """Twelve months whole, then half pay: the rateo of the day is cut as the pay."""
    day = date(2026, 3, 10)
    illness = SicknessEpisode("illness", day - timedelta(days=before), day)
    paid = reduced_shares(load_ccnl(_CCNL), (illness,)).get(day)
    assert paid == (None if share is None else Decimal(share))


def test_parental_leave_cuts_no_rateo() -> None:
    """D.P.R. 57/2022 art. 26 c. 1, p. 44.

    Parental leave counts "nell'anzianità di servizio, compresi gli effetti
    relativi alla maturazione del congedo ordinario e alla tredicesima mensilità".
    """
    leave = ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 31),
        date(2025, 9, 1),
        ParentalLeaveTaken(0, 0, 0),
        protection_ended_on=date(2025, 12, 1),
        topped_up_days_before=90,
    )
    assert reduced_shares(load_ccnl(_CCNL), (leave,)) == {}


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
