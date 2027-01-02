"""The day the pay of an extra month is read on."""

from __future__ import annotations

from datetime import date
from typing import Literal

import pytest

from italian_payroll_engine import (
    PayrollRun,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.payment_day.models import ExtraMonthPay
from italian_payroll_engine.compensation.payment_day.rules import (
    pay_until,
    with_pay_day,
)
from italian_payroll_engine.employment.context.models import TemporalContext
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_GUARDS = "vigilanza-privata-federdat-gpg"
_PAID = date(2026, 7, 15)


def _read(ccnl_id: str, run: PayrollRun | None, paid: date) -> date | None:
    tctx = TemporalContext.from_period(2026, 6, paid)
    moved = with_pay_day(tctx, load_ccnl(ccnl_id), run)
    assert moved.competence == date(2026, 6, 1)
    assert moved.pay == (moved.pay_from or moved.competence)
    return moved.pay_from


@pytest.mark.parametrize(
    ("ccnl_id", "run", "paid", "day"),
    [
        (_GUARDS, PayrollRun.fourteenth(2026, 6), _PAID, date(2026, 7, 1)),
        (_GUARDS, PayrollRun.fourteenth(2026, 6), date(2026, 7, 1), date(2026, 7, 1)),
        (_GUARDS, PayrollRun.fourteenth(2026, 6), date(2026, 9, 1), date(2026, 7, 1)),
        (_GUARDS, PayrollRun.fourteenth(2026, 6), date(2026, 6, 30), None),
        (_GUARDS, PayrollRun.regular(2026, 6), _PAID, None),
        (_GUARDS, None, _PAID, None),
        ("commercio-confcommercio", PayrollRun.fourteenth(2026, 6), _PAID, None),
        ("alimentari-pmi-unionalimentari", PayrollRun.fourteenth(2026, 6), _PAID, None),
    ],
    ids=[
        "july",
        "first-of-july",
        "late",
        "paid-in-june",
        "regular",
        "no-run",
        "pay-of-30-june",
        "no-clause",
    ],
)
def test_the_day_of_the_pay(
    ccnl_id: str, run: PayrollRun | None, paid: date, day: date | None
) -> None:
    """The first of July for a 14th paid from then on, by a clause without a day."""
    assert _read(ccnl_id, run, paid) == day


def _pay(kind: Literal["thirteenth", "fourteenth"], month: int) -> ExtraMonthPay:
    source = RuleProvenance(status=ProvenanceStatus.ASSUMED)
    return ExtraMonthPay(kind=kind, month=month, provenance=source)


_NOVEMBER, _JUNE = _pay("thirteenth", 11), _pay("fourteenth", 6)
_DECEMBER_RUN = PayrollRun.thirteenth(2026, 12)


@pytest.mark.parametrize(
    ("run", "last"),
    [
        (_DECEMBER_RUN, date(2026, 11, 30)),
        (PayrollRun.thirteenth(2026, 11), date(2026, 11, 30)),
        (PayrollRun.thirteenth(2027, 1), date(2026, 11, 30)),
        (PayrollRun.fourteenth(2026, 7), date(2026, 6, 30)),
        (PayrollRun.regular(2026, 12), None),
        (None, None),
    ],
)
def test_the_last_day_of_the_month_whose_pay_it_is(
    run: PayrollRun | None, last: date | None
) -> None:
    """The month of the clause of that extra month, before the run."""
    assert pay_until((_NOVEMBER, _JUNE), run, None) == last


def test_an_extra_month_without_the_clause_has_no_month() -> None:
    """The rule of one extra month says nothing of the other."""
    assert pay_until((_JUNE,), _DECEMBER_RUN, None) is None
    assert pay_until((), _DECEMBER_RUN, None) is None


@pytest.mark.parametrize(
    ("hired", "last"),
    [(date(2026, 11, 30), date(2026, 11, 30)), (date(2026, 12, 1), None)],
)
def test_a_later_hire_had_no_pay_in_that_month(hired: date, last: date | None) -> None:
    """Hired on its last day he had one."""
    period = EmploymentPeriod(hired)
    assert pay_until((_NOVEMBER,), _DECEMBER_RUN, period) == last


@pytest.mark.parametrize(
    ("hired", "day"),
    [(date(2020, 1, 1), date(2026, 11, 1)), (date(2026, 12, 1), None)],
)
def test_the_tables_are_those_of_the_first_day_of_the_month(
    hired: date, day: date | None
) -> None:
    """As the ordinary pay of November reads them, whatever the day of payment."""
    ccnl = load_ccnl("commercio-confcommercio")
    parameters = ccnl.parameters.model_copy(update={"extra_month_pay": (_NOVEMBER,)})
    tctx = TemporalContext.from_period(2026, 12, date(2026, 12, 18))

    moved = with_pay_day(
        tctx,
        ccnl.model_copy(update={"parameters": parameters}),
        _DECEMBER_RUN,
        EmploymentPeriod(hired),
    )

    assert moved.pay_from == day
    assert moved.competence == date(2026, 12, 1)
